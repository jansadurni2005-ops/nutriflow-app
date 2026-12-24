"""20 reels de NUTRICIÓN (B101-B120) con la carrera de 1000 m solo de fondo: genera los planes JSON y FICHAS.md.
El texto nunca habla de la carrera. Formatos como en B31-B100: BÁSICO (gancho fijo + CTA), RESPUESTA (gancho -> respuesta), LISTA y BUCLE.
Uso: python3 guiones.py <original.MOV>"""
import json, os, sys
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(AQ), 'carrera20'))
from generar import J, S, G, g, FRENO, D, P, BASE, SRC, tam
sys.path.insert(0, os.path.join(AQ, '..', '..', '..', 'editor', 'scripts'))
from descripcion import descripcion
R = []


def reel(n, rid, plantilla, estilo, esc, cap): R.append((n, rid, plantilla, estilo, esc, cap))
def basico(t, planos):
    """Gancho fijo todo el reel; el CTA entra a los 1,5 s."""
    n = sum(q['n'] for q in planos); return 'BÁSICO', lambda cta: [(dict(t=t, n=3), planos), (dict(t=t, sigue=1, cta=cta, n=n - 3), [])]
def respuesta(*tarjetas): return 'RESPUESTA', lambda cta: [({**dict(t=t), **({'cta': cta} if i == len(tarjetas) - 1 else {})}, s) for i, (t, s) in enumerate(tarjetas)]
def lista(gancho, s0, pill, items, planos, fin, check=0):
    c = dict(lista=items, tam=60 if len(items) < 4 else 56, y=640 if len(items) < 4 else 632, pill=pill, **({'check': 1} if check else {}))
    return 'LISTA', lambda cta: [(dict(t=gancho), s0)] + [({**c, 'vis': i + 1}, s) for i, s in enumerate(planos)] + [({**c, 'vis': len(items), 'cta': cta, 'sigue': 1}, fin)]


reel(101, 'te-faltaba-comer', 'Instantáneos 7', '', basico('Pensabas que te\nfaltaba entreno.\nTe faltaba *comer*.',
     [J(91.4, 5, FRENO, [560, 640], wi=4, **G), J(127.0, 3, .9, **g), J(96.6, 3, .9, **g), J(162.6, 5, .52, [600, 660], aud='sub', **G)]),
 'Si entrenas más y rindes igual, mira el plato antes que el plan.\n\nSeñales de que comes poco para lo que entrenas:\n• Llegas sin chispa a las series.\n• Te cuesta recuperar de un día para otro.\n• Tienes hambre a todas horas.\n\nEmpieza por aquí: hidratos en la comida de antes y en la de después de cada entreno fuerte.')

reel(102, 'tu-primer-gel', 'Instantáneos 8', 'caja', basico('Ojalá alguien te\nhubiera dicho esto\nantes de tu primer *gel*:',
     [J(64.3, 4, .85, [600, 660], punch=.12), J(30.6, 3, .9, **g), J(125.2, 3, .9, **g), J(95.4, 4, .7, **g)]),
 'Antes de tu primer gel:\n• Pruébalo en un entreno, nunca en carrera.\n• Tómalo con agua, salvo que el envase diga lo contrario.\n• No esperes a estar vacío: tarda un rato en hacer efecto.\n• Si te sienta mal, prueba otra marca o menos cantidad.\n\nEl gel no arregla un mal desayuno. Lo completa.')

reel(103, 'tu-desayuno-te-deja-tirado', 'Instantáneos 10', '', basico('Por qué tu *desayuno*\nte deja tirado\na media carrera:',
     [J(123.4, 5, .75, [500, 620], punch=.12), J(96.4, 3, .9, **g), J(159.2, 3, .9, **g), J(127.4, 4, .65, **g)]),
 'Suele ser por una de estas tres:\n• Pocos hidratos: un café y poco más.\n• Mucha fibra o grasa: sigue en el estómago cuando sales.\n• Demasiado tarde: no te da tiempo a digerir.\n\nCómo arreglarlo: pan con miel, arroz con leche o plátano, con tiempo y ya probado en un entreno.')

reel(104, 'la-verdad-del-cafe', 'Instantáneos 3', 'caja', basico('La *verdad* que nadie\nte cuenta del café\nantes de competir:',
     [S(1.2, 4, .55, [520, 600], punch=.1), S(2.7, 3, .8, **G), J(65.0, 3, .9, **g), J(92.0, 4, .7, [600, 660], **g)]),
 'El café ayuda a muchos deportistas, pero no a todos:\n• Pruébalo antes en un entreno fuerte.\n• Si te pone nervioso o te manda al baño, mejor sin él.\n• No sustituye al desayuno: la energía viene de los hidratos.\n• El día de la carrera, ni lo estrenes ni tomes más de lo normal.')

