"""50 reels (B182-B231). Jan (24/12): «quiero que me hagas 50 reels. Envíamelos todos».
Mismas reglas que B161-B181:
- PLANO ENTERO: zoom 1.0 siempre. Color original (HLG / Dolby Vision). Nunca texto encima de la cara.
- Cada reel sale de uno que ya funcionó (ref): los 4 suyos con más visitas, reels virales de running y nutrición, y los 3 de B136-B150 que le gustan.
- Una frase concreta por tarjeta, lo que se lee es lo que se ve, y «lee la descripción» al final. 5-12 s.
Descripciones: editor/scripts/lecciones.py. Uso: RAW=<dir originales> python3 guiones.py   (BORRADOR=1 mientras falten descripciones)"""
import glob, json, os, re, sys
AQ = os.path.dirname(os.path.abspath(__file__)); RE = os.path.join(AQ, '..', '..', '..'); sys.path.insert(0, os.path.join(RE, 'editor', 'scripts'))
from lecciones import LECCIONES, clase, fuente
RAW = os.environ['RAW']; CAT = {c['id']: c for c in json.load(open(os.path.join(RE, 'biblioteca', 'catalogo.json')))['clips']}
LEE = 'lee la descripción'
TAM = {'serif': 72, 'rojo': 70, 'errores': 68, 'claro': 60}
ABAJO = {None: (1310, 1275, 1212), LEE: (1225, 1180, 1140)}  # y máxima según las líneas y si lleva «lee la descripción» debajo: que nada pase de 1350


def S(cid, a, n, v=1):
    assert a + n * .5 * v <= CAT[cid]['duracion'] + .05, (cid, a, n, v, CAT[cid]['duracion'])
    return {'src': glob.glob(os.path.join(RAW, CAT[cid]['drive_id'] + '__*'))[0], 'clip': cid, 'a': a, 'n': n, 'v': v, 'fijo': [1, .5, .5]}
def T(t, segs, y=None, cta=None, estilo=None, **k): return {'t': t, 'segs': segs, 'y': y, 'cta': cta, 'estilo': estilo, **k}
def FIN(segs, y=1230, t=LEE): return {'t': t, 'segs': segs, 'y': y, 'cta': None, 'estilo': 'claro', 'tam': 74}


R = []
def reel(n, rid, grupo, ref, estilo, y, *tarjetas): R.append(dict(n=n, rid=rid, grupo=grupo, ref=ref, estilo=estilo, y=y, tarj=tarjetas))


TUYO, VIRAL, GUSTA = 'Variaciones de tus reels con más visitas', 'Versiones de reels virales del nicho', 'Variaciones de los tres que te gustan'
QUE = 'Tu reel «Qué comer antes de correr (y qué evitar)» · 4,2 mil visitas, 145 me gusta'
CINCO = 'Tu reel «5 ERRORES que te hacen correr lento» · 4,2 mil visitas, 105 me gusta'
IGUAL = 'Tu reel «limitar el azúcar = limitar rendimiento» · 4,1 mil visitas'
MAL = 'B137 «Probablemente estás tomando los geles mal (y ni siquiera te das cuenta)» (te gusta)'
NUEVO = 'B140 «Si eres nuevo en los 10K, necesitas escuchar esto» (te gusta)'
VERDAD = 'B144 «Esta es la verdad que nadie te cuenta sobre la creatina» (te gusta)'

# ---------- 1. variaciones de los reels de Jan que funcionaron, con su misma letra ----------
reel(182, 'que-comer-antes-de-la-san-silvestre', TUYO, QUE, 'serif', 520,
     T('Qué comer antes\nde la San Silvestre\n(y qué evitar)', [S('c017', 1.8, 9)]), FIN([S('c024', 3.2, 5)]))
reel(183, 'que-comer-despues-de-correr', TUYO, QUE, 'serif', 450,
     T('Qué comer después\nde correr\n(y qué evitar)', [S('c101', .3, 9)]), FIN([S('c028', .2, 5)], 1290))
