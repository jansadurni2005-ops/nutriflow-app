"""15 reels (B232-B246). Jan (27/12): «mira los reels que han funcionado mejor y los de prueba… replícalos o hazlos diferentes con nuevos formatos de vídeo».
La IDEA sale de sus 4 reels con números conocidos (capturas del 17/12); lo que cambia es el FORMATO: cuadrícula, duelo, deslizador, rebobinado y batería/reloj, 3 de cada uno.
Así se compara: misma idea, distinto formato. Reglas de siempre: plano entero, color original, texto de nutrición en y 250-1350, nunca encima de la cara, 7-12 s.
Descripciones: editor/scripts/lecciones.py. Uso: RAW=<dir originales> python3 guiones.py   (BORRADOR=1 mientras falten descripciones)"""
import glob, json, os, sys
AQ = os.path.dirname(os.path.abspath(__file__)); RE = os.path.join(AQ, '..', '..', '..'); sys.path.insert(0, os.path.join(RE, 'editor', 'scripts'))
from lecciones import LECCIONES, clase, fuente
RAW = os.environ['RAW']; CAT = {c['id']: c for c in json.load(open(os.path.join(RE, 'biblioteca', 'catalogo.json')))['clips']}
LEE = 'lee la descripción'; TAM = {'serif': 72, 'rojo': 74, 'errores': 66, 'claro': 60}
AI, AD, BI, BD, TODO = [0, 0, 540, 960], [540, 0, 540, 960], [0, 960, 540, 960], [540, 960, 540, 960], [0, 0, 1080, 1920]  # arriba/abajo, izquierda/derecha


def P(cid, a, caja=TODO, v=1, **k): return {'clip': cid, 'src': glob.glob(os.path.join(RAW, CAT[cid]['drive_id'] + '__*'))[0], 'a': a, 'v': v, 'caja': caja, **k}
def E(n, *pan, **k):
    for q in pan:
        fin = q['a'] + q['v'] * n / 2; assert -.01 <= fin <= CAT[q['clip']]['duracion'] + .05, (q['clip'], q['a'], fin, CAT[q['clip']]['duracion'])
    return {'n': n, 'paneles': list(pan), **k}
def T(ini, fin, t, y, estilo='claro', x=540, w=820, tam=None, **k): return {'ini': ini, 'fin': fin, 't': t, 'x': x, 'y': y, 'w': w, 'estilo': estilo, 'tam': tam or TAM[estilo], **k}
def IZ(ini, fin, t, y, **k): return T(ini, fin, t, y, x=335, w=400, tam=k.pop('tam', 54), **k)
def DE(ini, fin, t, y, **k): return T(ini, fin, t, y, x=745, w=400, tam=k.pop('tam', 54), **k)
def ICO(ini, fin, cual, x, y, tam=130, **k): return {'ini': ini, 'fin': fin, 'ico': cual, 'x': x, 'y': y, 'tam': tam, 'pop': 1, **k}
def REW(ini, fin, y=330): return {'ini': ini, 'fin': fin, 'rew': 1, 'x': 540, 'y': y}


QUE = 'Tu reel «Qué comer antes de correr (y qué evitar)» · 4,2 mil visitas, 145 me gusta'
CINCO = 'Tu reel «5 ERRORES que te hacen correr lento» · 4,2 mil visitas, 105 me gusta'
IGUAL = 'Tu reel «limitar el azúcar = limitar rendimiento» · 4,1 mil visitas'
DEJE = 'Tu reel «Dejé de hacer esto y empecé a correr más rápido» · 3,2 mil visitas'
R = []
def reel(n, rid, formato, ref, gancho, escenas, textos, **k): R.append(dict(n=n, rid=rid, formato=formato, ref=ref, gancho=gancho, escenas=escenas, textos=textos, extra=k))


# ---------- 1. cuadrícula: 4 vídeos a la vez ----------
reel(232, 'cuadricula-1-hora-antes', 'Cuadrícula', QUE, 'Qué comer 1 hora antes de correr (y qué evitar)',
     [E(18, P('c051', 4.4, AI), P('c088', 3, AD), P('c041', .6, BI), P('c028', 0, BD, .77))],
     [T(0, 6, 'Qué comer\n1 hora antes de correr\n(y qué evitar)', 960, 'serif'),
      ICO(6, 18, 'si', 335, 715), IZ(6, 18, 'Pan con miel', 850), ICO(8, 18, 'si', 745, 715), DE(8, 18, 'Tortitas\ny dátiles', 850),
      ICO(10, 18, 'no', 335, 1205), IZ(10, 18, 'Huevos fritos', 1070), ICO(12, 18, 'no', 745, 1205), DE(12, 18, 'Ñoquis\ncon carne', 1070), T(14, 18, LEE, 960, tam=50)])
