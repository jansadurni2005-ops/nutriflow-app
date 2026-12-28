"""20 reels (B247-B266). Jan (28/12): «me gustan estos formatos, cada vez intenta mejorarlos, dame 20 reels más».
Los mismos 5 formatos que B232-B246, 4 de cada uno, con lo que fallaba arreglado:
  1. Pantalla llena desde el primer fotograma (antes los duelos tenían media pantalla en negro 3,5 s).
  2. El panel que gana crece hasta llenar la pantalla, siempre 9:16 (no recorta).
  3. Algo que se mueve desde el segundo 0: barra, contador, cuenta atrás 3-2-1.
  4. Medidores nuevos: gramos de hidratos, hora, kilómetro y semáforo.
Reglas de siempre: plano entero, color original, texto de nutrición en y 250-1350, nunca encima de la cara, 7-12 s.
Descripciones: editor/scripts/lecciones.py. Uso: RAW=<dir originales> python3 guiones.py   (BORRADOR=1 mientras falten descripciones)"""
import glob, json, os, sys
AQ = os.path.dirname(os.path.abspath(__file__)); RE = os.path.join(AQ, '..', '..', '..'); sys.path.insert(0, os.path.join(RE, 'editor', 'scripts'))
from lecciones import LECCIONES, clase, fuente
RAW = os.environ['RAW']; CAT = {c['id']: c for c in json.load(open(os.path.join(RE, 'biblioteca', 'catalogo.json')))['clips']}
LEE = 'lee la descripción'; TAM = {'serif': 76, 'rojo': 78, 'errores': 66, 'claro': 66}
AI, AD, BI, BD, TODO = [0, 0, 540, 960], [540, 0, 540, 960], [0, 960, 540, 960], [540, 960, 540, 960], [0, 0, 1080, 1920]  # arriba/abajo, izquierda/derecha


def P(cid, a, caja=TODO, v=1, **k): return {'clip': cid, 'src': glob.glob(os.path.join(RAW, CAT[cid]['drive_id'] + '__*'))[0], 'a': a, 'v': v, 'caja': caja, **k}
def crece(c, *t):
    """Cajas de un panel que pasa del cuadrante c a pantalla entera en t[0]-t[1] (y vuelve en t[2]-t[3] si se dan)."""
    return [[0, c], [t[0], c], [t[1], TODO]] + ([[t[2], TODO], [t[3], c]] if len(t) > 2 else [])
def E(n, *pan, **k):
    for q in pan:
        fin = q['a'] + q['v'] * min(n, q.get('hasta', 1e9)) / 2; assert -.01 <= fin <= CAT[q['clip']]['duracion'] + .02, (q['clip'], q['a'], fin, CAT[q['clip']]['duracion'])
    return {'n': n, 'paneles': list(pan), **k}
def T(ini, fin, t, y, estilo='claro', x=540, w=820, tam=None, **k): return {'ini': ini, 'fin': fin, 't': t, 'x': x, 'y': y, 'w': w, 'estilo': estilo, 'tam': tam or TAM[estilo], **k}
def IZ(ini, fin, t, y, **k): return T(ini, fin, t, y, x=335, w=400, tam=k.pop('tam', 58), **k)
def DE(ini, fin, t, y, **k): return T(ini, fin, t, y, x=745, w=400, tam=k.pop('tam', 58), **k)
def ICO(ini, fin, cual, x, y, tam=130, **k): return {'ini': ini, 'fin': fin, 'ico': cual, 'x': x, 'y': y, 'tam': tam, 'pop': 1, **k}
def REW(ini, fin, y=330, x=540): return {'ini': ini, 'fin': fin, 'rew': 1, 'x': x, 'y': y}
def ATRAS(ini, fin, y, x=540): return {'tipo': 'atras', 'x': x, 'y': y, 'ini': ini, 'fin': fin}


QUE = 'Tu reel «Qué comer antes de correr (y qué evitar)» · 4,2 mil visitas, 145 me gusta'
CINCO = 'Tu reel «5 ERRORES que te hacen correr lento» · 4,2 mil visitas, 105 me gusta'
IGUAL = 'Tu reel «limitar el azúcar = limitar rendimiento» · 4,1 mil visitas'
DEJE = 'Tu reel «Dejé de hacer esto y empecé a correr más rápido» · 3,2 mil visitas'
R = []
def reel(n, rid, formato, ref, gancho, escenas, textos, **k): R.append(dict(n=n, rid=rid, formato=formato, ref=ref, gancho=gancho, escenas=escenas, textos=textos, extra=k))


