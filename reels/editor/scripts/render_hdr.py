"""Monta el reel desde los ORIGINALES del Drive + la capa de textos de Remotion. Dos salidas:
- SALIDA=vivo (por defecto): H.264 SDR con color VIVO y luces protegidas (sin quemar). Se ve igual en cualquier pantalla
  y visor. Es la salida buena desde el 18/12: el HDR se veía lavado/quemado fuera de los visores que soportan HLG.
- SALIDA=hdr: HEVC HLG (como graba el iPhone), solo si se va a ver/subir desde un visor HDR.
Uso: RAW_DIR=<originales> [SALIDA=vivo|hdr] python3 render_hdr.py <public_dir> <out_dir> plan.json [plan2.json ...]
Planos: "reverse": true lo reproduce al revés (boomerang = el mismo tramo al revés y luego normal).
Sirve para clips con voz (plan con hdr.src/segs) y para BÁSICOS (planos de la biblioteca o propios con "raw"; fotos incluidas).
El plan (de clip_voz.py) lleva hdr.src (clip original) y hdr.segs (tramos [ini, fin] en el orden en que suenan)."""
import json, os, subprocess, sys

public_dir, out_dir, *plans = sys.argv[1:]
os.makedirs(out_dir, exist_ok=True)
here = os.path.dirname(os.path.abspath(__file__))
# sRGB (Remotion) -> HLG BT.2020 con el blanco del texto a 203 nits (blanco de referencia HDR: como los textos de Instagram)
# (el alfa va aparte: zscale lo pasaría a rango limitado y el fondo quedaría oscurecido)
OV = ("[1:v]format=yuva444p12le,split[oc][oa];[oa]alphaextract,format=gray10le[oal];"
      "[oc]format=gbrpf32le,zscale=tin=bt709:pin=bt709:t=linear:p=bt709:npl=203,zscale=p=bt2020:t=arib-std-b67:npl=203,"
      "zscale=m=bt2020nc:r=tv,format=yuv420p10le[occ];[occ][oal]alphamerge,format=yuva420p10le[ov]")
RAW_DIR = os.environ.get('RAW_DIR', '')  # originales del Drive: <drive_id>__<archivo>
CAT = os.path.join(here, '../../biblioteca/catalogo.json')
# SDR (bt709) -> HLG con el blanco a 203 nits: los clips/fotos SDR se ven igual que en SDR, dentro de un vídeo HDR
SDR2HLG = ("format=gbrpf32le,zscale=tin=bt709:pin=bt709:t=linear:p=bt709:npl=203,zscale=p=bt2020:t=arib-std-b67:npl=203,"
           "zscale=m=bt2020nc:r=tv,format=yuv420p10le")

SALIDA = os.environ.get('SALIDA', 'vivo')
# HLG -> SDR vivo: tonemap mobius (comprime las luces en vez de quemarlas) sin desaturar + algo de saturación y contraste
VIVO_HLG = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,"
            "tonemap=mobius:param=0.4:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=saturation={sat}:contrast=1.04")
VIVO_SDR = "format=yuv420p,eq=saturation={sat}:contrast=1.02"  # clips/fotos ya en SDR: toque suave (ya vienen con color)

def color(f, sh=None):
    hlg = es_hlg(f)
    sat = (sh or {}).get('sat', 1.18 if hlg else 1.06)
    if SALIDA == 'hdr':
        return 'format=yuv420p10le' if hlg else SDR2HLG
    return (VIVO_HLG if hlg else VIVO_SDR).format(sat=sat)

def es_hlg(f):
    return subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=color_transfer', '-of', 'csv=p=0', f],
                          capture_output=True, text=True).stdout.strip() == 'arib-std-b67'

def raw_de(shot):
    if shot.get('raw'): return shot['raw']
    cid = os.path.splitext(os.path.basename(shot['src']))[0]
    cat = json.load(open(CAT)); cat = cat if isinstance(cat, list) else cat['clips']
    c = next(x for x in cat if x['id'] == cid)
    return next(os.path.join(RAW_DIR, f) for f in os.listdir(RAW_DIR) if f.startswith(c['drive_id'] + '__'))

