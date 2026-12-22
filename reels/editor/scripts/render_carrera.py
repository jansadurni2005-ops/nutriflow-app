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

out_dir, *plans = sys.argv[1:]
os.makedirs(out_dir, exist_ok=True)
FPS, W, H, PULSO, SR = 30, 1080, 1920, 15, 48000


SR_MODELO = os.environ.get('SR')  # ruta a sr_*.onnx (Real-ESRGAN general x4v3, ver sr_pesos.py): reescalado con IA
_net = None


def nitido(fr, x0, y0, cw, ch):
    """Recorta y reescala x4 con IA; luego ajusta a 1080x1920 y corrige el color para que sea EXACTAMENTE el del original."""
    global _net
    if _net is None:
        import openvino as ov
        c = ov.Core(); _net = c.compile_model(c.read_model(SR_MODELO), 'CPU', {'PERFORMANCE_HINT': 'LATENCY', 'INFERENCE_NUM_THREADS': int(os.environ.get('HILOS', 4))})
    sh, sw = fr.shape[:2]
    w = min(sw, (math.ceil(cw) + 8 + 31) // 32 * 32); h = min(sh, (math.ceil(ch) + 8 + 63) // 64 * 64)
    X = int(min(max(x0 + cw / 2 - w / 2, 0), sw - w)); Y = int(min(max(y0 + ch / 2 - h / 2, 0), sh - h))
    p = fr[Y:Y + h, X:X + w]
    o = _net((p.transpose(2, 0, 1)[None] / 255).astype(np.float32))[0][0].transpose(1, 2, 0)
    big = Image.fromarray((o.clip(0, 1) * 255 + 0.5).astype(np.uint8))
    caja = ((x0 - X) * 4, (y0 - Y) * 4, (x0 - X + cw) * 4, (y0 - Y + ch) * 4)
    ia = big.resize((W, H), Image.LANCZOS, box=tuple(max(0, q) for q in caja))
    base = Image.fromarray(fr).resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))
    m = np.asarray(ia).astype(np.float32) * 0.85 + np.asarray(base).astype(np.float32) * 0.15
    lo = lambda im: np.asarray(im.resize((W // 24, H // 24), Image.BOX)).astype(np.float32)
    dif = (lo(base) - lo(Image.fromarray(m.astype(np.uint8))))
    dif = np.stack([np.asarray(Image.fromarray(dif[..., k]).resize((W, H), Image.BICUBIC)) for k in range(3)], -1)
    return Image.fromarray((m + dif).round().clip(0, 255).astype(np.uint8))


def probe(src):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:stream_side_data=rotation',
                        '-of', 'json', src], capture_output=True, text=True, check=True).stdout
    s = json.loads(o)['streams'][0]
    rot = next((abs(int(d.get('rotation', 0))) for d in s.get('side_data_list', []) if 'rotation' in d), 0)
    return (s['height'], s['width']) if rot in (90, 270) else (s['width'], s['height'])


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
    """Desenfoque horizontal (barrido de cámara) con bordes en espejo."""
    L = max(1, int(largo)); h = np.pad(a, ((0, 0), (W, W), (0, 0)), mode='reflect').astype(np.float32)
    cs = np.cumsum(h, axis=1); x = np.arange(W) + W + int(desp)
    return ((cs[:, np.clip(x + L // 2, 0, 3 * W - 1)] - cs[:, np.clip(x + L // 2 - L, 0, 3 * W - 1)]) / L).astype(np.uint8)


def video(plan, sw, sh, ruta):
    tr = json.load(open(plan['track']))
    dur = sum(q['n'] for q in plan['segs']) * PULSO / FPS
    mbps = min(14, 28 * 8 / dur * 0.92 - 0.2)  # siempre < 30 MB
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-vf', 'scale=in_range=full:out_color_matrix=bt709:out_range=tv,format=yuv420p',
                            '-c:v', 'libx264', '-preset', 'slow', '-crf', os.environ.get('CRF', '18'), '-maxrate', f'{mbps:.2f}M', '-bufsize', f'{mbps:.2f}M', '-profile:v', 'high',
                            '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', ruta], stdin=subprocess.PIPE)
    rng = np.random.default_rng(7)
    for sg in plan['segs']:
        ts, fin = tiempos(sg); n = len(ts)
        a = max(0, sg['a'] - 0.02)
        if sg.get('xy', 'track') == 'track':
            cand = [c for c in tr if c[0][0] - 0.3 <= sg['a'] <= c[-1][0] + 0.3]
            if not cand: raise SystemExit(f"{plan['id']}: sin seguimiento en {sg['a']}")
            pos = camino(cand[0])
        else: pos = camino(sg['xy'] if len(sg['xy']) > 1 else sg['xy'] + [[sg['xy'][0][0] + 1, *sg['xy'][0][1:]]], 0.3)
        dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-i', plan['src'], '-t', f'{fin - a + 0.3:.3f}', '-an',
                                '-vf', 'fps=60,scale=in_color_matrix=bt709:in_range=tv:out_range=full,format=rgb24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        z = sg.get('z', 1); z0, z1 = z if isinstance(z, list) else (z, z)
        kz = float(os.environ.get('ZOOM', 1)); z0, z1 = 1 + (z0 - 1) * kz, 1 + (z1 - 1) * kz  # ZOOM=0.8 -> menos zoom, más nitidez
        fase = rng.uniform(0, 6.28, 4); k = -1; cola = []
        for i, t in enumerate(ts):
            sig = ts[i + 1] if i + 1 < n else fin
            want = round((t - a) * 60)
            nmez = min(8, max(1, round((sig - t) * 60))) if (sig - t) * 60 >= 6 else 1  # muy acelerado: mezcla = estela natural
            tope = max(want, round((sig - a) * 60) - 1) if nmez > 1 else want
            while k < tope:
                b = dec.stdout.read(sw * sh * 3)
                if len(b) < sw * sh * 3: break
                k += 1; cola.append((k, b)); cola = cola[-60:]
            u = i / max(1, n - 1); s = u * u * (3 - 2 * u)
            zz = z0 + (z1 - z0) * s
            zz *= 1 + sg.get('punch', 0) * math.exp(-i / 3.5)
            if sg.get('pulse') and i >= PULSO: zz *= 1 + sg['pulse'] * math.exp(-(i % PULSO) / 3.5)
            zz = max(1.0, zz); cw, ch = sw / zz, sh / zz
            cx, cy = pos(t); cx *= sw / 720; cy *= sh / 1280  # las posiciones están marcadas sobre 720x1280
            x0 = cx - cw * sg.get('ax', 0.5); y0 = cy - ch * sg.get('ay', 0.42)
            if sg.get('shake'):
                e = sg['shake'] * math.exp(-i / 5) / zz * sw / W
                x0 += e * math.sin(i * 2.3 + fase[0]); y0 += e * math.sin(i * 2.9 + fase[1])
            x0 = min(max(x0, 0), sw - cw); y0 = min(max(y0, 0), sh - ch)
            sel = [q for q in cola if want <= q[0] <= tope] or cola[-1:]
            if nmez == 1: sel = [min(cola, key=lambda q: abs(q[0] - want))]
            elif len(sel) > nmez: sel = [sel[int(j)] for j in np.linspace(0, len(sel) - 1, nmez)]
            if len(sel) == 1: src = Image.frombuffer('RGB', (sw, sh), sel[0][1], 'raw', 'RGB', 0, 1)
            else: src = Image.fromarray(np.mean([np.frombuffer(q[1], np.uint8) for q in sel], axis=0).astype(np.uint8).reshape(sh, sw, 3))
            wi, wo = sg.get('wi', 0), sg.get('wo', 0); f = 0
            if i < wi: f = (1 - i / wi) ** 2; d = -1
            elif i >= n - wo: f = ((i - (n - wo) + 1) / wo) ** 2; d = 1
            if SR_MODELO and nmez == 1 and f < 0.1: im = nitido(np.asarray(src), x0, y0, cw, ch)
            else: im = src.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))
            if f > 0.01: im = Image.fromarray(barrido(np.asarray(im), 620 * f, d * 330 * f))
            enc.stdin.write(im.tobytes())
        dec.stdout.close(); dec.terminate(); dec.wait()
    enc.stdin.close()
    if enc.wait(): raise SystemExit('error de ffmpeg al codificar')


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
    plan = json.load(open(pp)); sw, sh = probe(plan['src']); tmp = tempfile.mkdtemp(dir=out_dir)
    v, a, out = os.path.join(tmp, 'v.mp4'), os.path.join(tmp, 'a.m4a'), os.path.join(out_dir, plan['id'] + '.mp4')
    video(plan, sw, sh, v); audio(plan, a)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', v, '-i', a, '-map', '0:v', '-map', '1:a', '-c', 'copy', '-movflags', '+faststart', out], check=True)
    os.remove(v); os.remove(a); os.rmdir(tmp)
    print(f"{plan['id']}: {sum(s['n'] for s in plan['segs']) * PULSO / FPS:.1f} s · {os.path.getsize(out) / 1e6:.1f} MB", flush=True)
