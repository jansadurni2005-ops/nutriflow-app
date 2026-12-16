"""Ajuste fino de luz por clip, después de normalizar (tone-mapping HDR->SDR ya hecho).

python iluminacion.py <catalogo.json> <dir_lib> [c001 c002 ...]

Mide el brillo medio (YAVG, 0-255) de cada clip y corrige los que se salen:
  - muy claros (fondos blancos, sol)  -> baja medios tonos y da un poco de contraste
  - oscuros y planos (sombra, SDR)    -> sube medios tonos, contraste y color
Guarda en el catálogo "luz" (medida) y "ajuste" (lo aplicado) para que normalizar.py lo reproduzca
desde el original. Lleva un registro (.ajustado.json) en dir_lib para no aplicar dos veces."""
import json, os, statistics, subprocess, sys

REGLAS = [  # (condición sobre YAVG, ajuste)
    (lambda y: y >= 185, {'gamma': 0.85, 'contraste': 1.08}),
    (lambda y: 165 <= y < 185, {'gamma': 0.92, 'contraste': 1.05}),
    (lambda y: y < 85, {'gamma': 1.5, 'contraste': 1.2, 'saturacion': 1.2}),
]

def medir(f):
    txt = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', 'fps=2,scale=270:480,signalstats,metadata=print:file=-', '-f', 'null', '-'],
                         capture_output=True, text=True).stdout
    v = {'YAVG': [], 'YLOW': [], 'YHIGH': []}
    for line in txt.splitlines():
        for k in v:
            if f'lavfi.signalstats.{k}=' in line:
                v[k].append(float(line.split('=')[1]))
    return {k: round(statistics.median(x), 1) for k, x in v.items() if x}

def main():
    cat_path, lib = sys.argv[1], sys.argv[2]
    solo = set(sys.argv[3:])
    cat = json.load(open(cat_path))
    reg_path = os.path.join(lib, '.ajustado.json')
    reg = json.load(open(reg_path)) if os.path.exists(reg_path) else {}
    for c in cat['clips']:
        f = os.path.join(lib, c['id'] + '.mp4')
        if (solo and c['id'] not in solo) or not os.path.exists(f) or c['id'] in reg:
            continue
        luz = medir(f)
        if not luz:
            continue
        c['luz'] = luz
        aj = next((a for cond, a in REGLAS if cond(luz['YAVG'])), None)
        if aj:
            c['ajuste'] = aj
            eq = f"eq=gamma={aj.get('gamma', 1)}:contrast={aj.get('contraste', 1)}:saturation={aj.get('saturacion', 1)}"
            tmp = f + '.tmp.mp4'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-vf', eq + ',format=yuv420p', '-an', '-c:v', 'libx264', '-preset', 'veryfast',
                            '-crf', '18', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', tmp], check=True)
            os.replace(tmp, f)
        else:
            c.pop('ajuste', None)
        reg[c['id']] = c.get('ajuste') or {}
        json.dump(reg, open(reg_path, 'w'), indent=1, sort_keys=True)
        print(c['id'], luz['YAVG'], c.get('ajuste', '-'), flush=True)
    json.dump(cat, open(cat_path, 'w'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
