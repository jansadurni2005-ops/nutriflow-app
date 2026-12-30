"""20 reels (B267-B286). Jan (30/12): «hazme 20 nuevos reels con versiones diferentes, distintos formatos, y los vídeos que sean un poco diferentes, los clips, momentos y todo».
7 formatos que no habíamos probado y clips casi todos sin estrenar (pértiga, disco, jabalina, salto al cajón, cargadas, carrera en grupo, desayuno, pista de día):
  1. Imagen congelada: la acción se para en el aire y se señala el cuerpo.   2. Palabra a palabra: un corte y una palabra cada medio segundo.
  3. Mensajes: te escriben tus piernas, tus músculos o tu hígado.             4. Buscador: lo que la gente teclea, con la respuesta al lado.
  5. Baja un dedo: juego para comentar.   6. Lo que no se ve.                 7. Test: A/B/C con tiempo, o verdadero y falso.
Reglas de siempre: plano entero, color original, texto de nutrición en y 250-1350, nunca encima de la cara, 7-12 s, sin cajas blancas.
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
R = []
def reel(n, rid, formato, ref, gancho, escenas, textos, **k): R.append(dict(n=n, rid=rid, formato=formato, ref=ref, gancho=gancho, escenas=escenas, textos=textos, extra=k))


# ---------- 1. imagen congelada ----------
reel(267, 'congelado-gasolina-del-salto', 'Imagen congelada', CREA, '¿Qué gasolina gasta este salto?',
     [E(6, P('c022', 10.95, .5)), E(9, P('c022', 12.45, 0)), E(4, P('c022', 12.45, .5))],
     [T(0, 4.4, '¿Qué gasolina gasta\neste salto?', 380, 76), MARCO(6, 15), FL(6.4, 15, 590, 690, 540, 960), T(7, 11, 'Fosfocreatina.\nDura unos segundos.', 1080, 74, pop=1),
      T(11, 15, 'La misma que gastas\nen tu sprint final.', 1080, 74), T(15, 19, '3-5 g de creatina al día.', 1130, 72, cta=LEE)])
reel(268, 'congelado-tendon', 'Imagen congelada', DEJE, 'Tu tendón también come.',
     [E(5, P('c080', 22.05)), E(9, P('c080', 24.55, 0)), E(4, P('c080', 24.55))],
     [T(0, 6, 'Tu tendón\ntambién come.', 1190, 92), MARCO(5, 14), FL(5.4, 14, 622, 905, 520, 1090), T(6, 10, '15 g de gelatina\n+ vitamina C', 1200, 80, pop=1),
      T(10, 14, '1 hora antes\nde los saltos', 1200, 80), T(14, 18, 'Colágeno, y luego carga.', 1180, 72, cta=LEE)])
reel(269, 'congelado-dos-horas', 'Imagen congelada', QUE, 'Compites otra vez en 2 horas. ¿Qué comes?',
     [E(2, P('c002', .05)), E(12, P('c002', 1.05, 0)), E(2, P('c002', 1.05))],
     [T(0, 16, 'Compites otra vez\nen 2 horas. ¿Qué comes?', 345, 66), MARCO(2, 14), *[z for k, (ok, t) in enumerate((('no', 'un plato de pasta con carne'), ('si', 'pan blanco con miel'), ('si', 'agua con un poco de sal')))
        for z in (ICO(3 + 2 * k, 14, ok, 180, 515 + 112 * k), T(3 + 2 * k, 14, t, 515 + 112 * k, 52, x=250, w=690, izq=1))],
      T(9.5, 16, 'Empieza a comer\nal acabar.', 1200, 80, cta=LEE)])
reel(270, 'congelado-gel-km-9', 'Imagen congelada', GELES, 'Km 9 de un 10K. ¿Este gel te sirve?',
     [E(5, P('c061', 14.35, .5)), E(10, P('c061', 15.6, 0)), E(4, P('c061', 15.6, .5))],
     [T(0, 6, 'Km 9 de un 10K.\n¿Este gel te sirve?', 390, 78), MARCO(5, 15), FL(6, 15, 655, 1090, 560, 1210), T(6.5, 15, 'En las piernas:\nno llega a tiempo', 1265, 62, pop=1),
      FL(10, 15, 690, 830, 600, 640), T(10.5, 15, 'En la cabeza:\nsí, y al momento', 540, 66, pop=1), T(15, 19, 'Enjuágate y sigue.', 420, 84, cta=LEE)])

# ---------- 2. palabra a palabra ----------
es, tx, p = palabras([(1, 'c077', 9.1, 1, 'Nadie'), (1, 'c055', 4.45, 1, 'falla'), (1, 'c098', 9.0, 1, 'en el'), (2, 'c118', .2, 1, '*km 30.*', 170, 1270), (1, 'c078', 5.3, 1, 'Falla'), (2, 'c043', 20, 1, 'el *viernes*', 130), (3, 'c092', 2.2, 1, 'cenando\n*poco.*', 150)])
reel(271, 'palabras-falla-el-viernes', 'Palabra a palabra', CINCO, 'Nadie falla en el km 30. Falla el viernes, cenando poco.', es + [E(5, P('c008', .6))], tx + [T(p, p + 5, 'Los 2 días de antes,\nhidratos en cada comida.', 1170, 68, cta=LEE)])
es, tx, p = palabras([(2, 'c107', 8.4, 1, 'Tu *propósito*', 116), (1, 'c013', 5.2, 1, '*2027*', 180), (1, 'c080', 23.9, 1, 'no es'), (2, 'c042', 9.0, 1, 'correr más.', 130, 1270), (1, 'c076', 25.9, 1, 'Es'), (1, 'c057', 7.4, 1, 'no hacer', 140), (2, 'c082', 4.5, 1, 'otra serie', 140, 1270), (3, 'c092', .1, 1, 'en *ayunas.*', 140)])
reel(272, 'palabras-proposito-2027', 'Palabra a palabra', DEJE, 'Tu propósito 2027 no es correr más. Es no hacer otra serie en ayunas.', es + [E(5, P('c115', 7.0))], tx + [T(p, p + 5, '1 hora antes:\npan, plátano y miel.', 1170, 74, cta=LEE)])
es, tx, p = palabras([(1, 'c090', 1.6, 1, 'Hay'), (1, 'c053', 10.3, 1, 'runners'), (1, 'c076', 21.2, 1, 'que'), (1, 'c021', 4.1, 1, 'entrenan', 140), (2, 'c109', 5.55, 1, '*6 días*', 170), (1, 'c043', 7, 1, 'y comen', 140), (1, 'c051', 24, 1, 'como si', 140), (1, 'c055', 5.0, 1, 'entrenaran', 128), (3, 'c092', 3.4, 1, '*dos.*', 200)])
reel(273, 'palabras-seis-dias', 'Palabra a palabra', IGUAL, 'Hay runners que entrenan 6 días y comen como si entrenaran dos.', es + [E(5, P('c028', 3.2))], tx + [T(p, p + 5, 'Más km,\nmás plato.', 1160, 92, cta=LEE)])

# ---------- 3. mensajes ----------
reel(274, 'mensajes-tus-piernas', 'Mensajes', MSG, 'Km 15. Te escriben tus piernas: «¿Qué has desayunado?»',
     [E(17, P('c042', 6.1, .88))],
     [T(12, 17, '1 hora antes:\npan, plátano y miel.', 440, 76, cta=LEE)],
     chat={'y': 262, 'de': 'Tus piernas', 'sub': 'km 15', 'col': '#E3202B', 'fin': 12, 'msgs': [[0, '¿Qué has desayunado?'], [2.5, 'Un café', 1], [5, 'Llevamos 15 km con eso.'], [8, 'Nos paramos aquí.']]})
reel(275, 'mensajes-tus-musculos', 'Mensajes', MSG, 'Has acabado de entrenar y te escriben tus músculos: «¿Qué hay de cena?»',
     [E(17, P('c107', 1.6))],
     [T(12, 17, '20 g de proteína\ny un buen plato de arroz.', 1080, 68, cta=LEE)],
     chat={'y': 836, 'de': 'Tus músculos', 'sub': 'después de entrenar', 'col': '#7A3FF2', 'fin': 12, 'msgs': [[0, '¿Qué hay de cena?'], [2.5, 'Un yogur', 1], [5, 'Eso son 5 g de proteína.'], [8, 'Necesito cuatro.']]})
reel(276, 'mensajes-tu-higado', 'Mensajes', MSG, 'Tu hígado, a las 7:30: «Llevo toda la noche dándote gasolina»',
     [E(17, P('c043', 9.2))],
     [T(12, 17, 'El desayuno rellena\nlo que gastas durmiendo.', 1080, 66, cta=LEE)],
     chat={'y': 806, 'de': 'Tu hígado', 'sub': '7:30', 'col': '#0E8F6E', 'fin': 12, 'msgs': [[0, 'Toda la noche currando.'], [2.5, 'Voy al 60 %.'], [5, 'Pan, dátiles y café', 1], [8, 'Te quiero.']]})

# ---------- 4. buscador ----------
reel(277, 'buscador-cuanto-esperar', 'Buscador', QUE, 'Correr después de comer: cuánto esperar',
     [E(5, P('c013', .1)), E(2, P('c115', .1)), E(2, P('c051', 23.7)), E(2, P('c028', .4)), E(2, P('c095', .3)), E(5, P('c098', 8.2))],
     [T(13, 18, 'Cuanta más grasa,\nmás esperas.', 440, 80, cta=LEE)],
     busca={'y': 262, 'q': 'correr después de comer', 'ya': 6, 'fin': 13, 'sug': 4, 'filas': [[5, 'un plátano', '30 min'], [7, 'pan con miel', '1 h'], [9, 'ñoquis con carne', '3 h'], [11, 'huevos fritos', '3 h']]})
reel(278, 'buscador-resaca', 'Buscador', QUE, 'Correr con resaca el 1 de enero',
     [E(17, P('c117', .1, .85))],
     [T(12, 17, 'Hoy rellena.\nMañana corres.', 560, 90, cta=LEE)],
     busca={'y': 330, 'q': 'correr con resaca', 'ya': 6, 'fin': 12, 'sug': 3.5, 'filas': [[5, '¿hago series?', 'hoy no'], [7, '¿qué bebo?', 'agua y sal'], [9, '¿qué como?', 'pan y huevos']]})
reel(279, 'buscador-geles-media', 'Buscador', GELES, 'Geles para media maratón: cuántos según tu tiempo',
     [E(17, P('c061', 10.0, .5))],
     [T(12, 17, 'El primero,\nen el minuto 30.', 450, 84, cta=LEE)],
     busca={'y': 262, 'q': 'geles media maratón', 'ya': 5, 'fin': 12, 'sug': 3.5, 'filas': [[5, 'si tardas 1 h 30', '2 geles'], [7, 'si tardas 2 h', '3 geles'], [9, 'si pasas de 2 h', '4 geles']]})

# ---------- 5. baja un dedo ----------
def dedos(frases, y, ymano, cada=3):
    return ([T(0, cada, 'Baja un dedo si…', y, 92)] + [T(cada * (k + 1), cada * (k + 2), t, y, 68) for k, t in enumerate(frases)],
            {'x': 540, 'y': ymano, 'ini': 0, 'fin': cada * 6, 'baja': [cada * (k + 1) + 1.6 for k in range(5)]})
tx, m = dedos(['sales a entrenar\nsolo con un café', 'cenas ensalada antes\nde la tirada larga', 'te hundes\nen la última serie', 'tu primer gel es\nen el km 15', 'te despiertas de noche\ncon hambre'], 345, 610)
reel(280, 'baja-un-dedo-comes-poco', 'Baja un dedo', DEDO, 'Baja un dedo si… (señales de que comes poco)', [E(23, P('c077', .1))], tx + [T(18, 23, '¿Cuántos te quedan?', 1190, 80, cta=LEE)], mano=m)
tx, m = dedos(['estrenaste un gel\nel día de la carrera', 'guardas medio gel\npegado en el bolsillo', 'cenas dos veces\ntras la tirada larga', 'conoces todos\nlos baños de tu ruta', 'llevas gominolas\n«por si acaso»'], 345, 610)
reel(281, 'baja-un-dedo-runner', 'Baja un dedo', DEDO, 'Baja un dedo si… (edición runner)', [E(18, P('c021', .2, .665)), E(5, P('c078', 4.4))], tx + [T(18, 23, '¿Cuántos te quedan?', 420, 80, cta=LEE)], mano=m)

# ---------- 6. lo que no se ve ----------
def nose(items, p):
    es, tx = [], []
    for n, cid, a, v, t in items: es.append(E(n, P(cid, a, v))); tx.append(T(p, p + n, t, 1250, 78, pop=1)); p += n
    return es, tx, p
es, tx, p = nose([(2, 'c043', 14.2, 1, 'el desayuno'), (2, 'c102', 13.2, 1, 'la tostada de antes'), (2, 'c106', 4.6, 1, 'la merienda'), (2, 'c071', 13, 1, 'el bol de después'), (2, 'c008', 3.6, 1, 'la cena')], 5)
reel(282, 'lo-que-no-ven', 'Lo que no se ve', SUERTE, 'Lo que la gente ve. Lo que no ve.', [E(5, P('c109', 4.75))] + es + [E(5, P('c055', 3.7))],
     [T(0, 5, 'Lo que la gente ve:', 1180, 80), T(5, 15, 'Lo que no ve:', 1140, 54)] + tx + [T(p, p + 5, 'Entrenas 1 vez.\nComes 5.', 400, 84, cta=LEE)])
es, tx, p = nose([(2, 'c028', 5.0, 1, 'la cena de ayer'), (2, 'c102', 34.4, 1, 'el pan de las 7:30'), (2, 'c091', 1.6, 1, 'el café de antes'), (2, 'c094', 1.5, 1, 'todo el sudor'), (2, 'c060', 1.5, 1, 'el bol de después')], 5)
reel(283, 'lo-que-no-sale-en-strava', 'Lo que no se ve', SUERTE, 'Lo que sale en tu Strava. Lo que no sale.', [E(5, P('c061', 20.9, .9))] + es + [E(5, P('c108', 14))],
     [T(0, 5, 'Lo que sale\nen tu Strava:', 400, 88), T(5, 15, 'Lo que no sale:', 1140, 54)] + tx + [T(p, p + 5, 'Mismos km.\nDistinto plato.', 400, 88, cta=LEE)])

# ---------- 7. test ----------
S3 = (('El café te deshidrata', 0), ('El plátano quita\nlos calambres', 0), ('El estómago\nse entrena', 1))
reel(284, 'verdadero-o-falso', 'Test', CINCO, '¿Verdadero o falso? Edición runner', [E(22, P('c076', 20.6))],
     [T(0, 3, '¿Verdadero o falso?', 1130, 84)] + [z for k, (t, ok) in enumerate(S3) for z in (T(3 + 5 * k, 8 + 5 * k, t, 1080, 76), SELLO(5.5 + 5 * k, 8 + 5 * k, ok, 1248))] + [T(18, 22, '¿Cuántas has acertado?', 1170, 72, cta=LEE)])
reel(285, 'test-con-que-lo-bajas', 'Test', GELES, 'Te tomas un gel. ¿Con qué lo bajas?', [E(17, P('c082', .1))],
     [T(0, 12, 'Te tomas un gel.\n¿Con qué lo bajas?', 350, 72), T(12, 17, 'Con isotónica es\ndemasiado azúcar de golpe.', 450, 66, cta=LEE)],
     quiz={'y': 460, 'ini': 1, 'fin': 12, 'rev': 8, 'ok': 0, 'ops': [[1, 'A', 'agua'], [2, 'B', 'isotónica'], [3, 'C', 'nada, a pelo']]})
reel(286, 'test-cual-mas-hidratos', 'Test', IGUAL, '¿Cuál lleva más hidratos?', [E(14, P('c055', .15))],
     [T(0, 14, '¿Cuál lleva\nmás hidratos?', 400, 88), T(11, 14, LEE, 1290, 58)],
     quiz={'y': 860, 'ini': .5, 'fin': 14, 'rev': 9.7, 'ok': 2, 'ops': [[.5, 'A', '1 gel', '25 g'], [1.5, 'B', '1 plátano', '25 g'], [2.5, 'C', '2 dátiles grandes', '36 g']]})

ORDEN = [int(x) for x in os.environ.get('ORDEN', '').split(',') if x] or [278, 267, 274, 272, 284, 282, 280, 277, 270, 276, 271, 285, 283, 281, 279, 268, 275, 273, 286, 269]  # el de la resaca, el 1 de enero; en cada tanda, un reel de cada formato
if __name__ == '__main__':
    F = ['# 20 reels en 7 formatos nuevos (B267-B286), en orden de subida\n', 'Imagen congelada, palabra a palabra, mensajes, buscador, baja un dedo, lo que no se ve y test. Clips casi todos sin estrenar. Plano entero, color original, sin sonido: pon tú la canción.\n']
    assert sorted(ORDEN) == sorted(q['n'] for q in R)
    for o, q in enumerate(sorted(R, key=lambda q: ORDEN.index(q['n'])), 1):
        rid = f"B{q['n']}-{q['rid']}"; n = sum(e['n'] for e in q['escenas']); assert 13 <= n <= 24 and max(t['fin'] for t in q['textos']) <= n, rid
        ok = f"B{q['n']}" in LECCIONES; cap = clase(rid) if ok else ''; assert ok or os.environ.get('BORRADOR'), rid
        json.dump({'id': rid, 'orden': o, 'formato': q['formato'], 'referencia': q['ref'], 'gancho': q['gancho'], 'fuente': fuente(rid) if ok else '', 'escenas': q['escenas'], 'textos': q['textos'], **q['extra'], 'caption': cap},
                  open(os.path.join(AQ, rid + '.json'), 'w'), ensure_ascii=False, indent=1)
        F.append(f"## {o}. {q['gancho']}\n- **{rid}** · {q['formato']} · {n / 2:g} s\n- Sale de: {q['ref']}\n- Clips: {', '.join(dict.fromkeys(p['clip'] for e in q['escenas'] for p in e['paneles']))}\n\n```\n{cap}\n```\n")
    open(os.path.join(AQ, 'FICHAS.md'), 'w').write('\n'.join(F)); print(len(R), 'planes')
