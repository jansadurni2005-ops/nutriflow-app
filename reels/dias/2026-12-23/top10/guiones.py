"""10 reels nuevos (B151-B160). Jan (23/12): de B136-B150 solo le gustan B140, B137 y B144; el resto, «hooks muy básicos, muy genéricos».
Qué cambia:
- Gancho: la frase de sus capturas, pero el hueco se rellena con algo CONCRETO y raro (escupir, pis rosa, gominolas), nunca con un tema general.
- La 2ª tarjeta es el giro: 2-5 palabras que nadie espera. Luego el porqué y qué hacer.
- Texto pegado a la acción (justo encima de la cabeza de Jan o debajo de sus pies), nunca arriba del todo: se lee y se mira a la vez.
- Más cortes (cada 1-2,5 s) con golpe de zoom; el texto no se mueve de sitio en todo el reel.
Datos: «El Protocolo» y los estudios citados en FUENTES. Uso: RAW=<dir originales> python3 guiones.py"""
import glob, json, os, re, sys
AQ = os.path.dirname(os.path.abspath(__file__)); RE = os.path.join(AQ, '..', '..', '..'); sys.path.insert(0, os.path.join(RE, 'editor', 'scripts'))
from descripcion import descripcion
RAW = os.environ['RAW']; CAT = {c['id']: c for c in json.load(open(os.path.join(RE, 'biblioteca', 'catalogo.json')))['clips']}
D, P, TAM = 'lee la descripción', 'comenta PROTOCOLO', {159: 55, 160: 57}  # 58 px salvo si una línea no cabe: el mismo tamaño en todo el reel
PLANT = {}
for l in open(os.path.join(RE, 'biblioteca', 'plantillas_ganchos.md')):
    if l.startswith('## '): sec = {'1': 'Instantáneos', '2': 'Principiantes', '3': 'Consejos', '4': 'Narrativa'}.get(l[3])
    m = re.match(r'(\d+)\. (.+?)(?: ✅.*)?$', l.strip())
    if m and sec: PLANT[f'{sec} {m[1]}'] = m[2]


def S(cid, a, n, z, pt, en=950, v=1, mas=.05, punch=.05):
    """Plano de la biblioteca: n pulsos de 0,5 s desde a (s), zoom z. El punto pt = (x 0-1, y 0-1920) del original (la coronilla o los pies de Jan) queda
    centrado y a la altura "en" de la pantalla; "mas" = acercamiento durante el plano."""
    x = min(max(pt[0] - .5 / z, 0), 1 - 1 / z); y = min(max(pt[1] - en / z, 0), 1920 * (1 - 1 / z)); lib = max(1 - 1 / z, 1e-6)
    return {'src': glob.glob(os.path.join(RAW, CAT[cid]['drive_id'] + '__*'))[0], 'clip': cid, 'a': a, 'n': n, 'v': v, 'punch': punch, 'fijo': [[z, round(z * (1 + mas), 3)], round(x / lib, 3), round(y / 1920 / lib, 3)]}


R = []
def reel(n, rid, plantilla, tema, cta, y, tarjetas, cap): R.append((n, rid, plantilla, tema, cta, y, tarjetas, cap))


