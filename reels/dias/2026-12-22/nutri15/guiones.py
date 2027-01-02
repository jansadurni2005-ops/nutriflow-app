"""15 reels de nutrición (B121-B135) con la carrera de fondo: ganchos de máxima curiosidad, 4 de temporada (San Silvestre, Navidad, 10K, frío) y tomas sin usar.
Datos: solo los de «El Protocolo» de Jan. Descripción con descripcion.py. Uso: python3 guiones.py <original.MOV>"""
import json, os, sys
AQ = os.path.dirname(os.path.abspath(__file__)); D22 = os.path.dirname(AQ)
sys.path[:0] = [os.path.join(D22, 'carrera20'), os.path.join(D22, '..', '..', 'editor', 'scripts')]
from generar import J, S, G, g, FRENO, D, P, BASE, SRC, tam
from descripcion import descripcion
R = []
SUB = dict(aud='sub', **G)
AMIGO = 'mándaselo a quien la corre'


def reel(n, rid, plantilla, estilo, tema, cta, esc, cap): R.append((n, rid, plantilla, estilo, tema, cta, esc, cap))
def basico(t, planos, fmt='BÁSICO'):
    n = sum(q['n'] for q in planos); return fmt, lambda cta: [(dict(t=t, n=3), planos), (dict(t=t, sigue=1, cta=cta, n=n - 3), [])]
def respuesta(*tj, fmt='RESPUESTA'): return fmt, lambda cta: [({**(t if isinstance(t, dict) else dict(t=t)), **({'cta': cta} if i == len(tj) - 1 else {})}, s) for i, (t, s) in enumerate(tj)]
def lista(gancho, s0, pill, items, planos, fin):
    k = len(items); c = dict(lista=items, tam={3: 60, 4: 56, 5: 50}[k], y={3: 640, 4: 632, 5: 610}[k], pill=pill)
    return 'LISTA', lambda cta: [(dict(t=gancho), s0)] + [({**c, 'vis': i + 1}, s) for i, s in enumerate(planos)] + [({**c, 'vis': k, 'cta': cta, 'sigue': 1}, fin)]


reel(121, 'san-silvestre', 'Principiantes 7', 'caja', 'horario', AMIGO, respuesta(
     ('El error que todos\ncometen antes de la\n*San Silvestre*:', [J(64.2, 5, .8, [640, 720], punch=.12)]),
     ('Comer como si\n*no* corrieras.', [S(3.4, 4, .8, [440, 480], **g)]),
     ('Come 3-4 horas\nantes de salir.', [J(98.0, 4, .8, **g)]),
     ('Arroz o pasta.\nEl *turrón*, después.', [J(162.6, 6, .52, [600, 660], **SUB)])),
 'Muchas San Silvestres son por la tarde, justo después de una comida larga. Ahí se tuerce todo.\n\nCómo organizar el 31:\n• Desayuno: normal, con hidratos.\n• Comida: 3-4 horas antes de la salida. Arroz o pasta, algo de proteína, poca grasa y poca fibra.\n• Una hora antes: un plátano, si tienes hambre.\n• Cena, turrón y brindis: después, a disfrutar.\n\n¿La tuya es por la mañana? Desayuna 3 horas antes, algo que ya hayas probado.')

reel(122, 'navidad-no-arruina-tu-temporada', 'Instantáneos 15', '', 'hidratos', P, respuesta(
     ('Los polvorones no\narruinan tu temporada.\n*Esto* sí:', [J(91.4, 5, FRENO, [600, 680], wi=4, **G)]),
     ('Saltarte comidas\npara *compensar*.', [J(126.2, 4, .8, **g)]),
     ('Llegas sin energía\nal entreno.', [J(151.6, 4, .65, [430, 460], **g)]),
     ('Disfruta, come\ny *entrena*.', [J(158.2, 5, .75, [640, 700], **G)])),
 'Unos días de comidas grandes no borran meses de entreno. Lo que sí te frena es pasarte el día siguiente sin comer y salir a hacer series.\n\nEstos días:\n• Después de una cena grande, desayuna igual.\n• Pon el entreno fuerte el día después de una buena comida: llegas con el depósito lleno.\n• Agua entre brindis y brindis.\n• Vuelve a lo normal en la siguiente comida, sin castigos.')