reel(184, 'que-comer-antes-de-unas-series', TUYO, QUE, 'serif', 440,
     T('Qué comer antes\nde unas series\n(y qué evitar)', [S('c047', .2, 8, .7)]), FIN([S('c098', 8.7, 5)]))
reel(185, 'que-comer-si-entrenas-a-las-7', TUYO, QUE, 'serif', 1240,
     T('Qué comer si entrenas\na las 7 de la mañana\n(y qué evitar)', [S('c083', 8.4, 9)]), FIN([S('c013', 3.0, 5)], 560))
reel(186, 'que-beber-antes-de-correr', TUYO, QUE, 'serif', 480,
     T('Qué beber antes\nde correr\n(y qué evitar)', [S('c058', 6.0, 9)]), FIN([S('c081', 15.6, 5)]))
reel(187, '5-senales-de-que-comes-poco', TUYO, CINCO + ' · y «5 disgusting things I did during my IRONMAN» · 16 M', 'errores', 480,
     T('5 SEÑALES\nDE QUE COMES POCO\nPARA CORRER', [S('c052', 7.0, 9)]), FIN([S('c118', .3, 5)], 700))
reel(188, '5-errores-en-tu-primera-maraton', TUYO, CINCO, 'errores', 480,
     T('5 ERRORES\nCON LA COMIDA EN\nTU 1ª MARATÓN', [S('c024', .6, 9)]), FIN([S('c061', 20.6, 5)]))
reel(189, '5-desayunos-para-correr-mas-rapido', TUYO, CINCO + ' · y «Homemade protein bars» · 11,5 M con 6.675 seguidores', 'claro', 400,
     T('5 desayunos\npara correr\nmás rápido', [S('c102', 33.2, 2), S('c046', .9, 2), S('c060', .3, 2), S('c095', 7.2, 2), S('c112', 3.4, 2)], tam=76), FIN([S('c019', .2, 5)]))
reel(190, '5-meriendas-antes-de-entrenar', TUYO, CINCO, 'claro', 400,
     T('5 meriendas\npara antes\nde entrenar', [S('c106', 6.8, 2), S('c040', 1.1, 2), S('c071', .4, 2), S('c051', 33.0, 2), S('c048', 14.2, 2)], tam=76), FIN([S('c017', 4.4, 5)]))
reel(191, 'cenar-bien-correr-bien', TUYO, IGUAL, 'rojo', 480,
     T('cenar bien hoy\n=\ncorrer bien mañana', [S('c070', .8, 9)]), FIN([S('c028', 4.4, 5)], 1290))
reel(192, 'mas-kilometros-mas-arroz', TUYO, IGUAL, 'rojo', 420,
     T('más kilómetros\n=\nmás arroz', [S('c009', .4, 12, 1.4)]), FIN([S('c083', 2.6, 5)]))
reel(193, 'miedo-al-pan', TUYO, IGUAL, 'rojo', 420,
     T('miedo al pan\n=\nmiedo a ir rápido', [S('c040', .9, 5), S('c046', .3, 4)]), FIN([S('c047', 1.2, 5)]))
reel(194, 'saltarte-la-merienda', TUYO, IGUAL, 'rojo', 415,
     T('saltarte la merienda\n=\nsaltarte la última serie', [S('c098', 4.0, 8)], tam=64), FIN([S('c071', 10.4, 5)], 1290))
reel(195, 'deja-de-tenerle-miedo-a-esto', TUYO, 'Tu reel «Dejé de hacer esto y empecé a correr más rápido» · 3,2 mil visitas', 'claro', 1290,
     T('Deja de tenerle miedo\na esto y correrás\nmás rápido', [S('c051', 14.6, 10)]), FIN([S('c065', 4.6, 5)]))

# ---------- 2. versiones de nutrición de reels virales ----------
reel(196, 'barritas-caseras-para-correr', VIRAL, '«Homemade protein bars» · 11,5 M de visitas con 6.675 seguidores', 'claro', 1270,
     T('Barritas caseras para\ntus tiradas largas', [S('c119', .1, 5)]), T('Nubes y cereales\nde chocolate.', [S('c119', 3.52, 4, .47)]), T('Sin horno y\npara el bolsillo.', [S('c111', 17.6, 5)], y=1290, cta=LEE))
