"""Convierte guion + nota de voz en un plan de edición para Remotion.

python planificar.py <guion.json> <voz.(m4a|wav|mp3|ogg)> <public_dir> <plan_out.json>

1. Transcribe la voz con Whisper (marcas de tiempo por palabra).
2. Quita tropiezos marcados en el guion ("voz_quitar": [[ini, fin], ...] en s del audio original)
   y corta TODOS los silencios midiendo el volumen real ("ritmo": "dopamina" por defecto: huecos de ~0,08 s;
   "natural" o "rapido" usan las marcas de Whisper).
3. Alinea lo transcrito con el guion para que los subtítulos salgan bien escritos.
4. Marca palabras clave (más grandes / en ROJO), ancla cajas a palabras.
5. Monta la lista de planos (~1,5-2 s, cortes en arranque de palabra) desde la biblioteca,
   rotando clips/encuadres/velocidades y evitando repetir lo usado recientemente.
"""
import json, os, random, re, subprocess, sys, unicodedata
from difflib import SequenceMatcher

HERE = os.path.dirname(os.path.abspath(__file__))
REELS = os.path.abspath(os.path.join(HERE, '..', '..'))
CATALOGO = os.path.join(REELS, 'biblioteca', 'catalogo.json')
USO = os.path.join(REELS, 'biblioteca', 'uso.json')
WHISPER_PY = os.environ.get('WHISPER_PY', 'python3')
WHISPER_MODEL = os.environ.get('WHISPER_MODEL', 'medium')
WHISPER_DIR = os.environ.get('WHISPER_DIR')

# Tramos buenos (s del clip normalizado), revisados fotograma a fotograma.
# Evitan cielo/plano vacío, corredor diminuto, blur o gente. Varios tramos por clip = más variedad.
TRAMOS = {
    'c019': [(0.9, 8.0)], 'c045': [(0.5, 6.6)], 'c047': [(2.4, 6.3)], 'c049': [(3.8, 10.5)],
    'c065': [(1.0, 10.5)], 'c066': [(1.0, 25.0)], 'c070': [(2.8, 5.6)], 'c083': [(1.6, 3.6), (11.0, 12.7)],
    'c111': [(8.4, 10.3)], 'c116': [(0.0, 4.9)],
    'c017': [(2.0, 5.5)], 'c024': [(3.6, 5.3)], 'c025': [(1.6, 3.2)], 'c026': [(1.9, 4.0)], 'c030': [(4.2, 5.4)],
    'c058': [(5.6, 10.2)],
    'c003': [(3.0, 5.6)], 'c014': [(0.0, 4.5)], 'c022': [(10.3, 13.6)], 'c064': [(3.4, 6.3)], 'c089': [(0.0, 9.0)],
    'c091': [(0.8, 4.4)],  # solo se ve la taza aquí (después: cara sin taza)
    'c098': [(8.0, 10.5)], 'c013': [(0.3, 5.6)], 'c061': [(8.0, 23.0)], 'c113': [(0.0, 4.0)], 'c052': [(0.0, 14.0)],
}
# Planos de apertura: tú corriendo, cerca y nítido (nunca cielo ni plano vacío)
APERTURA = ['c045', 'c116', 'c065', 'c019', 'c047', 'c049', 'c070']

def norm(t):
    t = unicodedata.normalize('NFD', t.lower())
    t = ''.join(ch for ch in t if unicodedata.category(ch) != 'Mn')
    return re.sub(r'[^a-z0-9ñ]+', '', t)

def transcribe(audio, out_json):
    if os.path.exists(out_json):
        return json.load(open(out_json))
    code = f"""
import whisper, json
m = whisper.load_model({WHISPER_MODEL!r}{', download_root=' + repr(WHISPER_DIR) if WHISPER_DIR else ''})
r = m.transcribe({audio!r}, language='es', word_timestamps=True, fp16=False, condition_on_previous_text=False)
json.dump(r, open({out_json!r}, 'w'), ensure_ascii=False)
"""
    subprocess.run([WHISPER_PY, '-c', code], check=True)
    return json.load(open(out_json))

def whisper_words(r):
    ws = []
    for seg in r['segments']:
        for w in seg.get('words', []):
            txt = w['word'].strip()
            if txt:
                ws.append({'text': txt, 'start': float(w['start']), 'end': float(w['end'])})
    return ws