reel(123, 'gel-en-un-10k', 'Instantáneos 17', 'caja', 'geles', D, respuesta(
     ('El *mito* del gel\nen una carrera\nde 10 km:', [J(30.7, 5, .75, [640, 720], punch=.12)]),
     ('Si tardas menos\nde 1 hora, *sobra*.', [J(100.8, 4, .8, [440, 480], **g)]),
     ('Tu depósito\nya llega.', [J(128.6, 4, .8, **g)]),
     ('Lo que decide\nes el *desayuno*.', [J(162.8, 5, .5, [600, 660], **SUB)])),
 'Si acabas tus 10 km en menos de una hora, tu cuerpo ya lleva guardada la energía para llegar.\n\nPor tiempo, no por distancia:\n• Menos de 1 hora: agua, si la necesitas.\n• De 1 a 2 horas y media: 30-60 g de hidratos por hora.\n• Más de 2 horas y media: hasta 90 g por hora, y entrenado antes.\n\n¿Tardas más de una hora en tus 10 km? Un gel a mitad puede ayudarte. Pruébalo primero en un entreno.')

reel(124, 'manchas-blancas-en-la-camiseta', 'Instantáneos 2', '', 'agua', P, respuesta(
     ('Si tu camiseta acaba\ncon *manchas blancas*,\nnecesitas ver esto:', [J(125.2, 5, .75, [600, 660], punch=.12)]),
     ('Es *sal*.\nLa tuya.', [J(32.2, 3, .9, **g)]),
     ('El agua sola se te\nqueda corta.', [J(95.0, 4, .8, **g)]),
     ('Añade sales en tus\nentrenos *largos*.', [J(157.9, 6, .7, [620, 680], **G)])),
 'Esos cercos son el sodio que pierdes al sudar. Si te salen casi siempre, seguramente sudas más sal que la mayoría.\n\nQué hacer:\n• En sesiones de más de 90 minutos o con calor, bebida con sales.\n• Busca en la etiqueta entre 300 y 700 mg de sodio por litro. Si acabas con la ropa blanca, puede que necesites más.\n• En entrenos cortos, con agua y tu comida normal basta.\n\nSi tienes la tensión alta o problemas de riñón, consúltalo antes.')

reel(125, 'correr-buscando-un-bano', 'Narrativa 15', 'caja', 'previa', 'mándaselo a quien le pasa', lista(
     'Nadie habla de lo\n*difícil* que es correr\nbuscando un baño:', [J(60.0, 5, .8, [600, 660], punch=.12)], '3 CULPABLES',
     ['La fibra de ayer', 'Un café de más', 'Estrenar un gel'], [[J(99.0, 3, .9, **g)], [J(129.6, 3, .9, **g)], [J(151.6, 3, .85, [430, 460], **g)]], [J(162.7, 5, .5, [600, 640], **SUB)]),
 'Le pasa a mucha gente y casi siempre se puede prevenir:\n1. La fibra de ayer: las 24 horas antes, menos legumbres, integrales y ensaladas grandes.\n2. Un café de más: a muchos les mueve el intestino. Toma el de siempre y con tiempo para ir al baño antes de salir.\n3. Estrenar un gel: lo nuevo se prueba en los entrenos.\n\nSi te pasa casi siempre que corres, coméntalo con tu médico o tu dietista.')

reel(126, 'tu-amigo-mejora-y-tu-no', 'Instantáneos 10', '', 'hidratos', D, basico('Por qué tu amigo\nmejora y *tú no*, con\nel mismo entreno:',
     [J(64.6, 5, .75, [640, 720], punch=.12), J(89.05, 3, .6, [430, 470], **g), J(31.2, 3, .9, **g), J(127.4, 5, .7, [600, 680], **G)]),
 'Mismo plan y mismos kilómetros. Muchas veces la diferencia está en el plato: uno come igual todos los días y el otro come según lo que entrena.\n\nHidratos al día, por kilo de peso:\n• Descanso o rodaje suave: 3-5 g.\n• Una hora de entreno: 5-7 g.\n• De 1 a 3 horas fuertes: 6-10 g.\n\nEjemplo con 65 kg: unos 260 g un día suave y más de 500 g el de la tirada larga.\n\nTambién cuentan el descanso y los años entrenando. Pero esto lo puedes cambiar hoy.')