reel(197, 'pan-platano-y-miel', VIRAL, '«What happens if you blend coffee, a banana, salt, and honey?» · 4,2 M de visitas', 'claro', 1290,
     T('¿Qué pasa si juntas\npan, plátano y miel?', [S('c102', 12.6, 4), S('c051', 5.8, 4), S('c051', 36.6, 2)]), T('Que llegas al final\ncon piernas.', [S('c065', 5.2, 6, .5)], y=400, cta=LEE))
reel(198, 'pov-el-preentreno-mas-limpio', VIRAL, '«POV: you take the cleanest pre-workout there is» · 3,9 M de visitas con 8.200 seguidores', 'claro', 1290,
     T('POV: te tomas el preentreno\nmás limpio que existe', [S('c046', .1, 6)]), T('Pan, dátiles\ny un café.', [S('c043', 8.8, 5)], y=1290), FIN([S('c017', 3.6, 5)]))
reel(199, 'chocolate-antes-de-correr', VIRAL, '«I have eaten Coco Pops before every run for a year» · 2,4 M de visitas', 'claro', 1290,
     T('¿Chocolate antes\nde correr?', [S('c050', 1.6, 4), S('c060', .5, 3)]), T('Depende de cuánto falte.', [S('c019', .8, 6)], y=1250, cta=LEE))
reel(200, 'esto-no-es-suficiente-proteina', VIRAL, '«This is not enough fiber» · 2,1 M de visitas', 'claro', 1290,
     T('Esto no es\nsuficiente proteína.', [S('c040', 1.0, 5)]), T('Esto sí.', [S('c095', 5.2, 5)], tam=76), FIN([S('c057', 3.6, 5)], 480))
reel(201, 'asi-se-ven-100-g-de-hidratos', VIRAL, '«Your daily 100 grams of plant protein btw» · 1,8 M de visitas con 15.000 seguidores', 'claro', 330,
     T('Así se ven 100 g\nde hidratos', [S('c106', 1.0, 8, 1.5), S('c088', .8, 3, 1.2)]), T('4 tortitas de arroz\n+ 4 dátiles', [S('c088', 4.4, 5)]), FIN([S('c019', .6, 4)]))
reel(202, 'como-saber-si-bebes-suficiente', VIRAL, '«How to know if the fish is fresh» · 5,3 M de visitas con 5.300 seguidores', 'claro', 440,
     T('Cómo saber si bebes\nsuficiente para correr', [S('c058', 6.4, 7)]), T('Pésate antes\ny después.', [S('c081', 9.2, 5)], y=360), T('Y mira de qué color\nhaces pis.', [S('c081', 12.6, 6)], y=340, cta=LEE))
reel(203, 'pov-ensalada-y-series', VIRAL, '«POV: you slept for 3 hours and decided to go gym» · 27 M de visitas con 1.461 seguidores', 'claro', 360,
     T('POV: has comido ensalada\ny hoy tocan series', [S('c113', .2, 8)]), FIN([S('c058', 9.6, 5)]))
reel(204, 'le-fue-mal-la-tirada', VIRAL, '«When I said my marathon went poorly I meant a dog bit me at mile 21» · 40 M de visitas con 3.200 seguidores', 'claro', 1230,
     T('Cuando un runner dice\nque le fue mal la tirada', [S('c111', 8.6, 7)]), T('es que salió\nsin desayunar.', [S('c118', .8, 5)], y=700, cta=LEE))
reel(205, 'todo-iba-genial', VIRAL, '«Everything was going great until...» · 21 M de visitas', 'claro', 430,
     T('Todo iba genial\nhasta que…', [S('c019', 2.4, 6)]), T('…se acabaron\nlos hidratos.', [S('c108', 2.2, 6)], y=400, cta=LEE))