RITMOS = {'natural': (0.30, 0.11), 'rapido': (0.18, 0.07)}  # (pausa que se respeta, margen por lado)

def cut_silences_energia(words, src_audio, out_audio, umbral_db=-33, min_sil=0.07, pad=0.035):
    """Detecta silencios por volumen (ffmpeg silencedetect) y los elimina dejando ~2*pad de aire.
    Ritmo continuo, sin huecos muertos; nunca corta voz porque solo quita lo que está por debajo del umbral."""
    txt = subprocess.run(['ffmpeg', '-v', 'info', '-i', src_audio, '-af', f'silencedetect=noise={umbral_db}dB:d={min_sil}', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src_audio],
                               capture_output=True, text=True, check=True).stdout)
    sil, s0 = [], None
    for line in txt.splitlines():
        m = re.search(r'silence_start: ([\d.]+)', line)
        if m: s0 = float(m.group(1))
        m = re.search(r'silence_end: ([\d.]+)', line)
        if m and s0 is not None: sil.append((s0, float(m.group(1)))); s0 = None
    if s0 is not None: sil.append((s0, dur))
    segs, t = [], 0.0
    for a, b in sil:
        lo, hi = (a + pad if a > 0.01 else a), (b - pad if b < dur - 0.01 else b)
        if hi > lo and lo > t: segs.append([t, lo])
        t = max(t, hi)
    if t < dur: segs.append([t, dur])
    segs = [s for s in segs if s[1] - s[0] > 0.03]
    offs, acc = [], 0.0
    for s, e in segs:
        offs.append((s, e, acc)); acc += e - s
    def remap(x):
        for s, e, a in offs:
            if s - 1e-6 <= x <= e + 1e-6:
                return a + (x - s)
        best = min(offs, key=lambda o: min(abs(x - o[0]), abs(x - o[1])))
        return best[2] + (min(max(x, best[0]), best[1]) - best[0])
    out = []
    for w in words:
        st, en = remap(w['start']), remap(w['end'])
        out.append({**w, 'start': round(st, 3), 'end': round(max(en, st + 0.06), 3)})
    parts = [f"[0:a]atrim={s:.3f}:{e:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={max(0, e - s - 0.01):.3f}:d=0.01[a{i}]"
             for i, (s, e) in enumerate(segs)]
    fc = ';'.join(parts) + ';' + ''.join(f'[a{i}]' for i in range(len(segs))) + f'concat=n={len(segs)}:v=0:a=1,highpass=f=70,loudnorm=I=-14:TP=-1.0:LRA=9[out]'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src_audio, '-filter_complex', fc, '-map', '[out]', '-ar', '48000', '-ac', '1', out_audio], check=True)
    print(f"  silencios: {len(sil)} huecos quitados, {dur:.1f} s -> {acc:.1f} s")
    return out, round(acc, 3)

def quitar_tramos(src, dst, quitar):
    """Elimina del audio los tramos [ini, fin] (frases repetidas, trabas) con microfundidos."""
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src],
                               capture_output=True, text=True, check=True).stdout)
    keep, t = [], 0.0
    for a, b in sorted(quitar):
        if a > t: keep.append((t, a))
        t = max(t, b)
    if t < dur: keep.append((t, dur))
    parts = [f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={max(0, b - a - 0.012):.3f}:d=0.012[k{i}]"
             for i, (a, b) in enumerate(keep)]
    fc = ';'.join(parts) + ';' + ''.join(f'[k{i}]' for i in range(len(keep))) + f'concat=n={len(keep)}:v=0:a=1[out]'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-filter_complex', fc, '-map', '[out]', '-ar', '48000', '-ac', '1', dst], check=True)