def barridos(items, y, tams=66):
    """Cada plato entra con un barrido de la barra, una vez por cada lado. items: [(pulsos, clip, a, v, texto)]. Devuelve escenas, textos, línea y tramos en que se ve."""
    es, tx, li, ver, p = [], [], [], [], 0
    for k, (n, cid, a, v, t) in enumerate(items):
        lado = 'D' if k % 2 else 'I'
        if not k: es.append(E(n, P(cid, a, v=v))); li += [[0, 1]]
        else:
            q = items[k - 1]; ant = P(q[1], q[2] + q[3] * q[0] / 2, v=q[3], hasta=1.2); nue = P(cid, a, v=v)
            es.append(E(n, *((ant, nue) if lado == 'D' else (nue, ant)), desliza=True, dv=1 if lado == 'D' else 0)); li += [[p, li[-1][1]], [p + 1.1, 0 if lado == 'D' else 1]]; ver.append([p, p + 1.1])
        sig = items[k + 1][0] if k + 1 < len(items) else 0
        if t: tx.append(T(p, p + n + (1.1 if sig else 0), t, y, tam=tams, lado=lado))
        p += n
    return es, tx, li, ver


# ---------- 1. cuadrícula: se elige y el plato crece ----------
reel(247, 'cuadricula-cuantos-geles', 'Cuadrícula', IGUAL, '¿Cuántos geles hay en cada plato?',
     [E(19, P('c009', 7.7, AI, .2), P('c040', .2, AD, .7), P('c051', 8, BI), P('c048', 2, BD, cajas=crece(BD, 11.5, 12.5)), dv=3)],
     [T(0, 5, '¿Cuántos geles\nhay en cada plato?', 960, tam=76), T(5, 11.5, '1 gel = 25 g de hidratos', 960, tam=54),
      IZ(5, 11.5, '1', 800, tam=80, pop=1), DE(6.5, 11.5, '4', 800, tam=80, pop=1), IZ(8, 11.5, 'casi 3', 1110, tam=80, pop=1), DE(9.5, 11.5, '¿?', 1110, tam=90, pop=1), T(12.5, 19, 'Casi 5 geles', 1180, tam=92, cta=LEE)])
reel(248, 'cuadricula-elige-un-plato', 'Cuadrícula', QUE, 'Elige un plato. Te digo cuándo comerlo.',
     [E(21, P('c050', .1, AI, .55, cajas=crece(AI, 6, 6.8, 9, 9.6)), P('c088', 4, AD, cajas=crece(AD, 9.6, 10.4, 12.6, 13.2)), P('c095', .4, BI, .75, cajas=crece(BI, 13.2, 14, 16.2, 16.8)), P('c028', 0, BD, .65, cajas=crece(BD, 16.8, 17.6)), dv=3)],
     [T(0, 6, 'Elige un plato.\nTe digo cuándo comerlo.', 960), IZ(0, 6, '1', 330, tam=120), DE(0, 6, '2', 330, tam=120), IZ(0, 6, '3', 1270, tam=120), DE(0, 6, '4', 1270, tam=120),
      T(6.8, 9, '2 horas antes', 1190, tam=88), T(10.4, 12.6, '1 hora antes', 1190, tam=88), T(14, 16.2, 'al acabar', 1190, tam=88), T(17.6, 21, '3 horas antes', 1170, tam=88, cta=LEE)],
     medidores=[ATRAS(3, 6, 1210)])
G = lambda f, c: [360 * c, 640 * f, 360, 640]
reel(249, 'cuadricula-9-platos', 'Cuadrícula', QUE, '9 platos para correr mejor:',
     [E(20, P('c028', 0, G(0, 0), .65), P('c060', .1, G(0, 1), .47), P('c114', .1, G(0, 2), .4), P('c088', 3, G(1, 0)), P('c051', 12, G(1, 1)), P('c040', .2, G(1, 2), .65), P('c008', .9, G(2, 0), .45), P('c095', .2, G(2, 1), .8), P('c074', .1, G(2, 2), .38), dv=4)],
     [T(0, 6, '9 platos para\ncorrer mejor:', 960, tam=92), T(6, 20, '3 horas antes', 310, tam=70, pop=1), T(8, 20, '1 hora antes', 706, tam=70, pop=1), T(10, 20, 'al acabar', 1306, tam=66, pop=1), T(13, 20, 'guárdatelo y\n' + LEE, 1010, tam=70)])
