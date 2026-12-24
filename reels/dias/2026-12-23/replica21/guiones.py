"""21 reels (B161-B181). Jan (23/12) sobre B151-B160: «has ampliado tanto los vídeos que salen cortados», «mira vídeos que ya hayan funcionado en Instagram y replica lo que funciona».
Reglas de esta tanda:
- PLANO ENTERO: zoom 1.0 siempre. Ni recortes, ni golpes de zoom, ni acercamientos.
- Nada inventado: cada reel sale de uno que ya funcionó (REF): los 4 suyos con más visitas, reels virales de running/nutrición y los 3 de B136-B150 que le gustan.
- Como los suyos: un plano natural, una frase corta y «lee la descripción» en un segundo plano. 6-10 s.
Descripciones: las de editor/scripts/lecciones.py; el último texto de cada reel(...) es solo el primer borrador.
Datos: «El Protocolo» y FUENTES (lecciones.py). Uso: RAW=<dir originales> python3 guiones.py"""
import glob, json, os, re, sys
AQ = os.path.dirname(os.path.abspath(__file__)); RE = os.path.join(AQ, '..', '..', '..'); sys.path.insert(0, os.path.join(RE, 'editor', 'scripts'))
from lecciones import clase, fuente
RAW = os.environ['RAW']; CAT = {c['id']: c for c in json.load(open(os.path.join(RE, 'biblioteca', 'catalogo.json')))['clips']}
LEE, COM = 'lee la descripción', 'comenta PROTOCOLO'
TAM = {'serif': 72, 'rojo': 70, 'errores': 68, 'claro': 60}


def S(cid, a, n, v=1): return {'src': glob.glob(os.path.join(RAW, CAT[cid]['drive_id'] + '__*'))[0], 'clip': cid, 'a': a, 'n': n, 'v': v, 'fijo': [1, .5, .5]}
def T(t, segs, y=None, cta=None, estilo=None, **k): return {'t': t, 'segs': segs, 'y': y, 'cta': cta, 'estilo': estilo, **k}
def FIN(segs, y=1230, t=LEE): return {'t': t, 'segs': segs, 'y': y, 'cta': None, 'estilo': 'claro', 'tam': 74}


R = []
def reel(n, rid, grupo, ref, tema, estilo, y, tarjetas, cap, fuente='El Protocolo'): R.append(dict(n=n, rid=rid, grupo=grupo, ref=ref, tema=tema, estilo=estilo, y=y, tarj=tarjetas, cap=cap, fuente=fuente))


TUYO, VIRAL, GUSTA = 'Variaciones de tus reels con más visitas', 'Versiones de reels virales del nicho', 'Variaciones de los tres que te gustan'
A = 'https://aubrium.com/'

# ---------- 1. variaciones de los reels de Jan que funcionaron, con su misma letra ----------
reel(161, 'que-cenar-antes-de-una-carrera', TUYO, 'Tu reel «Qué comer antes de correr (y qué evitar)» · 4,2 mil visitas, 145 me gusta', 'previa', 'serif', 1165, [
    T('Qué cenar antes\nde una carrera\n(y qué evitar)', [S('c049', 4.2, 10)]), FIN([S('c017', 21.6, 5)])],
 'La noche antes no se inventa nada.\n\n✅ Qué cenar:\n• Arroz, pasta o patata: que sea la mitad del plato.\n• Pollo, pescado blanco o huevo.\n• Pan blanco y un plátano de postre.\n\n❌ Qué evitar:\n• Fritos y salsas con nata.\n• Legumbres y ensaladas enormes.\n• Picante y alcohol.\n• Cualquier plato que no hayas probado antes de entrenar.\n\nY sin reventar: el depósito se llena en 2-3 días, no en una cena.')

reel(162, 'que-desayunar-antes-de-una-tirada-larga', TUYO, 'Tu reel «Qué comer antes de correr (y qué evitar)» · 4,2 mil visitas, 145 me gusta', 'horario', 'serif', 1060, [
    T('Qué desayunar antes\nde una tirada larga\n(y qué evitar)', [S('c111', 17.2, 9)]), FIN([S('c083', 10.2, 5)])],
 '✅ Si tienes 3 horas:\n• Pan blanco con miel o mermelada, o arroz con plátano.\n• Algo de proteína: yogur, pavo o un huevo.\n• Café, si ya lo tomas siempre.\n\n✅ Si solo tienes 1 hora:\n• Un plátano o una tostada con miel. Y ya.\n\n❌ Qué evitar:\n• Salir solo con un café.\n• Bacon, queso curado o medio aguacate: la grasa tarda en salir del estómago.\n• Integral y mucha fibra.\n• Estrenar algo ese día.\n\nY si pasas de la hora, come también mientras corres.')

