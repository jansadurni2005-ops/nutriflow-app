"""30 reels (B287-B316). Jan (30/12): «creame otros 30 reels».
7 formatos que no habíamos hecho nunca:
  1. Fuera y dentro 2027.   2. Tu 2026 en comida (resumen del año).   3. Videojuego (barras de gasolina y agua).   4. Traductor: lo que dices y lo que significa.
  5. Ranking de la S a la D.   6. Notificaciones: si tu móvil supiera de nutrición.   7. Ticket: la cuenta de tu tirada, de tu plato o de tu día.
y los 4 mejores del lote anterior con otro texto y otro trozo de clip: palabra a palabra, imagen congelada, mensajes y buscador.
Reglas de siempre: plano entero, color original, texto de nutrición en y 250-1350, nunca encima de la cara, 6,5-12 s, sin cajas blancas.
Descripciones: editor/scripts/lecciones.py. Uso: RAW=<dir originales> python3 guiones.py   (BORRADOR=1 mientras falten descripciones)"""
import glob, json, os, sys
AQ = os.path.dirname(os.path.abspath(__file__)); RE = os.path.join(AQ, '..', '..', '..'); sys.path.insert(0, os.path.join(RE, 'editor', 'scripts'))
from lecciones import LECCIONES, clase, fuente
RAW = os.environ['RAW']; CAT = {c['id']: c for c in json.load(open(os.path.join(RE, 'biblioteca', 'catalogo.json')))['clips']}
LEE = 'lee la descripción'; TODO = [0, 0, 1080, 1920]


def P(cid, a, v=1, **k): return {'clip': cid, 'src': glob.glob(os.path.join(RAW, CAT[cid]['drive_id'] + '__*'))[0], 'a': a, 'v': v, 'caja': TODO, **k}
def E(n, *pan, **k):
    for q in pan:
        fin = q['a'] + q['v'] * n / 2; assert -.01 <= fin <= CAT[q['clip']]['duracion'] + .02, (q['clip'], q['a'], fin, CAT[q['clip']]['duracion'])
    return {'n': n, 'paneles': list(pan), **k}
def T(ini, fin, t, y, tam=66, estilo='claro', x=540, w=820, **k): return {'ini': ini, 'fin': fin, 't': t, 'x': x, 'y': y, 'w': w, 'estilo': estilo, 'tam': tam, **k}
def FL(ini, fin, *p): return {'ini': ini, 'fin': fin, 'flecha': list(p), 'x': 0, 'y': 0, 'crece': .6}
def MARCO(ini, fin): return {'ini': ini, 'fin': fin, 'marco': 1, 'x': 0, 'y': 0}
def ICO(ini, fin, cual, x, y, tam=92): return {'ini': ini, 'fin': fin, 'ico': cual, 'x': x, 'y': y, 'tam': tam, 'pop': 1}
def SELLO(ini, fin, ok, y): return {'ini': ini, 'fin': fin, 'sello': 'VERDADERO' if ok else 'FALSO', 'ok': ok, 'x': 540, 'y': y, 'pop': 1}


def palabras(items, y=1130):
    """Una palabra por corte. items: (pulsos, clip, a, v, texto[, tamaño[, y]]); lo que va entre asteriscos sale en amarillo."""
    es, tx, p = [], [], 0
    for n, cid, a, v, t, *k in items:
        es.append(E(n, P(cid, a, v))); q = t.split('*'); h = ''.join(f'<i>{s}</i>' if j % 2 else s for j, s in enumerate(q))
        tx.append(T(p, p + n, h, k[1] if len(k) > 1 else y, k[0] if k else 150, 'palabra', pop=1)); p += n
    return es, tx, p


