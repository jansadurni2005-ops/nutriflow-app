"""Lote «cine»: 3 reels muy elaborados (3D con física sobre planos reales de Jan). Escribe los JSON y FICHAS.md."""
import json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '..', '..', '..', 'editor', 'scripts'))
from lecciones import clase, fuente

REELS = [
    {'id': 'B319-todo-el-hidrato-en-golosinas', 'orden': 1, 'gancho': 'Todo el hidrato que cabe en tu cuerpo, en golosinas', 'clip': 'c022 (salto de pértiga, 60 fps)', 'dur': 8.1,
     'idea': 'Jan salta con pértiga y cae sobre 85 nubes de golosina gigantes, que salen volando. Se le quedan las zapatillas fuera.',
     'textos': [['0-2,5 s', 'Todo el hidrato que cabe en tu cuerpo, en golosinas'], ['4,6 s', '85 nubes'], ['5,2 s', '= 500 g: tu depósito lleno'], ['6,4 s', 'Por eso se come corriendo']],
     'scripts': ['sfm22.py', 'ba2.py', 'cam22.py', 'cam22t.py', 'nube3d.py', 'sim22.py', 'render22.py', 'son22.py', 'fin22.py']},
    {'id': 'B318-el-muro-del-km-30', 'orden': 2, 'gancho': 'Más de 4 de cada 10 maratonianos se estrellan contra esto', 'clip': 'c083 (bosque, trípode)', 'dur': 9.4,
     'idea': 'Un muro de 388 ladrillos con «KM 30» pintado cae en mitad del camino. Dos golpes por detrás y Jan lo revienta corriendo.',
     'textos': [['0-2,3 s', 'Más de 4 de cada 10 maratonianos se estrellan contra esto'], ['2,3-4,2 s', 'No te fallan las piernas: se te acaba el glucógeno'], ['5,2 s', 'El muro se rompe comiendo:'], ['6,0 s', '60-90 g de hidratos cada hora de maratón'], ['7,5 s', '¿En qué km te chocaste tú?']],
     'scripts': ['interp.py', 'mate83.py', 'cam83.py', 'pinta.py', 'sim83.py', 'render83.py', 'son83.py', 'fin83.py']},
    {'id': 'B317-un-maraton-en-platanos', 'orden': 3, 'gancho': 'Lo que gasta tu cuerpo en un maratón, en plátanos', 'clip': 'c024 (pista de noche, 60 fps)', 'dur': 11.8,
     'idea': 'Jan corre hacia la cámara mientras caen 26 plátanos gigantes detrás de él. El contador de plátanos y el de km avanzan con cada golpe.',
     'textos': [['0-9,3 s', 'Lo que gasta tu cuerpo en un maratón, en plátanos + contador (plátanos y km)'], ['todo', 'corredor de 65 kg · 1 plátano mediano = 105 kcal'], ['9,3 s', 'Un maratón = 26 plátanos'], ['10,0 s', 'Los tuyos: tu peso × 0,4'], ['10,7 s', '¿Cuántos te salen?']],
     'scripts': ['alinea2.py', 'camara.py', 'tex.py', 'banana.py', 'sim24.py', 'part24b.py', 'render24.py', 'son24.py', 'fin24.py']},
]

if __name__ == '__main__':
    f = ['# Fichas · 1 de enero de 2027 · lote «cine» (3 reels)', '', '3D con física real sobre planos de Jan, con sonido propio y color original (HDR + Dolby Vision). Orden de publicación de arriba abajo, 1 cada 2-3 días.', '']
    for r in sorted(REELS, key=lambda r: r['orden']):
        r = {**r, 'formato': 'Cine 3D', 'caption': clase(r['id']), 'fuente': fuente(r['id'])}
        json.dump(r, open(os.path.join(AQUI, r['id'] + '.json'), 'w'), ensure_ascii=False, indent=1)
        f += [f"## {r['orden']}. {r['gancho']} ({r['id'].split('-')[0]})", '', f"**Qué pasa:** {r['idea']}", '', f"**Clip:** {r['clip']} · {r['dur']} s", '', '**Texto en pantalla:**', *[f'- {a}: {b}' for a, b in r['textos']], '', '**Descripción:**', '', '```', r['caption'], '```', '', f"**Fuentes:** {r['fuente']}", '']
        print(r['id'], len(r['caption'].encode('utf-16-le')) // 2, 'caracteres')
    open(os.path.join(AQUI, 'FICHAS.md'), 'w').write('\n'.join(f))
