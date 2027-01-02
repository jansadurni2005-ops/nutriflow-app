"""10 reels naturales (B340-B349). Jan (2/1/2027), tras ver el lote 3D B320-B339: «No me gustan nada, quiero que se vean mucho más naturales,
prepárame 10 más normales poniendo mucho foco en los hooks para mucha viralidad y que sean simples».
- UN SOLO PLANO real por reel, tal cual lo grabó el móvil: sin 3D, sin cortes, sin zoom, sin efectos. Color original.
- UNA frase de 5-12 palabras, quieta desde el primer fotograma, y «lee la descripción» en pequeño a mitad. Nada más.
- El plano hace lo que dice la frase (mira el reloj, bebe, come, levanta la barra, está tirado en el suelo).
Uso: RAW=<originales> python3 guiones.py   (BORRADOR=1 mientras falten descripciones)"""
import glob, json, os, re, sys
AQ = os.path.dirname(os.path.abspath(__file__)); RE = os.path.join(AQ, '..', '..', '..'); sys.path.insert(0, os.path.join(RE, 'editor', 'scripts'))
from lecciones import LECCIONES, clase, fuente
RAW = os.environ['RAW']; CAT = {c['id']: c for c in json.load(open(os.path.join(RE, 'biblioteca', 'catalogo.json')))['clips']}
LEE = 'lee la descripción'
R = []
# n, nombre, tipo de gancho, de dónde sale, clip, inicio, pulsos (0,5 s), velocidad, letra, tamaño, y, texto, pulso en que sale «lee la descripción»
def reel(n, rid, tipo, ref, clip, a, pul, v, estilo, tam, y, t, lee=5, cta=LEE, fps=30): R.append(dict(fps=fps, n=n, rid=rid, tipo=tipo, ref=ref, clip=clip, a=a, pul=pul, v=v, estilo=estilo, tam=tam, y=y, t=t, lee=lee, cta=cta))

NEG = 'Negativo / aviso: lo que más lejos llega en running (reel medio, 28-35 veces los seguidores de la cuenta; biblioteca de Aubrium, 22/10/2026)'
reel(340, 'comes-sano-y-corres-lento', 'negativo', NEG, 'c049', 3.5, 14, 1, 'ig', 62, 460, 'Comes sano y corres lento.\nNo es casualidad.')
reel(341, 'bestia-y-pajarito', 'esto me pasa a mí', '«Esto me pasa a mí»: 24 veces los seguidores de la cuenta en running (Aubrium, 22/10/2026)', 'c076', 18.6, 14, 1, 'ig', 62, 318, 'Entrenas como una bestia\ny comes como un pajarito.')
reel(342, 'lo-que-comen-los-keniatas', 'curiosidad', 'Hueco de curiosidad: el tipo de gancho más usado en los virales de running (17 %; Aubrium, 22/10/2026)', 'c061', 13.2, 10, .5, 'ig', 64, 400, 'Los corredores keniatas\ncomen justo lo que\ntú evitas.')
reel(343, 'no-le-des-al-play', 'aviso', NEG + ' · y «Stop eating this NOW» · 1,8 M de visitas', 'c013', .3, 12, 1, 'ig', 66, 520, '¿4 horas sin comer?\nNo le des al play.')
reel(344, 'nunca-estoy-lleno', 'humor', '«They don\'t warn you about this» · 3,4 M de visitas (el hambre de correr)', 'c079', 0, 12, 1, 'ig', 62, 1215, 'Lo que un runner\nno ha dicho nunca:\n«estoy lleno»', cta=None)
reel(345, 'dime-que-desayunas', 'juego para comentar', '«What to Eat Before A Run & What NOT To Eat…» · 1,5 M de visitas con 5.900 seguidores', 'c091', 0, 12, 1, 'ig', 62, 318, 'Dime qué desayunas\ny te digo si vas a petar.', cta='déjalo en comentarios')
reel(346, '3-cosas-que-un-dietista', 'curiosidad + número', 'Tu reel «Qué comer antes de correr (y qué evitar)» · 4,2 mil visitas · y su versión en inglés · 1,5 M', 'c047', 0, 14, .8, 'serif', 70, 470, '3 cosas que un dietista\nnunca comería\nantes de correr')
reel(347, 'parece-un-postre', 'contraste', '«This before the gym» (miel cayendo sobre tortitas de arroz) · 1,3 M de visitas con 2.075 seguidores', 'c048', .5, 13, 1, 'ig', 68, 1165, 'Parece un postre.\nEs gasolina para correr.')
reel(348, 'piernas-de-plomo', 'esto me pasa a mí', '«Shin splints made me quit running» · 3,3 M de visitas (un dolor que todos conocen)', 'c118', .1, 9, 1, 'ig', 70, 690, '¿Piernas de plomo\nen el km 1?\nMira qué cenaste ayer.', lee=4)
reel(349, 'el-agua-tambien', 'aviso', NEG, 'c058', 6.21, 10, 1.25, 'ig', 64, 420, 'El agua también puede\narruinarte un maratón.', lee=4, fps=24)  # clip a 24 fps: se toma un fotograma real por fotograma (v 1,25) y se exporta a 24, a velocidad normal y sin repetidos

