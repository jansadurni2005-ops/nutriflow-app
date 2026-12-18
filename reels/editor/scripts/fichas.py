"""Genera FICHAS.md (lo que Jan necesita para grabar y publicar) a partir de los guiones JSON del día.
python fichas.py <dir_dia>"""
import glob, json, os, re, sys
d = sys.argv[1]
cat = {c['id']: c for c in json.load(open(os.path.join(os.path.dirname(__file__), '..', '..', 'biblioteca', 'catalogo.json')))['clips']}
out = [f"# Reels del {os.path.basename(os.path.normpath(d))}\n",
       "Cada ficha: gancho · guion para grabar · texto en pantalla · caption · planos · música.\n",
       "**Cómo grabar la voz:** una nota por reel (R01, R02…), móvil a un palmo de la boca, sitio sin eco, ritmo alto y con energía. "
       "Si te equivocas, repite la nota entera. Yo corto silencios y pausas.\n"]
for p in sorted(glob.glob(os.path.join(d, 'guiones', 'R[0-9]*.json'))):
    r = json.load(open(p))
    if 'demo' in r['id']: continue
    out.append(f"\n---\n\n## {r['id']} · {r.get('tema','')}\n")
    out.append(f"**Gancho (0-2 s):** {r['gancho']}\n")
    if r.get('variante'): out.append(f"**Versión:** {r['variante']}\n")
    out.append(f"**Guion para grabar (~{r['palabras']} palabras ≈ {round(r['palabras']/3.2)} s):**\n\n> {r['locucion']}\n")
    # beats: frases con la palabra clave en MAYÚSCULA (rojo = nivel 2)
    beats = []
    for frase in re.split(r'(?<=[.?!:])\s+', r['locucion']):
        ws = frase.split()
        marked = []
        for w in ws:
            core = re.sub(r'[^\wáéíóúñü]', '', w.lower())
            lvl = next((v for k, v in r['enfasis'].items() if core == k.lower() or (len(k) > 4 and core.startswith(k.lower()))), 0)
            marked.append(f"**{w.upper()}**{' 🔴' if lvl == 2 else ''}" if lvl else w)
        beats.append('- ' + ' '.join(marked))
    out.append("**Texto en pantalla por beat** (blanco; MAYÚSCULA = palabra clave más grande; 🔴 = en rojo):\n")
    out.extend(beats)
    cajas = []
    for b in r.get('cajas', []):
        if b['type'] == 'chip': cajas.append(f"- Chip deslizante: **{b['texto']}** (entra con \"{b['ancla']}\")")
        else: cajas.append(f"- Checklist **{b.get('titulo','')}**: " + ' → '.join(f"{i+1}. {it['texto']}" for i, it in enumerate(b['items'])))
    cajas.append(f"- Tarjeta final **EL PROTOCOLO** · comenta **{r.get('palabra_clave','PROTOCOLO')}** (entra con \"{r.get('cta_ancla','comenta')}\")")
    out.append("\n**Cajas:**\n"); out.extend(cajas)
    pl = []
    for s in r['planos']:
        pl.append(f"{s} ({cat[s]['descripcion']})" if s in cat else s)
    out.append("\n**Planos (orden, cortes de 1,5-2 s; siempre abre corriendo):** " + ' → '.join(pl) + "\n")
    out.append(f"**Música:** {r['musica']}\n")
    out.append("**Caption:**\n\n```\n" + r['caption'] + "\n```\n")
# Reels de solo texto (sin voz): T01, T02…
textos = sorted(glob.glob(os.path.join(d, 'guiones', 'T[0-9]*.json')))
if textos and not glob.glob(os.path.join(d, 'guiones', 'R[0-9]*.json')):
    out = out[:1] + ["Cada ficha: pregunta · texto en pantalla · música · caption.\n", "**Reels sin voz:** solo texto sobre tus clips. Sube el MP4 y añade la música en Instagram al 100 %.\n"]
for p in textos:
    r = json.load(open(p))
    out.append(f"\n---\n\n## {r['id']} · {r.get('tema','')} · SIN VOZ\n")
    out.append(f"**Pregunta (0-3 s):** {r['gancho']}\n")
    out.append("**Texto en pantalla, en orden** (MAYÚSCULAS = rojo):\n")
    for c in r['tarjetas']:
        t = c['tipo']
        if t == 'hook': out.append(f"- PREGUNTA: {c['texto']}" + (f" · _{c['sub']}_" if c.get('sub') else ''))
        elif t == 'beat': out.append(f"- {c['texto']}")
        elif t == 'cuenta': out.append(f"- {c.get('texto','Piensa tu respuesta')} · cuenta atrás 3-2-1")
        elif t == 'reveal': out.append(f"- RESPUESTA: {c.get('pre','')} **{c['texto']}**")
        elif t == 'lista': out.append(f"- {c.get('titulo','')}: " + ' · '.join(('✕ ' if c.get('marca') == 'x' else '✓ ') + i for i in c['items']))
        elif t == 'protocolo': out.append(f"- COMENTA **{r.get('palabra_clave','PROTOCOLO')}** y te envío EL PROTOCOLO por DM")
    out.append(f"\n**Música:** {r['musica']}\n")
    out.append("**Caption:**\n\n```\n" + r['caption'] + "\n```\n")
for p in sorted(glob.glob(os.path.join(d, 'guiones', 'B[0-9]*.json'))):
    r = json.load(open(p))
    out.append(f"\n---\n\n## {r['id']} · BÁSICO\n")
    out.append(f"**Frase:** {r['gancho']}  \n**Prueba:** {r.get('tipo_gancho','')} · {r.get('estilo','')}\n")
    out.append(f"**Música:** {r['musica']}\n")
    out.append("**Descripción:**\n\n```\n" + r['caption'] + "\n```\n")
# Clips propios con voz: V01, V02…
for p in sorted(glob.glob(os.path.join(d, 'guiones', 'V[0-9]*.json'))):
    r = json.load(open(p))
    out.append(f"\n---\n\n## {r['id']} · CLIP CON VOZ\n")
    out.append(f"**Título en pantalla:** {r['gancho']}  \n**Lo que dices:** {r['locucion']}  \n**Prueba:** {r.get('tipo_gancho','')} · {r.get('estilo','')}\n")
    out.append(f"**Música:** {r['musica']}\n")
    out.append("**Descripción:**\n\n```\n" + r['caption'] + "\n```\n")
open(os.path.join(d, 'FICHAS.md'), 'w').write('\n'.join(out))
print('ok', os.path.join(d, 'FICHAS.md'))
