"""Previa rápida de los reels hechos con varios clips (planes de render_carrera.py con "src" por tramo) y comprobación de que el texto se lee.
Uso: python3 previa_mezcla.py <out_dir> <dir_ligeros> plan.json ...   (ligeros: <clip>.mp4 pequeños en SDR; solo para mirar)
Una tira por reel con el principio, el medio y el final de cada plano. Avisa si el texto se sale de la zona segura (y 250-1350, 820 px de ancho),
si la letra ha encogido o si el blanco contrasta menos de 3:1 (mínimo para letra grande) con lo que rodea a las letras."""
import json, os, shutil, subprocess, sys, tempfile
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageFilter
out, lig, *planes = sys.argv[1:]; sys.argv = ['x', out]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_carrera as rc
LIN = np.array([.2126, .7152, .0722])


def lum(a):
    c = a[..., :3].astype(float) / 255
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4) @ LIN


def contraste(im, letra):
    """Peor contraste del blanco con el aro de 2-9 px que rodea a las letras, por trozos: que ninguna palabra se pierda."""
    ng = lambda k: np.asarray(letra.filter(ImageFilter.BoxBlur(k)).point(lambda v: 255 if v else 0)) > 0
    y0, y1 = 200, 1360; letra = letra.crop((0, y0, 1080, y1)); aro = ng(9) & ~ng(2); L = lum(np.asarray(im)[y0:y1]); q = [99]
    for yy in range(0, y1 - y0, 60):
        for xx in range(130, 950, 82):
            s = aro[yy:yy + 60, xx:xx + 82]
            if s.sum() > 300: q.append(1.05 / (L[yy:yy + 60, xx:xx + 82][s].mean() + .05))
    return min(q)


CACHE = os.path.join(out, 'fotogramas')
def foto(clip, t):
    """Fotograma del clip ligero, guardado para no volver a buscarlo en la siguiente pasada."""
    f = os.path.join(CACHE, f'{clip}_{t:.2f}.jpg')
    if not os.path.exists(f):
        os.makedirs(CACHE, exist_ok=True); g = f'{f}.{os.getpid()}.jpg'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '1', '-ss', f'{t:.3f}', '-i', os.path.join(lig, clip + '.mp4'), '-frames:v', '1', '-vf', 'scale=720:1280', '-q:v', '2', g], capture_output=True)
        if not os.path.exists(g): return None
        os.replace(g, f)
    return Image.open(f).convert('RGB')


def uno(pp):
    p = json.load(open(pp)); rc.CABEZA['tr'] = json.load(open(p['cabeza'])); rng = np.random.default_rng(7); T, C, M, i = [], [], [], 0
    for g in p['segs']:
        w, h, _ = rc.probe(g['src']); ts, _, cj = rc.encuadres(g, [], w, h, rng, p['id']); T += ts; C += [(g['clip'], *(np.array(c) / [w, h, w, h])) for c in cj]
        n = len(ts); M += [(i + 2, g), (i + n // 2, g), (i + n - 2, g)]; i += n
    tmp = tempfile.mkdtemp(dir=out); lt = rc.capa_textos(p, T, tmp); tam = json.load(open(os.path.join(tmp, 'textos', 'tam.json'))); av, ims, peor = [], [], 99
    for f in set(lt):
        a = np.asarray(Image.open(f).convert('RGBA')); b = (a[..., 3] > 250) & (a[..., :3].max(-1) > 200); ys, xs = np.where(b.any(1))[0], np.where(b.any(0))[0]
        if ys[0] < 250 or ys[-1] > 1350 or xs[0] < 130 or xs[-1] > 950: av.append(f'FUERA DE ZONA x {xs[0]}-{xs[-1]} y {ys[0]}-{ys[-1]}')
    if min(tam) < max(tam): av.append(f'LETRA {min(tam)}-{max(tam)}')
    for m, g in M:
        clip, x, y, w, h = C[m]; b = foto(clip, T[m])
        if b is None: av.append(f'SIN IMAGEN {clip} {T[m]:.2f}'); continue
        im = b.resize((1080, 1920), Image.BICUBIC, box=(x * 720, y * 1280, (x + w) * 720, (y + h) * 1280)).convert('RGBA'); t = Image.open(lt[m]).convert('RGBA'); im.alpha_composite(t)
        a = np.asarray(t); letra = Image.fromarray(((a[..., 3] > 250) & (a[..., :3].min(-1) > 200)).astype(np.uint8) * 255)  # la roja lleva contorno blanco (ese es el que contrasta) o va sobre el blanco de «errores»
        q = contraste(im, letra); peor = min(peor, q)
        if q < 3: av.append(f'CONTRASTE {q:.1f} en {clip} {T[m]:.1f}')
        ims.append(im.convert('RGB').resize((216, 384), Image.LANCZOS))
    o = Image.new('RGB', (216 * len(ims), 384)); [o.paste(q, (216 * k, 0)) for k, q in enumerate(ims)]; o.save(os.path.join(out, p['id'] + '.jpg'), quality=88); shutil.rmtree(tmp)
    return f"{p['id']:32} letra {min(tam)}-{max(tam)} · contraste mínimo {peor:.1f} {'⚠ ' + ' · '.join(av) if av else 'OK'}"


if __name__ == '__main__':
    os.makedirs(out, exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(uno, planes): print(r, flush=True)
