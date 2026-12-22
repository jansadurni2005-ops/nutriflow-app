"""Previa rápida y comprobación de márgenes de los planes con "textos" (sin renderizar en 4K).
Uso: python3 previa_carrera.py <out_dir> <video_ligero> plan.json ...   -> una hoja por reel (un fotograma por tarjeta) y un informe:
zona segura (y 250-1350, x 130-950) y distancia entre el texto y la coronilla de Jan en TODOS los fotogramas."""
import json, os, shutil, subprocess, sys, tempfile
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
out, ligero, *planes = sys.argv[1:]; sys.argv = ['x', out]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_carrera as rc
SW, SH = 2160, 3840


def uno(pp):
    p = json.load(open(pp)); tr = json.load(open(p['cabeza'])); rc.CABEZA['tr'] = tr; rng = np.random.default_rng(7); T, C, K = [], [], []
    for g in p['segs']:
        ts, _, cj = rc.encuadres(g, [], SW, SH, rng, p['id']); T += ts; C += cj
        c = g.get('xyh') or next(c for c in tr if c[0][0] - .05 <= ts[0] and ts[-1] <= c[-1][0] + .15); c = np.array(c)
        for t, (x0, y0, cw, ch) in zip(ts, cj):
            x, y, h = (np.interp(t, c[:, 0], c[:, k]) for k in (1, 2, 3)); e = 1920 / ch
            K.append(((x * 3 - x0) * e, (y * 3 - y0) * e, h * 3 * e, 2160 / cw))
    K = np.array(K); tmp = tempfile.mkdtemp(dir=out); lt = rc.capa_textos(p, T, tmp); caj = {}
    for f in set(lt):
        a = np.asarray(Image.open(f))[..., 3] > 215; ys, xs = np.where(a.any(1))[0], np.where(a.any(0))[0]; caj[f] = (xs[0], ys[0], xs[-1], ys[-1])
    B = np.array([caj[f] for f in lt]); hueco = K[:, 1] - B[:, 3]; tam = json.load(open(os.path.join(tmp, 'textos', 'tam.json')))
    av = []
    if B[:, 0].min() < 128 or B[:, 2].max() > 952: av.append(f'ANCHO {B[:, 0].min()}-{B[:, 2].max()}')
    if B[:, 1].min() < 250 or B[:, 3].max() > 1350: av.append(f'ALTURA {B[:, 1].min()}-{B[:, 3].max()}')
    if hueco.min() < 15: i = int(hueco.argmin()); av.append(f'CABEZA a {hueco.min():.0f}px en {i / 30:.1f}s (orig {T[i]:.1f})')
    # cuerpo entero dentro del cuadro: brazos y pies ocupan ~0,24 alturas a cada lado de la cabeza
    borde = np.minimum(K[:, 0], 1080 - K[:, 0]) - .24 * K[:, 2]
    if borde.min() < 0: i = int(borde.argmin()); av.append(f'JAN CORTADO {-borde.min():.0f}px en {i / 30:.1f}s (orig {T[i]:.1f}), {int((borde < 0).sum())} fotogramas')
    m, i = [], 0
    for c in p['textos']: m.append(min(i + c['n'] * 15 // 2, len(T) - 1)); i += c['n'] * 15
    ims = []
    for i in m:
        x0, y0, cw, ch = (v / 3 for v in C[i])
        b = subprocess.run(['ffmpeg', '-v', 'error', '-threads', '1', '-ss', f'{T[i]:.3f}', '-i', ligero, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        im = Image.frombytes('RGB', (720, 1280), b).resize((1080, 1920), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch)).convert('RGBA'); im.alpha_composite(Image.open(lt[i]).convert('RGBA')); ims.append(im.convert('RGB').resize((270, 480)))
    o = Image.new('RGB', (270 * len(ims), 480)); [o.paste(q, (270 * k, 0)) for k, q in enumerate(ims)]; o.save(os.path.join(out, p['id'] + '.jpg'), quality=88); shutil.rmtree(tmp)
    return f"{p['id']:30} texto x {B[:, 0].min()}-{B[:, 2].max()} y {B[:, 1].min()}-{B[:, 3].max()} · letra {min(tam)}-{max(tam)} · hueco cabeza {hueco.min():.0f}px · cuerpo {K[:, 2].min():.0f}-{K[:, 2].max():.0f} · zoom {K[:, 3].min():.2f}-{K[:, 3].max():.2f} {'⚠ ' + ' · '.join(av) if av else 'OK'}"


if __name__ == '__main__':
    os.makedirs(out, exist_ok=True)
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as ex:
        for r in ex.map(uno, planes): print(r, flush=True)