reel(233, 'cuadricula-uno-de-estos-4', 'Cuadrícula', CINCO, '1 de estos 4 te hace correr lento',
     [E(18, P('c040', .2, AI, .7, hasta=10), P('c106', 8, AD, hasta=10), P('c041', .4, BI), P('c102', 26, BD, hasta=10))],
     [T(0, 10, '1 de estos 4\nte hace correr lento\nsi sales en 1 hora', 960, tam=68),
      IZ(1, 10, '1', 330, tam=110), DE(1, 10, '2', 330, tam=110), IZ(1, 18, '3', 1270, tam=110), DE(1, 10, '4', 1270, tam=110),
      ICO(10, 18, 'no', 455, 1270, 110), T(10, 18, 'El 3.\nLa grasa tarda\nen dejar el estómago.', 640, cta=LEE)])
reel(234, 'cuadricula-se-apaga', 'Cuadrícula', IGUAL, 'Quita los hidratos uno a uno:',
     [E(11, P('c102', 27, AI, hasta=5), P('c065', .6, AD), P('c106', 9, BI, hasta=7), P('c028', 1, BD, hasta=9)), E(8, P('c118', .7))],
     [T(0, 5, 'Quita los hidratos\nuno a uno:', 960), T(11, 19, 'limitar hidratos\n=\nlimitar ritmo', 430, 'rojo'), T(14, 19, LEE, 660, tam=66)])

# ---------- 2. duelo: el mismo corredor, dos comidas ----------
reel(235, 'duelo-distinta-merienda', 'Duelo', IGUAL, 'Mismo corredor. Distinta merienda.',
     [E(7, P('c024', 2.7, AI, .68), P('c024', 2.7, AD)), E(10, P('c118', 0, AI, .95), P('c065', 1, AD), P('c092', 0, BI, .24), P('c048', 7, BD))],
     [T(0, 7, 'Mismo corredor.\nDistinta merienda.', 1130, tam=66), ICO(8, 17, 'no', 335, 740), IZ(7, 17, 'nada', 1070), ICO(10, 17, 'si', 745, 740), DE(9, 17, 'tortitas,\ndátiles y miel', 1070), T(12, 17, LEE, 925, tam=50)])
reel(236, 'duelo-solo-cafe', 'Duelo', DEJE, 'Deja de hacer esto y correrás más rápido',
     [E(7, P('c091', .2, AI), P('c046', 0, AD, .5)), E(9, P('c091', 2.0, AI), P('c046', 1.7, AD, .37), P('c101', .3, BI), P('c116', .1, BD))],
     [T(0, 7, 'Deja de hacer esto\ny correrás más rápido:', 1130), ICO(2, 16, 'no', 335, 760), IZ(3, 16, 'solo café', 880), ICO(5, 16, 'si', 745, 760), DE(6, 16, 'café y pan\ncon dátiles', 880), T(10, 16, LEE, 1060, tam=60)])
reel(237, 'duelo-mismo-plato', 'Duelo', QUE, 'Mismo plato. Distinta hora.',
     [E(7, P('c083', 8.6, AI), P('c083', 9.6, AD)), E(10, P('c101', .2, AI), P('c049', 2.4, AD), P('c028', .2, BI), P('c028', .2, BD))],
     [T(0, 7, 'Mismo plato.\nDistinta hora.', 1130, tam=66), ICO(8, 17, 'no', 335, 740), IZ(7, 17, '1 hora antes', 1060), ICO(10, 17, 'si', 745, 740), DE(9, 17, '3 horas antes', 1060), T(12, 17, LEE, 925, tam=50)])