reel(250, 'cuadricula-acabas-de-correr', 'Cuadrícula', QUE, 'Acabas de correr. ¿Cuál eliges?',
     [E(17, P('c091', .2, AI, .9), P('c112', .2, AD, .6), P('c060', .2, BI, .55), P('c008', .9, BD, .52, cajas=crece(BD, 9, 10)), dv=3)],
     [T(0, 9, 'Acabas de correr.\n¿Cuál eliges?', 960, tam=76), IZ(0, 9, '1', 790, tam=110), DE(0, 9, '2', 790, tam=110), IZ(0, 9, '3', 1270, tam=110), DE(0, 9, '4', 1270, tam=110), T(10, 17, 'El 4: hidratos\ny proteína.', 1160, tam=84, cta=LEE)],
     medidores=[ATRAS(3, 9, 1210)])

# ---------- 2. duelo: pantalla llena desde el segundo 0 y crece el que gana ----------
reel(251, 'duelo-mismos-huevos', 'Duelo', QUE, 'Mismos huevos. Distinto momento.',
     [E(18, P('c095', .2, AI, .75), P('c095', .2, AD, .75, cajas=crece(AD, 11.5, 12.5)), P('c108', 1, BI), P('c010', 3.6, BD), dv=1)],
     [T(0, 11.5, 'Mismos huevos.\nDistinto momento.', 960, tam=72), ICO(4, 11.5, 'no', 335, 640), IZ(4, 11.5, 'justo antes\nde correr', 785), ICO(6.5, 11.5, 'si', 745, 640), DE(6.5, 11.5, 'justo\nal acabar', 785), T(12.5, 18, '3 huevos =\n19 g de proteína', 1165, tam=80, cta=LEE)])
reel(252, 'duelo-descanso-20-km', 'Duelo', IGUAL, 'Hoy descanso. Mañana, 20 km.',
     [E(18, P('c079', .1, AI, .68), P('c083', 7, AD), P('c060', .1, BI, .54), P('c028', 0, BD, .75, cajas=crece(BD, 12, 13)), dv=3)],
     [T(0, 6, 'Hoy descanso.\nMañana, 20 km.', 960, tam=76), T(6, 12, 'con 65 kilos', 960, tam=54), IZ(6, 12, '195-325 g\nde hidratos', 1110, pop=1), DE(8, 12, '390-650 g\nde hidratos', 1110, pop=1), IZ(6, 12, 'descanso', 830), DE(6, 12, '20 km', 830), T(13, 18, 'El doble\nde hidratos.', 1160, tam=88, cta=LEE)])
reel(253, 'duelo-primer-gel', 'Duelo', DEJE, 'Mismo corredor. Distinto primer gel.',
     [E(17, P('c070', 1.6, AI, .5), P('c070', 1.6, AD, .5), P('c108', 1.4, BI), P('c047', .1, BD, .7, cajas=crece(BD, 11, 12)), dv=3)],
     [T(0, 11, 'Mismo corredor.\nDistinto primer gel.', 960, tam=70), ICO(3.5, 11, 'no', 335, 312, 104), IZ(3.5, 11, 'en el km 30', 403), ICO(6, 11, 'si', 745, 312, 104), DE(6, 11, 'en el minuto 30', 403), T(12, 17, 'Come antes\nde necesitarlo.', 1165, tam=80, cta=LEE)])
reel(254, 'duelo-los-dos-son-sanos', 'Duelo', QUE, 'Los dos son sanos. Solo uno te deja correr en 1 hora.',
     [E(18, P('c050', .1, AI, .65), P('c051', 13, AD, cajas=crece(AD, 12, 13)), P('c010', .2, BI, .9), P('c019', .2, BD, .9), dv=1)],
     [T(0, 6, 'Los dos son sanos.\nSolo uno te deja\ncorrer en 1 hora.', 960, tam=70), ICO(6, 12, 'no', 335, 680), IZ(6, 12, 'bol con crema\ny chocolate', 830), ICO(8, 12, 'si', 745, 680), DE(8, 12, 'pan con miel', 800), T(13, 18, 'Poca grasa,\npoca fibra.', 1165, tam=84, cta=LEE)])

