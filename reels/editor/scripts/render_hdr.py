"""Monta el reel desde los ORIGINALES del Drive + la capa de textos de Remotion.

SALIDA=original (por defecto, orden de Jan 21/12: «no me edites los colores»): el color es EXACTAMENTE el del original.
  - Clips del iPhone (HLG + Dolby Vision 8.4): mismos píxeles HLG, sin tonemap ni ajustes, y se copian del original
    los metadatos Dolby Vision de cada fotograma (RPU) y las cajas dvvC/amve (dolby.py). Así el iPhone/Instagram lo
    muestran igual que el clip original. Sin esos metadatos el iPhone lo enseña como HLG «pelado» (quemado/lavado).
  - Clips/fotos SDR: tal cual, en H.264 SDR.
SALIDA=vivo: SDR con tonemap + saturación. DESCARTADO por Jan («los colores salen horrible»): no usar.
SALIDA=hdr: HLG sin Dolby Vision (lo que se entregó el 18/12; se veía distinto a los originales).

Uso: RAW_DIR=<originales> [SALIDA=original|vivo|hdr] python3 render_hdr.py <public_dir> <out_dir> plan.json [plan2.json ...]
Sirve para clips con voz (plan con hdr.src/segs) y para BÁSICOS (planos de la biblioteca o propios con "raw"; fotos incluidas).
Planos: "reverse": true lo reproduce al revés (boomerang = el mismo tramo al revés y luego normal)."""
import json, os, subprocess, sys, tempfile

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import dolby

public_dir, out_dir, *plans = sys.argv[1:]
os.makedirs(out_dir, exist_ok=True)
FPS = 30
RAW_DIR = os.environ.get('RAW_DIR', '')  # originales del Drive: <drive_id>__<archivo>
CAT = os.path.join(here, '../../biblioteca/catalogo.json')
SALIDA = os.environ.get('SALIDA', 'original')

# capa de textos sRGB (Remotion) -> HLG BT.2020 con el blanco del texto a 203 nits (blanco de referencia HDR, como los textos de Instagram)
# (el alfa va aparte: zscale lo pasaría a rango limitado y el fondo quedaría oscurecido)
OV_HLG = ("[1:v]format=yuva444p12le,split[oc][oa];[oa]alphaextract,format=gray10le[oal];"
          "[oc]format=gbrpf32le,zscale=tin=bt709:pin=bt709:t=linear:p=bt709:npl=203,zscale=p=bt2020:t=arib-std-b67:npl=203,"
          "zscale=m=bt2020nc:r=tv,format=yuv420p10le[occ];[occ][oal]alphamerge,format=yuva420p10le[ov]")
OV_SDR = "[1:v]format=yuva420p[ov]"
# SDR (bt709) -> HLG (solo si un reel mezcla clips HDR y SDR)
SDR2HLG = ("format=gbrpf32le,zscale=tin=bt709:pin=bt709:t=linear:p=bt709:npl=203,zscale=p=bt2020:t=arib-std-b67:npl=203,"
           "zscale=m=bt2020nc:r=tv,format=yuv420p10le")
VIVO_HLG = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,"
            "tonemap=mobius:param=0.4:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=saturation={sat}:contrast=1.04")
VIVO_SDR = "format=yuv420p,eq=saturation={sat}:contrast=1.02"

HLG_TAGS = ['-color_primaries', 'bt2020', '-color_trc', 'arib-std-b67', '-colorspace', 'bt2020nc', '-color_range', 'tv']
X265 = 'colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:log-level=error'
ENC_SDR = ['-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-maxrate', '16M', '-bufsize', '32M', '-profile:v', 'high',
           '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv']


def es_hlg(f):
    return subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=color_transfer', '-of', 'csv=p=0', f],
                          capture_output=True, text=True).stdout.strip().strip(',') == 'arib-std-b67'  # ffprobe añade «,» si hay side data


def es_foto(f):
    return f.lower().endswith(('.jpg', '.jpeg', '.png', '.heic'))


def raw_de(shot):
    if shot.get('raw'): return shot['raw']
    cid = os.path.splitext(os.path.basename(shot['src']))[0]
    cat = json.load(open(CAT)); cat = cat if isinstance(cat, list) else cat['clips']
    c = next(x for x in cat if x['id'] == cid)
    return next(os.path.join(RAW_DIR, f) for f in os.listdir(RAW_DIR) if f.startswith(c['drive_id'] + '__'))