reel(151, 'escupe-la-isotonica', 'Instantáneos 18', 'horario', P, 750, [
    ('Si estás bebiendo isotónica\nen los 10K, haz esto\nen su lugar.', [S('c058', 6.0, 5, 1.5, (.74, 650), v=.8), S('c081', 5.8, 3, 1.75, (.32, 510), v=.8)]),
    ('Escúpela.', [S('c058', 9.0, 3, 1.5, (.70, 660), v=.8)]),
    ('Tu boca nota el azúcar\ny tu cerebro aprieta más.', [S('c081', 14.2, 4, 1.95, (.32, 490), v=.8), S('c081', 7.6, 3, 1.85, (.36, 510), v=.8)]),
    ('10 segundos en la boca\ny fuera.', [S('c058', 10.0, 6, 1.8, (.76, 540), 970, v=.8)])],
 'Suena raro, pero está estudiado: enjuagarte la boca con una bebida con azúcar puede ayudarte a rendir un poco más en esfuerzos de 30 a 75 minutos, como un 10K. Sin tragar nada.\n\nCómo hacerlo:\n• Un sorbo de isotónica, 10 segundos en la boca y escupe.\n• Repite en cada avituallamiento.\n• Va genial si el estómago te da guerra cuando corres rápido.\n• La mejora es pequeña: no sustituye a un buen desayuno.\n\n¿Corres más de 75-90 minutos? Entonces trágatela: ahí sí necesitas esos hidratos.')

reel(152, 'pis-rosa', 'Instantáneos 3', 'suplementos', D, 750, [
    ('Esta es la verdad\nque nadie te cuenta sobre\nhacer pis rosa.', [S('c045', .2, 4, 1.58, (.42, 600), 950, v=.6), S('c065', 6.9, 4, 1.85, (.55, 500), 940, v=.9)]),
    ('No es sangre.\nEs remolacha.', [S('c024', 3.85, 4, 1.15, (.5, 860), 960, v=.55)]),
    ('Su zumo puede ayudarte\na aguantar más.', [S('c045', 3.8, 5, 1.68, (.44, 575), 950, v=.65)]),
    ('Tómalo 2-3 horas antes\nde correr.', [S('c070', 2.9, 6, 1.22, (.55, 820), 1000)])],
 'Si has tomado remolacha y tu pis sale rosa, tranquilidad: es su color natural. Le pasa a más de 1 de cada 10 personas y es inofensivo.\n\n¿Y por qué la toman los corredores? Por sus nitratos: ayudan a gastar menos oxígeno al mismo ritmo. Se nota más en corredores populares que en la élite.\n\nCómo usarla:\n• En zumo, 2-3 horas antes de correr.\n• Ese día, sin enjuague bucal antibacteriano: frena su efecto.\n• Pruébala antes en un entreno: a algunas personas les suelta el estómago.\n\n⚠️ ¿Pis rosa o rojo sin haber comido remolacha, o que dura más de 2 días? Ve al médico.')

reel(153, 'gominolas', 'Consejos 7', 'geles', P, 750, [
    ('Cómo reducir a la mitad\ntu gasto en geles\nsin perder calidad.', [S('c047', 1.9, 4, 1.22, (.57, 760), v=.9), S('c065', 4.9, 4, 1.75, (.46, 545), v=.9)]),
    ('Gominolas.', [S('c093', .1, 3, 1.0, (.5, 950))]),
    ('30 g llevan casi los mismos\nhidratos que un gel.', [S('c016', .8, 4, 1.55, (.5, 610)), S('c015', 1.4, 3, 1.25, (.3, 760))]),
    ('Siempre con agua.\nY pruébalas entrenando.', [S('c111', 16.5, 6, 1.45, (.78, 700), 1010)])],
 'Haz la cuenta: 30 g de ositos de gominola llevan unos 23 g de hidratos (mira la etiqueta). Muchos geles llevan entre 20 y 30 g.\n\nEn un estudio, las gominolas para deportistas rindieron igual que el gel y que la bebida. Y las tres, mejor que el agua sola.\n\nCómo usarlas:\n• En tiradas largas a ritmo cómodo: masticar corriendo rápido cuesta.\n• De 3 en 3 o de 4 en 4, con sorbos de agua.\n• Cuenta 30-60 g de hidratos por hora.\n• Nunca «sin azúcar»: no te dan energía y pueden acabar contigo en el baño.\n\nEl día de la carrera, lo que hayas probado: gel, gominolas o los dos.')