# ---------- 3. deslizador: la barra se mueve desde el segundo 0 ----------
reel(255, 'deslizador-tu-km-15', 'Deslizador', DEJE, 'Tu kilómetro 15:',
     [E(17, P('c017', 22, v=.45), P('c024', 1.3, v=.44), desliza=True, dv=1)],
     [T(0, 12, 'Tu kilómetro 15:', 330, tam=88), ICO(1, 12, 'no', 300, 1085, lado='I'), IZ(1, 12, 'sin desayunar', 1195, lado='I'), ICO(1, 12, 'si', 780, 1085, lado='D'), DE(1, 12, 'con desayuno', 1195, lado='D'), T(12.2, 17, 'Mismo entreno.\nOtro desayuno.', 440, tam=80, cta=LEE)],
     linea=[[0, .75], [2, .95], [4, .95], [6, .08], [8, .08], [10, .75], [12, 0]], y_linea=900, ver_linea=[[0, 12]])
es, tx, li, ver = barridos([(3, 'c017', 4.4, 1, ''), (4, 'c092', 0, .3, '40 minutos suaves:\nnada'), (4, 'c106', 4.3, .5, '1 hora fuerte:\n4 tortitas y 2 dátiles'), (4, 'c051', 14, 1, '2 horas:\npan, plátano y miel'), (6, 'c028', .4, .8, 'maratón:\n2 días de carga')], 1185)
tx[-1]['cta'] = LEE; tx[-1]['y'] = 1160
reel(256, 'deslizador-segun-lo-que-corres', 'Deslizador', QUE, 'Cuánto comer según lo que corres:', es, [T(0, 21, 'Cuánto comer según\nlo que corres:', 335, 'serif', tam=76), *tx], linea=li, ver_linea=ver, y_linea=900)
reel(257, 'deslizador-lo-que-te-falta', 'Deslizador', DEJE, 'Lo que crees que te falta / lo que te falta',
     [E(17, P('c037', 18.7, v=.5), P('c028', .4, v=.72), desliza=True, dv=1)],
     [T(0, 12, 'Lo que crees\nque te falta', 1180, tam=88, lado='I'), T(0, 12, 'Lo que\nte falta', 1180, tam=88, lado='D'), T(12.2, 17, 'Cenar hidratos.', 1200, tam=88, cta=LEE)],
     linea=[[0, .9], [1.5, .97], [3, .9], [5, .06], [7, .06], [9, .94], [10.3, .94], [12, 0]], y_linea=900, ver_linea=[[0, 12]])
reel(258, 'deslizador-cena-ligera', 'Deslizador', IGUAL, 'Mañana, tirada larga. ¿Cuál cenas?',
     [E(17, P('c092', 2.35, v=.22), P('c008', .9, v=.52), desliza=True, dv=1)],
     [T(0, 12, 'Mañana, tirada larga.\n¿Cuál cenas?', 335, tam=70), ICO(2, 12, 'no', 300, 1085, lado='I'), IZ(1, 12, 'cena «ligera»', 1195, lado='I'), ICO(5, 12, 'si', 780, 1085, lado='D'), DE(1, 12, 'cena que corre', 1195, lado='D'), T(12.2, 17, 'Medio plato\nde hidratos.', 1165, tam=84, cta=LEE)],
     linea=[[0, .5], [2, .92], [4, .92], [6, .08], [8, .08], [10, .7], [12, 0]], y_linea=900, ver_linea=[[0, 12]])

# ---------- 4. rebobinado: con hora, día o kilómetro que corre hacia atrás ----------
H = lambda h, m=0: h * 60 + m
reel(259, 'rebobinado-san-silvestre', 'Rebobinado', QUE, 'Tu San Silvestre, marcha atrás:',
     [E(5, P('c024', 2)), E(1, P('c024', 4.5, v=-4)), E(4, P('c048', 13.4, v=-2)), E(4, P('c008', 5.3, v=-1.6)), E(6, P('c116', .1))],
     [T(0, 6, 'Tu San Silvestre,\nmarcha atrás:', 610, 'serif', tam=84), REW(6, 14, 560), T(6, 10, 'tortitas, dátiles y miel', 1240, tam=66), T(10, 14, 'plato completo\ncon poca grasa', 1210), T(14, 20, 'Las uvas, después.', 1190, tam=80, cta=LEE)],
     medidores=[{'tipo': 'hora', 'x': 540, 'y': 380, 'tam': 170, 'marcas': [[0, H(18)], [5, H(18)], [6.6, H(17)], [10, H(17)], [11, H(14, 30)], [14, H(14, 30)], [15, H(18)]]}])