QUE = 'Tu reel «Qué comer antes de correr (y qué evitar)» · 4,2 mil visitas, 145 me gusta'
CINCO = 'Tu reel «5 ERRORES que te hacen correr lento» · 4,2 mil visitas, 105 me gusta'
IGUAL = 'Tu reel «limitar el azúcar = limitar rendimiento» · 4,1 mil visitas'
DEJE = 'Tu reel «Dejé de hacer esto y empecé a correr más rápido» · 3,2 mil visitas'
GELES = 'B137 «Probablemente estás tomando los geles mal (y ni siquiera te das cuenta)» (te gusta)'
CREA = 'B144 «Esta es la verdad que nadie te cuenta sobre la creatina» (te gusta)'
MSG = '«POV: You text your BF that you are struggling on your 13km run» · 901 mil visitas en TikTok'
DEDO = 'Juego «Put a finger down» de TikTok · un vídeo de la edición «rich kid» pasó de 108.900 me gusta'
SUERTE = '«"you got lucky" the luck:» · 8,2 M de visitas con 2.000 seguidores'
INOUT = 'Listas «ins & outs» de Año Nuevo en TikTok · una pasó de 335.000 visitas en 3 semanas y el formato vuelve cada enero'
WRAP = 'Parodias del resumen del año · un «Dating Wrapped» rozó 2,5 M de visitas y 250.000 me gusta'
JUEGO = 'Correr como un personaje de videojuego (#fakerun) · 249,2 M de visitas en TikTok'
SNACK = '«Snackgate», los snacks de una maratoniana · 3,7 M de visitas, con el tema de tu reel «Qué comer antes de correr»'
PRECIO = 'Adivina el precio en el súper (#guesstheprice) · 6,4 M de visitas'
TRAD = 'Tu reel «5 ERRORES que te hacen correr lento», con el formato clásico «lo que dice un runner / lo que significa» (sin cifra de visitas)'
R = []
def reel(n, rid, formato, ref, gancho, escenas, textos, **k): R.append(dict(n=n, rid=rid, formato=formato, ref=ref, gancho=gancho, escenas=escenas, textos=textos, extra=k))


# ---------- 1. fuera y dentro ----------
CAB = ['FUERA EN 2027', 'DENTRO EN 2027']
reel(287, 'fuera-dentro-correr', 'Fuera y dentro', INOUT, 'Fuera en 2027: las series en ayunas. Dentro: pan con miel.',
     [E(13, P('c022', .05, .5)), E(6, P('c022', 9.6, .5))],
     [T(13, 19, '¿Qué dejas tú en 2026?', 1210, 72, cta=LEE)],
     io={'y': 262, 'fin': 19, 'alto': 72, 'cab': CAB, 'filas': [[0, 0, 'series en ayunas'], [1.5, 0, 'el primer gel en el km 15'], [3, 0, 'cenar poco el viernes'], [5, 1, 'pan con miel, 1 h antes'], [7, 1, 'el primer gel, minuto 30'], [9, 1, 'arroz las dos noches']]})
reel(288, 'fuera-dentro-desayuno', 'Fuera y dentro', INOUT, 'Fuera en 2027: salir a correr solo con un café.',
     [E(15, P('c043', 17.4)), E(5, P('c040', 3.0))],
     [T(15, 20, 'El mejor desayuno:\nel que ya has probado.', 400, 70, cta=LEE)],
     io={'y': 846, 'fin': 15, 'cab': CAB, 'filas': [[0, 0, 'salir solo con un café'], [2, 0, 'aguacate a última hora'], [5, 1, 'pan, dátiles y café'], [8, 1, '1 hora para digerirlo']]})
reel(289, 'fuera-dentro-recuperar', 'Fuera y dentro', INOUT, 'Fuera en 2027: ducha, sofá y ya cenaré.',
     [E(17, P('c017', 18.1, .9))],
     [T(11, 17, 'Se recupera comiendo.', 1220, 74, cta=LEE)],
     io={'y': 262, 'fin': 17, 'cab': CAB, 'filas': [[0, 0, 'ducha, sofá y ya cenaré'], [2, 0, 'ensalada tras las series'], [5, 1, 'arroz con pollo, sin esperar'], [8, 1, 'agua y algo salado']]})

