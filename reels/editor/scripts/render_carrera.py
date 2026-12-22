"""Edits dinámicos de vídeos de competición: zoom que sigue al atleta, rampas de velocidad, golpes de zoom y barridos.
SIN texto y SIN tocar el color (solo recorte, escalado y mezcla de fotogramas en movimiento).

Uso: python3 render_carrera.py <out_dir> plan.json [plan2.json ...]

Todo va en una rejilla de 120 BPM (1 pulso = 15 fotogramas a 30 fps): cualquier canción a ~120 BPM cae en los cortes.
Tramo: {"a": inicio en el original (s), "n": duración en pulsos, "v": velocidad o [[u, vel], ...] (u = 0-1 del tramo),
        "z": zoom o [z0, z1], "xy": "track" | [[t, x, y], ...] (px del original girado), "ax"/"ay": dónde queda el atleta (0-1),
        "punch": golpe de zoom al entrar, "pulse": latido de zoom en cada pulso, "shake": sacudida al entrar (px),
        "wi"/"wo": barrido de entrada/salida (fotogramas), "aud": "amb" | "sub" (amortiguado + latido), "hit": impacto al entrar}
track.json: lista de tramos [[t, x, y], ...] con la posición del atleta (tracker automático)."""
import json, math, os, subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dolby

out_dir, *plans = sys.argv[1:]
os.makedirs(out_dir, exist_ok=True)
FPS, W, H, PULSO, SR = 30, 1080, 1920, 15, 48000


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


def encuadres(sg, tr, sw, sh, rng, rid):
    """Instante del original y recorte (x0, y0, ancho, alto) de cada fotograma de salida del tramo."""
    ts, fin = tiempos(sg); n = len(ts)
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


def video(plan, sw, sh, hlg, ruta):
    """Recorta y escala los planos Y, U y V del original en 10 bits: nunca se convierte a RGB ni a otro espacio de color.
    Devuelve el instante del original de cada fotograma (para copiar su Dolby Vision)."""
    tr = json.load(open(plan['track'])); dur = sum(q['n'] for q in plan['segs']) * PULSO / FPS
    mbps = min(18, float(os.environ.get('MAX_MB', 29)) * 8 / dur * 0.93 - 0.2); vbv = f'{int(mbps * 1000)}'; crf = os.environ.get('CRF', '17')
    if hlg:
        cod = ['-c:v', 'libx265', '-preset', 'medium', '-crf', crf, '-pix_fmt', 'yuv420p10le', '-profile:v', 'main10', '-x265-params',
               f'colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:log-level=error:aud=1:bframes=0:vbv-maxrate={vbv}:vbv-bufsize={vbv}',
               '-color_primaries', 'bt2020', '-color_trc', 'arib-std-b67', '-colorspace', 'bt2020nc', '-color_range', 'tv', '-f', 'hevc']
    else:
        cod = ['-c:v', 'libx264', '-preset', 'slow', '-crf', crf, '-maxrate', vbv + 'k', '-bufsize', vbv + 'k', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
               '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-f', 'mp4']
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuv420p10le', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', *cod, ruta], stdin=subprocess.PIPE)
    rng = np.random.default_rng(7); origen = []
    for sg in plan['segs']:
        ts, fin, cajas = encuadres(sg, tr, sw, sh, rng, plan['id']); n = len(ts); a = max(0, sg['a'] - 0.02); origen += ts
        hiper = (fin - ts[0]) / n * FPS >= 6; red = 2 if hiper and sw >= 2160 else 1; fd = 30 if hiper else 60
        # solo se saca de ffmpeg la zona que se va a ver (4K entero sería carísimo)
        X = int(min(c[0] for c in cajas)) // 4 * 4; Y = int(min(c[1] for c in cajas)) // 4 * 4
        w = min(sw - X, (math.ceil(max(c[0] + c[2] for c in cajas)) - X + 7) // 4 * 4); h = min(sh - Y, (math.ceil(max(c[1] + c[3] for c in cajas)) - Y + 7) // 4 * 4)
        dec = subprocess.Popen(['ffmpeg', '-v', 'error', *(['-skip_frame', 'noref'] if hiper else []), '-ss', f'{a:.3f}', '-i', plan['src'], '-t', f'{fin - a + 0.3:.3f}',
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
                k += 1; cola.append((k, b)); cola = cola[-40:]
            if not cola: raise SystemExit(f"{plan['id']}: no se pudo leer el original en {t:.2f}")
            sel = [q for q in cola if want <= q[0] <= tope] if hiper else []
            if len(sel) > 8: sel = [sel[int(j)] for j in np.linspace(0, len(sel) - 1, 8)]
            if not sel: sel = [min(cola, key=lambda q: abs(q[0] - want))]
            fr = planos(sel[0][1]) if len(sel) == 1 else [np.mean(c, axis=0, dtype=np.float32) for c in zip(*(planos(q[1]) for q in sel))]
            wi, wo = sg.get('wi', 0), sg.get('wo', 0); f = d = 0
            if i < wi: f, d = (1 - i / wi) ** 2, -1
            elif i >= n - wo: f, d = ((i - (n - wo) + 1) / wo) ** 2, 1
            for pl, e in zip(fr, (1, 2, 2)):
                r = red * e; caja = [(x0 - X) / r, (y0 - Y) / r, (x0 - X + cw) / r, (y0 - Y + ch) / r]
                caja[2] = min(caja[2], pl.shape[1]); caja[3] = min(caja[3], pl.shape[0])
                im = np.asarray(Image.fromarray(np.ascontiguousarray(pl, np.float32)).resize((W // e, H // e), Image.LANCZOS, box=caja))
                if f > 0.01: im = barrido(im, 620 * f / e, d * 330 * f / e)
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
    plan = json.load(open(pp)); sw, sh, hlg = probe(plan['src']); tmp = tempfile.mkdtemp(dir=out_dir)
    v, a, out = os.path.join(tmp, 'v.hevc' if hlg else 'v.mp4'), os.path.join(tmp, 'a.m4a'), os.path.join(out_dir, plan['id'] + '.mp4')
    origen = video(plan, sw, sh, hlg, v); audio(plan, a); cajas = dolby.cajas_dovi(plan['src']) if hlg else None
    if cajas:  # Dolby Vision del iPhone: el RPU de cada fotograma del original
        fu = dolby.Fuente(plan['src'], min(origen), max(origen)); dv = os.path.join(tmp, 'dv.hevc')
        dolby.inyectar(v, dv, [fu.en(t) for t in origen]); os.remove(v); v = dv
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *(['-f', 'hevc', '-r', str(FPS)] if hlg else []), '-i', v, '-i', a, '-map', '0:v', '-map', '1:a', '-c', 'copy',
                    *(['-tag:v', 'hvc1', '-color_primaries', 'bt2020', '-color_trc', 'arib-std-b67', '-colorspace', 'bt2020nc', '-color_range', 'tv'] if hlg
                      else ['-movflags', '+faststart']), out], check=True)
    if cajas: dolby.anadir_cajas(out, cajas)
    for f in os.listdir(tmp): os.remove(os.path.join(tmp, f))
    os.rmdir(tmp)
    print(f"{plan['id']}: {len(origen) / FPS:.1f} s · {os.path.getsize(out) / 1e6:.1f} MB · {'HDR original + Dolby Vision' if cajas else 'HLG original' if hlg else 'SDR original'}", flush=True)