reel(260, 'rebobinado-km-30', 'Rebobinado', CINCO, 'Te hundes en el km 30. Rebobina:',
     [E(5, P('c010', 4.8)), E(3, P('c065', 8, v=-4)), E(3, P('c083', 12.9, v=-4)), E(3, P('c019', 7.9, v=-4)), E(7, P('c070', .1))],
     [T(0, 5, 'Te hundes en el km 30.\nRebobina:', 1220, tam=72), REW(5, 14, 372, 220), T(14, 21, 'Aquí tocaba\nel primer gel.', 1170, tam=84, cta=LEE)],
     medidores=[{'tipo': 'cuenta', 'pre': 'km ', 'x': 540, 'y': 360, 'tam': 190, 'marcas': [[0, 30], [5, 30], [14, 5]]}])
reel(261, 'rebobinado-peor-entreno', 'Rebobinado', CINCO, 'Rebobina tu peor entreno:',
     [E(4, P('c108', 2)), E(1, P('c108', 4, v=-3)), E(4, P('c091', 6, v=-1.5)), E(4, P('c092', 7.2, v=-2.6)), E(3, P('c037', 27.5, v=-2.6)), E(6, P('c024', 1.6, v=1.1))],
     [T(0, 5, 'Rebobina tu\npeor entreno:', 420, tam=92), REW(5, 16), T(5, 9, '1 hora antes:\nsolo un café', 1225, tam=70), T(9, 13, 'al mediodía:\ncuatro bocados', 1225, tam=70), T(13, 16, 'ayer: gimnasio\ny a dormir sin cenar', 1225, tam=70), T(16, 22, 'No te falló la forma.\nTe falló el menú.', 450, tam=76, cta=LEE)])
reel(262, 'rebobinado-maraton', 'Rebobinado', QUE, 'Tu maratón no empieza el domingo.',
     [E(5, P('c026', .1)), E(1, P('c026', 2.6, v=-4)), E(4, P('c051', 19, v=-2.4)), E(4, P('c028', 6.8, v=-1.8)), E(3, P('c088', 9, v=-2)), E(6, P('c047', .3))],
     [T(0, 6, 'Tu maratón no empieza\nel domingo.', 440, tam=76), REW(6, 17), T(6, 10, 'domingo, 3 h antes:\npan, plátano y miel', 1225, tam=70), T(10, 14, 'sábado:\nmás hidratos, menos fibra', 1225, tam=70), T(14, 17, 'viernes:\nempieza la carga', 1225, tam=70), T(17, 23, 'Empieza el viernes.', 420, tam=80, cta=LEE)])

# ---------- 5. medidores: contador, batería y semáforo ----------
reel(263, 'contador-suma-los-hidratos', 'Contador', IGUAL, 'Suma los hidratos de esta merienda:',
     [E(8, P('c106', .3, v=1.8)), E(3, P('c088', .3)), E(8, P('c048', 2.0, v=.9))],
     [T(0, 4, 'Suma los hidratos\nde esta merienda:', 1220, tam=72), T(4.3, 9.6, '+18 g por dátil', 1240, tam=72), T(9.6, 11.2, '4 dátiles: 72 g', 1240, tam=72), T(11.2, 14.6, 'y una cucharada de miel', 1240, tam=66), T(14.6, 19, '2 horas antes\nde tu tirada.', 1165, tam=84, cta=LEE)],
     medidores=[{'tipo': 'cuenta', 'post': ' g', 'sub': 'de hidratos', 'x': 540, 'y': 395, 'tam': 190, 'meta': 117, 'marcas': [[0, 28], [1.1, 28], [1.5, 46], [4.2, 46], [4.6, 64], [6.9, 64], [7.3, 82], [9.5, 82], [9.9, 100], [11.4, 100], [14.4, 117]]}])
reel(264, 'bateria-90-minutos', 'Batería', DEJE, 'Tu gasolina dura unos 90 minutos:',
     [E(5, P('c083', 9.3)), E(4, P('c019', 1)), E(3, P('c010', 1)), E(8, P('c047', .1, v=1.2))],
     [T(0, 5, 'Tu gasolina dura\nunos 90 minutos:', 700, tam=76), T(5, 9, 'si vas fuerte\ny no comes', 1220, tam=76), T(9, 12, 'aquí se acaba', 1240, tam=80), T(12, 20, 'Con 30-60 g por hora,\nsigues.', 1175, tam=74, cta=LEE)],
     bateria={'x': 540, 'y': 335, 'niveles': [[0, 5], [3.5, 4], [4.8, 3], [6.0, 2], [7.2, 1], [9.3, 0], [12.6, 1], [13.2, 2], [13.8, 3], [14.4, 4]]},
     medidores=[{'tipo': 'cuenta', 'post': ' min', 'x': 540, 'y': 505, 'tam': 150, 'fin': 12, 'marcas': [[0, 90], [1, 90], [9.7, 0]]}])