reel(127, '5-suplementos-con-evidencia', 'Instantáneos 14', 'caja', 'suplementos', 'guárdalo y ' + P, lista(
     'Todo el mundo complica\nlos suplementos.\nQuédate con *estos 5*:', [J(91.4, 5, .6, [600, 680], punch=.12)], 'CON EVIDENCIA',
     ['Cafeína', 'Creatina', 'Remolacha', 'Beta-alanina', 'Bicarbonato'], [[J(30.2, 2, .95, **g)], [J(65.2, 2, .95, **g)], [J(96.8, 2, .95, **g)], [J(126.6, 2, .95, **g)], [J(159.4, 2, .95, **g)]], [J(162.6, 6, .5, [580, 620], **SUB)]),
 'Los que tienen estudios serios detrás para rendir:\n1. Cafeína: 3-6 mg por kilo, 45-60 minutos antes.\n2. Creatina: 3-5 g al día, todos los días.\n3. Remolacha (nitratos): 2-3 horas antes.\n4. Beta-alanina: 3-5 g al día durante semanas.\n5. Bicarbonato: para esfuerzos cortos y muy intensos. Ojo con el estómago.\n\nSon la guinda. Primero, comer y dormir bien. No necesitas los cinco: elige según tu prueba y pruébalos en entrenos.\n\nSi tomas medicación o tienes algún problema de salud, consúltalo antes. Y si te hacen controles antidopaje, solo productos certificados.')

reel(128, 'la-verdad-de-la-creatina', 'Instantáneos 3', 'caja', 'suplementos', D, basico('La *verdad* que nadie\nte cuenta de la\ncreatina para correr:',
     [J(158.4, 5, .7, [640, 720], punch=.12), J(100.0, 3, .9, **g), J(61.0, 3, .75, **g), J(92.6, 4, .65, [600, 660], **G)]),
 'No es solo para el gimnasio. A un corredor también le sirve:\n• Ayuda en esfuerzos cortos y repetidos: series, cuestas, cambios de ritmo y trabajo de fuerza.\n• 3-5 g al día, todos los días, a la hora que quieras.\n• No hace falta fase de carga.\n• Al principio puedes retener algo de agua en el músculo: es normal.\n\nElige monohidrato. No sustituye ni a los hidratos ni al descanso.\n\nSi tienes problemas de riñón, habla antes con tu médico.')

reel(129, 'el-gel-con-isotonica', 'Instantáneos 6', '', 'geles', D, respuesta(
     ('Probablemente tomas\n*mal* los geles\n(y ni te enteras):', [J(94.2, 5, .75, [600, 680], punch=.12)]),
     ('¿Con isotónica?\n*Error*.', [J(65.6, 3, .8, [640, 700], **G)]),
     ('Demasiado azúcar\nde golpe.', [J(151.6, 4, .65, [430, 460], **g)]),
     ('El gel, con *agua*.', [J(130.0, 5, .75, **g)])),
 'Gel e isotónica a la vez es mucho azúcar junto en el estómago. A muchos corredores les acaba sentando mal.\n\nMejor así:\n• Cada gel, con unos sorbos de agua.\n• La isotónica, en otro momento.\n• Primer gel sobre el minuto 30. Después, uno cada 20-30 minutos.\n• Todo ensayado antes en tus tiradas largas.\n\n¿Tu gel dice en el envase que no necesita agua? Entonces sigue el envase.')