reel(154, 'bano-en-el-km-8', 'Narrativa 15', 'horario', D, 1190, [
    ('Nadie habla de lo solitario\nque a veces puede sentirse\nbuscar un baño en el km 8.', [S('c083', 3.0, 5, 1.5, (.5, 1420), 1040), S('c111', 9.8, 5, 1.7, (.74, 1200), 990)]),
    ('No es mala suerte.\nEs lo que cenaste.', [S('c074', 0, 5, 1.6, (.45, 1000), 1180)]),
    ('La noche antes, sin fritos\nni legumbres.', [S('c083', 8.6, 5, 1.8, (.25, 1360), 1040)]),
    ('Y poca fibra.', [S('c111', 17.2, 5, 1.45, (.72, 1430), 1070)])],
 'A muchísimos corredores les pasa alguna vez. Y casi siempre se decide antes de salir de casa.\n\nLas 24 horas antes:\n• Fuera fritos y salsas pesadas.\n• Fuera legumbres, coles y mucha ensalada.\n• Lácteos, solo si sabes que te sientan bien.\n• Arroz, pasta o patata, con pollo, pescado o huevo.\n\nEl día de la carrera:\n• Desayuna 3 horas antes, lo de siempre.\n• Café con tiempo: también mueve el intestino.\n• Ningún gel ni bebida que no hayas probado.\n\nEtiqueta a quien siempre pregunta dónde está el baño 😅')

reel(155, 'platano-para-los-calambres', 'Instantáneos 18', 'agua', P, 700, [
    ('Si estás comiendo plátanos\npara los calambres,\nhaz esto en su lugar.', [S('c071', 7.2, 4, 1.42, (.43, 660), 930), S('c047', 3.0, 4, 1.3, (.52, 715), 930, v=.9)]),
    ('Agua de pepinillos.', [S('c101', 4.5, 3, 1.5, (.66, 610), 900)]),
    ('En un estudio cortó el\ncalambre antes que el agua.', [S('c010', 4.0, 3, 1.6, (.46, 570), 900), S('c065', 4.4, 4, 1.65, (.45, 570), 930, v=.8)]),
    ('Y estira el músculo\nhasta que pase.', [S('c017', 23.6, 6, 1.12, (.5, 850), 930)])],
 'El plátano es buenísimo para darte energía. Pero su potasio casi no cambia el de tu sangre en la hora siguiente: no te va a quitar un calambre.\n\nQué hacer si te da uno:\n1. Para y estira ese músculo, suave, hasta que afloje. Es lo que mejor funciona.\n2. Un trago de agua de pepinillos (unos 70 ml). En un estudio de laboratorio lo cortó unos 49 segundos antes que el agua. Se cree que es un reflejo de la boca, no las sales. Ojo: otro estudio no vio diferencia.\n3. Vuelve más suave.\n\nPara que no vuelva: casi siempre aparece con la fatiga. Entrena el ritmo de carrera y toma hidratos durante las tiradas largas.\n\n¿Te pasa mucho, también en reposo? Consúltalo. Y si tienes la tensión alta, cuidado con la sal del pepinillo.')

reel(156, 'bocadillo-de-jamon', 'Instantáneos 14', 'proteina', D, 750, [
    ('Todo el mundo complica\ndemasiado los batidos.\nEste es el verdadero secreto.', [S('c101', 2.9, 4, 1.6, (.62, 600)), S('c010', 5.2, 4, 1.65, (.47, 560))]),
    ('Un bocadillo de jamón.', [S('c015', .9, 4, 1.22, (.3, 780))]),
    ('Hidratos, proteína y sal.\nTodo en uno.', [S('c008', 0, 2, 1.45, (.42, 660), 950), S('c108', 9.6, 4, 1.25, (.55, 800), 970)]),
    ('Y un buen vaso\nde agua.', [S('c017', 22.6, 6, 1.18, (.52, 830), 980)])],
 'El batido no tiene nada mágico. Lo que tu cuerpo quiere después de entrenar es esto:\n• Hidratos para rellenar el depósito: 100 g de pan llevan unos 50 g.\n• Proteína para reparar: 60-70 g de jamón serrano llevan unos 20 g.\n• Sal, la que has sudado. El jamón va sobrado.\n• Agua: esa la pones tú.\n\nPara variar: tortilla francesa, atún, pavo, queso fresco o hummus. El jamón, de vez en cuando y sin pasarte si tienes la tensión alta.\n\n¿No tienes cocina cerca? Entonces el batido sí te salva: es cómodo, no mejor.\n\n¿De qué es tu bocadillo? Te leo 👇')

