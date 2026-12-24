"""15 reels (B136-B150) que sustituyen a B121-B135. Pedido de Jan: fuera las cajas blancas, fácil de leer, ganchos SACADOS de sus capturas y no solo la pista cubierta.
- Gancho: la frase de la plantilla entera, palabra por palabra; solo se rellena el hueco (ver "plantilla"; el script comprueba que coincide).
- Letra: estilo 'claro' (un tipo, un tamaño, sin cajas) siempre arriba, sobre cielo de noche o fondos tranquilos.
- Imagen: mezcla de clips originales (correr de noche, comida, gimnasio y la carrera). Sin sonido: la canción la pone Jan.
Datos: solo los de «El Protocolo». Uso: RAW=<dir originales> python3 guiones.py"""
import glob, json, os, re, sys
AQ = os.path.dirname(os.path.abspath(__file__)); RE = os.path.join(AQ, '..', '..', '..'); sys.path.insert(0, os.path.join(RE, 'editor', 'scripts'))
from descripcion import descripcion
from lecciones import LECCIONES, clase
RAW = os.environ['RAW']; CAT = {c['id']: c for c in json.load(open(os.path.join(RE, 'biblioteca', 'catalogo.json')))['clips']}
D, P = 'lee la descripción', 'comenta PROTOCOLO'
TAM, Y = 58, 470
PLANT = {}
for l in open(os.path.join(RE, 'biblioteca', 'plantillas_ganchos.md')):
    if l.startswith('## '): sec = {'1': 'Instantáneos', '2': 'Principiantes', '3': 'Consejos', '4': 'Narrativa'}.get(l[3])
    m = re.match(r'(\d+)\. (.+?)(?: ✅.*)?$', l.strip())
    if m and sec: PLANT[f'{sec} {m[1]}'] = m[2]


def C(cid, a, n, v=1, z=(1, 1.05), x=.5, y=0):
    """Clip de la biblioteca: empieza en a (s), dura n pulsos de 0,5 s, a velocidad v, con un acercamiento suave que conserva la parte de arriba."""
    return {'src': glob.glob(os.path.join(RAW, CAT[cid]['drive_id'] + '__*'))[0], 'clip': cid, 'a': a, 'n': n, 'v': v, 'fijo': [list(z), x, y]}
def K(a, n, v=.6, al=600):
    """La carrera (IMG_9088), encuadre por la cabeza."""
    return {'src': os.path.join(RAW, 'orig', 'IMG_9088.MOV'), 'clip': 'carrera', 'a': a, 'n': n, 'v': v, 'cab': 900, 'alto': al, 'ax': .5}


R = []
def reel(n, rid, plantilla, tema, cta, tarjetas, cap): R.append((n, rid, plantilla, tema, cta, tarjetas, cap))
def lista(items, planos, fin):
    return [(dict(lista=items, vis=i + 1), [p] if p else None) for i, p in enumerate(planos)] + [(dict(lista=items, vis=len(items)), fin)]


reel(136, 'san-silvestre', 'Principiantes 7', 'horario', D, [
    ('El error que todo\nprincipiante comete en\nla San Silvestre.', [C('c024', 2.35, 8, .68)]),
    ('Comer mucho y salir\na correr a las 2 horas.', [C('c074', 0, 7)]),
    ('Come 3 o 4 horas antes.\nEl turrón, después.', [C('c017', 21.2, 7)])],
 'Muchas San Silvestres son por la tarde, justo después de una comida larga. Ahí se tuerce todo.\n\nCómo organizar el 31:\n• Desayuno: normal, con hidratos.\n• Comida: 3-4 horas antes de la salida. Arroz o pasta, algo de proteína, poca grasa y poca fibra.\n• Una hora antes: un plátano, si tienes hambre.\n• Cena, turrón y brindis: después, a disfrutar.\n\n¿La tuya es por la mañana? Desayuna 3 horas antes, algo que ya hayas probado.')

reel(137, 'geles-mal', 'Instantáneos 6', 'geles', P, [
    ('Probablemente estás\ntomando los geles mal\n(y ni siquiera te das cuenta).', [C('c047', 0, 5, .95), C('c047', 2.4, 4, .8)]),
    ('Con isotónica, no.\nEs mucho azúcar de golpe.', [C('c065', 1.0, 6, .8, (1.12, 1.15))]),
    ('Con agua, sí.\nUnos sorbos en cada gel.', [C('c111', 17.3, 6)])],
 'Gel e isotónica a la vez es mucho azúcar junto en el estómago. A muchos corredores les acaba sentando mal.\n\nMejor así:\n• Cada gel, con unos sorbos de agua.\n• La isotónica, en otro momento.\n• Primer gel sobre el minuto 30. Después, uno cada 20-30 minutos.\n• Todo ensayado antes en tus tiradas largas.\n\n¿Tu gel dice en el envase que no necesita agua? Entonces sigue el envase.')