# ---------- 2. tu 2026 en comida ----------
reel(290, 'tu-2026-en-comida', 'Tu 2026 en comida', WRAP, 'Tu 2026 en comida: tu desayuno más repetido, el café solo.',
     [E(3, P('c109', .8)), E(4, P('c098', 2.0)), E(4, P('c017', .2)), E(4, P('c052', 2.3)), E(5, P('c049', 7.75))],
     [],
     wrap={'y': 262, 'alto': 470, 'pags': [[0, 3, 'Ya está aquí', 'Tu 2026\nen comida', '', 132], [3, 7, 'Tu desayuno más repetido', 'Café solo', 'y lo llamabas desayuno', 138], [7, 11, 'Tu artista del año', 'El flato', 'de gira en el km 3', 156],
                                           [11, 15, 'Tu frase más dicha', '«Ya comeré»', 'eran las cinco de la tarde', 112], [15, 20, 'En 2027', 'Come antes.', 'lee la descripción', 122]]})
reel(291, 'tu-2026-en-numeros', 'Tu 2026 en comida', WRAP, '4 entrenos a la semana son 208 al año. ¿Cuántos desayunos te saltaste?',
     [E(5, P('c057', .2)), E(5, P('c080', 12.6)), E(5, P('c090', 20.9)), E(5, P('c076', 14.4))],
     [],
     wrap={'y': 884, 'alto': 460, 'pags': [[0, 5, '4 días a la semana en 2026:', '208', 'entrenos', 220], [5, 10, 'O sea,', '208', 'desayunos de antes', 220], [10, 15, 'Y otras', '208', 'comidas de después', 220], [15, 20, '¿Cuántas te saltaste?', 'En 2027,\nninguna.', 'lee la descripción', 118]]})

# ---------- 3. videojuego ----------
reel(292, 'videojuego-maraton', 'Videojuego', JUEGO, 'Si la maratón fuera un videojuego:',
     [E(22, P('c045', .1, .5))],
     [T(0, 4, 'Si la maratón fuera\nun videojuego:', 1190, 78), *[T(k, k + 2, '+25 g', 1190, 96, 'pixel', pop=1) for k in (4, 8, 12)], T(6, 8, 'gel: cada 30 min', 1190, 74), T(10, 12, 'agua: cada 15 min', 1190, 74), T(17, 22, 'Come antes de\nquedarte sin barra.', 1190, 76, cta=LEE)],
     juego={'y': 262, 'fin': 22, 'tit': [[0, 'KM 0 DE 42'], [4, 'KM 10 DE 42'], [8, 'KM 20 DE 42'], [12, 'KM 30 DE 42'], [17, 'KM 42 DE 42']],
            'barras': [['GASOLINA', [[0, 1], [4, .58], [4.6, .82], [8, .48], [8.6, .74], [12, .38], [12.6, .64], [17, .3]]], ['AGUA', [[0, 1], [6, .6], [6.5, .85], [10, .55], [10.5, .85], [14, .5], [14.5, .8], [17, .5]]]]})
reel(293, 'videojuego-game-over', 'Videojuego', JUEGO, 'Maratón sin geles: game over en el km 30.',
     [E(6, P('c116', .15, .5)), E(9, P('c118', .2)), E(6, P('c065', 8.75, .45))],
     [T(0, 6, 'Maratón sin geles', 1190, 84), T(6, 10.5, 'GAME OVER', 430, 80, 'pixel', pop=1), *[T(10.5 + 1.5 * k, 12 + 1.5 * k, f'¿CONTINUAR?\n{3 - k}', 440, 64, 'pixel') for k in range(3)], T(15, 21, '1 gel cada 30 min.\nDesde el minuto 30.', 1190, 74, cta=LEE)],
     juego={'y': 262, 'fin': 6, 'tit': [[0, 'KM 10'], [2, 'KM 20'], [4, 'KM 30']], 'barras': [['GASOLINA', [[0, .7], [5, 0]]], ['AGUA', [[0, .9], [5, .55]]]]})
def nivel(*m):
    """Barra que se rellena de 0 a v al empezar cada tramo: (pulso, v)."""
    return [q for p, v in m for q in ([p, 0], [p + 1.5, v], [p + 4.99, v])]