reel(163, '5-comidas-que-te-hacen-correr-lento', TUYO, 'Tu reel «5 ERRORES que te hacen correr lento» · 4,2 mil visitas · y «7 Things Killing Your Speed» (892 mil)', 'horario', 'errores', 480, [
    T('5 COMIDAS\nQUE TE HACEN\nCORRER LENTO', [S('c017', 7.6, 4), S('c026', 1.9, 4)]), FIN([S('c070', .3, 5)])],
 'No son malas. Lo malo es comerlas justo antes de correr:\n\n1. Fritos y embutido graso.\n2. Legumbres.\n3. Ensalada grande o verdura cruda.\n4. Queso curado, nata y salsas.\n5. Picante.\n\nLa grasa y la fibra tardan más en salir del estómago. Tú quieres correr y tu cuerpo sigue digiriendo.\n\nDéjalas para después de entrenar.\n\nAntes, mejor: arroz, pan blanco, plátano, miel o dátiles.', 'El Protocolo (antes: poca grasa y poca fibra). Molestias digestivas en corredores: PMC7288429.')

reel(164, '5-errores-que-te-hacen-llegar-vacio', TUYO, 'Tu reel «5 ERRORES que te hacen correr lento» · 4,2 mil visitas, 105 me gusta', 'geles', 'errores', 480, [
    T('5 ERRORES\nQUE TE HACEN\nLLEGAR VACÍO', [S('c108', 2.4, 9)]), FIN([S('c108', 13.4, 5)])],
 'Llegar vacío a los últimos kilómetros casi nunca es falta de piernas:\n\n1. Cenar poco la noche antes.\n2. Salir solo con un café.\n3. Esperar a tener hambre para tomar el primer gel. Tómalo sobre el minuto 30.\n4. Beber solo agua en una tirada de más de hora y media.\n5. Comer lo mismo el día de tirada que el día de descanso.\n\n¿Cuál es el tuyo? Te leo en comentarios.')

reel(165, 'quitar-hidratos-quitar-velocidad', TUYO, 'Tu reel «limitar el azúcar = limitar rendimiento» · 4,1 mil visitas', 'hidratos', 'rojo', 1210, [
    T('quitar hidratos\n=\nquitar velocidad', [S('c079', .3, 9)]), FIN([S('c015', .3, 5)], 1270)],
 'Los hidratos son la gasolina de ir rápido. Si los quitas, el ritmo cae, las piernas pesan y recuperas peor.\n\nCuántos comer al día, según lo que entrenas:\n• Descanso o suave: 3-5 g por kilo.\n• 1 hora de entreno: 5-7 g por kilo.\n• 1-3 horas duras: 6-10 g por kilo.\n\nEjemplo: 65 kilos y tirada larga, unos 520 g en todo el día.\n\nNo es comer sin mirar. Es comer lo que gastas.')

reel(166, 'entrenar-mas-comer-mas', TUYO, 'Tu reel «limitar el azúcar = limitar rendimiento» · 4,1 mil visitas', 'proteina', 'rojo', 520, [
    T('entrenar más\n=\ncomer más', [S('c037', 12.0, 8)]), FIN([S('c112', .2, 5)], 1290)],
 'Subir kilómetros y seguir comiendo igual es la forma más rápida de estancarte.\n\nSeñales de que comes poco:\n• Cansancio que no se va.\n• Duermes peor.\n• Te resfrías cada dos por tres.\n• Molestias que no se curan.\n• Entrenas más y corres igual.\n\nQué subir primero:\n1. Hidratos en la comida de antes y en la de después de entrenar.\n2. Una merienda los días fuertes.\n3. Proteína en cada comida, 25-40 g.')

reel(167, 'deja-de-hacer-esto', TUYO, 'Tu reel «Dejé de hacer esto y empecé a correr más rápido» · 3,2 mil visitas', 'horario', 'claro', 1040, [
    T('Deja de hacer esto\ncon la comida\ny correrás mejor', [S('c116', .5, 9, .9)]), FIN([S('c017', 2.7, 5)])],
 'Comes a las dos. Entrenas a las ocho. Y entre medias, nada.\n\nSon 6 horas sin comer. Por eso las series se te hacen eternas.\n\nMeriéndate el entreno, 1-2 horas antes:\n• Tostadas con miel o mermelada.\n• Plátano y un yogur.\n• Pan con dátiles.\n• Tortitas de arroz con lo que quieras.\n\n¿Solo te quedan 30 minutos? Un plátano o un par de dátiles.\n\nPruébalo una semana y compara cómo acabas la última serie.')