def base_de_planos(plan):
    """Reels BÁSICOS: monta los planos (clipStart, dur, rate, zoom, foco x/y, reverse) desde los originales. Sin audio."""
    ins, fc = [], []
    for i, sh in enumerate(plan['shots']):
        f = raw_de(sh)
        ins += (['-loop', '1', '-t', str(sh['dur'] + 0.5)] if f.lower().endswith(('.jpg', '.jpeg', '.png')) else []) + ['-i', f]
        rate = sh.get('rate', 1)
        x, y, z = sh.get('x', 0.5), sh.get('y', 0.5), sh.get('zoom', 1)
        fc.append(f"[{i}:v]trim=start={sh['clipStart']:.3f}:duration={sh['dur'] * rate:.3f},setpts=(PTS-STARTPTS)/{rate},fps=30,"
                  f"scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,scale=iw*{z}:ih*{z}:flags=lanczos,"
                  f"crop=1080:1920:(iw-1080)*{x}:(ih-1920)*{y},setsar=1," + color(f, sh)
                  + (",reverse,setpts=PTS-STARTPTS" if sh.get('reverse') else '') + f",trim=duration={sh['dur']:.3f}[p{i}]")
    n = len(plan['shots'])
    fc.append(''.join(f'[p{i}]' for i in range(n)) + f"concat=n={n}:v=1:a=0[base]")
    return ins, fc

OV_VIVO = "[1:v]format=yuva420p[ov]"
OVERLAY = ("[base][ov]overlay=format=yuv420p10:eof_action=pass,format=yuv420p10le[out]" if SALIDA == 'hdr'
           else "[base][ov]overlay=format=yuv420:eof_action=pass,format=yuv420p[out]")
ENC_HDR = ['-c:v', 'libx265', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p10le', '-profile:v', 'main10', '-tag:v', 'hvc1',
           '-x265-params', 'colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:log-level=error',
           '-color_primaries', 'bt2020', '-color_trc', 'arib-std-b67', '-colorspace', 'bt2020nc', '-color_range', 'tv']
ENC_VIVO = ['-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-maxrate', '16M', '-bufsize', '32M', '-profile:v', 'high',
            '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv']
ENC = ENC_HDR if SALIDA == 'hdr' else ENC_VIVO
EXT = '.mov' if SALIDA == 'hdr' else '.mp4'
OVC = OV if SALIDA == 'hdr' else OV_VIVO

for plan_path in plans:
    plan = json.load(open(plan_path))
    rid = plan['id']
    ov_plan = os.path.join(out_dir, f'{rid}.overlay.json')
    json.dump({**plan, 'overlay': True}, open(ov_plan, 'w'), ensure_ascii=False)
    subprocess.run(['node', os.path.join(here, 'render.mjs'), public_dir, out_dir, ov_plan], check=True)
    ov = os.path.join(out_dir, f'{rid}.overlay.mov')
    if not isinstance(plan.get('hdr'), dict):  # BÁSICOS: se monta desde los planos
        ins, fc = base_de_planos(plan)
        k = len(plan['shots'])
        fc.append(OVC.replace('[1:v]', f'[{k}:v]'))
        fc.append(OVERLAY)
        out = os.path.join(out_dir, rid + EXT)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-i', ov, '-filter_complex', ';'.join(fc), '-map', '[out]', '-an',
                        '-t', str(plan['duration']), *ENC, '-movflags', '+faststart', out], check=True)
        for f in (ov, ov_plan): os.remove(f)
        print(f"{rid}: {SALIDA} {os.path.getsize(out) / 1e6:.1f} MB -> {out}")
        continue
    src, segs = plan['hdr']['src'], plan['hdr']['segs']
    n = len(segs)
    fc = [f"[0:v]split={n}" + ''.join(f'[vs{i}]' for i in range(n)), f"[0:a:0]asplit={n}" + ''.join(f'[as{i}]' for i in range(n))]
    for i, (a, b) in enumerate(segs):
        fc.append(f"[vs{i}]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS[v{i}]")
        fc.append(f"[as{i}]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={max(0, b - a - 0.01):.3f}:d=0.01[a{i}]")
    fc.append(''.join(f'[v{i}][a{i}]' for i in range(n)) + f"concat=n={n}:v=1:a=1[vc][ac]")
    fc.append("[vc]fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1," + color(src) + "[base]")
    fc.append(OVC)
    fc.append(OVERLAY)
    fc.append("[ac]highpass=f=70,loudnorm=I=-14:TP=-1.0:LRA=9,aresample=48000[aout]")
    out = os.path.join(out_dir, rid + EXT)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-i', ov, '-filter_complex', ';'.join(fc),
                    '-map', '[out]', '-map', '[aout]', *ENC, '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
    for f in (ov, ov_plan): os.remove(f)
    print(f"{rid}: {SALIDA} {os.path.getsize(out) / 1e6:.1f} MB -> {out}")