reel(105, 'este-error-en-la-cena', 'Instantáneos 4 (en segunda persona)', '', basico('Este *error* en la cena\nte deja sin piernas\nal día siguiente:',
     [J(126.4, 5, .7, [580, 640], punch=.12), J(60.0, 3, .8, 640, **g), J(94.6, 3, .85, **g), J(158.3, 4, .7, **g)]),
 'El error: cenar solo ensalada y proteína la noche antes de entrenar fuerte.\n\nTe acuestas con el depósito a medias y lo notas en las primeras series.\n\nMonta el plato así:\n• Arroz, patata, pasta o pan.\n• Huevo, pescado, pollo o tofu.\n• Verdura, sin que ocupe todo el plato.')

reel(106, 'pequeno-cambio-merienda', 'Instantáneos 5', 'caja', basico('Este pequeño cambio\nen tu *merienda*\ntransforma tus series.',
     [J(95.6, 4, .8, [600, 660], punch=.12), J(129.3, 3, .85, **g), J(31.2, 3, .9, **g), J(162.7, 5, .5, [600, 660], aud='sub', **G)]),
 'Si entrenas por la tarde, la merienda es parte del entreno.\n\nEl cambio: pasar de un café a algo con hidratos, con tiempo para digerirlo.\n• Pan con miel o mermelada.\n• Plátano y yogur.\n• Arroz con leche.\n\nPruébalo en tu próximo día de series y compara cómo acabas la última.')

reel(107, 'bebes-mal-antes-de-competir', 'Instantáneos 6', '', basico('Probablemente bebes\n*mal* antes de competir\n(y ni te enteras).',
     [S(2.4, 5, .65, [540, 600], punch=.12, hit=1), J(64.6, 3, .9, **g), J(97.0, 3, .9, **g), J(125.6, 4, .7, **g)]),
 'Lo típico: no beber en toda la mañana y acabarse la botella justo antes de salir.\n\nMejor así:\n• Empieza al levantarte, a sorbos.\n• Bebe también con el desayuno.\n• Orina amarillo claro: vas bien.\n• Si hace calor o sudas mucho, suma algo de sal.\n\nBeber de más tampoco ayuda: barriga llena y visita al baño.')

reel(108, 'precarrera-3-cosas', 'Instantáneos 14', 'caja', lista('Todo el mundo complica\nla *precarrera*.\nSon 3 cosas:', [J(91.9, 5, .6, [600, 660], punch=.12)], 'PRECARRERA',
     ['Hidratos', 'Poca fibra y grasa', 'Tiempo para digerir'], [[J(30.5, 3, .9, **g)], [J(96.5, 3, .9, **g)], [J(127.2, 3, .9, **g)]], [J(162.6, 5, .52, [600, 640], aud='sub', **G)]),
 'Tu comida precarrera en 3 cosas:\n1. Hidratos: arroz, pasta, pan o patata. Son la base.\n2. Poca fibra y poca grasa: se digieren lento y pesan.\n3. Tiempo: que no salgas con el estómago lleno.\n\nEjemplo fácil: arroz blanco con pollo y un plátano. Y siempre algo que ya hayas probado.')

reel(109, 'lo-que-arruina-tus-series', 'Instantáneos 15', '', respuesta(
     ('Lo que arruina tus\n*series* en silencio:', [J(123.6, 5, .8, [500, 620], punch=.12)]),
     ('No es el ritmo.', [J(64.8, 3, .9, **g)]),
     ('Es llegar con el\ndepósito *vacío*.', [J(91.5, 5, FRENO, [560, 640], wi=4, **G)]),
     ('Come *antes*,\nno solo después.', [J(162.6, 6, .5, [600, 660], aud='sub', **G)])),
 'Si las primeras series salen y las últimas se te caen, mira lo que comiste antes.\n\nPara llegar con el depósito lleno:\n• Hidratos en la comida anterior al entreno.\n• Si hay muchas horas entre medias, un snack: plátano, pan con miel o dátiles.\n• No hagas las series fuertes con el estómago vacío.\n\nLa comida de antes te da el entreno. La de después, la recuperación.')