# ---------- 2. versiones de nutrición de reels virales de running ----------
reel(168, 'esto-antes-de-correr', VIRAL, '«This before the gym» (miel cayendo sobre tortitas de arroz) · 1,3 M de visitas con 2.075 seguidores', 'horario', 'claro', 1290, [
    T('Esto antes de correr', [S('c048', 1.9, 11)], tam=76), FIN([S('c019', 4.3, 5)])],
 'Tortitas de arroz + dátiles + miel.\n\nPor qué funciona: casi todo son hidratos, lleva muy poca grasa y se come en dos minutos.\n\nCómo lo haces:\n• 2-3 tortitas de arroz.\n• 1 dátil sin hueso en cada una.\n• Un chorro de miel por encima.\n\nCuándo: 30-60 minutos antes de entrenar.\n\nSi vas muy justo de tiempo, come la mitad. Y pruébalo primero en un entreno, no el día de la carrera.')

reel(169, 'correr-con-y-sin-hidratos', VIRAL, '«How I think I look when I\'m running» (comparar dos planos) · 12 M de visitas con 8.900 seguidores', 'hidratos', 'claro', 700, [
    T('Correr con hidratos:', [S('c098', 9.05, 5)], tam=74), T('Correr sin hidratos:', [S('c118', .6, 5)], tam=74), FIN([S('c118', 3.1, 3)], 700)],
 'Etiqueta a quien entrena sin comer 😅\n\nTu depósito de hidratos da para unos 90-120 minutos a ritmo alto. Si sales con él medio vacío, se acaba mucho antes.\n\nPara no terminar así:\n• 3 horas antes: arroz, pasta o pan, con poca grasa.\n• 30-60 minutos antes: un plátano o una tostada con miel.\n• Si pasas de la hora: 30-60 g de hidratos por hora mientras corres.\n• Al acabar: hidratos y proteína.')

reel(170, 'que-suerte-correr-asi', VIRAL, '«"you got lucky" the luck:» · 8,2 M de visitas con 2.000 seguidores', 'proteina', 'claro', 480, [
    T('«Qué suerte correr así.»', [S('c065', 4.4, 4)]), T('La suerte:', [S('c071', 7.7, 3), S('c008', .2, 3), S('c037', 7.4, 3)]), T('La suerte:', [S('c118', 1.6, 4)], cta=LEE)],
 'La suerte es esto, cada semana:\n\n• Desayunar de verdad antes de entrenar.\n• Hidratos y proteína en el mismo plato.\n• Fuerza, aunque lo tuyo sea correr.\n• Merendar antes de las series.\n• Comer algo al acabar.\n• Dormir 7-9 horas.\n\nNinguna es difícil. Lo difícil es hacerlas todas la misma semana.\n\n¿Cuál te falta a ti?')

reel(171, 'pov-manana-tirada-larga', VIRAL, '«POV: runners when it\'s time to carb load for a weekend long run» · 148 mil visitas (los POV son de lo que más se mueve en running)', 'hidratos', 'claro', 470, [
    T('POV: mañana toca\ntirada larga', [S('c092', 1.1, 12, 1.25)]), FIN([S('c111', 19.3, 5)])],
 'Cargar hidratos no es reventar en la cena. Es sumar un poco en cada comida del día antes.\n\nCómo hacerlo:\n• Hidratos en todas las comidas: arroz, pasta, patata, pan.\n• Entre horas, tortitas de arroz con miel, mermelada o dátiles: suman mucho y llenan poco.\n• Menos fibra y menos grasa que un día normal.\n• Bebe a sorbos durante el día.\n• Cena normal, no doble.\n\nMándaselo a quien corre contigo mañana.')

