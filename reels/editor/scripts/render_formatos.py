"""Formatos de pantalla (Jan, 27/12: «replícalos o hazlos diferentes con nuevos formatos de vídeo»): cuadrícula, duelo, deslizador, rebobinado, batería y reloj.
PLANO ENTERO siempre (cada panel 540x960 enseña su clip 9:16 completo) y color original: solo se escalan Y, U y V en 10 bits; se copia el Dolby Vision del panel principal.

Uso: python3 render_formatos.py <out> plan.json ...            render final
     PREVIA=<dir de clips ligeros> python3 render_formatos.py <out> plan.json ...   una tira por reel + márgenes y contraste
Plan: {"id", "escenas": [...], "textos": [...], "bateria"/"reloj"/"linea" opcionales}. Tiempos en pulsos (1 = 0,5 s) desde el principio del reel.
Escena: {"n", "paneles": [{"clip", "src", "a", "v" (negativa = marcha atrás desde a), "caja": [x, y, w, h], "desde", "hasta"}], "dv": panel que da el Dolby Vision, "desliza": true}
Con "desliza", el panel 0 se ve a la izquierda de la barra y el 1 a la derecha; "linea": [[pulso, 0-1], ...] mueve la barra.
Panel que se mueve: "cajas": [[pulso de la escena, [x, y, w, h]], ...] (de un cuadrante a pantalla entera; siempre 9:16, no recorta). El panel más grande va encima.
"medidores": [{"tipo": "cuenta" (marcas [[pulso, valor]], pre, post, sub, meta) | "hora" (marcas en minutos) | "atras" (3-2-1 desde ini) | "semaforo" (marcas [[pulso, "r"|"a"|"v"|""]]), "x", "y", "ini", "fin"}]
Texto: {"ini", "fin", "x", "y", "w", + elemento de formatos_texto.mjs}; "pop": rebote al entrar. "bateria": {"x", "y", "niveles": [[pulso, 0-5], ...]}. "reloj": {"x", "y", "fin": minutos, "pasos": [min], "marcas": [[pulso, min], ...]}
Imagen congelada: panel con "v": 0 (el mismo fotograma toda la escena). "crece": pulsos que tarda en dibujarse una "flecha": [x1, y1, x2, y2] (del cuerpo al rótulo).
"chat": {"y", "de", "sub", "col", "fin", "msgs": [[pulso, texto, 1 si lo escribe el corredor]]} · "busca": {"y", "q", "ini", "fin", "sug": pulso de la lista, "filas": [[pulso de la respuesta, izquierda, respuesta]]}
"quiz": {"y", "ini", "fin", "rev": pulso de la respuesta, "ok": nº, "ops": [[pulso, letra, texto, dato]]} · "mano": {"x", "y", "ini", "fin", "baja": [pulsos en que baja un dedo]}
"juego": {"y", "ini", "fin", "tit": [[pulso, texto]], "barras": [[nombre, [[pulso, 0-1]]]]} · "tier": {"y", "ini", "fin", "alto", "filas": [[letra, pulso, texto]]} · "trad": {"y", "fin", "de", "a", "pares": [[pulso, original, pulso, traducción]]}
"notis": {"y", "ini", "fin", "max", "reloj": 1 = hora grande arriba, "items": [[pulso, emoji, color, título, texto, hora]]} · "io": {"y", "ini", "fin", "cab": [fuera, dentro], "filas": [[pulso, 0 fuera | 1 dentro, texto]]}
"wrap": {"y", "alto", "pags": [[ini, fin, arriba, grande, abajo, tamaño]]} · "ticket": {"y", "ini", "fin", "tit", "filas": [[pulso, izquierda, derecha]], "total": [pulso, izquierda, derecha]}"""
import functools, itertools, json, math, os, shutil, subprocess, sys, tempfile
import cv2
import numpy as np
from PIL import Image