def cut_silences(words, src_audio, out_audio, gap=0.30, pad=0.11):
    """Junta tramos de voz y elimina pausas. Devuelve palabras con tiempos remapeados."""
    segs = []
    for w in words:
        s, e = max(0.0, w['start'] - pad), w['end'] + pad
        if segs and s - segs[-1][1] <= gap:
            segs[-1][1] = max(segs[-1][1], e)
        else:
            segs.append([s, e])
    # cada palabra -> nuevo tiempo
    offs, acc = [], 0.0
    for s, e in segs:
        offs.append((s, e, acc)); acc += e - s
    def remap(t):
        for s, e, a in offs:
            if s - 1e-6 <= t <= e + 1e-6:
                return a + (t - s)
        best = min(offs, key=lambda o: min(abs(t - o[0]), abs(t - o[1])))
        return best[2] + (min(max(t, best[0]), best[1]) - best[0])
    out = [{**w, 'start': round(remap(w['start']), 3), 'end': round(remap(w['end']), 3)} for w in words]
    parts = []
    for i, (s, e) in enumerate(segs):
        parts.append(f"[0:a]atrim={s:.3f}:{e:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={max(0, e - s - 0.025):.3f}:d=0.025[a{i}]")
    fc = ';'.join(parts) + ';' + ''.join(f'[a{i}]' for i in range(len(segs))) + f'concat=n={len(segs)}:v=0:a=1,highpass=f=70,loudnorm=I=-14:TP=-1.0:LRA=9[out]'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src_audio, '-filter_complex', fc, '-map', '[out]', '-ar', '48000', '-ac', '1', out_audio], check=True)
    return out, round(acc, 3)

def align_to_script(wwords, script):
    """Sustituye el texto transcrito por el del guion (bien escrito) conservando tiempos."""
    sw = script.split()
    a = [norm(w['text']) for w in wwords]
    b = [norm(w) for w in sw]
    sm = SequenceMatcher(a=a, b=b, autojunk=False)
    if sm.ratio() < 0.6:
        print(f'  ! la locución se aparta del guion (similitud {sm.ratio():.2f}); uso la transcripción')
        return wwords
    out = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            for k in range(i2 - i1):
                out.append({**wwords[i1 + k], 'text': sw[j1 + k]})
        elif tag == 'replace' or tag == 'insert':
            # palabras del guion sin equivalente exacto: reparte el tramo de tiempo
            if i2 > i1:
                t0, t1 = wwords[i1]['start'], wwords[i2 - 1]['end']
            else:
                t0 = out[-1]['end'] if out else 0.0
                t1 = wwords[i1]['start'] if i1 < len(wwords) else t0 + 0.25 * (j2 - j1)
                if t1 <= t0: t1 = t0 + 0.2 * (j2 - j1)
            n = j2 - j1
            for k in range(n):
                out.append({'text': sw[j1 + k], 'start': round(t0 + (t1 - t0) * k / n, 3), 'end': round(t0 + (t1 - t0) * (k + 1) / n, 3)})
        # 'delete': whisper oyó algo que no está en el guion (muletillas) -> fuera del subtítulo
    return out

def find_word(words, token, after=0.0):
    tok = norm(token)
    for w in words:
        if w['start'] >= after - 1e-6 and norm(w['text']).startswith(tok):
            return w
    return None

def load_uso():
    return json.load(open(USO)) if os.path.exists(USO) else {}

def pick_clip(spec, cats, used_today, uso, rng, orden=None):
    if re.fullmatch(r'c\d{3}', spec):
        return cats['_by_id'][spec]
    pool = cats.get(spec, [])
    if not pool:
        print(f'  ! sin clips de "{spec}" en la biblioteca: uso "correr"')
        pool = cats.get('correr', [])
    libres = [c for c in pool if c['id'] not in used_today]
    if not libres and orden:
        # todos usados en este reel: el que hace más rato que salió (nunca uno de los 3 últimos)
        recientes = orden[-3:]
        cand = [c for c in pool if c['id'] not in recientes] or pool
        return min(cand, key=lambda c: (max(i for i, x in enumerate(orden) if x == c['id']) if c['id'] in orden else -1))
    pool = libres or pool
    # prioriza calidad A y lo menos usado últimamente
    pool = sorted(pool, key=lambda c: (c['calidad'] != 'A', uso.get(c['id'], 0) + rng.random() * 0.9))
    return pool[0]

