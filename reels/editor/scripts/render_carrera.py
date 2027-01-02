"""Edits dinámicos de vídeos de competición: zoom que sigue al atleta, rampas de velocidad, golpes de zoom y barridos.
SIN texto y SIN tocar el color (solo recorte, escalado y mezcla de fotogramas en movimiento).

Uso: python3 render_carrera.py <out_dir> plan.json [plan2.json ...]

Todo va en una rejilla de 120 BPM (1 pulso = 15 fotogramas a 30 fps): cualquier canción a ~120 BPM cae en los cortes.
Tramo: {"a": inicio en el original (s), "n": duración en pulsos, "v": velocidad o [[u, vel], ...] (u = 0-1 del tramo),
        "z": zoom o [z0, z1], "xy": "track" | [[t, x, y], ...] (px del original girado), "ax"/"ay": dónde queda el atleta (0-1),
        "punch": golpe de zoom al entrar, "pulse": latido de zoom en cada pulso, "shake": sacudida al entrar (px),
        "wi"/"wo": barrido de entrada/salida (fotogramas), "aud": "amb" | "sub" (amortiguado + latido), "hit": impacto al entrar}
"datos" (opcional): {"t0": instante del disparo, "pasos": [instante de cada paso por meta], "vuelta_m": 200} pinta distancia, ritmo, tiempo y
recorrido sincronizados con el instante real de cada fotograma (datos_carrera.mjs); en el último paso sale la tarjeta final.
Encuadre por cabeza: "cab" (altura en px a la que queda la coronilla de Jan) y "alto" (px que mide su cuerpo, o [a, b]); usa plan["cabeza"]
(seguir_cabeza.py) o "xyh": [[t, x, coronilla, altura], ...] a mano. Así el texto nunca lo tapa.
"textos" (opcional): tarjetas seguidas [{"n": pulsos, "t": "texto con *cursiva*", "pill", "vuelta", "cta", "lista", "vis", "check", "sigue"}, ...]
con "estilo_texto" y "y" comunes en el plan, o "estilo" e "y" propios de una tarjeta (textos_reel.mjs). {crono} en el texto = tiempo de carrera en ese instante.
MEZCLA de vídeos: cada tramo puede llevar su "src" (todos HLG o todos SDR) y un encuadre "fijo": [zoom, x, y] o [[zoom0, zoom1], x, y], con x/y = 0-1
(qué lado se conserva: y 0 = se ve la parte de arriba, así la cabeza baja y deja sitio al texto); admite "punch" (golpe de zoom al cortar). "mudo": true en el plan = sin sonido (la música la pone Jan).
track.json: lista de tramos [[t, x, y], ...] con la posición del atleta (tracker automático)."""
import functools, json, math, os, shutil, subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dolby

out_dir, *plans = sys.argv[1:]
os.makedirs(out_dir, exist_ok=True)
FPS, W, H, PULSO, SR = 30, 1080, 1920, 15, 48000


@functools.lru_cache(None)
def probe(src):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,color_transfer:stream_side_data=rotation',
                        '-of', 'json', src], capture_output=True, text=True, check=True).stdout
    s = json.loads(o)['streams'][0]
    rot = next((abs(int(d.get('rotation', 0))) for d in s.get('side_data_list', []) if 'rotation' in d), 0)
    w, h = (s['height'], s['width']) if rot in (90, 270) else (s['width'], s['height'])
    return w, h, s.get('color_transfer') == 'arib-std-b67'


def camino(pts, suave=0.16, fps=60):
    p = np.array(sorted(pts), float)
    t = np.arange(p[0, 0], p[-1, 0] + 1e-6, 1 / fps)
    r = max(1, int(suave * fps)); k = np.hanning(2 * r + 3)[1:-1]; k /= k.sum()
    c = []
    for j in (1, 2):
        v = np.pad(np.interp(t, p[:, 0], p[:, j]), r, mode='edge')
        c.append(np.convolve(v, k, 'valid'))
    return lambda x: (float(np.interp(x, t, c[0])), float(np.interp(x, t, c[1])))