reel(294, 'videojuego-elige-desayuno', 'Videojuego', JUEGO, 'Corres en 1 hora. Elige tu desayuno.',
     [E(5, P('c117', 4.9)), E(5, P('c041', 6.8)), E(5, P('c068', .9)), E(5, P('c065', 6.2, .6))],
     [T(0, 5, 'Corres en 1 hora.\nElige desayuno.', 640, 84), T(5, 10, 'Para después\nde correr', 1240, 72), T(11.5, 15, '¡ELEGIDO!', 1250, 80, 'pixel', pop=1), T(15, 20, 'Llena y no pesa.', 1220, 84, cta=LEE)],
     juego={'y': 262, 'fin': 15, 'tit': [[0, 'EN AYUNAS'], [5, 'HUEVOS FRITOS'], [10, 'TORTITAS Y MIEL']], 'barras': [['GASOLINA', nivel((0, .08), (5, .3), (10, 1))], ['LIGEREZA', nivel((0, .93), (5, .2), (10, .86))]]})

# ---------- 4. traductor ----------
reel(295, 'traductor-runner', 'Traductor', TRAD, '«Hoy iban pesadas.» Traducción: ayer cenaste ensalada.',
     [E(5, P('c049', 7.75)), E(5, P('c052', 8.6)), E(6, P('c098', 1.8)), E(5, P('c065', 8.6, .6))],
     [T(16, 21, '¿Cuál dices tú?', 1190, 92, cta=LEE)],
     trad={'y': 262, 'fin': 16, 'de': 'Runner', 'a': 'Dietista', 'pares': [[0, 'Hoy iban pesadas.', 2, 'Ayer cené ensalada.'], [5, 'Me ha dado el flato.', 7, 'He comido hace\n20 minutos.'], [10, 'Voy bien sin geles.', 12, 'Me verás andando\nen el km 30.']]})
reel(296, 'traductor-no-me-entra-nada', 'Traductor', TRAD, '«No me entra nada después de correr.» Traducción: bébetelo.',
     [E(9, P('c108', 5.3)), E(4, P('c094', .75)), E(5, P('c071', 8.2))],
     [T(13, 18, 'Leche, cacao y plátano.\nY en una hora, comes.', 400, 68, cta=LEE)],
     trad={'y': 262, 'fin': 13, 'de': 'Runner', 'a': 'Dietista', 'pares': [[0, 'Después de correr\nno me entra nada.', 3.5, 'Pues bébetelo.'], [8, '¿El qué?', 9.5, 'Hidratos y proteína,\nen un vaso.']]})
reel(297, 'traductor-etiquetas', 'Traductor', TRAD, '«Alto en proteínas.» Traducción: al menos el 20 % de sus calorías.',
     [E(5, P('c015', .05)), E(5, P('c117', 2.4)), E(5, P('c102', .1)), E(5, P('c083', 2.9))],
     [T(15, 20, 'Mira los gramos,\nno el cartel.', 420, 84, cta=LEE)],
     trad={'y': 262, 'fin': 15, 'de': 'Etiqueta', 'a': 'Runner', 'pares': [[0, '«0 azúcares»', 1.6, '0 gasolina\npara correr.'], [5, '«Alto en proteínas»', 7, 'Al menos el 20 %\nde sus calorías.'], [10, '«Energético»', 11.6, 'Tiene calorías.\nComo el pan.']]})

# ---------- 5. ranking ----------
def ranking(tit, filas, fin, cta):
    return [T(0, fin, tit, 304, 70), T(fin - 5, fin, cta, 1180, 76, cta=LEE)], {'y': 362, 'fin': fin, 'filas': [[l, p, x] for l, p, x in zip('SABCD', (10.5, 8, 5.5, 3, .5), filas)]}