out, *planes = sys.argv[1:]; sys.argv = ['x', out]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_carrera as rc, dolby
FPS, W, H, PULSO = rc.FPS, rc.W, rc.H, rc.PULSO
COL = {'S': '#C51D27', 'A': '#B3550A', 'B': '#8A6A00', 'C': '#17803D', 'D': '#4A5058'}  # filas del ranking: tonos oscuros, el HDR los aclara


def clave(marcas, p, suave=True):
    """Valor interpolado de [[pulso, valor], ...] en el pulso p."""
    if p <= marcas[0][0]: return marcas[0][1]
    for (p0, v0), (p1, v1) in zip(marcas, marcas[1:]):
        if p < p1: u = (p - p0) / (p1 - p0); return v0 + (v1 - v0) * (u * u * (3 - 2 * u) if suave else u)
    return marcas[-1][1]


def caja_en(pn, p):
    """Caja del panel en el pulso p de su escena (múltiplos de 4 para que el color case)."""
    if not pn.get('cajas'): return pn['caja']
    return [round(clave([[t, c[k]] for t, c in pn['cajas']], p) / 4) * 4 for k in range(4)]


def grande(pn): return max([c for _, c in pn['cajas']], key=lambda c: c[2]) if pn.get('cajas') else pn['caja']


