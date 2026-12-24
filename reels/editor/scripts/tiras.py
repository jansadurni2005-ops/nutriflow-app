"""Hoja de control: 12 fotogramas por clip (con su segundo) para elegir tramos buenos.
python tiras.py <dir_lib> <salida.jpg> c001 c002 ..."""
import json, os, subprocess, sys
lib, out, ids = sys.argv[1], sys.argv[2], sys.argv[3:]
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
rows = []
for cid in ids:
    f = os.path.join(lib, cid + '.mp4')
    if not os.path.exists(f): continue
    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
    n = 12; step = d / n
    row = f'{out}.{cid}.jpg'
    vf = (f"fps=1/{step:.4f},scale=120:214,drawtext=fontfile={FONT}:text='%{{pts\\:hms}}':fontcolor=yellow:fontsize=18:x=3:y=3,"
          f"tile={n}x1,pad=1530:214:90:0,drawtext=fontfile={FONT}:text='{cid}':fontcolor=white:fontsize=24:x=6:y=95")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-vf', vf, '-frames:v', '1', row])
    rows.append(row)
args = sum((['-i', r] for r in rows), [])
subprocess.run(['ffmpeg', '-v', 'error', '-y', *args, '-filter_complex', ''.join(f'[{i}]' for i in range(len(rows))) + f'vstack={len(rows)}' if len(rows) > 1 else 'null', out])
print(out, len(rows))