# ---------- 3. deslizador: media pantalla y media pantalla ----------
reel(238, 'deslizador-antes-de-correr', 'Deslizador', QUE, 'Qué comer antes de correr (y qué evitar)',
     [E(18, P('c051', 4.4), P('c041', .5), desliza=True)],
     [T(0, 18, 'Qué comer antes de correr\n(y qué evitar)', 335, 'serif', tam=64), ICO(3, 18, 'si', 300, 1085, lado='I'), IZ(3, 18, 'Pan con miel', 1195, lado='I'), ICO(3, 18, 'no', 780, 1085, lado='D'), DE(3, 18, 'Huevos fritos', 1195, lado='D'), T(14, 18, LEE, 1285, tam=54)],
     linea=[[0, .5], [3, .5], [6, .93], [8, .93], [11, .07], [13, .07], [15, .5]], y_linea=900)
reel(239, 'deslizador-limitar-esto', 'Deslizador', IGUAL, 'limitar esto = limitar esto',
     [E(9, P('c048', 7), P('c070', .2), desliza=True), E(4, P('c116', .2))],
     [T(0, 9, 'limitar esto', 430, 'rojo', tam=96, lado='I'), T(0, 9, '= limitar esto', 430, 'rojo', tam=96, lado='D'), T(9, 13, LEE, 1230, tam=74)],
     linea=[[0, 1], [4, 1], [6, 0]], y_linea=960, ver_linea=[[4, 6]])
reel(240, 'deslizador-salir-en-vacio', 'Deslizador', DEJE, 'Deja de salir a correr así y correrás más rápido',
     [E(16, P('c092', 0, v=.15), P('c088', 5), desliza=True)],
     [T(0, 16, 'Deja de salir a correr así\ny correrás más rápido', 335), ICO(2, 16, 'no', 300, 1085, lado='I'), IZ(2, 16, 'en vacío', 1195, lado='I'), ICO(2, 16, 'si', 780, 1085, lado='D'), DE(2, 16, 'con gasolina', 1195, lado='D'), T(12, 16, LEE, 1285, tam=54)],
     linea=[[0, .97], [5, .97], [8, .05], [10, .05], [12.5, .5]], y_linea=900)

# ---------- 4. rebobinado: de la carrera a la cena ----------
reel(241, 'rebobinado-correr-mas-rapido', 'Rebobinado', DEJE, 'Cómo correr más rápido, marcha atrás:',
     [E(5, P('c065', 1.0)), E(1, P('c065', 3.5, v=-4)), E(4, P('c048', 13.4, v=-2)), E(4, P('c028', 6.8, v=-2)), E(5, P('c116', .1))],
     [T(0, 6, 'Cómo correr más rápido,\nmarcha atrás:', 1240), REW(5, 14), T(6, 10, '1 hora antes:\ntortitas, dátiles y miel', 1240), T(10, 14, 'La noche antes:\nñoquis con carne', 1240), T(14, 19, 'Se corre\ndesde la cena.', 1170, cta=LEE)])
reel(242, 'rebobinado-3-errores', 'Rebobinado', CINCO, '3 ERRORES QUE TE DEJAN ASÍ',
     [E(5, P('c118', .6)), E(4, P('c111', 20.4, v=-1.5)), E(4, P('c092', 6.6, v=-2.7)), E(5, P('c108', 16, v=-1.6))],
     [T(0, 5, '3 ERRORES\nQUE TE DEJAN ASÍ', 440, 'errores', tam=72), REW(5, 18), T(5, 9, '1. Dos horas\nsin comer nada', 480), T(9, 13, '2. Salir sin\ndesayunar', 480), T(13, 18, '3. Cenar poco\nla noche antes', 500, cta=LEE)])
reel(243, 'rebobinado-que-comer', 'Rebobinado', QUE, 'Qué comer antes de correr, marcha atrás:',
     [E(5, P('c024', 3.3)), E(1, P('c024', 5.7, v=-4)), E(4, P('c040', 6.6, v=-1.5)), E(4, P('c051', 19, v=-2.4)), E(5, P('c028', 6.8, v=-1.6))],
     [T(0, 6, 'Qué comer\nantes de correr,\nmarcha atrás:', 480, 'serif'), REW(6, 19), T(6, 10, '15 minutos antes:\nun dátil', 1240), T(10, 14, '1 hora antes:\npan con plátano y miel', 1240), T(14, 19, '3 horas antes:\nun plato completo', 1170, cta=LEE)])