reel(157, 'solo-una-cerveza', 'Principiantes 19', 'agua', P, 1200, [
    ('Cómo recuperarte cuando\nfallas en lo de\n«solo una cerveza».', [S('c118', 1.3, 3, 1.42, (.5, 1350), 1085, mas=.02), S('c118', 2.8, 4, 1.62, (.56, 1355), 1080, mas=.02)]),
    ('Si te pasas, tu músculo\nse repara un 24 % menos.', [S('c101', 1.2, 3, 1.56, (.52, 1415), 1060), S('c026', 0, 2, 1.5, (.46, 1180), 1040), S('c070', .4, 2, 1.7, (.53, 1180), 1040)]),
    ('Antes de dormir: agua\ny algo de comer.', [S('c108', 11.8, 5, 1.5, (.5, 1310), 1060)]),
    ('Y mañana, trote suave.\nNada de series.', [S('c024', 2.2, 6, 1.5, (.43, 1285), 1060, v=.65)])],
 'Estos días va a pasar 😅 Una caña con la comida no te arruina el entreno. El problema es cuando la «solo una» son seis.\n\nEn un estudio, beber mucho después de entrenar bajó un 24 % la reparación del músculo. Y eso tomando también proteína.\n\nPlan de rescate:\n• Antes de dormir: agua y algo con hidratos y proteína. Un bocadillo vale.\n• Por la mañana: agua, desayuno de verdad y algo de sal, como un caldo.\n• Ese día, trote suave o descanso. Las series, cuando hayas dormido bien.\n\nY la próxima vez: primero come y bebe agua. Después, brinda.\n\nSi bebes, no conduzcas. Mándaselo a quien siempre dice «solo una» 🍻')

reel(158, 'tomando-el-hierro-mal', 'Instantáneos 6', 'suplementos', D, 720, [
    ('Probablemente estás\ntomando el hierro mal\n(y ni siquiera te das cuenta).', [S('c045', 3.8, 4, 1.68, (.44, 575), 950, v=.65), S('c047', 4.3, 4, 1.3, (.5, 720), 920, v=.8)]),
    ('Con café, no.\nFrena su absorción.', [S('c091', 1.6, 5, 1.75, (.62, 510), 900)]),
    ('Con zumo de naranja, sí.\nSe absorbe 4 veces más.', [S('c070', 3.3, 3, 1.2, (.55, 820), 960), S('c065', 6.2, 4, 1.85, (.52, 500), 930, v=.9)]),
    ('Y solo si te lo pide\nuna analítica.', [S('c024', 3.55, 6, 1.12, (.5, 890), 960, v=.45)])],
 'El hierro bajo es frecuente en corredores, sobre todo en mujeres. Y muchos toman la pastilla con el café del desayuno: justo lo que frena su absorción.\n\nEn un estudio con mujeres con déficit de hierro, tomarlo por la mañana con zumo de naranja lo multiplicó por 4 frente a tomarlo con café.\n\nCómo tomarlo:\n• Por la mañana, con zumo de naranja o un kiwi.\n• Café y té, al menos 1 hora después.\n• Lejos de los lácteos.\n• Si te sienta mal, dilo: hay otras formas de tomarlo.\n\n⚠️ No lo tomes por tu cuenta. Primero analítica (con ferritina) y que tu médico decida: de más también hace daño.')

