"""Formatos de pantalla (Jan, 27/12: «replícalos o hazlos diferentes con nuevos formatos de vídeo»): cuadrícula, duelo, deslizador, rebobinado, batería y reloj.
PLANO ENTERO siempre (cada panel 540x960 enseña su clip 9:16 completo) y color original: solo se escalan Y, U y V en 10 bits; se copia el Dolby Vision del panel principal.

Uso: python3 render_formatos.py <out> plan.json ...            render final
     PREVIA=<dir de clips ligeros> python3 render_formatos.py <out> plan.json ...   una tira por reel + márgenes y contraste
Plan: {"id", "escenas": [...], "textos": [...], "bateria"/"reloj"/"linea" opcionales}. Tiempos en pulsos (1 = 0,5 s) desde el principio del reel.
Escena: {"n", "paneles": [{"clip", "src", "a", "v" (negativa = marcha atrás desde a), "caja": [x, y, w, h], "desde", "hasta"}], "dv": panel que da el Dolby Vision, "desliza": true}
Con "desliza", el panel 0 se ve a la izquierda de la barra y el 1 a la derecha; "linea": [[pulso, 0-1], ...] mueve la barra.
Texto: {"ini", "fin", "x", "y", "w", + elemento de formatos_texto.mjs}; "pop": rebote al entrar. "bateria": {"x", "y", "niveles": [[pulso, 0-5], ...]}. "reloj": {"x", "y", "fin": minutos, "pasos": [min], "marcas": [[pulso, min], ...]}"""
import functools, json, math, os, shutil, subprocess, sys, tempfile
import numpy as np
from PIL import Image

out, *planes = sys.argv[1:]; sys.argv = ['x', out]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_carrera as rc, dolby
FPS, W, H, PULSO = rc.FPS, rc.W, rc.H, rc.PULSO


def clave(marcas, p, suave=True):
    """Valor interpolado de [[pulso, valor], ...] en el pulso p."""
    if p <= marcas[0][0]: return marcas[0][1]
    for (p0, v0), (p1, v1) in zip(marcas, marcas[1:]):
        if p < p1: u = (p - p0) / (p1 - p0); return v0 + (v1 - v0) * (u * u * (3 - 2 * u) if suave else u)
    return marcas[-1][1]


def barra(plan, i): return round(clave(plan['linea'], i / PULSO) * W / 2) * 2


def estados(plan):
    N = sum(e['n'] for e in plan['escenas']) * PULSO; r = []
    for i in range(N):
        p = i / PULSO; es = []; corte = barra(plan, i) if plan.get('linea') else None
        if corte is not None and any(a <= p < b for a, b in plan.get('ver_linea', [[0, 1e9]])): es.append({'linea': corte, 'y': plan.get('y_linea', 960)})
        if plan.get('bateria'):
            b = plan['bateria']; nv = [q for q in b['niveles'] if q[0] <= p + 1e-6]; e = {'bat': nv[-1][1], 'x': b['x'], 'y': b['y']}; d = i - round(nv[-1][0] * PULSO)
            if len(nv) > 1 and nv[-1][1] < nv[-2][1] and d < 9 and d // 3 % 2 == 0: e['fant'] = 1  # el trozo que se pierde parpadea
            es.append(e)
        if plan.get('reloj'):
            k = plan['reloj']; m = clave(k['marcas'], p); es.append({'reloj': f'{int(m) // 60}:{int(m) % 60:02d} h', 'u': round(m / k['fin'], 3), 'pasos': [q / k['fin'] for q in k['pasos']], 'x': k['x'], 'y': k['y']})
        for t in plan['textos']:
            if not t['ini'] <= p + 1e-6 < t['fin']: continue
            e = {k: v for k, v in t.items() if k not in ('ini', 'fin', 'pop')}
            if t.get('pop'): e['k'] = min(4, i - round(t['ini'] * PULSO))
            if e.get('rew'): e['rew'] = 1 + (i // 6) % 2
            if e.get('lado'): e['corte'] = corte
            es.append(e)
        r.append(es)
    return r


def capa(plan, tmp):
    r, k, ind = [], {}, []
    for es in estados(plan):
        s = json.dumps(es, sort_keys=True)
        if s not in k: k[s] = len(r); r.append(es)
        ind.append(k[s])
    ruta = os.path.join(tmp, 'e.json'); json.dump({'estados': r}, open(ruta, 'w')); dd = os.path.join(tmp, 'textos')
    subprocess.run(['node', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'formatos_texto.mjs'), ruta, dd], check=True)
    enc = [f'{a}->{b}: {next(e["t"] for e in es if "t" in e)!r}' for es, q in zip(r, json.load(open(os.path.join(dd, 'tam.json')))) for a, b in q if b < a - 6]
    return [os.path.join(dd, f'{j:04d}.png') for j in ind], sorted(set(enc))


