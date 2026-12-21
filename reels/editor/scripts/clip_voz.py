"""Reel con UN clip propio en el que Jan habla (imagen y voz del mismo vídeo, sincronizadas).
Uso: WHISPER_PY=.../python WHISPER_DIR=... python3 clip_voz.py <guion.json> <clip.mov> <public_dir> <plan_out.json>
- Color natural: HLG (iPhone HDR) -> SDR con el mismo tone-mapping que normalizar.py, sin filtros.
- Voz dopamínica: quita el silencio inicial/final y las pausas >= min_pausa, cortando imagen y voz a la vez
  (cortes en salto, siempre sincronizados). Deja ~2*pad de aire para que no suene robótico.
- Subtítulos palabra a palabra (Whisper) + título fijo opcional (`textos`, letra tipo Instagram)."""
import json, os, re, subprocess, sys, unicodedata

guion_path, clip, public_dir, plan_out = sys.argv[1:5]
g = json.load(open(guion_path))
rid = g['id']
WHISPER_PY = os.environ.get('WHISPER_PY', 'python3')
WHISPER_DIR = os.environ.get('WHISPER_DIR')
HLG = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,"
       "tonemap=mobius:param=0.5,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,")

def run(*a, **k):
    return subprocess.run(list(a), check=True, capture_output=True, text=True, **k).stdout

def norm(t):
    t = unicodedata.normalize('NFD', t.lower())
    return re.sub(r'[^a-z0-9ñ]+', '', ''.join(c for c in t if unicodedata.category(c) != 'Mn'))

os.makedirs(os.path.join(public_dir, 'voz'), exist_ok=True)
os.makedirs(os.path.join(public_dir, 'lib'), exist_ok=True)
work = os.path.join(os.path.dirname(os.path.abspath(plan_out)), rid + '_tmp')
os.makedirs(work, exist_ok=True)

# 1) imagen: 1080x1920, color natural
vid_rel = f'lib/{rid}.mp4'
vid = os.path.join(public_dir, vid_rel)
if not os.path.exists(vid):
    trc = run('ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=color_transfer', '-of', 'csv=p=0', clip).strip().strip(',')
    vf = ("scale=1080:1920:force_original_aspect_ratio=increase:flags=bicubic,crop=1080:1920,setsar=1,"
          + (HLG if trc == 'arib-std-b67' else '') + 'format=yuv420p')
    run('ffmpeg', '-v', 'error', '-y', '-i', clip, '-vf', vf, '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16',
        '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', vid)

# 2) voz: transcripción palabra a palabra
wav = os.path.join(work, 'a.wav')
run('ffmpeg', '-v', 'error', '-y', '-i', clip, '-map', '0:a:0', '-ac', '1', '-ar', '16000', wav)
tj = os.path.join(work, 'whisper.json')
if not os.path.exists(tj):
    code = (f"import whisper,json\nm=whisper.load_model('medium'{', download_root=' + repr(WHISPER_DIR) if WHISPER_DIR else ''})\n"
            f"r=m.transcribe({wav!r},language='es',word_timestamps=True,fp16=False,condition_on_previous_text=False)\n"
            f"json.dump(r,open({tj!r},'w'),ensure_ascii=False)")
    subprocess.run([WHISPER_PY, '-c', code], check=True)
words = [{'text': w['word'].strip(), 'start': float(w['start']), 'end': float(w['end'])}
         for s in json.load(open(tj))['segments'] for w in s.get('words', []) if w['word'].strip()]

# 3) tramos que se quedan: fuera pausas >= min_pausa (por volumen real)
umbral, min_pausa, pad, cola = g.get('umbral_db', -30), g.get('min_pausa', 0.15), g.get('pad', 0.04), g.get('cola', 0.25)
dur = float(run('ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', wav))
txt = subprocess.run(['ffmpeg', '-v', 'info', '-i', wav, '-af', f'silencedetect=noise={umbral}dB:d={min_pausa}', '-f', 'null', '-'],
                     capture_output=True, text=True).stderr