def color(f, sh, salida_hdr):
    """Cadena de color de un plano. En 'original' no se toca nada (solo el formato de píxel del propio original)."""
    hlg = es_hlg(f)
    if SALIDA == 'vivo':
        return (VIVO_HLG if hlg else VIVO_SDR).format(sat=(sh or {}).get('sat', 1.18 if hlg else 1.06))
    if salida_hdr:
        return 'format=yuv420p10le' if hlg else SDR2HLG
    return 'format=yuv420p'


def base_de_planos(plan, salida_hdr):
    """Reels BÁSICOS: monta los planos (clipStart, dur, rate, zoom, foco x/y, reverse) desde los originales. Sin audio."""
    ins, fc = [], []
    for i, sh in enumerate(plan['shots']):
        f = raw_de(sh)
        ins += (['-loop', '1', '-t', str(sh['dur'] + 0.5)] if es_foto(f) else []) + ['-i', f]
        rate = sh.get('rate', 1)
        x, y, z = sh.get('x', 0.5), sh.get('y', 0.5), sh.get('zoom', 1)
        fc.append(f"[{i}:v]trim=start={sh['clipStart']:.3f}:duration={sh['dur'] * rate:.3f},setpts=(PTS-STARTPTS)/{rate},fps={FPS},"
                  f"scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,scale=iw*{z}:ih*{z}:flags=lanczos,"
                  f"crop=1080:1920:(iw-1080)*{x}:(ih-1920)*{y},setsar=1," + color(f, sh, salida_hdr)
                  + (",reverse,setpts=PTS-STARTPTS" if sh.get('reverse') else '') + f",trim=duration={sh['dur']:.3f}[p{i}]")
    n = len(plan['shots'])
    fc.append(''.join(f'[p{i}]' for i in range(n)) + f"concat=n={n}:v=1:a=0[base]")
    return ins, fc


def mapa_planos(plan, nframes):
    """Para cada fotograma del reel: (original, segundo del original) del que sale. Sirve para copiar su Dolby Vision."""
    out = []
    for sh in plan['shots']:
        f, rate = raw_de(sh), sh.get('rate', 1)
        n = round(sh['dur'] * FPS)
        for j in range(n):
            i = n - 1 - j if sh.get('reverse') else j
            out.append((f, sh['clipStart'] + i / FPS * rate))
    return (out + out[-1:] * nframes)[:nframes]


def mapa_voz(src, segs, nframes):
    out, acum = [], []
    for a, b in segs:
        acum += [a + k / FPS for k in range(round((b - a) * FPS))]
    for k in range(nframes):
        out.append((src, acum[min(k, len(acum) - 1)]))
    return out


def codificar(rid, ins, fc, mapa_fn, duracion, salida_hdr, audio):
    """Codifica [out] (+[aout]). En HDR con originales Dolby Vision copia sus metadatos fotograma a fotograma."""
    out = os.path.join(out_dir, rid + '.mp4')
    aud_args = ['-map', '[aout]', '-c:a', 'aac', '-b:a', '192k'] if audio else ['-an']
    if not salida_hdr:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[out]', *aud_args,
                        '-t', f'{duracion:.3f}', *ENC_SDR, '-movflags', '+faststart', out], check=True)
        return out, 'SDR original'
    nframes = round(duracion * FPS)
    mapa = mapa_fn(nframes)
    fuentes = {f for f, _ in mapa}
    cajas = {f: dolby.cajas_dovi(f) for f in fuentes}
    dovi = all(cajas[f] for f in fuentes) and SALIDA == 'original'
    tmp = tempfile.mkdtemp(dir=out_dir)
    hevc = os.path.join(tmp, 'v.hevc')
    x265 = X265 + (':aud=1:bframes=0' if dovi else '')
    cmd = ['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[out]', '-frames:v', str(nframes),
           '-c:v', 'libx265', '-preset', 'medium', '-crf', os.environ.get('CRF', '16'), '-pix_fmt', 'yuv420p10le', '-profile:v', 'main10',
           '-x265-params', x265, *HLG_TAGS, '-f', 'hevc', hevc]
    if audio:
        cmd += ['-map', '[aout]', '-t', f'{duracion:.3f}', '-c:a', 'aac', '-b:a', '192k', os.path.join(tmp, 'a.m4a')]
    subprocess.run(cmd, check=True)
    if dovi:
        tramos = {}
        for f, t in mapa:
            lo, hi = tramos.get(f, (t, t))
            tramos[f] = (min(lo, t), max(hi, t))
        fuente = {f: dolby.Fuente(f, *tramos[f]) for f in fuentes}
        inj = os.path.join(tmp, 'dv.hevc')
        dolby.inyectar(hevc, inj, [fuente[f].en(t) for f, t in mapa])
        hevc = inj
    mux = ['ffmpeg', '-v', 'error', '-y', '-f', 'hevc', '-r', str(FPS), '-i', hevc]
    if audio:
        mux += ['-i', os.path.join(tmp, 'a.m4a')]
    mux += ['-map', '0:v'] + (['-map', '1:a'] if audio else []) + ['-c', 'copy', '-tag:v', 'hvc1', *HLG_TAGS, out]
    subprocess.run(mux, check=True)  # sin +faststart: el moov va al final y se le pueden añadir cajas
    if dovi:
        dolby.anadir_cajas(out, cajas[next(iter(fuentes))])
    for f in os.listdir(tmp): os.remove(os.path.join(tmp, f))
    os.rmdir(tmp)
    return out, 'HDR original + Dolby Vision' if dovi else 'HDR original'