reel(265, 'semaforo-merienda', 'Semáforo', QUE, 'Sales en 1 hora. ¿Qué meriendas?',
     [E(4, P('c013', 3.2)), E(4, P('c041', .5)), E(4, P('c071', 11.8)), E(7, P('c112', .1, v=1.45))],
     [T(0, 4, 'Sales en 1 hora.\n¿Qué meriendas?', 560, tam=84), T(4, 8, 'huevos fritos:\nmucha grasa', 1220, tam=74), T(8, 12, 'bol con chocolate:\nmedia ración', 1220, tam=74), T(12, 19, 'tortitas, dátiles y miel:\ntodo tuyo', 1170, tam=72, cta=LEE)],
     medidores=[{'tipo': 'semaforo', 'x': 540, 'y': 345, 'marcas': [[0, ''], [1, 'r'], [2, 'a'], [3, 'v'], [4, 'r'], [8, 'a'], [12, 'v']]}])
reel(266, 'contador-antes-de-la-media', 'Contador', QUE, 'Mañana, media maratón. Así llenas el depósito:',
     [E(4, P('c098', 8.4)), E(3, P('c051', 6)), E(3, P('c106', 4.3)), E(3, P('c008', 1)), E(3, P('c102', 22)), E(6, P('c028', .3))],
     [T(0, 4, 'Mañana, media maratón.\nAsí llenas el depósito:', 1210, tam=70), T(4, 7, 'desayuno', 1240, tam=84), T(7, 10, 'media mañana', 1240, tam=84), T(10, 13, 'comida', 1240, tam=84), T(13, 16, 'merienda', 1240, tam=84), T(16, 22, 'cena y un zumo', 1190, tam=84, cta=LEE)],
     medidores=[{'tipo': 'cuenta', 'post': ' g', 'sub': 'de hidratos', 'x': 540, 'y': 395, 'tam': 180, 'meta': 520, 'marcas': [[0, 0], [4, 0], [5.2, 119], [7, 119], [8.2, 183], [10, 183], [11.2, 314], [13, 314], [14.2, 386], [16, 386], [17.4, 524]]}])

ORDEN = [int(x) for x in os.environ.get('ORDEN', '').split(',') if x] or [259, 247, 255, 251, 263, 248, 260, 264, 256, 254, 250, 253, 257, 265, 262, 249, 261, 266, 258, 252]  # San Silvestre primero; cada 5, uno de cada formato
if __name__ == '__main__':
    F = ['# 20 reels con los 5 formatos mejorados (B247-B266), en orden de subida\n', 'Pantalla llena desde el primer segundo, el plato ganador crece y medidores nuevos. Plano entero, color original, sin sonido: pon tú la canción.\n']
    assert sorted(ORDEN) == sorted(q['n'] for q in R)
    for o, q in enumerate(sorted(R, key=lambda q: ORDEN.index(q['n'])), 1):
        rid = f"B{q['n']}-{q['rid']}"; n = sum(e['n'] for e in q['escenas']); assert 13 <= n <= 24 and max(t['fin'] for t in q['textos']) <= n, rid
        ok = f"B{q['n']}" in LECCIONES; cap = clase(rid) if ok else ''; assert ok or os.environ.get('BORRADOR'), rid
        json.dump({'id': rid, 'orden': o, 'formato': q['formato'], 'referencia': q['ref'], 'gancho': q['gancho'], 'fuente': fuente(rid) if ok else '', 'escenas': q['escenas'], 'textos': q['textos'], **q['extra'], 'caption': cap},
                  open(os.path.join(AQ, rid + '.json'), 'w'), ensure_ascii=False, indent=1)
        F.append(f"## {o}. {q['gancho']}\n- **{rid}** · {q['formato']} · {n / 2:g} s\n- Sale de: {q['ref']}\n- Clips: {', '.join(dict.fromkeys(p['clip'] for e in q['escenas'] for p in e['paneles']))}\n\n```\n{cap}\n```\n")
    open(os.path.join(AQ, 'FICHAS.md'), 'w').write('\n'.join(F)); print(len(R), 'planes')