def instantes(pn, n):
    """Instante del original de cada fotograma de la escena (marcha atrás si v < 0)."""
    return [max(0, pn['a'] + pn.get('v', 1) * i / FPS) for i in range(n * PULSO)]


def leer(pn, n):
    """Fotogramas (Y, U, V en 10 bits) del panel, ya a su tamaño. Un fotograma del original por cada uno de salida."""
    x, y, w, h = pn['caja']; ts = instantes(pn, n); v = abs(pn.get('v', 1)); sw, sh, _ = rc.probe(pn['src']); m = n * PULSO; t0 = max(0, min(ts) - .004)
    ch = min(sh, sw * h // w); cw = min(sw, ch * w // h)  # un original 3:4 se recorta a 9:16, no se deforma
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-threads', '2', '-ss', f'{t0:.3f}', '-i', pn['src'], '-t', f'{m * v / FPS + .5:.3f}', '-map', '0:v:0', '-vf',
                          f'fps={FPS / v:.5f},crop={cw}:{ch},scale={w}:{h}:flags=lanczos,format=yuv420p10le', '-frames:v', str(m), '-f', 'rawvideo', '-'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    tam = w * h * 3

    def sigue():
        ult = None
        for _ in range(m):
            b = p.stdout.read(tam)
            if len(b) == tam: ult = b
            if ult is None: raise SystemExit(f"no se pudo leer {pn['clip']} en {t0:.2f}")
            q = np.frombuffer(ult, '<u2'); k = w * h
            yield q[:k].reshape(h, w), q[k:k + k // 4].reshape(h // 2, w // 2), q[k + k // 4:].reshape(h // 2, w // 2)
        p.stdout.close(); p.wait()
    return iter(list(sigue())[::-1]) if pn.get('v', 1) < 0 else sigue()


def render(plan):
    esc = plan['escenas']; hlg = {rc.probe(q['src'])[2] for e in esc for q in e['paneles']}
    if len(hlg) > 1: raise SystemExit(f"{plan['id']}: no se pueden mezclar clips HDR y SDR sin tocar el color")
    hlg = hlg.pop(); tmp = tempfile.mkdtemp(dir=out); dur = sum(e['n'] for e in esc) * PULSO / FPS; vbv = str(int(min(18, 29 * 8 / dur * .93 - .2) * 1000)); ruta = os.path.join(tmp, 'v.hevc' if hlg else 'v.mp4')
    cod = (['-c:v', 'libx265', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p10le', '-profile:v', 'main10', '-x265-params',
            f'colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:log-level=error:aud=1:bframes=0:vbv-maxrate={vbv}:vbv-bufsize={vbv}', *rc_tags(), '-f', 'hevc'] if hlg else
           ['-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-maxrate', vbv + 'k', '-bufsize', vbv + 'k', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-colorspace', 'bt709', '-color_primaries', 'bt709',
            '-color_trc', 'bt709', '-color_range', 'tv', '-f', 'mp4'])
    lt, enc = capa(plan, tmp); memo = functools.lru_cache(4)(lambda f, nits: rc.capa_yuv(f, hlg, nits)); origen = []; i = 0
    sal = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuv420p10le', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', *cod, ruta], stdin=subprocess.PIPE)
    for e in esc:
        pan = e['paneles']; ent = [leer(q, e['n']) for q in pan]; dv = pan[e.get('dv', 0)]; origen += [(dv['src'], t) for t in instantes(dv, e['n'])]
        for j in range(e['n'] * PULSO):
            fr = [next(q) for q in ent]; Y, U, V = np.full((H, W), 64, np.float32), np.full((H // 2, W // 2), 512, np.float32), np.full((H // 2, W // 2), 512, np.float32)
            for q, f in zip(pan, fr):
                if not q.get('desde', 0) * PULSO <= j < q.get('hasta', 1e9) * PULSO: continue
                x, y, w, h = q['caja']; x0, x1 = 0, w
                if e.get('desliza'): c = barra(plan, i); x0, x1 = (0, c) if q is pan[0] else (c, w)
                for P, a, s in ((Y, f[0], 1), (U, f[1], 2), (V, f[2], 2)): P[y // s:(y + h) // s, (x + x0) // s:(x + x1) // s] = a[:, x0 // s:x1 // s]
            if len(pan) > 1 and not e.get('desliza'):  # separación fina entre paneles
                for P, s, neg in ((Y, 1, 64), (U, 2, 512), (V, 2, 512)): P[(960 - 4) // s:(960 + 4) // s] = neg; P[:, (540 - 4) // s:(540 + 4) // s] = neg
            if not j: nits = rc.blanco_para(Y, memo(lt[i + min(6, e['n'] * PULSO - 1)], 300)[0][1]) if hlg else 300
            for P, (c, al) in zip((Y, U, V), memo(lt[i], nits)): P += (c - P) * al; sal.stdin.write(np.rint(P).clip(4, 1019).astype('<u2').tobytes())
            i += 1
    sal.stdin.close()
    if sal.wait(): raise SystemExit('error de ffmpeg al codificar')
    fin = os.path.join(out, plan['id'] + '.mp4'); cajas = None; fu = {f for f, _ in origen}
    if hlg and all(map(dolby.cajas_dovi, fu)):
        cajas = dolby.cajas_dovi(origen[0][0]); F = {f: dolby.Fuente(f, min(t for g, t in origen if g == f), max(t for g, t in origen if g == f)) for f in fu}
        dolby.inyectar(ruta, ruta + '.dv', [F[f].en(t) for f, t in origen]); ruta += '.dv'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *(['-f', 'hevc', '-r', str(FPS)] if hlg else []), '-i', ruta, '-map', '0:v', '-c', 'copy', *(['-tag:v', 'hvc1', *rc_tags()] if hlg else ['-movflags', '+faststart']), fin], check=True)
    if cajas: dolby.anadir_cajas(fin, cajas)
    shutil.rmtree(tmp); print(f"{plan['id']}: {i / FPS:.1f} s · {os.path.getsize(fin) / 1e6:.1f} MB · {'HDR original + Dolby Vision' if cajas else 'HLG original' if hlg else 'SDR original'}", flush=True)


def rc_tags(): return ['-color_primaries', 'bt2020', '-color_trc', 'arib-std-b67', '-colorspace', 'bt2020nc', '-color_range', 'tv']


def previa(plan, lig):
    """Tira con el principio, el medio y el final de cada escena (clips ligeros en SDR, solo para mirar) y avisos de márgenes, letra encogida y contraste."""
    import previa_mezcla as pm
    tmp = tempfile.mkdtemp(dir=out); lt, enc = capa(plan, tmp); av = [f'LETRA {q}' for q in enc]; ims, peor, i = [], 99, 0
    for f in set(lt):
        a = np.asarray(Image.open(f).convert('RGBA')); m = (a[..., 3] > 250) & (a[..., :3].max(-1) > 200)
        if plan.get('linea'): c = np.asarray(Image.open(f).convert('RGBA'))[1700, :, 3] > 250; m[:, np.where(c)[0]] = False; q = np.where(c)[0]; m[:, max(0, q[0] - 50 if q.size else 0):(q[-1] + 50 if q.size else 0)] = False
        if m.any():
            ys, xs = np.where(m.any(1))[0], np.where(m.any(0))[0]
            if ys[0] < 250 or ys[-1] > 1350 or xs[0] < 126 or xs[-1] > 954: av.append(f'FUERA DE ZONA x {xs[0]}-{xs[-1]} y {ys[0]}-{ys[-1]}')
    for e in plan['escenas']:
        n = e['n'] * PULSO
        for j in (1, n // 2, n - 2):
            im = Image.new('RGBA', (W, H), 'black')
            for q in e['paneles']:
                if not q.get('desde', 0) * PULSO <= j < q.get('hasta', 1e9) * PULSO: continue
                b = pm.foto(q['clip'], instantes(q, e['n'])[j]); x, y, w, h = q['caja']
                if b is None: av.append(f"SIN IMAGEN {q['clip']}"); continue
                b = b.resize((w, h), Image.BICUBIC)
                if e.get('desliza'): c = barra(plan, i + j); b, x = (b.crop((0, 0, c, h)), 0) if q is e['paneles'][0] else (b.crop((c, 0, w, h)), c)
                if b.width: im.paste(b, (x, y))
            t = Image.open(lt[i + j]).convert('RGBA'); a = np.asarray(t); im.alpha_composite(t); letra = Image.fromarray(((a[..., 3] > 250) & (a[..., :3].min(-1) > 200)).astype(np.uint8) * 255)
            r = pm.contraste(im, letra); peor = min(peor, r)
            if r < 3: av.append(f'CONTRASTE {r:.1f} en escena {plan["escenas"].index(e) + 1}')
            ims.append(im.convert('RGB').resize((216, 384), Image.LANCZOS))
        i += n
    o = Image.new('RGB', (216 * len(ims), 384)); [o.paste(q, (216 * k, 0)) for k, q in enumerate(ims)]; o.save(os.path.join(out, plan['id'] + '.jpg'), quality=88); shutil.rmtree(tmp)
    return f"{plan['id']:36} {i / FPS:4.1f} s · contraste {peor:.1f} {'⚠ ' + ' · '.join(sorted(set(av))) if av else 'OK'}"


if __name__ == '__main__':
    os.makedirs(out, exist_ok=True); lig = os.environ.get('PREVIA')
    for f in planes:
        if lig: sys.argv = ['x', out, lig]; print(previa(json.load(open(f)), lig), flush=True)
        else: render(json.load(open(f)))