reel(138, 'constante-en-navidad', 'Principiantes 8', 'hidratos', P, [
    ('Cómo mantenerte constante\ncon el entreno en Navidad\nsin agotarte.', [C('c108', 2.2, 7)]),
    ('No te saltes comidas\npara compensar.', [C('c112', 0, 5)]),
    ('Desayuna igual después\nde una cena grande.', [C('c102', 9.6, 5, 1, (1.35, 1.38), 0)]),
    ('Y sal a entrenar\ncon energía.', [C('c019', 3.0, 6, 1, (1.1, 1.13))])],
 'Unos días de comidas grandes no borran meses de entreno. Lo que sí te frena es pasarte el día siguiente sin comer y salir a hacer series.\n\nEstos días:\n• Después de una cena grande, desayuna igual.\n• Pon el entreno fuerte el día después de una buena comida: llegas con el depósito lleno.\n• Agua entre brindis y brindis.\n• Vuelve a lo normal en la siguiente comida, sin castigos.')

reel(139, 'tu-desayuno-antes-de-correr', 'Instantáneos 10', 'horario', D, [
    ('Por qué tu desayuno\nantes de correr no está\nfuncionando\n(y cómo arreglarlo).', [C('c070', 0, 8)]),
    ('Lleva demasiada\nfibra y grasa.', [C('c101', 1.2, 5)]),
    ('Prueba pan con\nmiel y plátano.', [C('c102', 5.8, 6, 1, (1.35, 1.38), 0)]),
    ('Y desayuna\n3 horas antes.', [C('c017', 17.2, 6)])],
 'Si sales pesado o con flato, mira qué hay en ese desayuno. La fibra y la grasa tardan más en digerirse.\n\nCómo arreglarlo:\n• 3-4 horas antes: pan, arroz o avena cocida si ya la toleras, con algo de proteína.\n• 30-60 minutos antes: un plátano, pan con miel o un par de dátiles.\n• Cuanto menos tiempo tengas, más pequeño y más fácil de digerir.\n• El café, el de siempre y con tiempo.\n\nPruébalo en un entreno, nunca el día de la carrera.')

reel(140, 'nuevo-en-los-10k', 'Instantáneos 2', 'previa', D, [
    ('Si eres nuevo en los 10K,\nnecesitas escuchar esto.', [C('c017', 1.7, 7)]),
    ('No estrenes nada\nel día de la carrera.', [C('c092', 5.9, 6)]),
    ('Ni desayuno, ni gel,\nni bebida.', [C('c108', 13.0, 5)]),
    ('Todo se prueba antes,\nentrenando.', [C('c116', 2.4, 6, .75, (1.2, 1.24))])],
 'Lo nuevo es la forma más rápida de acabar en el baño a mitad de carrera.\n\nTu semana antes de un 10K:\n• Repite el desayuno que ya usas antes de tus entrenos fuertes.\n• El día antes: hidratos en todas las comidas, menos fibra y menos grasa.\n• El día de la carrera: desayuna 3 horas antes.\n• ¿Gel? Si tardas menos de una hora, no lo necesitas. Si tardas más, pruébalo antes en un entreno.\n• Agua, a sorbos y sin pasarte.')

reel(141, 'si-se-te-olvida-beber', 'Consejos 10', 'agua', P, [
    ('Si siempre se te olvida\nbeber agua, prueba esto.', [C('c058', 5.0, 7)]),
    ('Un vaso en cada comida.\nY otro antes de correr.', [C('c058', 8.5, 7)])],
 'No hace falta contar litros. Solo pegar el agua a cosas que ya haces.\n\nAsí de simple:\n• Un vaso con el desayuno, otro con la comida y otro con la cena.\n• Uno antes de salir a correr y otro al volver.\n• En invierno se nota menos la sed: una infusión o un caldo también cuentan.\n• En sesiones de más de 90 minutos, bebida con sales.\n• Orina amarillo claro: vas bien. Oscura: te falta agua.')

