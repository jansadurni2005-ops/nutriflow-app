"""Monta el reel en HDR (HLG, como graba el iPhone): el vídeo original sin pasar a SDR + la capa de textos de Remotion.
Así Instagram lo muestra con el mismo color y brillo que los vídeos que Jan sube directamente.
Uso: RAW_DIR=<originales> python3 render_hdr.py <public_dir> <out_dir> plan.json [plan2.json ...]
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
    """Reels BÁSICOS: monta los planos (clipStart, dur, rate, foco x) desde los originales, en HLG. Sin audio."""
    ins, fc = [], []
    for i, sh in enumerate(plan['shots']):
        f = raw_de(sh)
        ins += (['-loop', '1', '-t', str(sh['dur'] + 0.5)] if f.lower().endswith(('.jpg', '.jpeg', '.png')) else []) + ['-i', f]
        rate = sh.get('rate', 1)
        x, y, z = sh.get('x', 0.5), sh.get('y', 0.5), sh.get('zoom', 1)
        fc.append(f"[{i}:v]trim=start={sh['clipStart']:.3f}:duration={sh['dur'] * rate:.3f},setpts=(PTS-STARTPTS)/{rate},fps=30,"
                  f"scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,scale=iw*{z}:ih*{z}:flags=lanczos,"
                  f"crop=1080:1920:(iw-1080)*{x}:(ih-1920)*{y},setsar=1,"
                  + ('format=yuv420p10le' if es_hlg(f) else SDR2HLG) + f",trim=duration={sh['dur']:.3f}[p{i}]")
    n = len(plan['shots'])
    fc.append(''.join(f'[p{i}]' for i in range(n)) + f"concat=n={n}:v=1:a=0[base]")
    return ins, fc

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
        fc.append(OV.replace('[1:v]', f'[{k}:v]'))
        fc.append("[base][ov]overlay=format=yuv420p10:eof_action=pass,format=yuv420p10le[out]")
        out = os.path.join(out_dir, f'{rid}.mov')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-i', ov, '-filter_complex', ';'.join(fc), '-map', '[out]', '-an',
                        '-t', str(plan['duration']), '-c:v', 'libx265', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p10le',
                        '-profile:v', 'main10', '-tag:v', 'hvc1',
                        '-x265-params', 'colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:log-level=error',
                        '-color_primaries', 'bt2020', '-color_trc', 'arib-std-b67', '-colorspace', 'bt2020nc', '-color_range', 'tv',
                        '-movflags', '+faststart', out], check=True)
        for f in (ov, ov_plan): os.remove(f)
        print(f"{rid}: HDR {os.path.getsize(out) / 1e6:.1f} MB -> {out}")
        continue
    src, segs = plan['hdr']['src'], plan['hdr']['segs']
    n = len(segs)
    fc = [f"[0:v]split={n}" + ''.join(f'[vs{i}]' for i in range(n)), f"[0:a:0]asplit={n}" + ''.join(f'[as{i}]' for i in range(n))]
    for i, (a, b) in enumerate(segs):
        fc.append(f"[vs{i}]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS[v{i}]")
        fc.append(f"[as{i}]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={max(0, b - a - 0.01):.3f}:d=0.01[a{i}]")
    fc.append(''.join(f'[v{i}][a{i}]' for i in range(n)) + f"concat=n={n}:v=1:a=1[vc][ac]")
    fc.append("[vc]fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,format=yuv420p10le[base]")
    fc.append(OV)
    fc.append("[base][ov]overlay=format=yuv420p10:eof_action=pass,format=yuv420p10le[out]")
    fc.append("[ac]highpass=f=70,loudnorm=I=-14:TP=-1.0:LRA=9,aresample=48000[aout]")
    out = os.path.join(out_dir, f'{rid}.mov')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-i', ov, '-filter_complex', ';'.join(fc),
                    '-map', '[out]', '-map', '[aout]', '-c:v', 'libx265', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p10le',
                    '-profile:v', 'main10', '-tag:v', 'hvc1',
                    '-x265-params', 'colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:log-level=error',
                    '-color_primaries', 'bt2020', '-color_trc', 'arib-std-b67', '-colorspace', 'bt2020nc', '-color_range', 'tv',
                    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
    for f in (ov, ov_plan): os.remove(f)
    print(f"{rid}: HDR {os.path.getsize(out) / 1e6:.1f} MB -> {out}")