def build_shots(words, duration, planos, seed, uso, lib_dir=None, anclas=None, heredar=False):
    """heredar=True: los cortes intermedios siguen la categoría del último plano anclado (reels de texto)."""
    rng = random.Random(seed)
    cat = json.load(open(CATALOGO))['clips']
    if lib_dir:  # solo clips ya preparados en 1080x1920
        cat = [c for c in cat if os.path.exists(os.path.join(lib_dir, c['id'] + '.mp4'))]
    cats = {'_by_id': {c['id']: c for c in cat}}
    for c in cat:
        if c['calidad'] in 'AB':
            cats.setdefault(c['categoria'], []).append(c)
    starts = [w['start'] for w in words]
    cuts, t = [0.0], 0.0
    while True:
        target = t + rng.uniform(1.45, 2.05)
        if target >= duration - 1.0:
            break
        near = [s for s in starts if target - 0.35 <= s <= target + 0.35 and s - t >= 1.2]
        t = min(near, key=lambda s: abs(s - target)) if near else target
        cuts.append(round(t, 3))
    # planos anclados a palabras: el corte cae justo en la palabra y se usa ese clip/categoría
    forced, cursor = {}, 0.0
    for tok, spec in (anclas or []):
        w = find_word(words, tok, cursor)
        if not w:
            print(f"  ! ancla de plano '{tok}' no encontrada"); continue
        a = round(max(0.0, w['start'] - 0.04), 3); cursor = w['start']
        if a < 0.3:
            forced[0.0] = spec; continue
        cuts = [c for c in cuts if c == 0.0 or abs(c - a) >= 0.8]
        cuts.append(a); forced[a] = spec
    cuts = sorted(set(cuts))
    # ningún plano > 2,4 s: parte los largos
    fixed = [cuts[0]]
    for c in cuts[1:] + [round(duration, 3)]:
        while c - fixed[-1] > 2.4:
            fixed.append(round(fixed[-1] + (c - fixed[-1]) / 2 if c - fixed[-1] < 3.6 else fixed[-1] + 1.8, 3))
        fixed.append(c)
    cuts = fixed
    shots, used_today, orden = [], set(), []
    reservados = {v for v in forced.values() if re.fullmatch(r'c\d{3}', v)}  # no gastarlos antes de su palabra
    k_plan = 0
    last_cat = None
    plan = list(planos)
    for i in range(len(cuts) - 1):
        if cuts[i] in forced:
            spec = forced[cuts[i]]
            last_cat = cats['_by_id'][spec]['categoria'] if re.fullmatch(r'c\d{3}', spec) and spec in cats['_by_id'] else spec
        elif heredar and last_cat:
            spec = last_cat
        else:
            spec = plan[k_plan % len(plan)] if plan else 'correr'; k_plan += 1
        if i == 0 and not re.fullmatch(r'c\d{3}', spec):
            spec = 'correr'
        if i == 0 and spec == 'correr':
            cand = [cid for cid in APERTURA if cid not in used_today | reservados and cid in cats['_by_id']]
            cand.sort(key=lambda cid: uso.get(cid, 0) + rng.random() * 0.9)
            clip = cats['_by_id'][cand[0]]
        else:
            clip = pick_clip(spec, cats, used_today | (reservados - {spec}), uso, rng, orden)
            if clip['id'] in used_today and not re.fullmatch(r'c\d{3}', spec) and spec != 'correr':
                clip = pick_clip('correr', cats, used_today, uso, rng, orden)
        used_today.add(clip['id']); orden.append(clip['id'])
        dur = cuts[i + 1] - cuts[i]
        slow = clip['fps'] >= 50 and clip['categoria'] in ('correr', 'detalle', 'competicion') and rng.random() < 0.6
        rate = 0.5 if slow else (0.85 if clip['categoria'] == 'correr' and rng.random() < 0.3 else 1.0)
        need = dur * rate + 0.1
        tramos = TRAMOS.get(clip['id'], [(0.0, min(40.0, clip['duracion']))])
        if rate < 1 and not any(hi - lo >= need for lo, hi in tramos):
            rate = 1.0; need = dur + 0.1  # sin hueco para cámara lenta
        fits = [t for t in tramos if t[1] - t[0] >= need] or tramos
        lo, hi = rng.choice(fits)
        start = round(rng.uniform(lo, max(lo, hi - need)), 2)
        shots.append({
            'src': f"lib/{clip['id']}.mp4", 'clip': clip['id'], 'from': cuts[i], 'dur': round(dur, 3),
            'clipStart': start, 'rate': rate, 'zoom': round(rng.choice([1.0, 1.0, 1.03, 1.06]), 2),  # poco zoom = imagen nítida
            'x': round(rng.uniform(0.38, 0.62), 2), 'y': round(rng.uniform(0.4, 0.6), 2),
            'kb': rng.choice(['in', 'out']), 'mirror': clip['categoria'] in ('comida',) and rng.random() < 0.35,
        })
    return shots

