"""Plan de edición para reels SIN VOZ (solo texto): pregunta → intriga → respuesta → PROTOCOLO.

python planificar_texto.py <guion.json> <public_dir> <plan_out.json>

El guion lleva "tarjetas" en orden. Tipos:
  {"tipo": "hook", "texto": "¿...?", "sub": "...", "fijar": "¿pregunta corta?", "plano": "correr"}
  {"tipo": "beat", "texto": "...", "plano": "c118"}
  {"tipo": "cuenta", "texto": "Piensa tu respuesta"}            (3-2-1)
  {"tipo": "reveal", "pre": "...", "texto": "LA RESPUESTA"}     (cierra la pregunta fijada)
  {"tipo": "lista", "titulo": "...", "items": ["...", ...], "marca": "check|x", "planos": [...]}
  {"tipo": "protocolo"}
Palabras en MAYÚSCULAS dentro del texto salen en rojo. "plano" = id de clip o categoría.
Duraciones por tiempo de lectura (se puede forzar con "dura").
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from planificar import build_shots, load_uso, USO

def nwords(t):
    return len([w for w in (t or '').split() if w.strip('….,')])

def lectura(c):
    t = c['tipo']
    if 'dura' in c:
        return c['dura']
    if t == 'hook':
        return min(4.2, max(2.6, 1.0 + 0.27 * nwords(c['texto']) + (0.7 if c.get('sub') else 0)))
    if t == 'beat':
        return min(3.4, max(1.25, 0.7 + 0.27 * nwords(c['texto'])))
    if t == 'reveal':
        return 1.5 + (0.35 if c.get('pre') else 0)
    if t == 'cuenta':
        return 1.8
    if t == 'protocolo':
        return 3.6
    raise ValueError(t)

def main():
    guion_path, public_dir, plan_out = sys.argv[1:4]
    g = json.load(open(guion_path))
    rid = g['id']
    rot = g.get('planos', ['correr', 'comida'])
    k_rot = 0
    t = 0.0
    cards, boxes, words, anclas = [], [], [], []
    pin = None  # (texto, desde)

    def ancla(at, spec):
        nonlocal k_rot
        if spec is None:
            spec = rot[k_rot % len(rot)]; k_rot += 1
        tok = f'k{len(words):03d}'
        words.append({'text': tok, 'start': round(at, 3), 'end': round(at + 0.1, 3)})
        anclas.append((tok, spec))

    for c in g['tarjetas']:
        tipo = c['tipo']
        if tipo == 'lista':
            at = t
            ancla(at, (c.get('planos') or [None])[0])
            t += 0.55 if c.get('titulo') else 0.0
            items = []
            for j, it in enumerate(c['items']):
                if j > 0 and c.get('planos') and j < len(c['planos']):
                    ancla(t, c['planos'][j])
                items.append({'text': it, 'at': round(t, 3)})
                t += min(2.2, 0.75 + 0.24 * nwords(it))
            t += c.get('final', 1.1)
            boxes.append({'type': 'check', 'title': c.get('titulo'), 'items': items, 'at': round(at, 3), 'until': round(t, 3),
                          'mark': c.get('marca', 'check')})
            continue
        d = lectura(c)
        at, until = round(t, 3), round(t + d, 3)
        if tipo == 'protocolo':
            ancla(at, c.get('plano', 'correr'))
            boxes.append({'type': 'protocolo', 'keyword': g.get('palabra_clave', 'PROTOCOLO'), 'at': at, 'until': until})
        else:
            ancla(at, c.get('plano'))
            card = {'type': tipo, 'at': at, 'until': until}
            for k_src, k_dst in (('texto', 'text'), ('sub', 'sub'), ('pre', 'pre')):
                if c.get(k_src):
                    card[k_dst] = c[k_src]
            cards.append(card)
            if tipo == 'hook' and c.get('fijar'):
                pin = (c['fijar'], until)
            if tipo == 'reveal' and pin:
                cards.append({'type': 'pin', 'text': pin[0], 'at': round(pin[1], 3), 'until': at}); pin = None
        t = until
    duration = round(t, 3)
    uso = load_uso()
    shots = build_shots(words, duration, rot, g.get('seed', rid), uso, os.path.join(public_dir, 'lib'), anclas, heredar=True)
    plan = {'id': rid, 'duration': duration, 'shots': shots, 'cards': cards, 'boxes': boxes}
    json.dump(plan, open(plan_out, 'w'), ensure_ascii=False, indent=1)
    if g.get('registrar_uso', True):
        for s in shots:
            uso[s['clip']] = uso.get(s['clip'], 0) + 1
        json.dump(uso, open(USO, 'w'), indent=1, sort_keys=True)
    print(f"{rid}: {duration:.1f} s, {len(cards)} tarjetas, {len(boxes)} cajas, {len(shots)} planos: " + ' '.join(s['clip'] for s in shots))

if __name__ == '__main__':
    main()