tx, m = ranking('1 hora antes de correr', ['pan blanco con miel', 'plátano y tortitas', 'avena', 'huevos con aguacate', 'nada'], 18, '¿Qué cambiarías?')
reel(298, 'ranking-una-hora-antes', 'Ranking', SNACK, 'Ranking: qué comer 1 hora antes de correr', [E(7, P('c083', 3.2)), E(6, P('c111', 9.6)), E(5, P('c042', 3.2))], tx, tier=m)
tx, m = ranking('Comer mientras corres', ['gel con agua', 'isotónica', 'dátiles', 'barrita de frutos secos', 'nada'], 19, '¿Qué llevas tú?')
reel(299, 'ranking-corriendo', 'Ranking', SNACK, 'Ranking: qué comer mientras corres', [E(8, P('c052', 2.1)), E(6, P('c052', 8.0)), E(5, P('c042', 4.2))], tx, tier=m)
tx, m = ranking('La cena de antes de correr', ['arroz con pollo', 'pasta con tomate', 'pizza', 'lentejas', 'ensalada'], 19, '¿Y tú qué cenas?')
reel(300, 'ranking-cena', 'Ranking', SNACK, 'Ranking: la cena de antes de una carrera', [E(11, P('c022', 4.9, .8)), E(8, P('c042', 8.4))], tx, tier=m)

# ---------- 6. notificaciones ----------
reel(301, 'notificaciones-dia-de-carrera', 'Notificaciones', MSG, 'Si tu móvil supiera de nutrición: el día de la carrera',
     [E(4, P('c102', .05)), E(4, P('c117', 1.4)), E(4, P('c053', .02, .45)), E(5, P('c098', 7.7)), E(5, P('c098', 10.4))],
     [T(0, 4, 'Si tu móvil supiera\nde nutrición:', 1180, 78), T(17, 22, 'La carrera se come\ncon horario.', 420, 80, cta=LEE)],
     notis={'y': 262, 'fin': 17, 'max': 2, 'reloj': 1, 'items': [[0, '🍞', '#7A4A00', 'Desayuno', 'Pan blanco y miel. Ya.', '6:30'], [4, '💧', '#0A4FC4', 'Agua', '200 ml. Y luego, baño.', '8:30'], [8, '🏁', '#4A5058', 'Salida', 'Despacio. Más despacio.', '9:00'], [12, '⚡', '#8A6A00', 'Gel 1', 'No, no es pronto.', '9:30']]})
reel(302, 'notificaciones-dia-antes', 'Notificaciones', MSG, 'Si tu móvil supiera de nutrición: el día antes de tu media',
     [E(4, P('c028', 2.6)), E(4, P('c068', .9)), E(4, P('c008', .05)), E(4, P('c108', 5.4)), E(5, P('c077', 6.2))],
     [T(0, 4, 'El día antes\nde tu media:', 1180, 84), T(16, 21, 'Nada nuevo.\nMás pan.', 420, 92, cta=LEE)],
     notis={'y': 262, 'fin': 16, 'max': 2, 'reloj': 1, 'items': [[0, '🍽️', '#A3201C', 'Comida', 'Ñoquis. Repite.', '14:00'], [4, '🍯', '#7A4A00', 'Merienda', 'Tortitas, dátiles y miel.', '17:30'], [8, '🥗', '#17803D', 'Cena', 'La ensalada, el lunes.', '20:30'], [12, '😴', '#3B0A78', 'A dormir', 'Y los geles, en la mochila.', '22:30']]})
reel(303, 'notificaciones-despues-tirada', 'Notificaciones', MSG, 'Si tu móvil supiera de nutrición: después de la tirada larga',
     [E(4, P('c094', .75)), E(4, P('c041', 6.8)), E(4, P('c071', 8.2)), E(4, P('c008', .3)), E(5, P('c101', 4.6))],
     [T(0, 4, 'Después de tu\ntirada larga:', 1180, 84), T(16, 21, 'Recuperar son 4 comidas,\nno 1 batido.', 1200, 66, cta=LEE)],
     notis={'y': 262, 'fin': 16, 'max': 2, 'reloj': 1, 'items': [[0, '💧', '#0A4FC4', 'Bebe', 'Agua y algo salado.', '12:05'], [4, '🍳', '#8A6A00', 'Come', 'Huevos, pan y plátano.', '12:30'], [8, '🍓', '#A3104F', 'Merienda', 'Bol de fruta y granola.', '17:00'], [12, '🍗', '#7A4A00', 'Cena', 'Pollo y ñoquis. Hoy sí.', '21:00']]})