ORDEN = [340, 346, 347, 341, 345, 342, 343, 349, 344, 348]
if __name__ == '__main__':
    malos = []; assert sorted(ORDEN) == [r['n'] for r in R]
    fi = ['# B340-B349 · 10 reels naturales (02/01/2027)', '', 'Un solo plano real, sin cortes, zoom ni efectos. Color original. Sin sonido: añadir canción en Instagram.', '']
    for r in sorted(R, key=lambda r: ORDEN.index(r['n'])):
        k = f"B{r['n']}"; rid = f"{k}-{r['rid']}"; c = CAT[r['clip']]; d = r['pul'] / 2 * 30 / r['fps']; pos = ORDEN.index(r['n']) + 1
        assert r['a'] + r['pul'] / 2 * r['v'] <= c['duracion'] + .05, (rid, 'el clip no da')
        b = {'t': r['t'], 'tam': r['tam'], 'y': r['y'], 'estilo': r['estilo']}
        tx = [{**b, 'n': r['lee']}, {**b, 'n': r['pul'] - r['lee'], 'sigue': 1, 'cta': r['cta']}] if r['cta'] else [{**b, 'n': r['pul']}]
        pal = len(re.findall(r'[\wáéíóúüñ]+', r['t']))
        if d < pal / 3.6 + .5: malos.append((rid, 'poco tiempo para leer', d, pal))
        if pal > 12: malos.append((rid, 'gancho largo', pal))
        if k not in LECCIONES and os.environ.get('BORRADOR'): cap = fu = '(pendiente)'
        else: cap, fu = clase(k), fuente(k)
        sg = [{'src': glob.glob(os.path.join(RAW, c['drive_id'] + '__*'))[0], 'clip': r['clip'], 'a': r['a'], 'n': r['pul'], 'v': r['v'], 'fijo': [1, .5, .5]}]
        g = r['t'].replace('\n', ' ')
        json.dump({'id': rid, 'orden': pos, 'src': sg[0]['src'], 'cabeza': os.path.join(RE, 'dias/2026-12-22/carrera1000/track_cabeza.json'), 'mudo': True, **({'fps_final': r['fps']} if r['fps'] != 30 else {}), 'estilo_texto': r['estilo'], 'y': r['y'], 'segs': sg, 'textos': tx,
                   'grupo': r['tipo'], 'referencia': r['ref'], 'gancho': g, 'caption': cap, 'fuente': fu}, open(os.path.join(AQ, rid + '.json'), 'w'), ensure_ascii=False, indent=1)
        fi += [f'## {pos:02d}. {rid} · {d:g} s · {r["clip"]}', '', f'**Gancho:** {g}  ', f"**Tipo:** {r['tipo']}  ", f"**Sale de:** {r['ref']}  ", f'**Fuente del dato:** {fu}', '', '```', cap, '```', '']
        print(f'{pos:02d} {rid} {d:g} s · {pal} palabras')
    open(os.path.join(AQ, 'FICHAS.md'), 'w').write('\n'.join(fi)); print('\n'.join(map(str, malos)) or 'todo cabe')