reel(142, 'mito-de-beber-agua', 'Instantáneos 17', 'agua', D, [
    ('El mito sobre beber agua\nque mantiene a la mayoría\nestancada.', [C('c026', 0, 7, 1, (1.05, 1.1))]),
    ('«Cuanta más, mejor».\nFalso.', [C('c055', 1.0, 5, 1, (1.15, 1.2))]),
    ('En tiradas largas,\nañade también sales.', [C('c083', 9.4, 6, 1, (1.15, 1.18))])],
 'Beber de más también te frena: el agua sola, en muchas horas, diluye el sodio de tu cuerpo. Y eso puede ser peligroso.\n\nQué hacer:\n• Menos de una hora: agua, si tienes sed.\n• Más de 90 minutos o con calor: bebida con sales, entre 300 y 700 mg de sodio por litro.\n• A sorbos pequeños y seguidos, no medio litro de golpe.\n• ¿Tu camiseta acaba con manchas blancas? Sudas mucha sal: puede que necesites más.\n\nSi tienes la tensión alta o problemas de riñón, consúltalo antes.')

reel(143, 'series-en-ayunas', 'Instantáneos 18', 'horario', P, [
    ('Si estás haciendo\ntus series en ayunas,\nhaz esto en su lugar.', [C('c049', 4.6, 8, 1, (1.05, 1.08))]),
    ('Come un plátano\n30-60 minutos antes.', [C('c102', 6.6, 6, 1, (1.35, 1.38), 0)]),
    ('En ayunas, solo rodajes\nsuaves y cortos.', [C('c111', 17.3, 6)])],
 'En ayunas, las series salen peor y te recuperas peor. Necesitas energía para apretar.\n\nSi entrenas a primera hora:\n• Series o tirada larga: un plátano, pan con miel o un par de dátiles, 30-60 minutos antes.\n• Rodaje suave y corto: en ayunas puede ir bien, si te sientes bien.\n• Al volver, desayuno completo con hidratos y proteína.\n\n¿No te entra nada tan temprano? Empieza con medio plátano y ve subiendo.')

reel(144, 'la-verdad-de-la-creatina', 'Instantáneos 3', 'suplementos', D, [
    ('Esta es la verdad que nadie\nte cuenta sobre la creatina.', [C('c116', 0, 7, .68, (1.2, 1.24))]),
    ('No es solo para\nel gimnasio.', [C('c057', 2.4, 5, 1, (1.25, 1.28))]),
    ('También te ayuda\nen series y cuestas.', [C('c065', .6, 5, .9, (1.12, 1.15))]),
    ('3-5 g al día,\ntodos los días.', [C('c024', 2.8, 6, .72)])],
 'No es solo para el gimnasio. A un corredor también le sirve:\n• Ayuda en esfuerzos cortos y repetidos: series, cuestas, cambios de ritmo y trabajo de fuerza.\n• 3-5 g al día, todos los días, a la hora que quieras.\n• No hace falta fase de carga.\n• Al principio puedes retener algo de agua en el músculo: es normal.\n\nElige monohidrato. No sustituye ni a los hidratos ni al descanso.\n\nSi tienes problemas de riñón, habla antes con tu médico.')

reel(145, 'antes-de-empezar-a-competir', 'Instantáneos 8', 'geles', P, [
    ('Ojalá alguien me hubiera\ndicho esto antes de\nempezar a competir.', [C('c022', 8.7, 8, .62, (1.1, 1.15))]),
    ('El estómago también\nse entrena.', [C('c047', 0, 5, .9)]),
    ('Practica tus geles en\nlas tiradas largas.', [C('c083', 9.4, 6, 1, (1.15, 1.18))])],
 'Puedes llegar con las piernas perfectas y que te pare la barriga. Tolerar hidratos corriendo se aprende, igual que el ritmo.\n\nCómo entrenarlo:\n• Una vez por semana, en la tirada larga, toma lo mismo que tomarás en carrera.\n• Empieza con 30 g de hidratos por hora y sube poco a poco hasta 60 g.\n• Misma marca, mismo sabor y con agua.\n• Apunta qué te sienta bien y qué no.\n\nEl día de la carrera, cero sorpresas.')