reel(110, 'el-alimento-infravalorado', 'Instantáneos 16', 'caja', respuesta(
     ('El alimento más\n*infravalorado*\nantes de competir:', [J(95.3, 5, .75, [600, 660], punch=.12)]),
     ('El *arroz blanco*.', [J(162.6, 5, .5, [600, 660], aud='sub', **G)]),
     ('Energía fácil\nde digerir.', [J(127.0, 4, .8, **g)]),
     ('Y sienta bien\n*casi siempre*.', [J(159.0, 5, .75, **g)])),
 'El arroz blanco tiene mala fama, y antes de competir es de lo mejor que puedes comer:\n• Muchos hidratos.\n• Muy poca fibra y grasa.\n• Fácil de digerir.\n\nCómo usarlo: con pollo, huevo o pescado blanco, un poco de sal y aceite. O en arroz con leche si compites por la mañana.\n\nEl integral, mejor para los días normales.')

reel(111, 'el-mito-de-la-pasta', 'Instantáneos 17', '', respuesta(
     ('El *mito* de la pasta\nla noche antes\nde competir:', [S(2.5, 5, .65, [540, 600], punch=.12)]),
     ('Una cena no llena\nel depósito.', [J(30.4, 4, .85, **g)]),
     ('Se llena durante\n*todo el día* anterior.', [J(92.0, 5, .6, [600, 660], **G)]),
     ('Repártelo en\ncada comida.', [J(158.1, 6, .6, **g)])),
 'Un plato enorme de pasta por la noche puede dejarte pesado y durmiendo mal.\n\nMejor repartir los hidratos el día antes:\n• Desayuno: pan, avena o cereales.\n• Comida: arroz o pasta.\n• Merienda: fruta y pan con miel.\n• Cena: una ración normal, y pronto.\n\nCuanto más larga sea tu carrera, más se nota.')

reel(112, 'solo-bebes-agua-al-acabar', 'Instantáneos 18', 'caja', respuesta(
     ('Si acabas de entrenar\ny solo bebes agua,\nhaz *esto* en su lugar:', [J(129.2, 5, .7, [580, 620], punch=.12)]),
     ('Hidratos para\n*rellenar*.', [J(96.4, 3, .9, **g)]), ('Proteína para\n*reparar*.', [J(65.0, 3, .9, **g)]), ('Agua y sal para\n*reponer*.', [J(159.2, 3, .9, **g)]),
     ('En *la misma*\ncomida.', [J(162.7, 5, .5, [600, 660], aud='sub', **G)])),
 'Después de un entreno fuerte, el agua sola se queda corta:\n• Hidratos: arroz, pan, patata o fruta.\n• Proteína: huevo, yogur, pollo, pescado o tofu.\n• Agua y algo de sal, sobre todo si has sudado mucho.\n\nFácil y rápido: bocadillo de tortilla y fruta. O yogur con plátano y cereales.\n\nSi vuelves a entrenar ese día o al siguiente, no lo dejes para tarde.')

reel(113, 'el-estomago-se-entrena', 'Instantáneos 19', '', respuesta(
     ('Nadie te dijo que\nel *estómago*\ntambién se entrena:', [J(60.0, 3, .8, 640, punch=.12), J(65.2, 2, .9, **g)]),
     ('Come entrenando lo\nmismo que en carrera.', [J(94.4, 4, .8, **g)]), ('Empieza con\n*poca cantidad*.', [J(126.8, 4, .8, **g)]),
     ('Y llega a competir\n*sin sorpresas*.', [J(162.6, 6, .52, [600, 660], aud='sub', **G)])),
 'Si los geles o el desayuno te sientan mal en carrera, quizá es que nunca los has entrenado.\n\nCómo hacerlo:\n• Usa en los entrenos lo mismo que tomarás el día de la carrera.\n• Empieza con poco y sube semana a semana.\n• Pruébalo a ritmo fuerte, no solo rodando suave.\n• Apunta qué te sienta bien y qué no.\n\nEl estómago se adapta, igual que las piernas.')

reel(114, 'llega-con-el-deposito-lleno', 'Principiantes 3', 'caja', lista('3 pasos para salir\ncon el depósito\n*lleno*:', [J(162.7, 5, .5, [620, 660], **G)], '3 PASOS',
     ['Hidratos el día antes', 'Desayuno conocido', 'Agua a sorbos'], [[J(29.8, 3, .9, **g)], [J(92.4, 3, .7, 640, **g)], [J(125.4, 3, .9, **g)]], [J(158.8, 5, .7, **g)]),
 '1. El día antes: hidratos en todas las comidas, no solo en la cena.\n2. El desayuno: el mismo que en tus entrenos fuertes, con tiempo para digerir.\n3. Agua: a sorbos desde que te levantas.\n\nY nada nuevo ese día. Si quieres cambiar algo, pruébalo antes en un entreno.')