# ---------- 7. palabra a palabra ----------
es, tx, p = palabras([(1, 'c013', 1.2, 1, 'Tu *reloj*', 150, 520), (1, 'c045', 3.2, 1, 'sabe', 170), (2, 'c065', 6.6, 1, 'tu *ritmo.*'), (1, 'c076', 9.7, 1, 'No sabe'), (1, 'c108', 7.2, 1, 'que anoche', 140), (3, 'c092', .0, 1, 'no *cenaste.*', 136)])
reel(304, 'palabras-tu-reloj', 'Palabra a palabra', CINCO, 'Tu reloj sabe tu ritmo. No sabe que anoche no cenaste.', es + [E(5, P('c008', .2))], tx + [T(p, p + 5, 'La cena de hoy corre\nla sesión de mañana.', 420, 72, cta=LEE)])
es, tx, p = palabras([(1, 'c037', 18.9, 1, 'No estás', 160), (2, 'c118', 1.4, 1, '*cansado.*', 150, 420), (1, 'c090', 17.3, 1, 'Estás', 160, 1265), (3, 'c009', .0, 1, '*vacío.*', 200, 1040), (1, 'c091', 1.7, 1, 'Y el café', 150, 1280), (2, 'c091', 7.4, 1, 'no *llena.*', 150)])
reel(305, 'palabras-estas-vacio', 'Palabra a palabra', DEJE, 'No estás cansado. Estás vacío. Y el café no llena.', es + [E(5, P('c102', 5.6))], tx + [T(p, p + 5, 'Pan, plátano y miel.\nEso sí llena.', 1190, 76, cta=LEE)])
es, tx, p = palabras([(1, 'c116', .1, 1, 'Zapatillas', 138), (2, 'c047', .9, 1, 'de *carbono.*', 122, 1262), (1, 'c013', 2.5, 1, 'Reloj', 170, 560), (2, 'c013', 4.7, 1, 'con *GPS.*', 160, 560), (2, 'c117', .4, 1, 'Y de desayuno', 106), (3, 'c091', 1.9, 1, 'un *café.*', 160, 1282)])
reel(306, 'palabras-carbono-y-cafe', 'Palabra a palabra', IGUAL, 'Zapatillas de carbono. Reloj con GPS. Y de desayuno, un café.', es + [E(5, P('c051', 36.6))], tx + [T(p, p + 5, 'Tu mejora más barata:\npan, plátano y miel.', 1190, 72, cta=LEE)])

# ---------- 8. imagen congelada ----------
reel(307, 'congelado-cucharadita-de-azucar', 'Imagen congelada', CREA, 'En toda tu sangre hay 1 cucharadita de azúcar.',
     [E(5, P('c065', 7.85, .5)), E(12, P('c065', 9.1, 0)), E(5, P('c065', 9.1, .4))],
     [T(0, 17, 'En toda tu sangre hay\n1 cucharadita de azúcar.', 345, 66), MARCO(5, 17), FL(5.5, 17, 505, 800, 730, 590), T(6, 17, 'sangre: 4 g', 545, 58, x=780, w=330, pop=1), FL(8.5, 17, 500, 930, 330, 960), T(9, 17, 'hígado\n100 g', 965, 58, x=245, w=230, pop=1),
      FL(11.5, 17, 540, 1130, 770, 1130), T(12, 17, 'piernas\n400 g', 1140, 58, x=838, w=200, pop=1), T(17, 22, 'Un gel lleva 25 g.', 1180, 88, cta=LEE)])
reel(308, 'congelado-musculo-en-obras', 'Imagen congelada', CREA, 'Acabas la serie. Empieza la obra.',
     [E(5, P('c057', 2.9, .9)), E(11, P('c057', 5.15, 0)), E(5, P('c057', 5.15, .9))],
     [T(0, 5.5, 'Acabas la serie.\nEmpieza la obra.', 440, 88), MARCO(5, 16), FL(5.4, 16, 600, 1500, 400, 1330), T(6, 16, 'cuádriceps', 1285, 60, x=290, w=310, pop=1), T(6, 11, '24 horas reparando\neste músculo.', 440, 78, pop=1), T(11, 16, '20-40 g de proteína,\n4 veces al día.', 440, 74, pop=1), T(16, 21, 'No toda en la cena.', 440, 80, cta=LEE)])