for plan_path in plans:
    plan = json.load(open(plan_path))
    rid = plan['id']
    ov_plan = os.path.join(out_dir, f'{rid}.overlay.json')
    json.dump({**plan, 'overlay': True}, open(ov_plan, 'w'), ensure_ascii=False)
    subprocess.run(['node', os.path.join(here, 'render.mjs'), public_dir, out_dir, ov_plan], check=True)
    ov = os.path.join(out_dir, f'{rid}.overlay.mov')
    if not isinstance(plan.get('hdr'), dict):  # BÁSICOS: se monta desde los planos
        fuentes = [raw_de(sh) for sh in plan['shots']]
        salida_hdr = SALIDA != 'vivo' and any(es_hlg(f) for f in fuentes)
        ins, fc = base_de_planos(plan, salida_hdr)
        k = len(plan['shots'])
        fc.append((OV_HLG if salida_hdr else OV_SDR).replace('[1:v]', f'[{k}:v]'))
        fc.append("[base][ov]overlay=format=yuv420p10:eof_action=pass,format=yuv420p10le[out]" if salida_hdr
                  else "[base][ov]overlay=format=yuv420:eof_action=pass,format=yuv420p[out]")
        out, modo = codificar(rid, ins + ['-i', ov], fc, lambda n: mapa_planos(plan, n), plan['duration'], salida_hdr, False)
    else:  # clip con voz
        src, segs = plan['hdr']['src'], plan['hdr']['segs']
        salida_hdr = SALIDA != 'vivo' and es_hlg(src)
        n = len(segs)
        fc = [f"[0:v]split={n}" + ''.join(f'[vs{i}]' for i in range(n)), f"[0:a:0]asplit={n}" + ''.join(f'[as{i}]' for i in range(n))]
        for i, (a, b) in enumerate(segs):
            fc.append(f"[vs{i}]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS[v{i}]")
            fc.append(f"[as{i}]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={max(0, b - a - 0.01):.3f}:d=0.01[a{i}]")
        fc.append(''.join(f'[v{i}][a{i}]' for i in range(n)) + f"concat=n={n}:v=1:a=1[vc][ac]")
        fc.append(f"[vc]fps={FPS},scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,"
                  + color(src, None, salida_hdr) + "[base]")
        fc.append(OV_HLG if salida_hdr else OV_SDR)
        fc.append("[base][ov]overlay=format=yuv420p10:eof_action=pass,format=yuv420p10le[out]" if salida_hdr
                  else "[base][ov]overlay=format=yuv420:eof_action=pass,format=yuv420p[out]")
        fc.append("[ac]highpass=f=70,loudnorm=I=-14:TP=-1.0:LRA=9,aresample=48000[aout]")
        dur = sum(b - a for a, b in segs)
        out, modo = codificar(rid, ['-i', src, '-i', ov], fc, lambda nf: mapa_voz(src, segs, nf), dur, salida_hdr, True)
    for f in (ov, ov_plan): os.remove(f)
    print(f"{rid}: {modo} {os.path.getsize(out) / 1e6:.1f} MB -> {out}")