reel(115, 'el-error-del-dia-antes', 'Principiantes 7', '', respuesta(
     ('El error que todo\ncorredor comete\n*el día antes*:', [J(125.0, 5, .75, [600, 640], punch=.12)]),
     ('Comer *menos* porque\nese día no entrena.', [J(31.0, 5, .75, **g)]),
     ('Es el día de *llenar*\nel depósito.', [J(91.5, 5, FRENO, [560, 640], wi=4, **G)]),
     ('No de vaciarlo.', [J(162.7, 5, .5, [600, 660], aud='sub', **G)])),
 'El día antes entrenas poco o nada, y por eso muchos comen menos. Es al revés.\n\nEse día:\n• Hidratos en cada comida: arroz, pasta, pan, patata o fruta.\n• Menos fibra de lo normal si tienes el estómago delicado.\n• Cena pronto y sin experimentos.\n\nNo se trata de atiborrarte. Se trata de no quedarte corto.')

reel(116, '3-errores-en-el-desayuno', 'Consejos 17', 'caja', lista('3 *errores* en el\ndesayuno que pagas\nen carrera:', [J(64.3, 5, .8, [600, 660], punch=.12)], '3 ERRORES',
     ['Mucha fibra', 'Mucha grasa', 'Algo nuevo'], [[S(2.8, 3, .9, **G)], [J(97.0, 3, .9, **g)], [J(127.6, 3, .9, **g)]], [J(162.6, 5, .52, [600, 640], aud='sub', **G)]),
 '1. Mucha fibra: integrales, semillas o legumbres. Buena cualquier día, menos ese.\n2. Mucha grasa: aguacate, frutos secos o bollería. Se digiere lento.\n3. Algo nuevo: el desayuno del hotel no es para probar cosas.\n\nQué sí: pan blanco con miel o mermelada, plátano, arroz con leche. Sencillo y conocido.')

reel(117, 'tu-mochila-para-competir', 'Consejos 5', '', lista('La checklist de tu\n*mochila* para\ncompetir:', [S(.5, 5, .6, [520, 600], punch=.1)], 'MOCHILA',
     ['Agua', 'Hidratos fáciles', 'Algo salado', 'Comida para después'], [[J(30.6, 3, .9, **g)], [J(65.0, 3, .9, **g)], [J(96.5, 3, .9, **g)], [J(127.4, 3, .9, **g)]], [J(162.7, 5, .5, [600, 640], aud='sub', **G)], check=1),
 'Prepárala la noche antes:\n✅ Agua: una botella para ir bebiendo a sorbos.\n✅ Hidratos fáciles: plátano, pan con miel, dátiles o tortitas de arroz.\n✅ Algo salado: pretzels o galletitas, si sudas mucho o hace calor.\n✅ Comida para después: bocadillo de pavo o tortilla y un yogur.\n\nAsí no dependes del bar ni de lo que encuentres allí.')

reel(118, 'la-leccion-de-comer-suficiente', 'Narrativa 9', 'caja', respuesta(
     ('La lección más *dura*\nsobre rendir (no es\nentrenar más):', [J(127.0, 5, .7, [580, 640], punch=.12)]),
     ('Es *comer*\nlo suficiente.', [J(91.5, 5, FRENO, [560, 640], wi=4, **G)]),
     ('Sin energía\nno hay mejora.', [J(96.6, 4, .8, **g)]),
     ('Comer *también*\nes entrenar.', [J(162.6, 6, .52, [600, 660], aud='sub', **G)])),
 'El entreno es el estímulo. La mejora llega después, si le das energía al cuerpo.\n\nPara no quedarte corto:\n• No te saltes comidas los días de entreno fuerte.\n• Hidratos según el día: más cuando entrenas duro, menos cuando descansas.\n• Proteína repartida en todas las comidas.\n\nSi llevas semanas cansado y sin progresar, revisa esto antes de añadir kilómetros.')