reel(146, 'el-secreto-de-los-suplementos', 'Instantáneos 14', 'suplementos', P, [
    ('Todo el mundo complica\ndemasiado los suplementos.\nEste es el verdadero secreto.', [C('c019', 3.0, 9, 1, (1.1, 1.13))]),
    ('Solo 5 tienen\nevidencia sólida:', [C('c057', 4.4, 4, 1, (1.25, 1.28))]),
    *lista(['Cafeína', 'Creatina', 'Remolacha', 'Beta-alanina', 'Bicarbonato'], [C('c091', 1.2, 2, 1, (1.35, 1.37)), C('c037', 19.0, 2, 1, (1.2, 1.22)), C('c071', 7.6, 2), C('c065', 1.0, 2), C('c026', .2, 2)], [C('c017', 20.6, 6)])],
 'Los que tienen estudios serios detrás para rendir:\n1. Cafeína: 3-6 mg por kilo, 45-60 minutos antes.\n2. Creatina: 3-5 g al día, todos los días.\n3. Remolacha (nitratos): 2-3 horas antes.\n4. Beta-alanina: 3-5 g al día durante semanas.\n5. Bicarbonato: para esfuerzos cortos y muy intensos. Ojo con el estómago.\n\nSon la guinda. Primero, comer y dormir bien. No necesitas los cinco: elige según tu prueba y pruébalos en entrenos.\n\nSi tomas medicación o tienes algún problema de salud, consúltalo antes. Y si te hacen controles antidopaje, solo productos certificados.')

reel(147, 'recuperar-mas-simple', 'Consejos 12', 'proteina', P, [
    ('Deja de complicar la\nrecuperación. Aquí tienes\nuna forma más simple.', [C('c010', 2.2, 8, 1, (1.2, 1.24))]),
    *lista(['Hidratos', 'Proteína', 'Agua y sal', 'Dormir 7-9 horas'], [C('c112', 0, 3), C('c008', 0, 2), C('c101', 1.2, 3), C('c017', 18.4, 3)], [C('c108', 3.2, 6)])],
 'Después de entrenar solo tienes que hacer cuatro cosas:\n1. Hidratos: arroz, pan, pasta o fruta. Rellenan el depósito.\n2. Proteína: 20-40 g. Un yogur griego con fruta, huevos o pollo ya suman.\n3. Agua y sal: sobre todo si has sudado mucho. Un caldo sirve.\n4. Dormir de 7 a 9 horas: es donde de verdad te reparas.\n\n¿Vuelves a entrenar en menos de 8 horas? Come hidratos cuanto antes. Si no, con tus comidas normales llegas bien.')

reel(148, 'trampa-de-la-media-maraton', 'Principiantes 14', 'geles', D, [
    ('La mayor trampa para\nprincipiantes en la media\nmaratón y cómo evitarla.', [C('c049', 4.6, 8, 1, (1.05, 1.08))]),
    ('Empezar a comer cuando\nya vas sin fuerzas.', [C('c101', 1.2, 6)]),
    ('Primer gel:\nen el minuto 30.', [C('c111', 17.3, 6)])],
 'Cuando notas el bajón ya llegas tarde: el gel necesita tiempo para hacer efecto.\n\nTu plan para la media:\n• Desayuno 3 horas antes, ya probado.\n• Primer gel sobre el minuto 30, cuando aún vas bien.\n• Después, uno cada 20-30 minutos, siempre con agua.\n• Objetivo: 30-60 g de hidratos por hora.\n• Ensáyalo antes en 2 o 3 tiradas largas.\n\nSigue el reloj, no la sensación.')

reel(149, '3-errores-maraton', 'Consejos 17', 'geles', P, [
    ('3 errores que hicieron que\ntu maratón fuera más difícil\nde lo necesario.', [C('c108', 11.8, 8)]),
    *lista(['Empezar a comer tarde', 'Estrenar un gel', 'Beber solo agua'], [C('c083', 10.2, 4, 1, (1.15, 1.18)), C('c047', .6, 4, .8), C('c019', 3.0, 4, 1, (1.1, 1.13))], [C('c017', 21.4, 6)])],
 '¿Cuál hiciste tú? Dímelo en comentarios.\n\n1. Empezar a comer tarde: el primer gel va sobre el km 5-7, no cuando ya notas el muro.\n2. Estrenar un gel: marca, sabor y cantidad se ensayan en las tiradas largas.\n3. Beber solo agua: en más de 3 horas también necesitas sodio.\n\nPara la próxima: calcula unos 60 g de hidratos por hora, escribe tu plan km a km y llévalo contigo el día de la carrera.')