reel(172, 'cuanto-esperar-para-correr', VIRAL, '«How much time each food takes to digest in stomach» · 10 M de visitas con 28.000 seguidores', 'horario', 'claro', 470, [
    T('Cuánto esperar para correr\nsegún lo que comas', [S('c024', 2.9, 5)]), T('Tortitas con miel:\n30-60 minutos', [S('c112', .2, 4)]),
    T('Tostadas:\n1-2 horas', [S('c040', 4.0, 4)]), T('Un plato entero:\n3-4 horas', [S('c008', .2, 5)], cta=LEE)],
 'Guárdalo para no volver a dudar:\n\n⏱ 30-60 minutos antes: plátano, dátiles o tortitas de arroz con miel.\n⏱ 1-2 horas antes: tostadas con mermelada, yogur con fruta.\n⏱ 3-4 horas antes: un plato entero, con hidratos, proteína y poca grasa.\n\nLa regla: cuanto más cerca de salir, menos cantidad, menos grasa y menos fibra.\n\nSon tiempos orientativos. Cada estómago es distinto: prueba el tuyo entrenando.')

reel(173, 'como-se-aguantan-15-km', VIRAL, '«How do you run 10 miles without stopping?» (y enseña lo que come) · 4,2 M de visitas con 26.000 seguidores', 'geles', 'claro', 1180, [
    T('¿Cómo se aguantan\n15 km sin parar?', [S('c083', 1.9, 6)]), T('Comiendo antes\nde tener hambre.', [S('c093', 0, 3)]), T('Comiendo antes\nde tener hambre.', [S('c079', 3.7, 5)], cta=LEE)],
 '15 km son más de una hora para casi todo el mundo. Y a partir de ahí, el depósito cuenta.\n\nQué hacer:\n• Primer bocado sobre el minuto 30, aunque no tengas hambre.\n• Después, algo cada 20-30 minutos.\n• Objetivo: 30-60 g de hidratos por hora.\n\nQué son 30 g:\n• 1 gel (mira la etiqueta).\n• 1 plátano grande y 2 dátiles.\n• 40 g de gominolas.\n\nSiempre con unos sorbos de agua. Cuando notas el bajón, ya llegas tarde.')

reel(174, 'el-hambre-que-da-correr', VIRAL, '«They don\'t warn you about this» · 3,4 M de visitas', 'proteina', 'claro', 1230, [
    T('Nadie te avisa\ndel hambre que da correr', [S('c016', .4, 9)]), FIN([S('c068', .2, 5)], 1290)],
 'Empiezas a correr por salud y acabas negociando con la nevera a las once de la noche 😅\n\nNo es falta de voluntad: has gastado y no has repuesto.\n\nPara que no te pase:\n• Come algo al llegar, con hidratos y proteína. Un yogur con fruta y miel vale.\n• No te saltes comidas los días que entrenas.\n• Mete una merienda los días de series y de tirada.\n• Proteína en cada comida: llena más.\n\nEtiqueta a quien siempre tiene hambre.')

reel(175, 'quiero-comer-bien-y-no-se-que', VIRAL, '«I want to eat clean but don\'t know what to eat» · 1,2 M de visitas con 15.000 seguidores', 'hidratos', 'claro', 450, [
    T('Quiero comer bien\npara correr, pero\nno sé qué comer', [S('c071', 7.6, 4), S('c008', .1, 4), S('c040', 3.4, 4), S('c060', 3.5, 3)]), FIN([S('c070', 3.4, 5)])],
 'Copia este día y ya tienes la base:\n\n🌅 Desayuno: yogur con fruta, avena y crema de cacahuete.\n🍽 Comida: ñoquis, arroz o pasta, con pollo y ensalada.\n🥖 Merienda: tostadas con aceite y dátiles.\n🌙 Cena: patata o arroz, pescado o huevos, y verdura.\n\nLa regla para montar tú los demás:\n• Un hidrato, una proteína y algo de color en cada plato.\n• Día fuerte: más hidrato.\n• Día suave: más verdura.')

reel(176, 'la-ensalada-despues-de-la-carrera', VIRAL, '«I don\'t know who needs to hear this but the fiber you eat matters» · 5,7 M de visitas con 4.200 seguidores', 'previa', 'claro', 480, [
    T('No sé quién necesita\nleer esto, pero la ensalada,\ndespués de la carrera', [S('c111', 8.4, 8)]), FIN([S('c008', .3, 5)], 1290)],
 'La ensalada es buenísima. El día antes de correr fuerte, no tanto.\n\nLa fibra se queda en el intestino justo cuando más lo vas a mover. Y el baño nunca está donde lo necesitas 😅\n\n24 horas antes, menos:\n• Ensalada y verdura cruda.\n• Legumbres.\n• Pan, pasta y arroz integrales.\n\nY más:\n• Arroz blanco, pasta, patata.\n• Pan blanco.\n• Plátano maduro.\n\nDespués de cruzar la meta, toda la ensalada que quieras.', 'El Protocolo (poca fibra antes). Molestias digestivas en corredores: PMC7288429.')