reel(206, 'cosas-raras-que-comen-los-runners', VIRAL, '«5 disgusting things I did during my IRONMAN» · 16 M de visitas con 13.000 seguidores', 'claro', 1290,
     T('Cosas raras que comemos\nlos runners (y funcionan):', [S('c052', 2.6, 6)], y=480), T('Nubes de azúcar.', [S('c119', .2, 4)]), T('Pan con dátiles.', [S('c040', 5.4, 3)]), T('Miel a cucharadas.', [S('c048', 8.0, 5)], cta=LEE))
reel(207, 'la-camiseta-blanca-de-sal', VIRAL, '«Does anyone else sweat out this much salt??» · 7,7 M de visitas', 'claro', 420,
     T('¿A alguien más le queda\nla camiseta blanca de sal?', [S('c010', .1, 8)]), T('No es que sudes mal.\nPierdes más sodio.', [S('c010', 6.1, 6)], y=340, cta=LEE))
reel(208, 'top-3-cenas-si-entrenas-de-noche', VIRAL, '«Top 3 songs for running at night» · 4,7 M de visitas con 1.000 seguidores', 'claro', 1290,
     T('Top 3 cenas\nsi entrenas de noche', [S('c052', 8.6, 5)], y=480), T('3. Huevos con pan\ny plátano', [S('c095', 5.6, 4)]), T('2. Ñoquis con pollo\ny ensalada', [S('c008', 3.2, 4)]), T('1. Ñoquis con carne\ny setas', [S('c028', 1.6, 5)], cta=LEE))
reel(209, 'la-carga-de-hidratos-explicada', VIRAL, '«HYROX explained» · 10,8 M de visitas con 7.574 seguidores', 'claro', 330,
     T('La carga de hidratos,\nexplicada:', [S('c009', 1.0, 5)]), T('2 días antes.\nNo una cena.', [S('c009', 4.4, 5)]), T('8-10 g por kilo al día.', [S('c106', 12.6, 5)]), T('Con menos fibra\ny menos grasa.', [S('c065', .5, 6, .6)], y=400, cta=LEE))
reel(210, 'un-gel-que-se-mastica', VIRAL, '«Bro invented a new burpee» · 7,2 M de visitas con 3.300 seguidores', 'claro', 1290,
     T('Alguien inventó un gel\nque se mastica:', [S('c083', 9.0, 6)], y=1230), T('El dátil.', [S('c046', 1.0, 4)], tam=76), T('2 grandes =\n1 gel y pico', [S('c088', 9.6, 5)], cta=LEE))
reel(211, 'ranking-de-desayunos', VIRAL, '«Ranking Indian cooking oils from worst to best» · 2,4 M de visitas', 'claro', 1290,
     T('Desayunos si corres\nen 1 hora,\nde peor a mejor:', [S('c013', 2.0, 7)], y=520), T('4. Ninguno', [S('c092', 0, 3, .7)]), T('3. Huevos fritos', [S('c041', .4, 3)]), T('2. Bol de fruta\ny chocolate', [S('c071', 5.4, 4)]), T('1. Pan con plátano\ny miel', [S('c051', 20.2, 5)], cta=LEE))
reel(212, 'opinion-impopular-fuerza-y-correr', VIRAL, '«Unpopular opinion: doing a run and a lift on the same day isn\'t the problem» · 1,3 M de visitas', 'claro', 440,
     T('Opinión impopular:\nfuerza y correr el mismo día\nno es el problema.', [S('c090', 9.2, 8)]), T('No comer\nentre medias, sí.', [S('c051', 29.4, 5)], y=1290), FIN([S('c065', 2.6, 4)]))
reel(213, 'el-muro-de-la-maraton', VIRAL, '«A lot of people talk about zone two training, but they don\'t really know what\'s going on» · 2 M de visitas con 3.000 seguidores', 'claro', 450,
     T('Mucha gente habla del muro,\npero pocos saben qué es.', [S('c061', 10.8, 7)]), T('Es tu depósito\nde hidratos, vacío.', [S('c101', .3, 6)], cta=LEE))
reel(214, 'necesitas-un-batido-para-recuperar', VIRAL, '«Do you really need an expensive fitness watch to become a better runner?» · 2,9 M de visitas', 'claro', 470,
     T('¿De verdad necesitas\nun batido para recuperar?', [S('c037', 25.0, 6)]), T('Con un plato así\nte basta.', [S('c028', 1.0, 6)], y=1290, cta=LEE))
