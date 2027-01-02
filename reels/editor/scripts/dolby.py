"""Dolby Vision de los clips del iPhone (perfil 8.4 = HLG + metadatos Dolby Vision por fotograma).

Al recodificar (para poner los textos) ffmpeg 6 pierde los metadatos Dolby Vision y el iPhone muestra el vídeo como
HLG «pelado»: se ve distinto a los originales (más quemado/lavado). Aquí se copian del original, sin tocar los píxeles:
- el RPU (NAL 62) de cada fotograma, en el mismo orden en que se montan los planos (también al revés / cámara lenta),
- las cajas dvvC (configuración Dolby Vision) y amve (entorno de visualización) de la entrada de muestra hvc1.
"""
import bisect, json, os, struct, subprocess

CONT = {b'moov', b'trak', b'mdia', b'minf', b'stbl'}


def _cajas(f, start, end, ruta, out):
    pos = start
    while pos + 8 <= end:
        f.seek(pos)
        size, typ = struct.unpack('>I4s', f.read(8))
        hdr = 8
        if size == 1:
            size = struct.unpack('>Q', f.read(8))[0]
            hdr = 16
        elif size == 0:
            size = end - pos
        r = ruta + [(typ, pos, size)]
        out.append(r)
        if typ in CONT:
            _cajas(f, pos + hdr, pos + size, r, out)
        elif typ == b'stsd':
            _cajas(f, pos + hdr + 8, pos + size, r, out)
        elif typ in (b'hvc1', b'hev1'):
            _cajas(f, pos + hdr + 78, pos + size, r, out)
        pos += size
    return out


def arbol(path):
    with open(path, 'rb') as f:
        f.seek(0, 2)
        return _cajas(f, 0, f.tell(), [], [])


def cajas_dovi(src):
    """Bytes de las cajas dvvC/dvcC y amve del vídeo del original (None si no es Dolby Vision)."""
    res = {}
    with open(src, 'rb') as f:
        for r in arbol(src):
            typ, pos, size = r[-1]
            if typ in (b'dvvC', b'dvcC', b'amve') and len(r) >= 2 and r[-2][0] in (b'hvc1', b'hev1'):
                f.seek(pos)
                res.setdefault(typ, f.read(size))
    if b'dvvC' not in res and b'dvcC' not in res:
        return None
    return res


def rpus(src, t0, t1):
    """[(pts en s, NAL RPU)] del original entre t0 y t1, ordenados por tiempo de presentación."""
    txt = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-read_intervals', f'{max(0, t0 - 1):.3f}%{t1 + 1:.3f}',
                          '-show_entries', 'packet=pts_time,pos,size', '-of', 'json', src], capture_output=True, text=True, check=True).stdout
    out = []
    with open(src, 'rb') as f:  # se saltan los NAL de imagen: solo se lee la longitud de cada uno y el RPU
        for p in json.loads(txt)['packets']:
            pos, fin = int(p['pos']), int(p['pos']) + int(p['size'])
            while pos + 5 <= fin:
                f.seek(pos)
                cab = f.read(5)
                n = int.from_bytes(cab[:4], 'big')
                if (cab[4] >> 1) & 0x3f == 62:
                    f.seek(pos + 4)
                    out.append((float(p['pts_time']), f.read(n)))
                pos += 4 + n
    out.sort(key=lambda x: x[0])
    return out


class Fuente:
    """RPUs de un original, para buscar el del fotograma más cercano a un instante."""

    def __init__(self, src, t0, t1):
        self.lista = rpus(src, t0, t1)
        self.ts = [t for t, _ in self.lista]

    def en(self, t):
        i = bisect.bisect_left(self.ts, t)
        cand = [j for j in (i - 1, i) if 0 <= j < len(self.ts)]
        j = min(cand, key=lambda j: abs(self.ts[j] - t))
        return self.lista[j][1]


def _nals_annexb(b):
    """Divide un flujo Annex B en NALs (sin el código de inicio)."""
    pos, n, starts = 0, len(b), []
    while True:
        i = b.find(b'\x00\x00\x01', pos)
        if i < 0:
            break
        starts.append(i + 3)
        pos = i + 3
    out = []
    for k, s in enumerate(starts):
        e = starts[k + 1] - 3 if k + 1 < len(starts) else n
        nal = b[s:e]
        while nal.endswith(b'\x00'):  # el cero de los códigos de inicio de 4 bytes
            nal = nal[:-1]
        out.append(nal)
    return out


def inyectar(hevc_in, hevc_out, rpus_por_frame):
    """Añade al final de cada unidad de acceso (separadas por AUD, x265 aud=1) el RPU de su fotograma."""
    nals = _nals_annexb(open(hevc_in, 'rb').read())
    aus, cur = [], []
    for nal in nals:
        if (nal[0] >> 1) & 0x3f == 35 and cur:  # AUD = empieza otra unidad de acceso
            aus.append(cur)
            cur = []
        cur.append(nal)
    if cur:
        aus.append(cur)
    if len(aus) != len(rpus_por_frame):
        raise RuntimeError(f'Dolby Vision: {len(aus)} fotogramas codificados y {len(rpus_por_frame)} RPU')
    with open(hevc_out, 'wb') as f:
        for au, rpu in zip(aus, rpus_por_frame):
            for nal in au + [rpu]:
                f.write(b'\x00\x00\x00\x01' + nal)


def anadir_cajas(mp4, cajas):
    """Mete dvvC/amve al final de la entrada hvc1 del mp4 (moov al final: no hay que mover offsets de mdat)."""
    extra = b''.join(cajas.get(k, b'') for k in (b'dvvC', b'dvcC', b'amve'))
    data = bytearray(open(mp4, 'rb').read())
    ruta = next(r for r in arbol(mp4) if r[-1][0] in (b'hvc1', b'hev1'))
    moov = next(p for t, p, s in ruta if t == b'moov')
    mdat = next(r[-1][1] for r in arbol(mp4) if len(r) == 1 and r[-1][0] == b'mdat')
    if moov < mdat:
        raise RuntimeError('Dolby Vision: el moov tiene que ir al final (sin +faststart)')
    typ, pos, size = ruta[-1]
    data[pos + size:pos + size] = extra
    for t, p, s in ruta:  # hvc1, stsd, stbl, minf, mdia, trak, moov crecen
        cur = struct.unpack('>I', data[p:p + 4])[0]
        if cur == 1:
            raise RuntimeError('Dolby Vision: caja de 64 bits no soportada')
        data[p:p + 4] = struct.pack('>I', cur + len(extra))
    open(mp4, 'wb').write(bytes(data))


def es_dovi(src):
    return cajas_dovi(src) is not None