reel(309, 'congelado-desayuno-esperando', 'Imagen congelada', QUE, 'Has desayunado hace 30 minutos. Esto pasa en la salida.',
     [E(3, P('c053', .02, .44)), E(13, P('c053', .68, 0)), E(6, P('c053', .68, .4))],
     [T(0, 16, 'Has desayunado\nhace 30 minutos.', 400, 78), MARCO(3, 16), FL(4, 16, 690, 1190, 520, 1265), T(4.5, 16, 'La sangre,\na las piernas', 1255, 56, x=325, w=380, pop=1), FL(8.5, 16, 672, 985, 500, 905), T(9, 16, 'El desayuno,\nesperando', 895, 56, x=325, w=370, pop=1),
      T(16, 22, 'La próxima:\n3 horas antes.', 420, 88, cta=LEE)])

# ---------- 9. mensajes ----------
reel(310, 'mensajes-tu-estomago', 'Mensajes', MSG, 'Te escribe tu estómago en el km 8: «¿Qué es esto?»',
     [E(17, P('c017', .05, .87))],
     [T(12, 17, 'Nada nuevo\nel día de la carrera.', 440, 78, cta=LEE)],
     chat={'y': 262, 'de': 'Tu estómago', 'sub': 'km 8', 'col': '#0E8F6E', 'fin': 12, 'msgs': [[0, '¿Qué es esto?'], [2.5, 'Un gel de la bolsa\ndel corredor', 1], [5.5, 'No nos conocemos.'], [8.5, 'Busca un baño.']]})
reel(311, 'mensajes-tu-yo-del-km-30', 'Mensajes', MSG, 'Te escribe tu yo del km 30, el viernes a las 21:00: «¿Qué cenas?»',
     [E(12, P('c107', 9.3)), E(5, P('c049', 7.8))],
     [T(12, 17, 'La carrera es el domingo.\nSe come el viernes.', 420, 64, cta=LEE)],
     chat={'y': 826, 'de': 'Tu yo del km 30', 'sub': 'viernes, 21:00', 'col': '#7A3FF2', 'fin': 12, 'msgs': [[0, '¿Qué cenas?'], [2.5, 'Una ensalada', 1], [5, 'Te odio.'], [8, 'Ponte arroz. Dos platos.']]})
reel(312, 'mensajes-tu-madre', 'Mensajes', MSG, 'Tu madre, después de la tirada: «¿Has comido?»',
     [E(13, P('c101', .1)), E(5, P('c028', 2.6))],
     [T(13, 18, 'Hazle caso\na tu madre.', 1180, 90, cta=LEE)],
     chat={'y': 826, 'de': 'Tu madre', 'sub': 'domingo, 12:40', 'col': '#A3104F', 'fin': 13, 'msgs': [[0, '¿Has comido?'], [2.5, 'Un gel', 1], [5, 'Eso no es comida.'], [8, 'Hay ñoquis con carne.']]})

# ---------- 10. ticket ----------
reel(313, 'ticket-un-dia-de-entreno', 'Ticket', PRECIO, 'La cuenta de hidratos de un día de entreno',
     [E(4, P('c046', 1.2)), E(4, P('c028', 2.6)), E(4, P('c068', .9)), E(4, P('c008', 1.2)), E(5, P('c042', 8.6))],
     [T(0, 16, 'Los hidratos de\nun día de entreno', 350, 76), T(16, 21, '65 kilos: casi 6 g\npor kilo.', 420, 84, cta=LEE)],
     ticket={'y': 762, 'fin': 16, 'tit': 'UN DÍA DE ENTRENO', 'filas': [[.5, 'pan y dátiles', '102 g'], [4, 'ñoquis con carne', '80 g'], [8, 'tortitas y miel', '117 g'], [12, 'pollo y ñoquis', '80 g']], 'total': [13.5, 'TOTAL', '379 g']})