# ---------- 5. batería y reloj: algo que se vacía o avanza ----------
reel(244, 'bateria-5-errores', 'Batería', CINCO, '5 ERRORES QUE TE DEJAN SIN BATERÍA',
     [E(5, P('c024', 2.6)), E(3, P('c070', 3.1)), E(3, P('c092', 0)), E(4, P('c017', 18.4)), E(4, P('c083', 10.2)), E(5, P('c118', 1))],
     [T(0, 5, '5 ERRORES\nQUE TE DEJAN\nSIN BATERÍA', 580, 'errores', tam=72), T(5, 8, '1. Series en ayunas', 500), T(8, 11, '2. Cenar poco', 500), T(11, 15, '3. El primer gel\nen el km 30', 530), T(15, 19, '4. Dos horas\nsolo con agua', 530), T(19, 24, '5. Acabar\ny no comer nada', 560, cta=LEE)],
     bateria={'x': 540, 'y': 335, 'niveles': [[0, 5], [5.7, 4], [8.7, 3], [11.7, 2], [15.7, 1], [19.7, 0]]})
reel(245, 'bateria-limitar-hidratos', 'Batería', IGUAL, 'limitar hidratos = (batería vacía)',
     [E(6, P('c049', 3.6)), E(7, P('c048', 7)), E(5, P('c070', 3.0))],
     [T(0, 6, 'limitar hidratos\n=', 390, 'rojo'), T(6, 13, 'comer hidratos\n=', 390, 'rojo'), T(13, 18, LEE, 390, tam=74)],
     bateria={'x': 540, 'y': 590, 'niveles': [[0, 1], [7.5, 2], [8.5, 3], [9.5, 4], [10.5, 5]]})
reel(246, 'reloj-tirada-larga', 'Reloj', QUE, 'Qué comer durante una tirada larga (y cuándo)',
     [E(6, P('c070', .1)), E(4, P('c106', 3.9)), E(4, P('c052', 9.6)), E(5, P('c049', 2.7))],
     [T(0, 5, 'Qué comer durante\nuna tirada larga\n(y cuándo)', 620, 'serif'), T(6, 10, '2 dátiles', 580, tam=76), T(10, 14, '1 gel', 580, tam=76), T(14, 19, '40 g de gominolas', 580, tam=70, cta=LEE)],
     reloj={'x': 540, 'y': 350, 'fin': 120, 'pasos': [30, 60, 90], 'marcas': [[0, 0], [4, 0], [6, 30], [8.6, 30], [10, 60], [12.6, 60], [14, 90]]})

ORDEN = [int(x) for x in os.environ.get('ORDEN', '').split(',') if x] or [232, 244, 239, 241, 235, 233, 246, 240, 242, 236, 243, 245, 237, 238, 234]  # cada 5, uno de cada formato
if __name__ == '__main__':
    F = ['# 15 reels en 5 formatos nuevos (B232-B246), en orden de subida\n', 'La idea sale de tus 4 reels con más visitas conocidas; lo que cambia es el formato. Plano entero, color original, sin sonido: pon tú la canción.\n']
    for o, q in enumerate(sorted(R, key=lambda q: ORDEN.index(q['n'])), 1):
        rid = f"B{q['n']}-{q['rid']}"; n = sum(e['n'] for e in q['escenas']); assert 13 <= n <= 24 and max(t['fin'] for t in q['textos']) <= n, rid
        ok = f"B{q['n']}" in LECCIONES; cap = clase(rid) if ok else ''; assert ok or os.environ.get('BORRADOR'), rid
        json.dump({'id': rid, 'orden': o, 'formato': q['formato'], 'referencia': q['ref'], 'gancho': q['gancho'], 'fuente': fuente(rid) if ok else '', 'escenas': q['escenas'], 'textos': q['textos'], **q['extra'], 'caption': cap},
                  open(os.path.join(AQ, rid + '.json'), 'w'), ensure_ascii=False, indent=1)
        F.append(f"## {o}. {q['gancho']}\n- **{rid}** · {q['formato']} · {n / 2:g} s\n- Sale de: {q['ref']}\n- Clips: {', '.join(dict.fromkeys(p['clip'] for e in q['escenas'] for p in e['paneles']))}\n\n```\n{cap}\n```\n")
    open(os.path.join(AQ, 'FICHAS.md'), 'w').write('\n'.join(F)); print(len(R), 'planes')
