"""Seguimiento fino de Jan (cabeza y altura del cuerpo) entre anclas puestas a mano: CSRT hacia delante y hacia atrás, mezclados.
Uso: python3 seguir_cabeza.py video720x1280 anclas.json salida.json
anclas: tramos [[t, x del torso, y de la coronilla, y de los pies], ...] (px sobre 720x1280). Salida: tramos [[t, x, coronilla, altura], ...] a 60 fps."""
import json, subprocess, sys
import cv2
import numpy as np
from concurrent.futures import ProcessPoolExecutor
src, anc, out = sys.argv[1:4]
W, H = 720, 1280


def caja(x, c, h): return (int(round(x - 0.17 * h)), int(round(c - 0.02 * h)), int(round(0.34 * h)), int(round(0.62 * h)))


def sigue(fr, x, c, h):
    tr = cv2.TrackerCSRT_create(); b = caja(x, c, h); M = 200  # relleno: Jan puede tocar el borde del cuadro
    p = lambda f: cv2.copyMakeBorder(f, M, M, M, M, cv2.BORDER_REPLICATE)
    tr.init(p(fr[0]), (b[0] + M, b[1] + M, b[2], b[3])); r = [(x, c + 0.29 * h)]
    for f in fr[1:]:
        ok, q = tr.update(p(f)); r.append((q[0] + q[2] / 2 - M, q[1] + q[3] / 2 - M) if ok else r[-1])
    return np.array(r)


def par(a):
    (t0, x0, c0, p0), (t1, x1, c1, p1) = a; n = round((t1 - t0) * 60) + 1; cv2.setNumThreads(1)
    d = subprocess.run(['ffmpeg', '-v', 'error', '-threads', '1', '-ss', f'{t0:.3f}', '-i', src, '-t', f'{t1 - t0 + .1:.3f}', '-an', '-vf', 'fps=60', '-frames:v', str(n), '-pix_fmt', 'bgr24', '-f', 'rawvideo', '-'], capture_output=True).stdout
    fr = np.frombuffer(d, np.uint8).reshape(-1, H, W, 3); n = len(fr); u = np.linspace(0, 1, n)
    f, b = sigue(fr, x0, c0, p0 - c0), sigue(fr[::-1], x1, c1, p1 - c1)[::-1]
    w = (u * u * (3 - 2 * u))[:, None]; m = f * (1 - w) + b * w; h = (p0 - c0) * (1 - u) + (p1 - c1) * u
    return [[round(t0 + i / 60, 4), round(float(m[i, 0]), 1), round(float(m[i, 1] - 0.29 * h[i]), 1), round(float(h[i]), 1)] for i in range(n)], float(np.abs(f - b).max())


if __name__ == '__main__':
    A = json.load(open(anc)); trab = [(k, (c[i], c[i + 1])) for k, c in enumerate(A) for i in range(len(c) - 1)]
    with ProcessPoolExecutor(4) as ex: res = list(ex.map(par, [q[1] for q in trab]))
    sal = [[] for _ in A]
    for (k, (a, b)), (r, e) in zip(trab, res):
        sal[k] += r[:-1] if b is not A[k][-1] else r
        if e > 25: print(f'{a[0]}-{b[0]}: ida y vuelta difieren {e:.0f} px')
    json.dump(sal, open(out, 'w'))