reel(215, 'pero-tu-cuanto-comes', VIRAL, '«Why are you running so slow? Those are just junk miles...» · 3,5 M de visitas', 'claro', 1290,
     T('«¿Pero tú\ncuánto comes?»', [S('c043', 9.4, 5)]), T('Lo que corro.', [S('c049', 7.3, 6)], y=1205, cta=LEE, tam=74))
reel(216, 'el-lado-oscuro-de-la-proteina', VIRAL, '«Nobody talks about the dark side of high protein» · gancho de biblioteca viral de nutrición', 'claro', 1290,
     T('Nadie habla del lado oscuro\nde comer mucha proteína\nsi corres.', [S('c041', 5.6, 9)]), T('Que le quitas el sitio\na los hidratos.', [S('c106', 8.8, 5)]), FIN([S('c017', 7.6, 4)]))
reel(217, 'la-cena-de-10-minutos', VIRAL, '«The 10 minute dinner your gut bacteria are craving» · 668 mil visitas con 7.400 seguidores', 'claro', 450,
     T('La cena de 10 minutos\nque te piden las piernas', [S('c108', 11.4, 7)]), T('Ñoquis, carne\ny setas.', [S('c028', 3.0, 6)], y=1290, cta=LEE))
reel(218, 'un-solo-habito-esta-semana', VIRAL, '«If you change just one habit this week, then make it this one» · 966 mil visitas', 'claro', 480,
     T('Si solo cambias un hábito\nesta semana, que sea este:', [S('c061', 1.6, 7)]), T('Merendar antes\nde entrenar.', [S('c048', 14.4, 5)], y=1290), FIN([S('c026', 1.8, 4)]))
reel(219, 'de-noche-hidratos-no', VIRAL, '«"you got lucky" the luck:» · 8,2 M de visitas con 2.000 seguidores', 'claro', 480,
     T('«De noche,\nhidratos no.»', [S('c070', 2.6, 4)]), T('Yo, cenando:', [S('c028', 5.0, 4)], y=1290, tam=72), T('Yo, al día siguiente:', [S('c049', 3.4, 6)], y=440, cta=LEE))
reel(220, 'como-empezar-con-los-geles', VIRAL, '«How to start running when you\'re out of shape» · 2,3 M de visitas con 4.300 seguidores', 'claro', 1230,
     T('Cómo empezar con los geles\nsi te sientan mal', [S('c083', 9.2, 7)]), T('Medio gel, con agua,\nen un rodaje suave.', [S('c111', 17.4, 6)], y=1290), T('A las dos semanas,\nuno entero.', [S('c049', 5.4, 5)], y=440, cta=LEE))
reel(221, 'todo-lo-que-necesitas-para-10-km', VIRAL, '«Is this all you need to get your first pull up?» · 20 M de visitas', 'claro', 1330,
     T('¿Esto es todo lo que\nnecesitas para tus 10 km?', [S('c112', 1.6, 7)]), T('Sí. Y te sobra la mitad.', [S('c019', 4.2, 6)], y=1290, cta=LEE))

# ---------- 3. variaciones de B137, B140 y B144 ----------
reel(222, 'tomando-la-remolacha-mal', GUSTA, MAL, 'claro', 440,
     T('Probablemente estás\ntomando la remolacha mal\n(y ni siquiera te das cuenta).', [S('c052', .7, 8)]), T('No al salir:\n2-3 horas antes.', [S('c070', 3.2, 5)]), T('Sin enjuague bucal\nese día.', [S('c108', 12.8, 5)]), T('Y en zumo concentrado,\nno en ensalada.', [S('c065', 7.4, 6, .6)], y=400, cta=LEE))
reel(223, 'comiendo-la-proteina-mal', GUSTA, MAL, 'claro', 440,
     T('Probablemente estás\ncomiendo la proteína mal\n(y ni siquiera te das cuenta).', [S('c090', 17.6, 8)]), T('Casi toda en la cena,\ncasi nada en el desayuno.', [S('c046', .2, 6)], y=1290), T('Repártela:\n25-40 g por comida.', [S('c041', 6.4, 5)], y=1290), T('Tu músculo la usa\ntodo el día.', [S('c076', 25.0, 5)], y=330, cta=LEE))