def orden(e, p):
    """Paneles de la escena de menor a mayor: el que crece tapa a los demás."""
    v = [q for q in e['paneles'] if q.get('desde', 0) - 1e-6 <= p < q.get('hasta', 1e9) - 1e-6]
    return v if e.get('desliza') else sorted(v, key=lambda q: caja_en(q, p)[2])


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
        for m in plan.get('medidores', []):
            if not m.get('ini', 0) <= p + 1e-6 < m.get('fin', 1e9): continue
            b = {'x': m['x'], 'y': m['y'], 'tam': m.get('tam')}; k = m.get('marcas')
            if m['tipo'] == 'cuenta': v = clave(k, p); es.append({**b, 'cuenta': str(round(v)), 'pre': m.get('pre', ''), 'post': m.get('post', ''), 'sub': m.get('sub', ''), **({'u': round(min(1, v / m['meta']), 3)} if m.get('meta') else {})})
            elif m['tipo'] == 'hora': v = round(clave(k, p)) % 1440; es.append({**b, 'cuenta': f'{v // 60}:{v % 60:02d}', 'pre': '', 'post': '', 'sub': m.get('sub', '')})
            elif m['tipo'] == 'atras': d = p - m.get('ini', 0); paso = (m['fin'] - m.get('ini', 0)) / 3; es.append({**b, 'atras': 3 - min(2, int(d / paso + 1e-6)), 'u': round(1 - d % paso / paso, 2)})
            else: es.append({**b, 'sem': [q[1] for q in k if q[0] <= p + 1e-6][-1]})
        sal = lambda t: min(4, i - round(t * PULSO))  # fotogramas desde que entra (para el rebote)
        c = plan.get('chat')
        if c and p < c['fin']:
            v = [m for m in c['msgs'] if m[0] <= p + 1e-6]; sig = next((m for m in c['msgs'] if m[0] > p + 1e-6), None)
            es.append({'chat': c['de'], 'sub': c['sub'], 'col': c['col'], 'y': c['y'], 'msgs': [[m[1], int(len(m) > 2)] for m in v], 'k': sal(v[-1][0]), **({'pts': i // 5 % 3 + 1} if sig and len(sig) < 3 and sig[0] - p < 1.5 and p - v[-1][0] > .5 else {})})
        c = plan.get('busca')
        if c and c.get('ini', 0) <= p + 1e-6 < c['fin']:
            f = (p - c.get('ini', 0)) / max(.1, c['sug'] - .5 - c.get('ini', 0)); n = min(len(c['q']), max(c.get('ya', 0), int(f * len(c['q'])) + 1))
            es.append({'busca': c['q'][:n], 'y': c['y'], 'cur': int(p < c['sug'] + .5 and i // 6 % 2 == 0 or n < len(c['q'])), 'filas': [[a, b if t <= p + 1e-6 else '', sal(t) if t <= p + 1e-6 else 4] for t, a, b in c['filas']] if p + 1e-6 >= c['sug'] else []})
        c = plan.get('quiz')
        if c and c['ini'] <= p + 1e-6 < c['fin']:
            v = [o for o in c['ops'] if o[0] <= p + 1e-6]; rv = p + 1e-6 >= c['rev']; u0 = c['ops'][-1][0]
            es.append({'quiz': [[o[1], o[2], (o[3] if len(o) > 3 else '') if rv else '', '' if not rv else 'si' if j == c['ok'] else 'no', sal(o[0])] for j, o in enumerate(v)], 'n': len(c['ops']), 'y': c['y'], 'alto': c.get('alto', 112), **({} if rv or p < u0 else {'u': round(1 - (p - u0) / (c['rev'] - u0), 2)})})
        c = plan.get('mano')
        if c and c['ini'] <= p + 1e-6 < c['fin']: es.append({'mano': [round(1 - min(1, max(0, i - round(t * PULSO)) / 5), 1) for t in c['baja']], 'x': c['x'], 'y': c['y'], 'tam': c.get('tam', 230)})
        def activo(q): c = plan.get(q); return c if c and c.get('ini', 0) <= p + 1e-6 < c['fin'] else None
        c = activo('juego')
        if c: es.append({'juego': [q[1] for q in c['tit'] if q[0] <= p + 1e-6][-1], 'y': c['y'], 'barras': [[n, 0 if v < .12 and i // 5 % 2 else round(v * 14) / 14] for n, m in c['barras'] for v in [clave(m, p, False)]]})  # casi vacía: parpadea
        c = activo('tier')
        if c: es.append({'tier': [[l, COL[l], x if q <= p + 1e-6 else '', sal(q) if q <= p + 1e-6 else 4] for l, q, x in c['filas']], 'y': c['y'], 'alto': c.get('alto', 92)})
        c = activo('notis')
        if c:
            v = [q for q in c['items'] if q[0] <= p + 1e-6][::-1][:c.get('max', 3)]
            if v: es.append({'notis': [[*q[1:], sal(q[0])] for q in v], 'y': c['y'], 'hora': v[0][5] if c.get('reloj') else ''})
        c = activo('trad')
        if c:
            q = [q for q in c['pares'] if q[0] <= p + 1e-6][-1]; n = int((p - q[0]) / max(.1, q[2] - q[0] - .8) * len(q[1])) + 1; n2 = int((p - q[2]) / 1.2 * len(q[3])) + 1 if p + 1e-6 >= q[2] else 0
            es.append({'trad': [c['de'], c['a']], 'a': q[1][:n], 'b': q[3][:n2], 'cur': int(n < len(q[1])), 'y': c['y']})
        c = activo('io')
        if c: es.append({'io': [[c['cab'][j], [[x if q <= p + 1e-6 else '', sal(q) if q <= p + 1e-6 else 4] for q, l, x in c['filas'] if l == j]] for j in (0, 1)], 'y': c['y'], 'alto': c.get('alto', 80)})
        for n, q in enumerate(plan.get('wrap', {}).get('pags', [])):
            if q[0] <= p + 1e-6 < q[1]: es.append({'wrap': q[2:5], 'tam': q[5] if len(q) > 5 else 120, 'n': n, 'alto': plan['wrap'].get('alto', 460), 'y': plan['wrap']['y'], 'k': sal(q[0])})
        c = activo('ticket')
        if c: es.append({'ticket': c['tit'], 'filas': [[a, b, sal(q)] for q, a, b in c['filas'] if q <= p + 1e-6], 'total': [*c['total'][1:], sal(c['total'][0])] if c['total'][0] <= p + 1e-6 else None, 'y': c['y']})
        for t in plan['textos']:
            if not t['ini'] <= p + 1e-6 < t['fin']: continue
            e = {k: v for k, v in t.items() if k not in ('ini', 'fin', 'pop', 'crece')}
            if t.get('crece'): e['u'] = round(min(1, (i - round(t['ini'] * PULSO) + 1) / (t['crece'] * PULSO)), 2)
            if t.get('pop'): e['k'] = min(4, i - round(t['ini'] * PULSO))
            if e.get('rew'): e['rew'] = 1 + (i // 6) % 2
            if e.get('lado'): e['corte'] = corte
            es.append(e)
        r.append(es)
    return r


def capa(plan, tmp, solo=False, cuales=None):
    r, k, ind = [], {}, []
    for i, es in enumerate(estados(plan)):
        if cuales is not None and i not in cuales: es = []
        if solo: es = [e for e in es if e.get('t') and e.get('estilo') != 'rojo' or e.get('cuenta')]
        s = json.dumps(es, sort_keys=True)
        if s not in k: k[s] = len(r); r.append(es)
        ind.append(k[s])
    ruta = os.path.join(tmp, 'e.json'); json.dump({'estados': r}, open(ruta, 'w')); dd = os.path.join(tmp, 'solo' if solo else 'textos')
    subprocess.run(['node', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'formatos_texto.mjs'), ruta, dd], check=True)
    enc = [f'{a}->{b}: {next(e["t"] for e in es if "t" in e)!r}' for es, q in zip(r, json.load(open(os.path.join(dd, 'tam.json')))) for a, b in q if b < a - 6]
    return [os.path.join(dd, f'{j:04d}.png') for j in ind], sorted(set(enc))


def instantes(pn, n):
    """Instante del original de cada fotograma de la escena (marcha atrás si v < 0)."""
    return [max(0, pn['a'] + pn.get('v', 1) * i / FPS) for i in range(n * PULSO)]


def leer(pn, n):
    """Fotogramas (Y, U, V en 10 bits) del panel, ya a su tamaño. Un fotograma del original por cada uno de salida."""
    x, y, w, h = grande(pn); ts = instantes(pn, n); v = abs(pn.get('v', 1)); sw, sh, _ = rc.probe(pn['src']); m = n * PULSO; t0 = max(0, min(ts) - .004)
    if not v: q = next(leer({**pn, 'v': 1}, 1)); return itertools.repeat(q)  # imagen congelada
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
    lt, enc = capa(plan, tmp); que = [json.dumps([q.get('t') for q in es]) for es in estados(plan)]; memo = functools.lru_cache(4)(lambda f, nits: rc.capa_yuv(f, hlg, nits)); origen = []; i = 0
    sal = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuv420p10le', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', *cod, ruta], stdin=subprocess.PIPE)
    for e in esc:
        pan = e['paneles']; ent = [leer(q, e['n']) for q in pan]; dv = pan[e.get('dv', 0)]; origen += [(dv['src'], t) for t in instantes(dv, e['n'])]
        for j in range(e['n'] * PULSO):
            fr = [next(q) for q in ent]; Y, U, V = np.full((H, W), 64, np.float32), np.full((H // 2, W // 2), 512, np.float32), np.full((H // 2, W // 2), 512, np.float32)
            for q in orden(e, j / PULSO):
                f = next(f for z, f in zip(pan, fr) if z is q); x, y, w, h = caja_en(q, j / PULSO); x0, x1 = 0, w
                if e.get('desliza'): c = barra(plan, i); x0, x1 = (0, c) if q is pan[0] else (c, w)
                for P, a, s in ((Y, f[0], 1), (U, f[1], 2), (V, f[2], 2)):
                    if a.shape != (h // s, w // s): a = cv2.resize(a.astype(np.float32), (w // s, h // s), interpolation=cv2.INTER_AREA)
                    P[y // s:(y + h) // s, (x + x0) // s:(x + x1) // s] = a[:, x0 // s:x1 // s]
                    z, neg = 4 // s, 64 if s == 1 else 512  # filo negro solo en los bordes interiores del panel
                    if x > 0: P[y // s:(y + h) // s, x // s:x // s + z] = neg
                    if x + w < W: P[y // s:(y + h) // s, (x + w) // s - z:(x + w) // s] = neg
                    if y > 0: P[y // s:y // s + z, x // s:(x + w) // s] = neg
                    if y + h < H: P[(y + h) // s - z:(y + h) // s, x // s:(x + w) // s] = neg
            if not j or que[i] != que[i - 1]: nits = rc.blanco_para(Y, memo(lt[min(i + 6, len(lt) - 1)], 300)[0][1]) if hlg else 300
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


def muestras(e):
    """Fotogramas de la escena que salen en la tira: principio, final y uno cada pulso y medio más o menos."""
    n, m = e['n'] * PULSO, max(1, round(e['n'] / 3) - 1); return [1, *(int((k + 1) * n / (m + 1)) for k in range(m)), n - 2]


def previa(plan, lig):
    """Tira con el principio, el medio y el final de cada escena (clips ligeros en SDR, solo para mirar) y avisos de márgenes, letra encogida y contraste."""
    import previa_mezcla as pm
    tmp = tempfile.mkdtemp(dir=out); ini = 0; ver = set()
    for e in plan['escenas']: ver |= {ini + j for j in muestras(e)}; ini += e['n'] * PULSO
    ver |= {min(ini - 1, round(t['ini'] * PULSO) + k) for t in plan['textos'] for k in (2, 5)}  # al entrar cada texto (el salto lo agranda un 10 %)
    lt, enc = capa(plan, tmp, cuales=ver); ls, _ = capa(plan, tmp, True, ver); av = [f'LETRA {q}' for q in enc]; ims, peor, i = [], 99, 0
    for f in set(lt):
        a = np.asarray(Image.open(f).convert('RGBA')); m = (a[..., 3] > 250) & (a[..., :3].max(-1) > 200)
        if plan.get('linea'): c = np.asarray(Image.open(f).convert('RGBA'))[1700, :, 3] > 250; m[:, np.where(c)[0]] = False; q = np.where(c)[0]; m[:, max(0, q[0] - 50 if q.size else 0):(q[-1] + 50 if q.size else 0)] = False
        if m.any():
            ys, xs = np.where(m.any(1))[0], np.where(m.any(0))[0]
            if ys[0] < 250 or ys[-1] > 1350 or xs[0] < 126 or xs[-1] > 954: av.append(f'FUERA DE ZONA x {xs[0]}-{xs[-1]} y {ys[0]}-{ys[-1]}')
    for e in plan['escenas']:
        n = e['n'] * PULSO
        for j in muestras(e):
            im = Image.new('RGBA', (W, H), 'black')
            for q in orden(e, j / PULSO):
                b = pm.foto(q['clip'], instantes(q, e['n'])[j]); x, y, w, h = caja_en(q, j / PULSO)
                if b is None: av.append(f"SIN IMAGEN {q['clip']}"); continue
                b = b.resize((w, h), Image.BICUBIC)
                if e.get('desliza'): c = barra(plan, i + j); b, x = (b.crop((0, 0, c, h)), 0) if q is e['paneles'][0] else (b.crop((c, 0, w, h)), c)
                if b.width: im.paste(b, (x, y))
            im.alpha_composite(Image.open(lt[i + j]).convert('RGBA')); a = np.asarray(Image.open(ls[i + j]).convert('RGBA')); letra = Image.fromarray(((a[..., 3] > 250) & (a[..., :3].min(-1) > 200)).astype(np.uint8) * 255)
            r = pm.contraste(im, letra) if letra.getbbox() else 99; peor = min(peor, r)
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