def perfil(v, u):
    if not isinstance(v, list): return v
    us = [q[0] for q in v]; j = int(np.searchsorted(us, u))
    if j <= 0: return v[0][1]
    if j >= len(v): return v[-1][1]
    f = (u - us[j - 1]) / (us[j] - us[j - 1]); f = f * f * (3 - 2 * f)
    return v[j - 1][1] + (v[j][1] - v[j - 1][1]) * f


def tiempos(sg):
    n = sg['n'] * PULSO; t, ts = sg['a'], []
    for i in range(n):
        ts.append(t); t += perfil(sg.get('v', 1), i / max(1, n - 1)) / FPS
    return ts, t


def barrido(a, largo, desp):
    """Desenfoque horizontal (barrido de cámara) con bordes en espejo, sobre un plano (Y, U o V)."""
    w = a.shape[1]; L = max(1, int(largo)); cs = np.cumsum(np.pad(a, ((0, 0), (w, w)), mode='reflect'), axis=1, dtype=np.float64)
    x = np.arange(w) + w + int(desp)
    return (cs[:, np.clip(x + L // 2, 0, 3 * w - 1)] - cs[:, np.clip(x + L // 2 - L, 0, 3 * w - 1)]) / L


CABEZA = {}


def encuadre_cabeza(sg, ts, sw, sh, rng, rid):
    """Zoom automático para que el cuerpo mida "alto" px y la coronilla quede fija en y = "cab"."""
    if 'xyh' in sg: c = sg['xyh']; s1, s2 = 0.3, 0.5
    else:
        c = next((c for c in CABEZA['tr'] if c[0][0] - 0.05 <= ts[0] and ts[-1] <= c[-1][0] + 0.15), None); s1, s2 = 0.1, 0.6
        if c is None: raise SystemExit(f'{rid}: sin cabeza entre {ts[0]:.2f} y {ts[-1]:.2f}')
    pos = camino([[q[0], q[1], q[2]] for q in c], s1); alt = camino([[q[0], q[3], 0] for q in c], s2)
    al = sg.get('alto', 620); a0, a1 = al if isinstance(al, list) else (al, al); n = len(ts); fase = rng.uniform(0, 6.28, 4); r = []
    for i, t in enumerate(ts):
        u = i / max(1, n - 1); a = a0 + (a1 - a0) * u * u * (3 - 2 * u); z = min(max(a / (alt(t)[0] * W / 720), 1), sg.get('zmax', 2.35))
        z *= 1 + sg.get('punch', 0) * math.exp(-i / 3.5); cw, ch = sw / z, sh / z; x, y = pos(t)
        x0 = x * sw / 720 - cw * sg.get('ax', 0.5); y0 = y * sh / 1280 - ch * sg['cab'] / H
        if sg.get('shake'):
            e = sg['shake'] * math.exp(-i / 5) * cw / W; x0 += e * math.sin(i * 2.3 + fase[0]); y0 += e * math.sin(i * 2.9 + fase[1])
        r.append((min(max(x0, 0), sw - cw), min(max(y0, 0), sh - ch), cw, ch))
    return r


def encuadres(sg, tr, sw, sh, rng, rid):
    """Instante del original y recorte (x0, y0, ancho, alto) de cada fotograma de salida del tramo."""
    ts, fin = tiempos(sg); n = len(ts)
    if 'fijo' in sg:
        z, fx_, fy = sg['fijo']; z0, z1 = z if isinstance(z, list) else (z, z); alt = min(sh, sw * H / W)  # un original 3:4 se recorta a 9:16, no se deforma
        ch = [alt / ((z0 + (z1 - z0) * i / max(1, n - 1)) * (1 + sg.get('punch', 0) * math.exp(-i / 3.5))) for i in range(n)]
        return ts, fin, [((sw - h * W / H) * fx_, (sh - h) * fy, h * W / H, h) for h in ch]
    if 'cab' in sg: return ts, fin, encuadre_cabeza(sg, ts, sw, sh, rng, rid)
    if sg.get('xy', 'track') == 'track':
        cand = [c for c in tr if c[0][0] - 0.3 <= sg['a'] <= c[-1][0] + 0.3]
        if not cand: raise SystemExit(f"{rid}: sin seguimiento en {sg['a']}")
        pos = camino(cand[0])
    else: pos = camino(sg['xy'], 0.3)
    z = sg.get('z', 1); z0, z1 = z if isinstance(z, list) else (z, z); fase = rng.uniform(0, 6.28, 4); cajas = []
    for i, t in enumerate(ts):
        u = i / max(1, n - 1); zz = z0 + (z1 - z0) * u * u * (3 - 2 * u)
        zz *= 1 + sg.get('punch', 0) * math.exp(-i / 3.5)
        if sg.get('pulse') and i >= PULSO: zz *= 1 + sg['pulse'] * math.exp(-(i % PULSO) / 3.5)
        zz = max(1.0, zz); cw, ch = sw / zz, sh / zz
        cx, cy = pos(t); x0 = cx * sw / 720 - cw * sg.get('ax', 0.5); y0 = cy * sh / 1280 - ch * sg.get('ay', 0.42)  # track sobre 720x1280
        if sg.get('shake'):
            e = sg['shake'] * math.exp(-i / 5) * cw / W
            x0 += e * math.sin(i * 2.3 + fase[0]); y0 += e * math.sin(i * 2.9 + fase[1])
        cajas.append((min(max(x0, 0), sw - cw), min(max(y0, 0), sh - ch), cw, ch))
    return ts, fin, cajas


ALTO_DATOS = 1360


def capa_datos(plan, origen, tmp):
    """PNG con los datos de cada fotograma. Distancia: exacta en cada paso por meta e interpolada (monótona) entre pasos."""
    d = plan['datos']; t = np.array([d['t0'], *d['pasos']], float); m = np.arange(len(t)) * d['vuelta_m']; h = np.diff(t); v = np.diff(m) / h
    s = np.array([v[0] * 0.9, *(2 * v[1:] * v[:-1] / (v[1:] + v[:-1])), v[-1]])  # pendientes de Hermite monótonas
    fotos = []; kf = next((i for i, x in enumerate(origen) if x >= t[-1] - 1e-6), len(origen))
    for i, x in enumerate(origen):
        x = min(max(x, t[0] + 0.01), t[-1]); j = min(int(np.searchsorted(t, x, 'right')) - 1, len(h) - 1); q = (x - t[j]) / h[j]
        dist = (m[j] * (1 + 2 * q) * (1 - q) ** 2 + h[j] * s[j] * q * (1 - q) ** 2 + m[j + 1] * q * q * (3 - 2 * q) + h[j] * s[j + 1] * q * q * (q - 1))
        fin = i >= kf; seg = d['tiempo'] if fin else x - t[0]; dist = m[-1] if fin else min(dist, m[-1] - 0.5); r = int(seg / (dist / 1000))
        fotos.append(dict(km=f'{int(dist / 10 + 1e-9) / 100:.2f} km'.replace('.', ','), ritmo=f'{r // 60}:{r % 60:02d} /km', tiempo=f'{int(seg) // 60}m {int(seg) % 60:02d}s',
                          u=round(float(dist) / d['vuelta_m'], 4), fin=1 if fin else 0, g=round(math.exp(-(i - kf) / 3), 4) if fin else 0))
    ruta = os.path.join(tmp, 'estados.json'); json.dump({'alto': ALTO_DATOS, 'fotos': fotos}, open(ruta, 'w'))
    dd = os.path.join(tmp, 'datos'); subprocess.run(['node', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'datos_carrera.mjs'), ruta, dd], check=True)
    return dd


def capa_textos(plan, origen, tmp):
    """Un PNG por estado distinto (tarjeta, entrada, crono); devuelve la ruta que toca en cada fotograma."""
    est, clave, ind, i = [], {}, [], 0; d = plan.get('datos', {})
    for j, c in enumerate(plan['textos']):
        ant = plan['textos'][j - 1] if j else {}
        for q in range(c['n'] * PULSO):
            e = {k: v for k, v in c.items() if k not in ('n', 'sigue')}; e.update(estilo=c.get('estilo', plan.get('estilo_texto', '')), y=c.get('y', plan.get('y', 670)))
            e.setdefault('tam', 76 if e['estilo'] == 'caja' else 84); e['k'] = 4 if c.get('sigue') or not j else min(q, 4)
            if c.get('cta'): e['kc'] = 4 if ant.get('cta') == c['cta'] else min(q, 4)
            if '{crono}' in c.get('t', ''):
                x = origen[i]; x = d['tiempo'] if x >= d['pasos'][-1] - 1e-6 else x - d['t0']; e['t'] = c['t'].replace('{crono}', f'{int(x) // 60}m {int(x) % 60:02d}s')
            k = json.dumps(e, sort_keys=True); clave.setdefault(k, len(est)); ind.append(clave[k]); i += 1
            if clave[k] == len(est): est.append(e)
    if i != len(origen): raise SystemExit(f"{plan['id']}: los textos duran {i / PULSO:g} pulsos y los planos {len(origen) / PULSO:g}")
    ruta = os.path.join(tmp, 'textos.json'); json.dump({'alto': ALTO_DATOS, 'estados': est}, open(ruta, 'w')); dd = os.path.join(tmp, 'textos')
    subprocess.run(['node', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textos_reel.mjs'), ruta, dd], check=True)
    return [os.path.join(dd, f'{k:04d}.png') for k in ind]


def blanco_para(y, al):
    """Nits del blanco del texto en HLG: siempre por encima de lo que tiene detrás (un cielo de atardecer llega a 450 y dejaba gris un blanco de 300)."""
    m = np.asarray(al) > 0.3; f = y[:al.shape[0]][m]
    if not f.size: return 300
    e = (math.exp(((float(np.percentile(f, 85)) - 64) / 876 - 0.55991073) / 0.17883277) + 0.28466892) / 12
    return int(min(max(300, 1200 * e ** 1.2), 600) / 25) * 25


def capa_yuv(png, hlg, nits=300):
    """sRGB con alfa -> Y, U, V del vídeo en 10 bits (blanco a 300 nits o más en HLG: a 203 quedaba gris junto a las líneas de la pista) y su alfa a escala 1 y 1/2."""
    q = np.asarray(Image.open(png).convert('RGBA'), np.float32) / 255; c, al = q[..., :3], q[..., 3]
    if hlg:
        c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4) @ np.array([[.6274, .0691, .0164], [.3293, .9195, .0880], [.0433, .0114, .8956]], np.float32) * (nits / 1000)
        lum = np.maximum(c @ np.array([.2627, .6780, .0593], np.float32), 1e-6); e = c * lum[..., None] ** (-1 / 6)
        c = np.where(e <= 1 / 12, np.sqrt(3 * np.maximum(e, 0)), 0.17883277 * np.log(np.maximum(12 * e - 0.28466892, 1e-6)) + 0.55991073); kr, kb = .2627, .0593
    else: kr, kb = .2126, .0722
    y = kr * c[..., 0] + (1 - kr - kb) * c[..., 1] + kb * c[..., 2]
    med = lambda a: a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2).mean((1, 3))
    a2 = med(al); peso = np.maximum(a2, 1e-6)
    u, v = (med((c[..., k] - y) / d * al) / peso for k, d in ((2, 2 * (1 - kb)), (0, 2 * (1 - kr))))
    return (64 + 876 * y, al), (512 + 896 * u, a2), (512 + 896 * v, a2)


def video(plan, sw, sh, hlg, ruta):
    """Recorta y escala los planos Y, U y V del original en 10 bits: nunca se convierte a RGB ni a otro espacio de color.
    Devuelve el instante del original de cada fotograma (para copiar su Dolby Vision)."""
    tr = json.load(open(plan['track'])) if plan.get('track') else []; CABEZA['tr'] = json.load(open(plan['cabeza'])) if plan.get('cabeza') else []; dur = sum(q['n'] for q in plan['segs']) * PULSO / FPS
    mbps = min(18, float(os.environ.get('MAX_MB', 29)) * 8 / dur * 0.93 - 0.2); vbv = f'{int(mbps * 1000)}'; crf = os.environ.get('CRF', '17')
    if hlg:
        cod = ['-c:v', 'libx265', '-preset', os.environ.get('PRESET', 'medium'), '-crf', crf, '-pix_fmt', 'yuv420p10le', '-profile:v', 'main10', '-x265-params',
               f'colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:log-level=error:aud=1:bframes=0:vbv-maxrate={vbv}:vbv-bufsize={vbv}',
               '-color_primaries', 'bt2020', '-color_trc', 'arib-std-b67', '-colorspace', 'bt2020nc', '-color_range', 'tv', '-f', 'hevc']
    else:
        cod = ['-c:v', 'libx264', '-preset', 'slow', '-crf', crf, '-maxrate', vbv + 'k', '-bufsize', vbv + 'k', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
               '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-f', 'mp4']
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuv420p10le', '-s', f'{W}x{H}', '-r', str(plan.get('fps_final', FPS)), '-i', '-', *cod, ruta], stdin=subprocess.PIPE)
    capas = None
    todos = [t for sg in plan['segs'] for t in tiempos(sg)[0]]
    if plan.get('textos'):
        lt = capa_textos(plan, todos, os.path.dirname(ruta)); memo = functools.lru_cache(4)(lambda f, nits: capa_yuv(f, hlg, nits)); capas = iter(lt)
    elif plan.get('datos'):
        dd = capa_datos(plan, todos, os.path.dirname(ruta))
        capas = (capa_yuv(os.path.join(dd, f), hlg) for f in sorted(os.listdir(dd)))
    rng = np.random.default_rng(7); origen = []
    for sg in plan['segs']:
        src = sg.get('src', plan['src']); sw, sh, h2 = probe(src)
        if h2 != hlg: raise SystemExit(f"{plan['id']}: no se pueden mezclar clips HDR y SDR sin tocar el color ({src})")
        ts, fin, cajas = encuadres(sg, tr, sw, sh, rng, plan['id']); n = len(ts); a = max(0, sg['a'] - 0.02); origen += [(src, t) for t in ts]
        hiper = (fin - ts[0]) / n * FPS >= 6; red = 2 if hiper and sw >= 2160 else 1; fd = 30 if hiper else 60
        # solo se saca de ffmpeg la zona que se va a ver (4K entero sería carísimo)
        X = int(min(c[0] for c in cajas)) // 4 * 4; Y = int(min(c[1] for c in cajas)) // 4 * 4
        w = min(sw - X, (math.ceil(max(c[0] + c[2] for c in cajas)) - X + 7) // 4 * 4); h = min(sh - Y, (math.ceil(max(c[1] + c[3] for c in cajas)) - Y + 7) // 4 * 4)
        dec = subprocess.Popen(['ffmpeg', '-v', 'error', *(['-skip_frame', 'noref'] if hiper else []), '-ss', f'{a:.3f}', '-i', src, '-t', f'{fin - a + 0.3:.3f}',
                                '-map', '0:v:0', '-vf', f'fps={fd},crop={w}:{h}:{X}:{Y}' + (f',scale={w // red}:{h // red}:flags=area' if red > 1 else '') + ',format=yuv420p10le',
                                '-f', 'rawvideo', '-'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        w //= red; h //= red; tam = w * h * 3; k = -1; cola = []

        def planos(b):
            v = np.frombuffer(b, '<u2'); q = w * h
            return v[:q].reshape(h, w), v[q:q + q // 4].reshape(h // 2, w // 2), v[q + q // 4:].reshape(h // 2, w // 2)
        for i, (t, (x0, y0, cw, ch)) in enumerate(zip(ts, cajas)):
            want = round((t - a) * fd); sig = ts[i + 1] if i + 1 < n else fin; pasos = (sig - t) * fd
            tope = max(want, round((sig - a) * fd) - 1) if hiper else want
            while k < tope:
                b = dec.stdout.read(tam)
                if len(b) < tam: break
                k += 1; cola.append((k, b)); cola = cola[-(40 if hiper else 4):]
            if not cola: raise SystemExit(f"{plan['id']}: no se pudo leer el original en {t:.2f}")
            sel = [q for q in cola if want <= q[0] <= tope] if hiper else []
            if len(sel) > 8: sel = [sel[int(j)] for j in np.linspace(0, len(sel) - 1, 8)]
            if not sel: sel = [min(cola, key=lambda q: abs(q[0] - want))]
            fr = planos(sel[0][1]) if len(sel) == 1 else [np.mean(c, axis=0, dtype=np.float32) for c in zip(*(planos(q[1]) for q in sel))]
            wi, wo = sg.get('wi', 0), sg.get('wo', 0); f = d = 0
            if i < wi: f, d = (1 - i / wi) ** 2, -1
            elif i >= n - wo: f, d = ((i - (n - wo) + 1) / wo) ** 2, 1
            cap = next(capas) if capas else (None,) * 3; ruta_png = cap if isinstance(cap, str) else None
            if ruta_png: cap = memo(ruta_png, nits) if i else (True,) * 3
            for j, (pl, e, cp) in enumerate(zip(fr, (1, 2, 2), cap)):
                r = red * e; caja = [(x0 - X) / r, (y0 - Y) / r, (x0 - X + cw) / r, (y0 - Y + ch) / r]
                caja[2] = min(caja[2], pl.shape[1]); caja[3] = min(caja[3], pl.shape[0])
                im = np.asarray(Image.fromarray(np.ascontiguousarray(pl, np.float32)).resize((W // e, H // e), Image.LANCZOS, box=caja))
                if f > 0.01: im = barrido(im, 620 * f / e, d * 330 * f / e)
                if ruta_png and not i and not j:  # al empezar el plano se mide lo que hay detrás del texto
                    nits = sg.get('blanco') or (blanco_para(im, memo(ruta_png, 300)[0][1]) if hlg else 300); cap = memo(ruta_png, nits)
                if ruta_png: cp = cap[j]
                if cp: im = np.array(im); q = im[:cp[0].shape[0]]; q += (cp[0] - q) * cp[1]
                enc.stdin.write(np.rint(im).clip(4, 1019).astype('<u2').tobytes())
        dec.stdout.close(); dec.terminate(); dec.wait()
    enc.stdin.close()
    if enc.wait(): raise SystemExit('error de ffmpeg al codificar')
    return origen


# ---------- sonido: ambiente real de la carrera + efectos sintetizados (libres de derechos) ----------
def paso_bajo(x, fc):
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X * (1 / (1 + (f / fc) ** 4))[:, None], len(x), axis=0)


def paso_banda(x, f0, f1):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / (1 + (f0 / np.maximum(f, 1)) ** 4) / (1 + (f / f1) ** 4), len(x))


def fx():
    r = np.random.default_rng(3); t = np.arange(int(0.9 * SR)) / SR
    imp = np.sin(2 * np.pi * (45 * t + 75 * 0.09 * (1 - np.exp(-t / 0.09)))) * np.exp(-t / 0.22) * 0.9
    imp += paso_banda(r.normal(size=len(t)), 80, 2500) * np.exp(-t / 0.05) * 0.35
    tw = np.arange(int(0.42 * SR)) / SR / 0.42; w = np.zeros(len(tw)); ru = r.normal(size=len(tw))
    for f0, f1, c in ((250, 900, 0.25), (700, 2500, 0.5), (1800, 6000, 0.72)): w += paso_banda(ru, f0, f1) * np.exp(-((tw - c) / 0.2) ** 2)
    w *= np.sin(np.pi * tw) ** 0.7; w *= 0.45 / np.abs(w).max()
    tl = np.arange(int(0.5 * SR)) / SR
    g = lambda d, a: np.where(tl >= d, np.sin(2 * np.pi * 52 * (tl - d)) * np.exp(-np.maximum(tl - d, 0) / 0.07) * a, 0)
    return imp, w, g(0, 0.8) + g(0.17, 0.5)


def audio(plan, ruta):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', plan['src'], '-map', '0:a:0', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    amb = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)
    total = sum(s['n'] for s in plan['segs']) * PULSO * SR // FPS
    mix = np.zeros((total + SR, 2)); imp, whoosh, lat = fx()

    def pon(x, en, g=1.0):
        en = max(0, int(en)); m = min(len(x), len(mix) - en)
        if m > 0: mix[en:en + m] += (x[:m, None] if x.ndim == 1 else x[:m]) * g
    p = 0
    for sg in plan['segs']:
        d = sg['n'] * PULSO * SR // FPS; f = int(0.03 * SR); i0 = int(sg['a'] * SR)
        x = amb[i0:i0 + d + f].copy()
        if len(x) < d + f: x = np.pad(x, ((0, d + f - len(x)), (0, 0)))
        x /= max(0.02, np.sqrt((x ** 2).mean())) / 0.12
        if sg.get('aud') == 'sub':
            x = paso_bajo(x, 380) * 0.8
            for b in range(0, sg['n'], 2): pon(lat, p + b * PULSO * SR // FPS, 0.75)
        e = np.ones(len(x)); e[:f] = np.linspace(0, 1, f); e[-f:] = np.linspace(1, 0, f)
        pon(x * e[:, None], p)
        if sg.get('wi') or sg.get('wo_prev'): pon(whoosh, p - 0.24 * SR, 0.8)
        if sg.get('hit'): pon(imp, p, sg['hit'])
        p += d
    mix = mix[:total]; mix = np.tanh(mix * 1.1) * 0.9
    fo = int(0.08 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
    wv = ruta + '.wav'
    with wave.open(wv, 'wb') as fh:
        fh.setnchannels(2); fh.setsampwidth(2); fh.setframerate(SR); fh.writeframes((np.clip(mix, -1, 1) * 32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wv, '-af', 'loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000', '-c:a', 'aac', '-b:a', '192k', ruta], check=True)
    os.remove(wv)


for pp in plans:
    plan = json.load(open(pp)); sw, sh, hlg = probe(plan['segs'][0].get('src', plan['src'])); tmp = tempfile.mkdtemp(dir=out_dir)
    v, a, out = os.path.join(tmp, 'v.hevc' if hlg else 'v.mp4'), os.path.join(tmp, 'a.m4a'), os.path.join(out_dir, plan['id'] + '.mp4')
    origen = video(plan, sw, sh, hlg, v); mudo = plan.get('mudo'); fuentes = {f for f, _ in origen}
    if not mudo: audio(plan, a)
    cajas = dolby.cajas_dovi(plan['segs'][0].get('src', plan['src'])) if hlg and all(map(dolby.cajas_dovi, fuentes)) else None
    if cajas:  # Dolby Vision del iPhone: el RPU de cada fotograma del original
        fu = {f: dolby.Fuente(f, min(t for g, t in origen if g == f), max(t for g, t in origen if g == f)) for f in fuentes}; dv = os.path.join(tmp, 'dv.hevc')
        dolby.inyectar(v, dv, [fu[f].en(t) for f, t in origen]); os.remove(v); v = dv
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *(['-f', 'hevc', '-r', str(plan.get('fps_final', FPS))] if hlg else []), '-i', v, *([] if mudo else ['-i', a]), '-map', '0:v', *([] if mudo else ['-map', '1:a']), '-c', 'copy',
                    *(['-tag:v', 'hvc1', '-color_primaries', 'bt2020', '-color_trc', 'arib-std-b67', '-colorspace', 'bt2020nc', '-color_range', 'tv'] if hlg
                      else ['-movflags', '+faststart']), out], check=True)
    if cajas: dolby.anadir_cajas(out, cajas)
    shutil.rmtree(tmp)
    print(f"{plan['id']}: {len(origen) / plan.get('fps_final', FPS):.1f} s · {os.path.getsize(out) / 1e6:.1f} MB · {'HDR original + Dolby Vision' if cajas else 'HLG original' if hlg else 'SDR original'}", flush=True)