reel(224, 'nuevo-en-la-maraton', GUSTA, NUEVO, 'claro', 450,
     T('Si eres nuevo en la maratón,\nnecesitas escuchar esto.', [S('c061', 13.4, 7)]), T('No empieza en el km 1.\nEmpieza 2 días antes.', [S('c009', 5.2, 7)], y=330), T('Primer gel: minuto 30.\nNo el km 30.', [S('c017', 18.2, 6)]), T('Y luego, uno cada\nmedia hora.', [S('c070', 3.0, 5)], cta=LEE))
reel(225, 'nuevo-en-el-trail', GUSTA, NUEVO, 'claro', 1230,
     T('Si eres nuevo en el trail,\nnecesitas escuchar esto.', [S('c083', 2.0, 7)]), T('No comas por kilómetros.\nCome por tiempo.', [S('c111', 9.0, 5)]), T('Algo cada 20-30 minutos,\ntambién bajando.', [S('c083', 9.6, 6)]), T('Y lleva comida de más.', [S('c111', 18.2, 5)], y=1290, cta=LEE))
reel(226, 'nuevo-en-las-series', GUSTA, NUEVO, 'claro', 1230,
     T('Si eres nuevo en las series,\nnecesitas escuchar esto.', [S('c098', 8.6, 7)], y=1265), T('No llegues vacío.', [S('c047', 3.4, 4)], y=440), T('1-2 horas antes,\nun plátano y pan.', [S('c102', 5.8, 5)], y=1290), T('Y al acabar,\ncomida de verdad.', [S('c008', 3.0, 5)], y=1290, cta=LEE))
reel(227, 'la-verdad-de-las-gominolas', GUSTA, VERDAD, 'claro', 440,
     T('Esta es la verdad que nadie\nte cuenta sobre\nlas gominolas.', [S('c065', .5, 8, .5)]), T('40 g llevan lo mismo\nque un gel.', [S('c024', 3.4, 5)]), T('Corriendo, su azúcar\nes gasolina.', [S('c026', .6, 5)]), T('En el sofá, solo azúcar.', [S('c015', .3, 5)], y=1290, cta=LEE))
reel(228, 'la-verdad-de-correr-en-ayunas', GUSTA, VERDAD, 'claro', 1230,
     T('Esta es la verdad que nadie\nte cuenta sobre correr\nen ayunas.', [S('c083', 8.4, 8)]), T('No te hace más rápido.', [S('c111', 9.2, 5)]), T('Vale para rodajes\ncortos y suaves.', [S('c049', 2.2, 5)], y=440), T('Para series y tiradas,\ndesayuna.', [S('c102', 34.0, 5)], y=1290, cta=LEE))
reel(229, 'la-verdad-del-bicarbonato', GUSTA, VERDAD, 'claro', 470,
     T('Esta es la verdad que nadie\nte cuenta sobre\nel bicarbonato.', [S('c116', .2, 7, .85)], y=390), T('Funciona en esfuerzos\nde 30 s a 12 minutos.', [S('c098', 7.6, 6)], y=1265), T('En tu maratón, no.', [S('c061', 4.0, 4)]), T('Y te puede mandar\nal baño.', [S('c101', 1.4, 6)], cta=LEE))
reel(230, 'si-corres-en-navidad', GUSTA, NUEVO, 'claro', 450,
     T('Si corres en Navidad,\nnecesitas escuchar esto.', [S('c017', 22.0, 6)]), T('No tienes que\ncompensar nada.', [S('c037', 23.0, 4)], y=470), T('La cena de Navidad también\nllena el depósito.', [S('c114', .1, 6)], y=1290), T('Pon la tirada larga\nal día siguiente.', [S('c017', 2.2, 6)], cta=LEE))