reel(177, 'deja-de-comer-esto-justo-antes', VIRAL, '«Stop eating this NOW» · 1,8 M de visitas con 11.000 seguidores', 'horario', 'claro', 1270, [
    T('Deja de comer esto\njusto antes de correr', [S('c041', 6.2, 9)]), FIN([S('c047', 2.9, 5)])],
 'Huevos fritos, tostadas, arándanos y plátano. Un desayunazo.\n\nPero no media hora antes de correr: la grasa tarda en salir del estómago y lo vas a notar en cada zancada.\n\n✅ Cuándo sí: 3-4 horas antes, o al volver de entrenar.\n\n✅ Si sales en menos de una hora:\n• Plátano.\n• Tostada con miel.\n• Un par de dátiles.\n\nNo es lo que comes. Es cuándo.')

# ---------- 3. variaciones de B137, B140 y B144 ----------
reel(178, 'nuevo-en-la-media-maraton', GUSTA, 'B140 «Si eres nuevo en los 10K, necesitas escuchar esto» (te gusta)', 'geles', 'claro', 470, [
    T('Si eres nuevo en la media\nmaratón, necesitas\nescuchar esto.', [S('c047', .3, 7)]), T('No la corras\nsolo con agua.', [S('c108', 12.6, 5)]),
    T('Empieza a comer\nen el minuto 30.', [S('c024', 2.9, 5)]), T('Y ensáyalo antes\nen tus tiradas.', [S('c070', 2.9, 6)], cta=LEE)],
 'En una media ya no basta con el desayuno: casi todo el mundo pasa de la hora y media corriendo.\n\nTu plan:\n• 2-3 días antes: más hidratos en cada comida.\n• Ese día: desayuna 3 horas antes, lo de siempre.\n• Minuto 30: primer gel, con agua.\n• Después: uno cada 20-30 minutos.\n• Objetivo: 30-60 g de hidratos por hora.\n\nY lo más importante: ensáyalo todo en 2 o 3 tiradas largas. El estómago también se entrena.')

reel(179, 'la-verdad-de-la-cafeina', GUSTA, 'B144 «Esta es la verdad que nadie te cuenta sobre la creatina» (te gusta)', 'suplementos', 'claro', 400, [
    T('Esta es la verdad que nadie\nte cuenta sobre la cafeína.', [S('c091', .5, 7)]), T('No te da energía. Te quita\nsensación de esfuerzo.', [S('c065', .9, 6, .8)]),
    T('Y tarda 45-60 minutos\nen hacer efecto.', [S('c116', .5, 5)]), T('Tómala antes de salir,\nno al final.', [S('c024', 3.5, 6, .6)], cta=LEE)],
 'Por eso el gel con cafeína del kilómetro 35 llega tarde: cuando más lo notarías, ya has cruzado la meta.\n\nCómo usarla:\n• 45-60 minutos antes de lo duro.\n• 3-6 mg por kilo. Empieza por lo bajo: con 65 kilos, unos 200 mg.\n• Un café lleva unos 100 mg, pero cambia mucho de uno a otro.\n• Suma todo lo del día y no pases de 400 mg.\n• Si entrenas por la tarde, cuidado con el sueño.\n\nPruébala en un entreno, nunca en la carrera.', 'El Protocolo (cafeína). Posición de la ISSN 2021: PMC7777221.')

reel(180, 'tomando-la-isotonica-mal', GUSTA, 'B137 «Probablemente estás tomando los geles mal (y ni siquiera te das cuenta)» (te gusta)', 'agua', 'claro', 415, [
    T('Probablemente estás\ntomando la isotónica mal\n(y ni siquiera te das cuenta).', [S('c010', 2.6, 7)]), T('Rodaje corto y suave:\ncon agua te sobra.', [S('c017', 3.0, 5)]),
    T('Más de una hora,\no mucho calor: ahí sí.', [S('c026', .5, 6)]), T('A sorbos,\nno de un trago.', [S('c019', 3.4, 6)], cta=LEE)],
 'La isotónica no es agua con sabor: es comida para mientras corres. Lleva azúcar y sales.\n\nCuándo sí:\n• Más de 60-90 minutos.\n• Mucho calor o mucho sudor.\n• Dos entrenos el mismo día.\n\nCuándo no hace falta:\n• Rodajes suaves de menos de una hora.\n• En el sofá, viendo una carrera.\n\nCómo tomarla:\n• 400-800 ml por hora, a sorbos.\n• Que lleve 300-700 mg de sodio por litro.\n• Con el gel, mejor agua: juntos es mucho azúcar de golpe.')