def main():
    guion_path, voice, public_dir, plan_out = sys.argv[1:5]
    g = json.load(open(guion_path))
    rid = g['id']
    vdir = os.path.join(public_dir, 'voz'); os.makedirs(vdir, exist_ok=True)
    work = os.path.join(os.path.dirname(os.path.abspath(plan_out)), rid); os.makedirs(work, exist_ok=True)
    wav = os.path.join(work, 'voz_original.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', voice, '-vn', '-ac', '1', '-ar', '48000', wav], check=True)
    if g.get('voz_quitar'):
        limpio = os.path.join(work, 'voz_sin_trabas.wav')
        quitar_tramos(wav, limpio, g['voz_quitar']); wav = limpio
    r = transcribe(wav, os.path.join(work, 'whisper.json'))
    ww = whisper_words(r)
    cut_wav = os.path.join(vdir, f'{rid}.wav')
    ritmo = g.get('ritmo', 'dopamina')
    if ritmo == 'dopamina':
        ww, dur_voice = cut_silences_energia(ww, wav, cut_wav)
    else:
        ww, dur_voice = cut_silences(ww, wav, cut_wav, *RITMOS[ritmo])
    words = align_to_script(ww, g['locucion'])
    # énfasis
    for w in words:
        k = norm(w['text'])
        for token, lvl in g.get('enfasis', {}).items():
            if k == norm(token) or (len(norm(token)) > 4 and k.startswith(norm(token))):
                w['emph'] = lvl
    end = round(dur_voice + g.get('cierre', 0.5), 3)
    boxes, cursor = [], 0.0
    for b in g.get('cajas', []):
        w = find_word(words, b['ancla'], cursor)
        if not w:
            print(f"  ! ancla '{b['ancla']}' no encontrada; caja omitida"); continue
        at = round(max(0.0, w['start'] - 0.05), 3)
        cursor = w['start']
        if b['type'] == 'chip':
            boxes.append({'type': 'chip', 'text': b['texto'], 'sub': b.get('sub'), 'at': at, 'until': round(min(end, at + b.get('dura', 2.6)), 3), 'side': b.get('lado', 'left')})
        elif b['type'] == 'check':
            items, c2 = [], cursor
            for it in b['items']:
                wi = find_word(words, it['ancla'], c2)
                if wi:
                    items.append({'text': it['texto'], 'at': round(wi['start'] - 0.05, 3)}); c2 = wi['start']
            boxes.append({'type': 'check', 'title': b.get('titulo'), 'items': items, 'at': at, 'until': round(min(end, (items[-1]['at'] if items else at) + b.get('dura_final', 2.2)), 3)})
            cursor = c2
    cta = find_word(words, g.get('cta_ancla', 'comenta'), dur_voice * 0.6)
    if cta:
        boxes.append({'type': 'protocolo', 'keyword': g.get('palabra_clave', 'PROTOCOLO'), 'at': round(cta['start'] - 0.1, 3), 'until': end})
    uso = load_uso()
    shots = build_shots(words, end, g.get('planos', ['correr', 'comida']), g.get('seed', rid), uso, os.path.join(public_dir, 'lib'), g.get('planos_ancla'))
    plan = {'id': rid, 'voice': f'voz/{rid}.wav', 'duration': end, 'words': words, 'shots': shots, 'boxes': boxes}
    if g.get('musica_archivo'):
        plan['music'] = g['musica_archivo']; plan['musicVolume'] = g.get('musica_volumen', 0.12)
    json.dump(plan, open(plan_out, 'w'), ensure_ascii=False, indent=1)
    if g.get('registrar_uso', True):
        for s in shots:
            uso[s['clip']] = uso.get(s['clip'], 0) + 1
        json.dump(uso, open(USO, 'w'), indent=1, sort_keys=True)
    print(f"{rid}: {end:.1f} s, {len(words)} palabras, {len(shots)} planos, {len(boxes)} cajas")

if __name__ == '__main__':
    main()
