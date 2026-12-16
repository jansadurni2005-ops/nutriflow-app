"""Descarga (si falta) y normaliza los clips A/B del catálogo a 1080x1920 SDR H.264,
listos para Remotion. Uso: python3 normalizar.py <catalogo.json> <dir_raw> <dir_salida> [calidades=AB]
- HLG (iPhone HDR) -> SDR bt709 con tone-mapping reinhard: recupera cielos y altas luces sin quemar
  (la conversión directa quemaba el sol/los platos y hundía las sombras de noche).
- Ajuste fino por clip (campo "ajuste" del catálogo: gamma/contraste/saturación) para clips oscuros o planos.
- Recorta para llenar 9:16 (horizontales: recorte central).
- Mantiene fps nativos (60 fps permite cámara lenta real).
- Máximo 40 s por clip (de sobra para cortes de 1,5-2 s)."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
cat, raw, out = sys.argv[1:4]
qual = sys.argv[4] if len(sys.argv) > 4 else "AB"
os.makedirs(out, exist_ok=True); os.makedirs(raw, exist_ok=True)
# HLG -> lineal -> tonemap reinhard (rolloff suave de altas luces) -> bt709, con un toque de contraste/color
HLG = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,"
       "tonemap=reinhard:param=0.6:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=contrast=1.05:saturation=1.2:gamma=1.05,")
def ajuste(c):
    a = c.get('ajuste')
    return f"eq=gamma={a.get('gamma', 1)}:contrast={a.get('contraste', 1)}:saturation={a.get('saturacion', 1)}," if a else ""
def src(c):
    for f in os.listdir(raw):
        if f.startswith(c['drive_id'] + '__'): return os.path.join(raw, f)
    p = os.path.join(raw, f"{c['drive_id']}__{c['archivo']}")
    subprocess.run(['curl', '-sSL', '--fail', '-o', p,
                    f"https://drive.usercontent.google.com/download?id={c['drive_id']}&export=download&confirm=t"], check=True)
    return p
def job(c):
    o = os.path.join(out, c['id'] + '.mp4')
    if os.path.exists(o) and os.path.getsize(o) > 0: return c['id'], 'ya existe'
    # primero reducimos a 1080x1920 (barato) y después convertimos HDR->SDR (caro) sobre 2 Mpx, no 8 Mpx
    vf = "scale=1080:1920:force_original_aspect_ratio=increase:flags=bicubic,crop=1080:1920,setsar=1," + (HLG if c['hdr'] else '') + ajuste(c) + "format=yuv420p"
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src(c), '-t', '40', '-vf', vf, '-an',
                        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p',
                        '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
                        '-movflags', '+faststart', '-threads', '2', o + '.tmp.mp4'], capture_output=True, text=True)
    if r.returncode: return c['id'], 'ERROR ' + r.stderr[-300:]
    os.replace(o + '.tmp.mp4', o); return c['id'], 'ok'
clips = [c for c in json.load(open(cat))['clips'] if c['calidad'] in qual]
clips.sort(key=lambda c: (c['calidad'], c['categoria'] != 'correr'))  # primero A y correr
with ThreadPoolExecutor(int(os.environ.get('JOBS', 3))) as ex:
    for cid, st in ex.map(job, clips): print(cid, st, flush=True)