reel(314, 'ticket-huevos', 'Ticket', PRECIO, '¿Cuántos hidratos llevan estos huevos?',
     [E(8, P('c041', 6.7)), E(5, P('c041', .05)), E(5, P('c095', 5.6))],
     [T(0, 13, '¿Cuántos hidratos\nllevan estos huevos?', 345, 72), T(13, 18, 'Gasolina, el pan.\nLos huevos reparan.', 385, 72, cta=LEE)],
     ticket={'y': 832, 'ini': 1.5, 'fin': 18, 'tit': 'ESTE PLATO', 'filas': [[3, '3 huevos', '0 g'], [5.5, '2 rebanadas grandes', '60 g'], [7.5, '1 plátano', '25 g']], 'total': [9.5, 'TOTAL', '85 g']})
reel(315, 'ticket-20-km', 'Ticket', PRECIO, 'Tu tirada de 20 km te pasa la cuenta: 1.300 kcal.',
     [E(19, P('c047', .05, .5))],
     [T(0, 7, 'Tu tirada te pasa\nla cuenta:', 1190, 84), T(8, 13.5, 'Se paga hoy,\nen 3 comidas.', 1190, 84), T(13.5, 19, 'O te la cobra mañana.', 1190, 74, cta=LEE)],
     ticket={'y': 262, 'fin': 19, 'tit': 'TIRADA DE 20 KM', 'filas': [[1, '65 kg x 20 km', '1.300 kcal'], [4, '3 geles', '−300 kcal']], 'total': [7, 'A DEBER', '1.000 kcal']})

# ---------- 11. buscador ----------
reel(316, 'buscador-roscon', 'Buscador', QUE, 'Correr después del roscón de Reyes',
     [E(12, P('c098', 1.2, .95)), E(5, P('c083', 2.9))],
     [T(12, 17, 'El 6 de enero,\ntirada larga.', 420, 88, cta=LEE)],
     busca={'y': 262, 'q': 'roscón antes de correr', 'ya': 6, 'fin': 12, 'sug': 3.5, 'filas': [[5, '¿cuándo?', '2 h antes'], [7, '1 trozo', '50 g de hidratos'], [9, '¿con nata?', 'después']]})

ORDEN = [int(x) for x in os.environ.get('ORDEN', '').split(',') if x] or [290, 287, 316, 291, 292, 307, 298, 289, 295, 288, 301, 313, 304, 310, 293, 297, 299, 308, 302, 315, 312, 305, 294, 296, 300, 314, 303, 309, 306, 311]
if __name__ == '__main__':
    F = ['# 30 reels en 11 formatos (B287-B316), en orden de subida\n', 'Siete formatos sin estrenar (fuera y dentro, tu 2026 en comida, videojuego, traductor, ranking, notificaciones y ticket) y cuatro del lote anterior mejorados. Plano entero, color original, sin sonido: pon tú la canción.\n']
    assert sorted(ORDEN) == sorted(q['n'] for q in R)
    for o, q in enumerate(sorted(R, key=lambda q: ORDEN.index(q['n'])), 1):
        rid = f"B{q['n']}-{q['rid']}"; n = sum(e['n'] for e in q['escenas']); assert 13 <= n <= 24 and max([t['fin'] for t in q['textos']] or [0]) <= n, rid
        ok = f"B{q['n']}" in LECCIONES; cap = clase(rid) if ok else ''; assert ok or os.environ.get('BORRADOR'), rid
        json.dump({'id': rid, 'orden': o, 'formato': q['formato'], 'referencia': q['ref'], 'gancho': q['gancho'], 'fuente': fuente(rid) if ok else '', 'escenas': q['escenas'], 'textos': q['textos'], **q['extra'], 'caption': cap},
                  open(os.path.join(AQ, rid + '.json'), 'w'), ensure_ascii=False, indent=1)
        F.append(f"## {o}. {q['gancho']}\n- **{rid}** · {q['formato']} · {n / 2:g} s\n- Sale de: {q['ref']}\n- Clips: {', '.join(dict.fromkeys(p['clip'] for e in q['escenas'] for p in e['paneles']))}\n\n```\n{cap}\n```\n")
    open(os.path.join(AQ, 'FICHAS.md'), 'w').write('\n'.join(F)); print(len(R), 'planes')