reel(181, 'la-verdad-del-magnesio', GUSTA, 'B144 «Esta es la verdad que nadie te cuenta sobre la creatina» (te gusta)', 'suplementos', 'claro', 415, [
    T('Esta es la verdad que nadie\nte cuenta sobre el magnesio.', [S('c065', 7.6, 7, .45)]), T('No hay pruebas de que quite\nlos calambres al correr.', [S('c047', 3.3, 6, .9)]),
    T('Solo hace falta\nsi te falta.', [S('c037', 9.6, 4)]), T('Y está en los frutos secos\ny las legumbres.', [S('c017', 22.0, 6)], cta=LEE)],
 '¿Lo tomas para los calambres? Una revisión Cochrane de 2020 buscó ensayos que lo probaran en calambres por ejercicio y no encontró ni uno.\n\nQué hacer antes de comprar un bote:\n• Un puñado de almendras o anacardos al día.\n• Legumbres 2-3 veces por semana.\n• Verde: espinacas o acelgas.\n• Pan o arroz integral los días suaves.\n\n¿Te da un calambre? Para y estira ese músculo hasta que afloje.\n\nSi te lo ha pautado tu médico, sigue con él.', 'Cochrane 2020, CD009402.pub3 (magnesio y calambres): ningún ensayo en calambres por ejercicio. Estirar: PMC8775277.')

ORDEN = [168, 163, 169, 161, 170, 165, 176, 172, 178, 171, 164, 173, 179, 162, 174, 166, 177, 180, 175, 167, 181]
norm = lambda s: re.sub(r'[^\wáéíóúüñ]+', ' ', s.lower()).split()

if __name__ == '__main__':
    malos = []; assert sorted(ORDEN) == sorted(r['n'] for r in R) == list(range(161, 182))
    fichas = ['# B161-B181 · 21 reels que replican lo que ya ha funcionado (23/12/2026)', '', 'Plano entero, sin zoom. Color original (Dolby Vision). Sin sonido: añadir canción en Instagram.', '',
              'Visitas de los reels virales: [biblioteca de Aubrium](https://aubrium.com/) (oct-nov 2026, dato de un tercero). Visitas de los de Jan: sus capturas del 17/12.', '']
    for r in sorted(R, key=lambda r: ORDEN.index(r['n'])):
        rid = f"B{r['n']}-{r['rid']}"; tx, sg = [], []
        for c in r['tarj']:
            es = c['estilo'] or r['estilo']; e = {'t': c['t'], 'tam': c.get('tam', TAM[es]), 'n': sum(q['n'] for q in c['segs']), 'y': c['y'] or r['y'], 'estilo': es}
            if c['cta']: e['cta'] = c['cta']
            tx.append(e); sg += c['segs']; w = len(norm(c['t']))
            if e['n'] / 2 < w / 3.6 + .25: malos.append((rid, c['t'].replace('\n', ' '), e['n'] / 2, round(w / 3.6 + .3, 2)))
        gancho = tx[0]['t'].replace('\n', ' '); caption = clase(rid.split('-')[0]); r['fuente'] = fuente(rid); d = sum(q['n'] for q in sg) / 2; pos = ORDEN.index(r['n']) + 1
        if not 5 <= d <= 12.5: malos.append((rid, 'duración', d))
        print(f"{pos:02d} {rid} {d:g} s · {len(sg)} planos")
        json.dump({'id': rid, 'orden': pos, 'src': sg[0]['src'], 'cabeza': os.path.join(RE, 'dias/2026-12-22/carrera1000/track_cabeza.json'), 'mudo': True, 'estilo_texto': r['estilo'], 'y': r['y'], 'segs': sg, 'textos': tx,
                   'grupo': r['grupo'], 'referencia': r['ref'], 'gancho': gancho, 'caption': caption, 'fuente': r['fuente']}, open(os.path.join(AQ, rid + '.json'), 'w'), ensure_ascii=False, indent=1)
        fichas += [f'## {pos:02d}. {rid} · {d:g} s', '', f'**Gancho:** {gancho}  ', f"**Sale de:** {r['ref']}  ", f"**Fuente del dato:** {r['fuente']}", '', '```', caption, '```', '']
    open(os.path.join(AQ, 'FICHAS.md'), 'w').write('\n'.join(fichas))
    print('\n'.join(map(str, malos)))