reel(119, 'desayunar-con-nervios', 'Narrativa 15', '', respuesta(
     ('Nadie habla de lo\n*difícil* que es\ndesayunar con nervios:', [S(.9, 5, .55, [520, 600], punch=.1)]),
     ('No te lo saltes.', [S(2.6, 3, .8, **G)]), ('Que sea blando\no *líquido*.', [J(64.6, 4, .85, **g)]),
     ('Batido, plátano\no arroz con leche.', [J(92.0, 6, .6, [600, 660], **G)])),
 'Con nervios el estómago se cierra. Es normal. Pero salir sin comer se paga.\n\nTrucos que ayudan:\n• Algo blando o líquido: batido, yogur, plátano o arroz con leche.\n• Pocas cantidades y repartidas, en vez de un desayuno grande.\n• Levántate con tiempo: sin prisas entra mejor.\n• Cena bien la noche antes, por si acaso.\n\nY ensáyalo en un entreno temprano.')

reel(120, 'si-te-vacias-al-final', 'Consejos 10', 'caja', ('BUCLE', lambda cta: [(dict(t='Si siempre te *vacías*\nal final, revisa lo que\ncomes *antes*.', n=3), [J(157.9, 4, .5, [600, 640], punch=.1), J(158.9, 8, .5, [640, 660])]), (dict(t='Si siempre te *vacías*\nal final, revisa lo que\ncomes *antes*.', sigue=1, cta=cta, n=9), [])]),
 'Vaciarse al final no siempre es falta de fondo.\n\nRevisa estas tres cosas:\n• ¿La última comida llevaba hidratos o solo proteína y verdura?\n• ¿Cuántas horas llevabas sin comer?\n• ¿Bebiste algo durante el día?\n\nCambia una cada vez en tus entrenos fuertes y quédate con lo que te funcione.')

# Orden de publicación: alterna formato y letra para que dos seguidos no se parezcan
ORDEN = [101, 110, 116, 103, 112, 115, 114, 105, 108, 113, 102, 109, 117, 104, 111, 106, 119, 118, 107, 120]
# Qué recurso del Protocolo se promete en la 1ª línea de cada descripción
TEMA = {101: 'hidratos', 102: 'geles', 103: 'horario', 104: 'suplementos', 105: 'hidratos', 106: 'horario', 107: 'agua', 108: 'previa', 109: 'horario', 110: 'hidratos',
        111: 'previa', 112: 'proteina', 113: 'geles', 114: 'previa', 115: 'previa', 116: 'horario', 117: 'agua', 118: 'hidratos', 119: 'previa', 120: 'horario'}
if __name__ == '__main__':
    R.sort(key=lambda r: ORDEN.index(r[0]))
    fichas = ['# B101-B120 · 20 reels de nutrición con la carrera de fondo (22/12/2026)', '',
              'Jan: «que sea de nutri como los otros, no que hable del 1000». La carrera es solo la imagen; el texto y la descripción son de nutrición para rendir.',
              'Original 4K60 Dolby Vision, color sin tocar. Texto a la altura de los ojos (centro y=640-670), por encima de la cabeza y dentro de la zona segura. En orden de publicación.', '']
    for pos, (n, rid, pl, est, (fmt, f), cap) in enumerate(R, 1):
        rid = f'B{n}-{rid}'; cta = D if pos % 2 else P; tx, sg = [], []
        if fmt == 'LISTA': cta = 'guárdalo y ' + P if cta == P else 'guárdalo y ' + D
        for t, s in f(cta): tx.append({**({} if 'lista' in t else {'tam': tam(t['t'], est)}), 'n': sum(q['n'] for q in s), **t}); sg += s
        caption = descripcion(TEMA[n], cap)
        gancho = tx[0]['t'].replace('\n', ' ').replace('*', ''); d = sum(q['n'] for q in sg) / 2
        json.dump({'id': rid, 'orden': pos, 'src': SRC, 'cabeza': os.path.join(BASE, 'track_cabeza.json'), 'estilo_texto': est, 'y': 640 if fmt in ('BÁSICO', 'BUCLE') else 670, 'segs': sg, 'textos': tx, 'formato': fmt, 'plantilla': pl, 'cta': cta, 'gancho': gancho, 'caption': caption},
                  open(os.path.join(AQ, rid + '.json'), 'w'), ensure_ascii=False, indent=1)
        fichas += [f'## {pos:02d}. {rid} · {d:g} s', '', f'**Gancho:** {gancho}  ', f'**Prueba:** {fmt} · {pl} · {"caja blanca" if est else "letra limpia"} · CTA «{cta}»', '', '```', caption, '```', '']
        print(f'{pos:02d} {rid} {d:g} s {fmt}')
    open(os.path.join(AQ, 'FICHAS.md'), 'w').write('\n'.join(fichas))