reel(159, 'hambre-despues-de-correr', 'Instantáneos 10', 'horario', P, 750, [
    ('Por qué tu hambre después de\ncorrer no está funcionando\n(y cómo arreglarlo).', [S('c098', 8.9, 3, 1.15, (.55, 830)), S('c047', 2.3, 5, 1.27, (.56, 750), v=.9)]),
    ('Correr fuerte te la quita\nun buen rato.', [S('c010', 2.8, 5, 1.6, (.48, 590))]),
    ('Y por la noche\narrasas la nevera.', [S('c016', .9, 5, 1.55, (.5, 610))]),
    ('Come algo al llegar,\naunque no tengas hambre.', [S('c112', .2, 6, 1.42, (.48, 700), 975)])],
 '¿Llegas de entrenar sin hambre y a las 11 de la noche te comes media nevera? No es falta de voluntad.\n\nUn entreno intenso baja durante un rato la hormona que te da hambre. Si haces caso a eso, pasas horas sin reponer y el hambre vuelve toda de golpe.\n\nCómo arreglarlo:\n• Al llegar, algo fácil: yogur con fruta, leche con cacao o tortitas con mermelada.\n• Si no te entra nada sólido, bébetelo.\n• En 1-2 horas, comida completa: hidratos, proteína y verdura.\n• Y no llegues al entreno ya vacío.\n\nRecuperas mejor y cenas con calma.')

reel(160, 'el-picor-del-preentreno', 'Instantáneos 17', 'suplementos', D, 750, [
    ('El mito sobre el picor\ndel preentreno que mantiene\na la mayoría estancada.', [S('c037', 5.0, 4, 1.25, (.52, 765)), S('c090', 6.4, 4, 1.65, (.55, 570))]),
    ('«Si pica, funciona».\nFalso.', [S('c037', 9.6, 4, 1.3, (.55, 765))]),
    ('El picor es la beta-alanina.\nTarda semanas en funcionar.', [S('c057', 1.5, 3, 1.05, (.5, 930)), S('c090', 15.5, 4, 1.65, (.55, 570))]),
    ('Lo que notas hoy\nes la cafeína.', [S('c098', 9.0, 2, 1.15, (.55, 830)), S('c065', 1.5, 4, 1.8, (.36, 545), 970, v=.8)])],
 'Ese hormigueo en la cara y en las manos no es energía: es la beta-alanina. Es inofensivo, pero no significa que el preentreno esté funcionando.\n\nCómo va de verdad:\n• La beta-alanina se acumula en el músculo. Hay que tomarla cada día, de 2 a 4 semanas como mínimo.\n• Una dosis suelta antes de entrenar solo pica.\n• Sirve para esfuerzos duros de 1 a 4 minutos: series cortas, 400, 800.\n• ¿Te molesta el picor? Repártela en tomas pequeñas (1,6 g).\n• Lo que sí notas hoy es la cafeína: 3 mg por kilo, 45-60 minutos antes.\n\nSi eres sensible a la cafeína, tomas medicación o estás embarazada, consúltalo antes.')