reel(231, 'usando-las-sales-mal', GUSTA, MAL, 'claro', 440,
     T('Probablemente estás\nusando las sales mal\n(y ni siquiera te das cuenta).', [S('c081', 9.0, 8)], y=380), T('No está claro que\nquiten los calambres.', [S('c058', 10.4, 5)]), T('Sirven en tiradas largas\ny con calor.', [S('c058', 6.0, 6)]), T('Para una hora,\nagua y ya.', [S('c081', 14.0, 5)], y=340, cta=LEE))

# orden de subida: primero lo de fechas (San Silvestre, Navidad) y sin dos seguidos del mismo tipo
ORDEN = [182, 230, 201, 188, 219, 197, 183, 205, 210, 187, 218, 224, 196, 184, 215, 189, 207, 192, 211, 204, 227, 200, 186, 199, 191, 203, 209, 225, 190, 212, 206, 193, 216, 185, 213, 223, 198, 194, 208, 228, 214, 222, 195, 220, 226, 217, 202, 221, 231, 229]
norm = lambda s: re.sub(r'[^\wáéíóúüñ]+', ' ', s.lower()).split()

if __name__ == '__main__':
    malos = []; assert sorted(ORDEN) == sorted(r['n'] for r in R) == list(range(182, 232))
    fichas = ['# B182-B231 · 50 reels que replican lo que ya ha funcionado (24/12/2026)', '', 'Plano entero, sin zoom. Color original (Dolby Vision). Sin sonido: añadir canción en Instagram.', '',
              'Visitas de los reels virales: [biblioteca de Aubrium](https://aubrium.com/) (oct-nov 2026, dato de un tercero). Visitas de los de Jan: sus capturas del 17/12.', '']
    for r in sorted(R, key=lambda r: ORDEN.index(r['n'])):
        rid = f"B{r['n']}-{r['rid']}"; tx, sg = [], []
        for c in r['tarj']:
            es = c['estilo'] or r['estilo']; e = {'t': c['t'], 'tam': c.get('tam', TAM[es]), 'n': sum(q['n'] for q in c['segs']), 'y': min(c['y'] or r['y'], ABAJO[c['cta']][c['t'].count('\n')]), 'estilo': es}
            if c['cta']: e['cta'] = c['cta']
            tx.append(e); sg += c['segs']; w = len(norm(c['t']))
            if e['n'] / 2 < w / 3.6 + .25: malos.append((rid, c['t'].replace('\n', ' '), e['n'] / 2, round(w / 3.6 + .3, 2)))
        k = f"B{r['n']}"; gancho = tx[0]['t'].replace('\n', ' '); d = sum(q['n'] for q in sg) / 2; pos = ORDEN.index(r['n']) + 1
        if k not in LECCIONES and os.environ.get('BORRADOR'): caption, fu = '(pendiente)', '(pendiente)'
        else: caption, fu = clase(k), fuente(k)
        if not 5 <= d <= 12.5: malos.append((rid, 'duración', d))
        if len({CAT[q['clip']]['hdr'] for q in sg}) > 1: malos.append((rid, 'mezcla HDR y SDR'))
        print(f"{pos:02d} {rid} {d:g} s · {len(sg)} planos")
        json.dump({'id': rid, 'orden': pos, 'src': sg[0]['src'], 'cabeza': os.path.join(RE, 'dias/2026-12-22/carrera1000/track_cabeza.json'), 'mudo': True, 'estilo_texto': r['estilo'], 'y': r['y'], 'segs': sg, 'textos': tx,
                   'grupo': r['grupo'], 'referencia': r['ref'], 'gancho': gancho, 'caption': caption, 'fuente': fu}, open(os.path.join(AQ, rid + '.json'), 'w'), ensure_ascii=False, indent=1)
        fichas += [f'## {pos:02d}. {rid} · {d:g} s', '', f'**Gancho:** {gancho}  ', f"**Sale de:** {r['ref']}  ", f'**Fuente del dato:** {fu}', '', '```', caption, '```', '']
    open(os.path.join(AQ, 'FICHAS.md'), 'w').write('\n'.join(fichas))
    print('\n'.join(map(str, malos)) or 'todo cabe')