reel(130, 'si-no-te-entran-los-geles', 'Instantáneos 18', 'caja', 'geles', 'guárdalo y ' + P, lista(
     'Si no te entran\nlos *geles*, toma\nesto en su lugar:', [J(122.8, 5, .8, [430, 540], punch=.12)], 'VALE POR UN GEL',
     ['Plátano + 2 dátiles', '500 ml de isotónica', '60 g de pan blanco', '40 g de gominolas'], [[J(31.6, 3, .9, **g)], [J(60.6, 3, .85, **g)], [J(97.4, 3, .9, **g)], [J(158.8, 3, .9, **g)]], [J(162.8, 5, .5, [580, 620], **SUB)]),
 'Cada opción lleva unos 30 g de hidratos, más o menos como un gel:\n1. Un plátano grande y 2 dátiles.\n2. 500 ml de bebida isotónica.\n3. 60 g de pan blanco, con miel o mermelada si quieres más.\n4. 40 g de gominolas (sin grasa, no de chocolate).\n\nCómo usarlo: a partir de la hora de entreno, en bocados pequeños y con agua. Y pruébalo antes en un rodaje largo, nunca en carrera.')

reel(131, 'que-comerias-una-hora-antes', 'Pregunta directa (juego)', '', 'horario', P, respuesta(
     ('Falta una *hora*\npara correr.\n¿Qué comes?', [J(29.4, 4, .85, [560, 660], punch=.12)]),
     (dict(lista=['Yogur con avena', 'Un plátano', 'Tostada y aguacate'], tam=60, y=640, pill='ELIGE UNO', vis=3), [J(92.2, 4, .55, [600, 640], **G), J(126.8, 3, .8, **g)]),
     ('El *plátano*.', [J(159.6, 3, .85, [640, 700], **G)]),
     ('Poca grasa\ny poca fibra.', [J(101.0, 4, .8, **g)]),
     ('Los otros, con\nmás *tiempo*.', [J(162.7, 5, .5, [600, 660], **SUB)]), fmt='JUEGO'),
 '¿Has acertado? Dime en comentarios cuál habías elegido.\n\nA una hora de correr quieres energía que salga rápido del estómago:\n• Sí: plátano, pan con miel, un par de dátiles o tortitas de arroz.\n• Mejor otro rato: avena con yogur o aguacate. Son buenos, pero llevan más fibra o más grasa y tardan más en digerirse.\n\nSi tienes 3 horas por delante, entonces sí: comida completa.')

reel(132, 'tu-plato-de-pasta', 'Instantáneos 3', 'caja', 'horario', D, respuesta(
     ('Tu plato de pasta\nte ayuda o te *hunde*.\nDepende de esto:', [J(64.0, 5, .8, [620, 700], punch=.12)]),
     ('3 horas antes:\n*energía*.', [J(91.6, 4, .6, [600, 660], **G)]),
     ('30 minutos antes:\n*una piedra*.', [J(130.6, 4, .75, [500, 540], **g)]),
     ('No es el plato.\nEs la *hora*.', [J(158.0, 5, .75, [620, 680], **G)])),
 'La misma pasta te da gasolina o te deja pesado. Lo que cambia es el tiempo que tienes para digerirla.\n\nGuárdate esta regla:\n• 3-4 horas antes: comida completa. Pasta o arroz, algo de proteína, poca grasa y poca fibra.\n• 1-2 horas antes: algo ligero, como pan con miel.\n• Menos de 1 hora: un plátano o dátiles, si lo necesitas.\n\nCuanto menos tiempo, más pequeño y más fácil de digerir.')

reel(133, 'el-suplemento-que-no-se-compra', 'Instantáneos 16', '', 'proteina', P, respuesta(
     ('El suplemento más\n*infravalorado*\nno se compra:', [J(127.0, 5, .75, [600, 680], punch=.12)]),
     ('Se *duerme*.', [J(153.75, 3, .5, [430, 460], **G)]),
     ('Entre 7 y 9 horas.', [J(97.0, 4, .8, **g)]),
     ('Y cena algo\ncon *proteína*.', [J(162.6, 6, .5, [600, 660], **SUB)])),
 'Tu músculo se repara mientras duermes. Ningún batido arregla una semana durmiendo cinco horas.\n\nPara que la noche te cunda:\n• Cena con proteína: huevo, pescado, pollo o tofu.\n• Añade hidratos si has entrenado fuerte.\n• En semanas de mucha carga, un yogur o queso fresco antes de dormir.\n• El café, lejos de la noche.\n• De 7 a 9 horas, y a horas parecidas.')

