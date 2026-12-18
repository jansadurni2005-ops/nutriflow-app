"""Monta el reel en HDR (HLG, como graba el iPhone): el vídeo original sin pasar a SDR + la capa de textos de Remotion.
Así Instagram lo muestra con el mismo color y brillo que los vídeos que Jan sube directamente.
Uso: python3 render_hdr.py <public_dir> <out_dir> plan.json [plan2.json ...]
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
for plan_path in plans:
    plan = json.load(open(plan_path))
    rid, src, segs = plan['id'], plan['hdr']['src'], plan['hdr']['segs']
    ov_plan = os.path.join(out_dir, f'{rid}.overlay.json')
    json.dump({**plan, 'overlay': True}, open(ov_plan, 'w'), ensure_ascii=False)
    subprocess.run(['node', os.path.join(here, 'render.mjs'), public_dir, out_dir, ov_plan], check=True)
    ov = os.path.join(out_dir, f'{rid}.overlay.mov')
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