FUENTES = {
    151: 'Metaanálisis de enjuagues con hidratos (2022), PMC9325805: efecto pequeño, 10 s, esfuerzos de 30-75 min.',
    152: 'Beeturia: StatPearls NBK537012 (10-14 %). Nitratos: revisión PMC7551808 (más efecto en menos entrenados).',
    153: 'Campbell 2008 (PubMed 18458361): gominolas deportivas = gel = bebida > agua, 16 ciclistas y triatletas. Etiqueta Haribo: 77 g de hidratos/100 g.',
    154: 'Molestias digestivas en corredores: PMC7288429, PMC6332635.',
    155: 'Plátano y potasio: Miller 2012, PMC3499889. Pepinillos: Miller 2010, PubMed 19997012 (85 s frente a 134 s). Tratamiento: Miller 2022, PMC8775277 (estirar, grado A).',
    156: 'Jamón serrano, 31 g de proteína/100 g: tablas Moreiras (Ministerio de Agricultura). Pan blanco, unos 50 g de hidratos/100 g.',
    157: 'Parr 2014, PMC3922864: -24 % de síntesis proteica con alcohol + proteína (dosis alta, 8 hombres). Barnes 2014, PubMed 24748461: 0,5 g/kg afecta poco.',
    158: 'Hierro, zumo de naranja y café en mujeres con déficit: PubMed 37357807 (unas 4 veces más).',
    159: 'Grelina acilada baja tras correr fuerte: PubMed 17347386 y 27999089.',
    160: 'Beta-alanina: posición de la ISSN 2015, PMC4501114. Cafeína: ISSN 2021, PMC7777221.',
}
ORDEN = [151, 157, 152, 154, 153, 158, 156, 155, 160, 159]  # la de la cerveza, antes de Nochevieja
norm = lambda s: re.sub(r'[^\wáéíóúüñ]+', ' ', s.lower()).split()


def coincide(gancho, plant):
    g, falta, i = norm(gancho), [], 0
    for w in norm(plant.replace('_', ' ')):
        if w in g[i:]: i = g.index(w, i) + 1
        else: falta.append(w)
    return falta


if __name__ == '__main__':
    malos = []; R.sort(key=lambda r: ORDEN.index(r[0])); assert len(R) == 10
    fichas = ['# B151-B160 · 10 reels con gancho concreto y texto pegado a la acción (23/12/2026)', '', 'Color original (Dolby Vision; B151 es SDR porque sus clips lo son). Sin sonido: añadir canción.', '']
    for pos, (n, rid, pl, tema, cta, y, tarj, cap) in enumerate(R, 1):
        rid = f'B{n}-{rid}'; tx, sg = [], []
        for i, (t, s) in enumerate(tarj):
            e = {'t': t, 'tam': TAM.get(n, 58), 'n': sum(q['n'] for q in s)}
            if i == len(tarj) - 1: e['cta'] = cta
            tx.append(e); sg += s
            w = len(norm(t))
            if e['n'] / 2 < w / 3.6 + .25: malos.append((rid, t.replace('\n', ' '), e['n'] / 2, round(w / 3.6 + .3, 2)))
        gancho = tx[0]['t'].replace('\n', ' '); caption = descripcion(tema, cap); d = sum(q['n'] for q in sg) / 2
        print(f"{pos:02d} {rid} {d:g} s · {len(sg)} planos · {pl}: {PLANT[pl]} -> cambia: {' '.join(coincide(gancho, PLANT[pl])) or 'nada'}")
        json.dump({'id': rid, 'orden': pos, 'src': sg[0]['src'], 'cabeza': os.path.join(RE, 'dias/2026-12-22/carrera1000/track_cabeza.json'), 'mudo': True, 'estilo_texto': 'claro', 'y': y, 'segs': sg, 'textos': tx, 'plantilla': pl, 'cta': cta, 'gancho': gancho, 'caption': caption, 'fuente': FUENTES[n]}, open(os.path.join(AQ, rid + '.json'), 'w'), ensure_ascii=False, indent=1)
        fichas += [f'## {pos:02d}. {rid} · {d:g} s', '', f'**Gancho:** {gancho}  ', f'**Giro:** {tx[1]["t"]}  '.replace('\n', ' '), f'**Plantilla de las capturas:** {pl} · «{PLANT[pl]}» · CTA «{cta}»  ', f'**Fuente del dato:** {FUENTES[n]}', '', '```', caption, '```', '']
    open(os.path.join(AQ, 'FICHAS.md'), 'w').write('\n'.join(fichas))
    assert not malos, '\n'.join(map(str, malos))