reel(150, 'tu-rutina-de-cenas', 'Principiantes 11', 'proteina', D, [
    ('Cómo arreglar tu rutina de\ncenas de una vez por todas.', [C('c017', 23.0, 7)]),
    ('Hidratos, si mañana\nentrenas fuerte.', [C('c074', 0, 5)]),
    ('Proteína, siempre.\nEntre 25 y 40 g.', [C('c057', 5.4, 5, 1, (1.25, 1.28))]),
    ('Y a dormir\nentre 7 y 9 horas.', [C('c108', 2.4, 6)])],
 'La cena repara lo de hoy y prepara lo de mañana.\n\nMonta el plato así:\n• Proteína siempre: huevos, pescado, pollo, tofu o legumbre con arroz.\n• Hidratos según mañana: más arroz, pasta o patata si toca series o tirada larga. Menos si descansas.\n• Verdura y algo de aceite de oliva.\n• En semanas de mucha carga, un yogur griego o queso fresco antes de dormir.\n\nY no dejes toda la proteína para la noche: repártela en 3 o 4 comidas.')

# Navidad, San Silvestre y 10K primero: antes del 31 de diciembre
ORDEN = [138, 136, 140, 137, 139, 145, 142, 144, 143, 147, 141, 146, 150, 148, 149]
norm = lambda s: re.sub(r'[^\wáéíóúüñ]+', ' ', s.lower()).split()


def coincide(gancho, plant):
    """Todas las palabras de la plantilla, en su orden; el resto es el relleno del hueco. Devuelve las que faltan."""
    g, falta, i = norm(gancho), [], 0
    for w in norm(plant.replace('_', ' ')):
        if w in g[i:]: i = g.index(w, i) + 1
        else: falta.append(w)
    return falta


if __name__ == '__main__':
    malos = []
    R.sort(key=lambda r: ORDEN.index(r[0])); assert len(R) == 15
    fichas = ['# B136-B150 · 15 reels de nutrición, mezcla de clips (22/12/2026)', '', 'Sustituyen a B121-B135. Color original (Dolby Vision; B141 es SDR porque su clip lo es). Sin sonido: añadir canción. Los 3 primeros, antes del 31 de diciembre.', '']
    for pos, (n, rid, pl, tema, cta, tarj, cap) in enumerate(R, 1):
        rid = f'B{n}-{rid}'; tx, sg = [], []
        for i, (t, s) in enumerate(tarj):
            e = dict(t) if isinstance(t, dict) else {'t': t}; e.update(tam=TAM, n=sum(q['n'] for q in s))
            if 'lista' in e and e['vis'] > 1: e['sigue'] = 1
            if i == len(tarj) - 1: e['cta'] = cta
            tx.append(e); sg += s
        gancho = tx[0]['t'].replace('\n', ' '); caption = clase(rid) if rid.split('-')[0] in LECCIONES else descripcion(tema, cap); d = sum(q['n'] for q in sg) / 2
        print(f"{pos:02d} {rid} {d:g} s · {pl}: {PLANT[pl]} -> cambia: {' '.join(coincide(gancho, PLANT[pl])) or 'nada'}")
        for e in tx:  # tiempo de lectura: 3 palabras por segundo + 0,5 s
            w = len(norm(e.get('t', '')))
            if w and e['n'] / 2 < w / 3.6 + .3: malos.append((rid, e['t'].replace(chr(10), ' '), e['n'] / 2, round(w / 3.6 + .3, 2)))
        ruta = os.path.join(AQ, rid + '.json')
        with open(ruta + '.tmp', 'w') as h:
            json.dump({'id': rid, 'orden': pos, 'src': sg[0]['src'], 'cabeza': os.path.join(RE, 'dias/2026-12-22/carrera1000/track_cabeza.json'), 'mudo': True, 'estilo_texto': 'claro', 'y': Y, 'segs': sg, 'textos': tx, 'plantilla': pl, 'cta': cta, 'gancho': gancho, 'caption': caption}, h, ensure_ascii=False, indent=1)
        os.replace(ruta + '.tmp', ruta)
        fichas += [f'## {pos:02d}. {rid} · {d:g} s', '', f'**Gancho:** {gancho}  ', f'**Plantilla de las capturas:** {pl} · «{PLANT[pl]}» · CTA «{cta}»', '', '```', caption, '```', '']
    open(os.path.join(AQ, 'FICHAS.md'), 'w').write('\n'.join(fichas))
    assert not malos, '\n'.join(map(str, malos))