reel(134, 'si-te-lesionas-mira-tu-plato', 'Consejos 10', '', 'hidratos', D, basico('Si te *lesionas* cada\ndos por tres,\nmira tu plato:',
     [J(96.0, 5, .75, [600, 680], punch=.12), J(100.2, 3, .85, [450, 500], **g), J(65.0, 3, .9, [620, 660], **g), J(162.8, 5, .5, [600, 660], **SUB)]),
 'No todas las lesiones vienen de la zapatilla o del plan. Pasar semanas comiendo menos de lo que gastas también aumenta el riesgo.\n\nSeñales para prestar atención:\n• Cansancio que no se va y ritmos que no salen.\n• Te resfrías a menudo o duermes peor.\n• Se te retira la regla.\n• Lesiones que no acaban de curar, sobre todo de hueso.\n\nQué hacer: come más los días que entrenas y no recortes hidratos.\n\nSi te reconoces en varias, habla con un médico o un dietista deportivo.')

reel(135, 'en-invierno-no-tienes-sed', 'Instantáneos 15', 'caja', 'agua', P, basico('En invierno no\ntienes sed. Y ese\nes el *problema*.',
     [J(98.4, 4, .6, [600, 640], punch=.1), J(99.6, 8, .5, [640, 660])], fmt='BUCLE'),
 'Con frío la sed se nota menos, pero debajo de la ropa sigues sudando.\n\nEste invierno:\n• Bebe un vaso antes de salir, aunque no te apetezca.\n• Una infusión o un caldo también cuentan.\n• En tiradas de más de 90 minutos, lleva bebida igual que en verano.\n• Orina amarillo claro: vas bien. Oscura: te falta agua.')

# Orden de publicación: Navidad, San Silvestre, 10K y frío van antes del 31 de diciembre
ORDEN = [122, 126, 121, 125, 123, 124, 135, 132, 128, 131, 130, 134, 127, 129, 133]
if __name__ == '__main__':
    R.sort(key=lambda r: ORDEN.index(r[0])); assert len(R) == 15
    fichas = ['# B121-B135 · 15 reels de nutrición con la carrera de fondo (22/12/2026)', '', 'Original 4K60 Dolby Vision, color sin tocar. En orden de publicación: 01, 03, 05 y 07 son de temporada, antes del 31 de diciembre.', '']
    for pos, (n, rid, pl, est, tema, cta, (fmt, f), cap) in enumerate(R, 1):
        rid = f'B{n}-{rid}'; tx, sg = [], []
        for t, s in f(cta): tx.append({**({} if 'lista' in t else {'tam': tam(t['t'], est)}), 'n': sum(q['n'] for q in s), **t}); sg += s
        caption = descripcion(tema, cap); gancho = tx[0]['t'].replace('\n', ' ').replace('*', ''); d = sum(q['n'] for q in sg) / 2
        ruta = os.path.join(AQ, rid + '.json')
        with open(ruta + '.tmp', 'w') as h:
            json.dump({'id': rid, 'orden': pos, 'src': SRC, 'cabeza': os.path.join(BASE, 'track_cabeza.json'), 'estilo_texto': est, 'y': 640 if fmt in ('BÁSICO', 'BUCLE') else 670, 'segs': sg, 'textos': tx, 'formato': fmt, 'plantilla': pl, 'cta': cta, 'gancho': gancho, 'caption': caption}, h, ensure_ascii=False, indent=1)
        os.replace(ruta + '.tmp', ruta)
        fichas += [f'## {pos:02d}. {rid} · {d:g} s', '', f'**Gancho:** {gancho}  ', f'**Prueba:** {fmt} · {pl} · {"caja blanca" if est else "letra limpia"} · CTA «{cta}»', '', '```', caption, '```', '']
        print(f'{pos:02d} {rid} {d:g} s {fmt}')
    open(os.path.join(AQ, 'FICHAS.md'), 'w').write('\n'.join(fichas))