sil, s0 = [], None
for line in txt.splitlines():
    m = re.search(r'silence_start: ([\d.]+)', line)
    if m: s0 = float(m.group(1))
    m = re.search(r'silence_end: ([\d.]+)', line)
    if m and s0 is not None: sil.append((s0, float(m.group(1)))); s0 = None
if s0 is not None: sil.append((s0, dur))
segs, t = [], 0.0
manual = g.get('tramos')  # [[ini, fin], ...] en tiempo del clip original, en el orden en que deben sonar (permite reordenar frases)
for a, b in ([] if manual else sil):
    lo = a + (cola if b >= dur - 0.01 else pad) if a > 0.01 else a  # al final se deja una cola para que no corte en seco
    hi = b - pad if b < dur - 0.01 else b
    if hi > lo and lo > t: segs.append([t, min(lo, dur)])
    t = max(t, hi)
if not manual and t < dur: segs.append([t, dur])
# fuera tramos cortos sin palabra (ruidos antes de empezar a hablar)
if manual: segs = [list(x) for x in manual]
segs = [s for s in segs if s[1] - s[0] > 0.05 and any(w['end'] > s[0] + 0.02 and w['start'] < s[1] - 0.02 for w in words)]
offs, acc = [], 0.0
for s, e in segs:
    offs.append((s, e, acc)); acc += e - s

def remap(x):
    for s, e, a in offs:
        if s - 1e-6 <= x <= e + 1e-6: return a + (x - s)
    best = min(offs, key=lambda o: min(abs(x - o[0]), abs(x - o[1])))
    return best[2] + (min(max(x, best[0]), best[1]) - best[0])

enf = {norm(k): v for k, v in g.get('enfasis', {}).items()}
wout = []
for w in words:
    mid = (w['start'] + w['end']) / 2
    o = next((o for o in offs if o[0] <= mid <= o[1]), None)
    if o is None: continue  # palabra de un tramo que se ha quitado
    st, en = o[2] + max(0.0, w['start'] - o[0]), o[2] + min(o[1], w['end']) - o[0]
    wout.append({'text': w['text'], 'start': round(st, 3), 'end': round(max(en, st + 0.06), 3), **({'emph': enf[norm(w['text'])]} if norm(w['text']) in enf else {})})

wout.sort(key=lambda w: w['start'])  # con tramos reordenados, las palabras van en el orden en que suenan
voice_rel = f'voz/{rid}.wav'
parts = [f"[0:a:0]atrim={s:.3f}:{e:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={max(0, e - s - 0.01):.3f}:d=0.01[a{i}]"
         for i, (s, e) in enumerate(segs)]
fc = ';'.join(parts) + ';' + ''.join(f'[a{i}]' for i in range(len(segs))) + f'concat=n={len(segs)}:v=0:a=1,highpass=f=70,loudnorm=I=-14:TP=-1.0:LRA=9[out]'
run('ffmpeg', '-v', 'error', '-y', '-i', clip, '-filter_complex', fc, '-map', '[out]', '-ar', '48000', '-ac', '1',
    os.path.join(public_dir, voice_rel))

shots = [{'src': vid_rel, 'from': round(a, 3), 'dur': round(e - s, 3), 'clipStart': round(s, 3), 'rate': 1, 'zoom': 1,
          'x': 0.5, 'y': 0.5, 'kb': 'none', 'punch': False} for s, e, a in offs]
plan = {'id': rid, 'voice': voice_rel, 'duration': round(acc, 3), 'words': wout, 'shots': shots, 'boxes': [],
        'textos': g.get('textos', []), 'capTop': g.get('capTop', 1110), 'capStyle': g.get('capStyle', 'anton'), 'capY': g.get('capY', 1240),
        'hdr': {'src': os.path.abspath(clip), 'segs': [[round(s, 3), round(e, 3)] for s, e in segs]}}
json.dump(plan, open(plan_out, 'w'), ensure_ascii=False, indent=1)
print(f"{rid}: {dur:.2f} s -> {acc:.2f} s, tramos {[(round(s, 2), round(e, 2)) for s, e in segs]}")
print('  ' + ' '.join(w['text'] for w in wout))
