"""20 reels con texto a partir de la carrera de 1000 m (E01-E20): genera los planes JSON y FICHAS.md.
Retención: gancho completo en el fotograma 0, texto siempre a la misma altura (centro y=670), una idea por tarjeta, corte cada 1-3 s,
bucle abierto en el gancho que se cierra al cruzar la meta. Uso: python3 generar.py <original.MOV>"""
import json, os, sys
AQ = os.path.dirname(os.path.abspath(__file__)); SRC = sys.argv[1]; BASE = os.path.join(os.path.dirname(AQ), 'carrera1000')
SAL = [[.3, 489, 715, 195], [.9, 518, 732, 195], [1.3, 500, 741, 190], [1.7, 489, 763, 180], [2.1, 497, 778, 170], [2.9, 497, 785, 165], [3.1, 497, 785, 165],
       [3.3, 515, 757, 170], [3.6, 530, 733, 160], [4.2, 572, 707, 150], [4.8, 578, 713, 135], [5.6, 527, 668, 130]]
FIN = [[185.0, 520, 672, 190], [186.4, 530, 678, 218], [187.0, 530, 678, 218]]
D = 'lee la descripción'; P = 'comenta PROTOCOLO'
FRENO = [[0, 1.4], [.3, .5], [1, .5]]  # llega rápido y cae a cámara lenta


def J(a, n, v=1, al=620, **k): return {'a': a, 'n': n, 'v': v, 'cab': 935, 'alto': al, 'ax': .46, **k}
def S(a, n, v=1, al=540, **k): return {'a': a, 'n': n, 'v': v, 'cab': 950, 'alto': al, 'ax': .5, 'xyh': SAL, **k}
def F(a, n, v=1, al=560, **k): return {'a': a, 'n': n, 'v': v, 'cab': 950, 'alto': al, 'ax': .5, 'xyh': FIN, **k}
def V(n): return {'pill': f'VUELTA {n}', 'vuelta': n}
G = dict(hit=1, punch=.16, shake=16)      # golpe fuerte
g = dict(hit=.55, punch=.12)              # golpe suave en cada corte


def tam(t, est):
    """Cuanto más corta la frase, más grande (se lee de un golpe)."""
    li = [len(q) for q in t.replace('*', '').split('\n')]
    if len(li) == 1: b = 128 if li[0] <= 10 else 106 if li[0] <= 17 else 88
    elif len(li) == 2: b = 100 if max(li) <= 15 else 92
    else: b = 86
    return round(b * (.9 if est else 1))


# Orden de publicación: alterna formato, letra y CTA para que dos seguidos no se parezcan
ORDEN = [1, 11, 19, 7, 4, 12, 5, 2, 15, 18, 9, 13, 3, 8, 6, 16, 17, 14, 20, 10]
R = []
def reel(rid, plantilla, estilo, escenas, cap, **k): R.append((rid, plantilla, estilo, escenas, cap, k))


reel('E01-iba-segundo', 'Instantáneos 7', '', [
    (dict(t='Iba segundo.\nHasta que hice\n*esto*.'), [J(64.3, 3, .9, [600, 660], punch=.12), J(61.4, 2, .9, 640, **g)]),
    (dict(t='Cambiar el ritmo\n*aquí*.', **V(3)), [J(91.4, 5, FRENO, [540, 640], wi=4, **G)]),
    (dict(t='Y no mirar\natrás.', **V(4)), [J(129.3, 4, .8, **g)]),
    (dict(t='De segundo\na *primero*.', cta=D, **V(5)), [J(162.5, 6, .55, [600, 660], aud='sub', **G)])],
 'Las dos primeras vueltas iba segundo. En la tercera cambié el ritmo y ya no me cogieron.\n\nPara poder cambiar a mitad de carrera hay que llegar con gasolina:\n• Hidratos en la última comida, algo que ya hayas probado.\n• Bebe a sorbos durante la mañana.\n• Las primeras vueltas, tranquilo: el ritmo se guarda.')

reel('E02-cinco-ordenes', 'Instantáneos 14', 'caja', [
    (dict(t='Todo el mundo\ncomplica un 1000.\nSon *5 órdenes*:'), [S(2.3, 3, .6), S(3.2, 3, .75, [540, 600])]),
    (dict(t='Colócate.', **V(1)), [J(30.6, 3, 1, **g)]), (dict(t='Espera.', **V(2)), [J(64.7, 3, 1, **g)]),
    (dict(t='Ataca.', **V(3)), [J(91.9, 3, .8, 660, **G)]), (dict(t='Aguanta.', **V(4)), [J(127.0, 3, 1, **g)]),
    (dict(t='No mires atrás.', **V(5)), [J(159.9, 3, .95, **g)]), (dict(t='*Y ya está.*', cta=P), [J(162.7, 5, .5, [600, 660], aud='sub', **G)])],
 'Un 1000 son 5 vueltas y 5 órdenes:\n1. Colócate.\n2. Espera.\n3. Ataca.\n4. Aguanta.\n5. No mires atrás.\n\nLa 3 y la 4 solo salen si llegas con energía. Eso empieza en el plato de antes, no en la línea de salida.')

reel('E03-es-ajedrez', 'Narrativa 3', '', [
    (dict(t='Creías que un 1000\nera correr a tope.\nEs *ajedrez*.'), [J(65.0, 3, .8, [600, 660], punch=.12), J(60.0, 3, .7, 640, **g)]),
    (dict(t='Abres.', **V(1)), [J(29.6, 3, 1, **g)]), (dict(t='Esperas.', **V(2)), [J(61.5, 3, .7, **g)]),
    (dict(t='Mueves ficha.', **V(3)), [J(92.4, 4, .6, [600, 660], **G)]), (dict(t='Jaque.', **V(4)), [J(125.3, 3, 1, **g)]),
    (dict(t='*Jaque mate.*', cta=D, **V(5)), [J(162.6, 6, .5, [600, 660], aud='sub', **G)])],
 'Salir a tope es fácil. Lo difícil es saber cuándo moverte.\n\n• Vueltas 1 y 2: gasta lo mínimo.\n• Vuelta 3: cambia el ritmo de golpe.\n• Vueltas 4 y 5: aguanta.\n\nY para tener esa ficha en la vuelta 3, llega con las reservas llenas: hidratos en la última comida y nada nuevo ese día.')

reel('E04-la-mentira', 'Narrativa 20', '', [
    (dict(t='La *mentira* que\nte dices cuando\nquieres rendirte:'), [J(123.6, 5, .8, [500, 620], punch=.12)]),
    (dict(t='«Solo una\nvuelta más»', **V(3)), [J(96.4, 3, .9, **g)]), (dict(t='«Solo una\nvuelta más»', sigue=1, **V(4)), [J(127.6, 3, .9, **g)]),
    (dict(t='«Solo una\nvuelta más»', sigue=1, **V(5)), [J(159.3, 3, .9, **g)]),
    (dict(t='Hasta que\nes *verdad*.', cta=P), [J(162.5, 6, .55, [600, 660], aud='sub', **G)])],
 'No pienses en lo que queda. Piensa en la siguiente vuelta.\n\nFunciona en un 1000, en una tirada larga y en las series:\n• Divide el esfuerzo en trozos pequeños.\n• Cumple solo el que toca.\n• Repite.\n\nY llega con energía: con el depósito vacío, la cabeza se rinde antes.')

reel('E05-lo-solo-que-vas', 'Narrativa 15', '', [
    (dict(t='Nadie habla de\nlo *solo* que vas\ncuando vas primero.'), [J(122.7, 5, .8, [360, 600], punch=.12)]),
    (dict(t='Nadie a quien\nseguir.', **V(4)), [J(125.9, 4, .7, **g)]), (dict(t='Nadie que te\nmarque el ritmo.', sigue=0, **V(4)), [J(129.4, 4, .8, **g)]),
    (dict(t='Solo tú\ny el *crono*.', **V(5)), [J(158.4, 3, .9, **g)]), (dict(t='{crono}', tam=150, sigue=1, **V(5)), [J(162.2, 5, .62, [600, 640], aud='sub', **g)]),
    (dict(t='{crono}', tam=150, sigue=1, cta=D, pill='1000 M'), [J(163.75, 4, .55, [560, 480], **G)])],
 'Cuando vas segundo, sigues. Cuando vas primero, decides tú.\n\nAhí no te salva el rival, te salva lo que has entrenado:\n• Conocer tu ritmo de memoria.\n• Haber hecho series solo.\n• Llegar comido y descansado.\n\n1000 m en 2:41. Y desde la tercera vuelta, tirando solo.')

reel('E06-el-1000-del-heptatlon', 'Instantáneos 19', '', [
    (dict(t='Nadie me dijo que\nel 1000 del heptatlón\nera así de *difícil*.'), [S(.4, 4, .6, [500, 560]), S(1.7, 3, .5, 600, **g)]),
    (dict(t='6 pruebas\nen las piernas.', **V(1)), [J(30.2, 4, .8, **g)]), (dict(t='Aquí ya no tiran\nlas piernas.', **V(4)), [J(126.6, 5, .7, **g)]),
    (dict(t='Tira lo que\nhas *comido*.', cta=P, **V(5)), [J(159.4, 2, 1, **g), J(162.8, 5, .5, [600, 660], aud='sub', **G)])],
 'El 1000 es la última prueba del heptatlón. Llegas con seis pruebas encima.\n\nLo que hagas entre prueba y prueba decide cómo llegas:\n• Hidratos fáciles de digerir en los descansos.\n• Agua a sorbos, sin esperar a la sed.\n• Nada que no hayas probado entrenando.')

reel('E07-la-verdad-sobre-ganar', 'Instantáneos 3', 'caja', [
    (dict(t='La *verdad* que nadie\nte cuenta sobre\nganar un 1000:'), [J(162.8, 5, .5, [620, 660], **G)]),
    (dict(t='No siempre gana\nquien sale primero.', **V(1)), [J(30.9, 5, .7, **g)]),
    (dict(t='Gana quien llega\n*con energía* aquí.', **V(3)), [J(91.4, 6, FRENO, [540, 640], wi=4, **G)]),
    (dict(t='Y la energía\nse come *antes*.', cta=D), [J(96.9, 5, .6, **g)])],
 'En este 1000 fui dos vueltas segundo. La carrera se decidió en la tercera.\n\nPara tener energía ahí:\n• Última comida con hidratos y poca grasa o fibra.\n• Con tiempo para digerirla.\n• Bebe durante la mañana, no todo de golpe.\n• Pruébalo antes en un entreno fuerte.')

reel('E08-el-mito-del-sprint', 'Instantáneos 17', 'caja', [
    (dict(t='El mito del *sprint*\n*final* que te hace\nperder carreras.'), [J(158.5, 5, .85, [600, 660], punch=.12)]),
    (dict(t='No se gana aquí.', pill='ÚLTIMA RECTA'), [J(162.2, 4, .6, **g)]),
    (dict(t='Se gana *aquí*.', **V(3)), [J(91.3, 6, FRENO, [540, 640], wi=4, **G)]),
    (dict(t='Donde más cuesta\ncambiar el ritmo.', cta=P, **V(3)), [J(95.2, 3, .8, **g), J(97.6, 3, .7, **g)])],
 'Esperar al sprint es jugársela a una carta.\n\nEn este 1000 el hueco se abrió en la vuelta 3. En la última recta ya estaba hecho.\n\nEntrénalo así: en tus series, cambia el ritmo a mitad de la repetición, no en los últimos metros. Y hazlo comido: sin energía no hay cambio.')

reel('E09-primero-en-la-vuelta-1', 'Instantáneos 8', '', [
    (dict(t='Ojalá alguien me\nhubiera dicho esto\nantes de *competir*:'), [S(1.1, 5, .55, [520, 600], punch=.1)]),
    (dict(t='Ir primero en la\nvuelta 1 no sirve\nde *nada*.', **V(1)), [S(2.8, 2, 1, **G), J(30.0, 4, .8, **g)]),
    (dict(t='Ir primero\nen la 5, *sí*.', cta=D, **V(5)), [J(159.2, 2, 1.1, **g), J(162.6, 5, .52, [600, 660], aud='sub', **G)])],
 'La vuelta 1 no se gana: se sobrevive.\n\n• Sal controlado, aunque te sientas volando.\n• Busca sitio y ahorra.\n• Guarda el cambio para cuando los demás empiecen a sufrir.\n\nLas piernas frescas del principio engañan. La energía que ahorras y la que has comido es lo que te lleva al final.')

reel('E10-la-leccion-mas-dura', 'Narrativa 9', 'caja', [
    (dict(t='La lección más *dura*\nde competir (no es\nlo que crees):'), [J(66.0, 2, .7, [600, 640], punch=.12), F(185.1, 4, .6, **g)]),
    (dict(t='No es perder.', **V(2)), [J(64.6, 3, .8, **g)]), (dict(t='Es llegar aquí\n*vacío*.', **V(4)), [J(127.0, 5, .6, [580, 640], **G)]),
    (dict(t='Y eso se decide\n*antes de salir*.', cta=P), [S(.4, 6, .65, [520, 600], aud='sub', **g)])],
 'Puedes entrenar meses y quedarte sin gasolina a mitad de carrera.\n\nLo que pasa en la vuelta 4 se prepara antes:\n• El día anterior, no te saltes los hidratos.\n• La última comida, probada y con tiempo.\n• Llega hidratado a la línea.\n\nEntrenar es la mitad. La otra mitad es llegar con energía para demostrarlo.')

reel('E11-los-3-pasos', 'Principiantes 3', 'caja', [
    (dict(t='Los *3 pasos*\ncon los que gané\neste 1000:'), [J(162.7, 5, .5, [620, 660], **G)]),
    *[(dict(lista=['Esconderme', 'Atacar', 'No mirar atrás'], vis=i + 1, tam=64, y=640, pill='3 PASOS', **({'cta': 'guárdalo y ' + P} if i == 3 else {})), s) for i, s in enumerate([
        [J(30.6, 2, 1, **g), J(64.7, 2, 1, **g)], [J(91.8, 4, .7, 660, **G)], [J(129.3, 4, .9, **g)]])],
    (dict(lista=['Esconderme', 'Atacar', 'No mirar atrás'], vis=3, tam=64, y=640, pill='3 PASOS', cta='guárdalo y ' + P, sigue=1), [J(159.2, 5, .7, **g)])],
 'Los 3 pasos:\n1. Esconderme: dos vueltas segundo, gastando lo mínimo.\n2. Atacar: cambio de ritmo en la tercera, de golpe.\n3. No mirar atrás: a partir de ahí, solo mi ritmo.\n\nY el paso 0, el que no se ve: llegar bien comido y descansado.')

reel('E12-tres-errores', 'Consejos 17', 'caja', [
    (dict(t='3 *errores* que hacen\nque un 1000 duela\nmás de la cuenta:'), [J(123.5, 6, .7, [500, 620], punch=.12)]),
    *[(dict(lista=['Salir a tope', 'Llegar sin gasolina', 'Frenar en la línea'], vis=i + 1, tam=64, y=640, pill='3 ERRORES'), s) for i, s in enumerate([
        [S(2.7, 4, .7, **G)], [J(126.8, 4, .7, **g)], [J(162.6, 5, .5, [600, 640], aud='sub', **G)]])],
    (dict(lista=['Salir a tope', 'Llegar sin gasolina', 'Frenar en la línea'], vis=3, tam=64, y=640, pill='3 ERRORES', cta=D, sigue=1), [J(163.9, 3, .7, 520, punch=.1)])],
 '1. Salir a tope: los primeros 200 m se pagan en la vuelta 4.\n2. Llegar sin gasolina: última comida con hidratos, probada y con tiempo.\n3. Frenar en la línea: corre hasta pasarla, no hasta verla.\n\nUn 1000 va a doler igual. Que no duela por algo que podías evitar.')

reel('E13-la-checklist', 'Consejos 5', 'caja', [
    (dict(t='La checklist\nantes de *competir*:'), [J(92.2, 4, .6, [600, 640], punch=.12)]),
    *[(dict(lista=['Desayuno ya probado', 'Comida con hidratos', 'Agua a sorbos', 'Calentar de verdad'], vis=i + 1, tam=56, y=632, check=1, pill='ANTES DE SALIR'), s) for i, s in enumerate([
        [S(.35, 3, .5, 520, **g)], [S(1.1, 3, .45, 560, **g)], [S(1.75, 3, .45, 600, **g)], [S(2.4, 3, .6, 560, **G)]])],
    (dict(lista=['Desayuno ya probado', 'Comida con hidratos', 'Agua a sorbos', 'Calentar de verdad'], vis=4, tam=56, y=632, check=1, pill='ANTES DE SALIR', cta='guárdala y ' + P, sigue=1), [S(3.3, 4, .7, [540, 600])])],
 'Guárdala y repásala el día de tu carrera:\n✅ Desayuno ya probado en entrenos.\n✅ Última comida con hidratos, con tiempo para digerir.\n✅ Agua a sorbos, no todo de golpe.\n✅ Calentar de verdad: que la salida no sea tu primer esfuerzo.\n\nNada nuevo ese día.')

reel('E14-el-error-de-principiante', 'Principiantes 7', 'caja', [
    (dict(t='El error de todo\n*principiante* el día\nde su carrera:'), [S(2.6, 5, .65, [540, 600], punch=.12)]),
    (dict(t='Estrenar cosas.', **V(1)), [J(30.4, 3, 1, **g)]), (dict(t='Ni desayuno nuevo.', **V(2)), [J(65.0, 2, 1, **g)]),
    (dict(t='Ni gel nuevo.', **V(3)), [J(96.6, 2, 1, **g)]), (dict(t='Ni zapatillas nuevas.', **V(4)), [J(127.9, 2, 1, **g)]),
    (dict(t='Si no lo has probado\nentrenando, *no toca*.', cta=D, **V(5)), [J(162.5, 6, .55, [600, 660], aud='sub', **G)])],
 'El día de la carrera no se prueba nada:\n• Desayuno: el de tus entrenos fuertes.\n• Gel: solo si ya sabes cómo te sienta.\n• Zapatillas: ya rodadas.\n\nElige un entreno duro de esta semana y ensaya tu día de carrera entero, desayuno incluido.')

reel('E15-por-que-te-hundes', 'Instantáneos 10', '', [
    (dict(t='Por qué *te hundes*\nal final (y cómo\narreglarlo):'), [J(125.0, 5, .7, [600, 640], punch=.12)]),
    (dict(t='A veces no son\nlas piernas.', **V(4)), [J(127.3, 4, .65, **g)]),
    (dict(t='Es lo que *no* comiste\nantes de salir.'), [S(.5, 6, .6, [520, 600], aud='sub', **g)]),
    (dict(t='Come para la\n*última vuelta*.', cta=P, **V(5)), [J(159.4, 2, 1, **g), J(162.8, 5, .5, [600, 660], **G)])],
 'Si siempre te hundes al final, revisa dos cosas:\n\n1. El ritmo de salida. Si la primera parte es la más rápida, el final lo pagas.\n2. Lo que comes antes. En esfuerzos intensos tiras sobre todo de hidratos: si llegas con poco, se nota al final.\n\nPrueba esto: última comida con hidratos y con tiempo para digerir. Primero en un entreno.')

reel('E16-si-acabas-muerto', 'Instantáneos 18', 'caja', [
    (dict(t='Si acabas las series\nmuerto, haz *esto*\nen su lugar:'), [J(95.4, 5, .7, [600, 660], punch=.12)]),
    (dict(t='Empieza más lento\nde lo que te apetece.', **V(1)), [J(29.6, 3, .8, **g), J(31.9, 3, .7, **g)]),
    (dict(t='Y acaba más rápido\nde lo que empezaste.', **V(4)), [J(126.7, 6, .6, [580, 640], **G)]),
    (dict(t='Y acaba más rápido\nde lo que empezaste.', cta=D, sigue=1, **V(5)), [J(159.4, 5, .7, **g)])],
 'En tus próximas series:\n• La primera repetición tiene que parecerte fácil.\n• Las del medio, iguales.\n• La última, la mejor.\n\nSi la última es la peor, saliste rápido o llegaste sin energía. Come algo con hidratos antes de la sesión y compara.')

reel('E17-sales-demasiado-rapido', 'Instantáneos 6', '', [
    (dict(t='Probablemente sales\n*demasiado rápido*\n(y ni te enteras).'), [S(2.5, 6, .65, [540, 600], punch=.12, hit=1)]),
    (dict(t='En la vuelta 1\ntodos van bien.', **V(1)), [J(30.0, 5, .8, **g)]),
    (dict(t='La factura llega\nen la *4*.', **V(4)), [J(126.3, 6, .6, [580, 640], **G)]),
    (dict(t='La factura llega\nen la *4*.', cta=P, sigue=1, **V(4)), [J(129.6, 4, .8, **g)])],
 'Al salir te sientes fresco y el cuerpo te engaña.\n\nPara no pagarlo después:\n• Decide tu ritmo antes de salir, no en la línea.\n• Los primeros metros, un punto por debajo de lo que te pide el cuerpo.\n• Guarda para la segunda mitad.\n\nY llega con las reservas llenas: el ritmo se aguanta con energía.')

reel('E18-adivina-mi-tiempo', 'Instantáneos 2 (adaptado: reto)', 'caja', [
    (dict(t='Si corres, intenta\n*adivinar* mi tiempo:', pill='1000 METROS'), [J(64.3, 5, .8, [600, 660], punch=.12)]),
    (dict(t='Di un número *ya*.', pill='1000 METROS'), [J(92.0, 3, .7, 640, **g)]),
    (dict(t='?m ??s', tam=150, **V(3)), [J(96.6, 2, 1, **g)]), (dict(t='?m ??s', tam=150, sigue=1, **V(4)), [J(127.6, 2, 1, **g)]), (dict(t='?m ??s', tam=150, sigue=1, **V(5)), [J(159.3, 2, 1, **g), J(162.55, 4, .6, [600, 640], aud='sub', **g)]),
    (dict(t='2m 41s', tam=150, pill='MI TIEMPO', cta='¿cuánto te has ido?'), [J(163.75, 6, .45, [600, 480], **G)])],
 '¿Cuánto habías dicho? Ponlo en los comentarios antes de leer más.\n\n1000 m en pista cubierta, última prueba del heptatlón: 2:41.\n\nPara llegar con energía a la última prueba:\n• Hidratos fáciles de digerir en los descansos.\n• Agua a sorbos.\n• Nada nuevo ese día.')

reel('E19-mira-al-de-rojo', 'Narrativa 14', '', [
    (dict(t='Así se ve de verdad\n*ganar* un 1000.\nMira al de rojo.'), [S(2.5, 6, .65, [540, 600], punch=.12, hit=1)]),
    *[(dict(t=q, tam=190, **V(i + 1)), [J(a, 3, .9, **(G if i == 2 else g))]) for i, (q, a) in enumerate([('2.º', 31.2), ('2.º', 64.8), ('1.º', 96.5), ('1.º', 127.8), ('1.º', 159.5)])],
    (dict(t='1.º', tam=190, sigue=1, cta=P, pill='META'), [J(162.7, 5, .5, [600, 640], aud='sub', **G)])],
 'Vuelta 1: segundo.\nVuelta 2: segundo.\nVuelta 3: primero. Y hasta el final.\n\nGanar no es ir delante todo el rato. Es saber guardar y tener con qué atacar cuando toca.\n\nEse «con qué» se entrena y se come.')

reel('E20-tip-infravalorado', 'Instantáneos 16', '', [
    (dict(t='Este tip *infravalorado*\ncambia tus\núltimos metros.'), [J(157.9, 4, .5, [600, 640], punch=.1)]),
    (dict(t='Este tip *infravalorado*\ncambia tus\núltimos metros.', sigue=1, cta=D), [J(158.9, 8, .5, [640, 660])])],
 'El tip: come pensando en el final, no en la salida.\n\nAl principio vas bien con cualquier cosa. En los últimos metros se nota quién llegó con energía.\n\n• Última comida: hidratos fáciles de digerir.\n• Con tiempo para hacer la digestión.\n• Ensáyalo en tu próximo entreno fuerte y fíjate en la última serie.')


if __name__ == '__main__':
    fichas = ['# 20 reels de la carrera con texto (22/12/2026)', '',
              'Original 4K60 Dolby Vision, color sin tocar. Texto centrado a y=670 (altura de los ojos), siempre por encima de la cabeza de Jan y dentro de y 250-1350 / 820 px.',
              'Datos: 2:41.29 (marcador), última prueba del heptatlón, 2.º en las vueltas 1-2 y 1.º desde la 3 (vídeo). Música: tendencia de ~120 BPM.', 'Están en el orden en que conviene publicarlos.', '',
              'Prueba A/B: letra limpia blanca (10) frente a caja blanca estilo Instagram (10) · «lee la descripción» frente a «comenta PROTOCOLO».', '']
    for f in os.listdir(AQ):
        if f.endswith('.json') and f[:-5] not in [r[0] for r in R]: os.remove(os.path.join(AQ, f))
    R.sort(key=lambda r: ORDEN.index(int(r[0][1:3])))
    for pos, (rid, pl, est, esc, cap, k) in enumerate(R, 1):
        tx, sg = [], []
        for t, s in esc:
            n = sum(q['n'] for q in s); tx.append({'n': n, **({} if 'lista' in t else {'tam': tam(t['t'], est)}), **t}); sg += s
        cta = next(t['cta'] for t in reversed(tx) if t.get('cta'))
        caption = 'Comenta PROTOCOLO y te envío GRATIS mi biblioteca de nutrición para corredores 👇\n\n' + cap + '\n\n👇 Solo escribe PROTOCOLO y te lo mando por DM.\n\n#running #atletismo #nutriciondeportiva'
        json.dump({'id': rid, 'src': SRC, 'cabeza': os.path.join(BASE, 'track_cabeza.json'), 'estilo_texto': est, 'y': 670, 'segs': sg, 'textos': tx,
                   'datos': {'t0': 2.46, 'pasos': [35.4, 68.95, 100.68, 131.72, 163.75], 'vuelta_m': 200, 'tiempo': 161.29}, 'orden': pos, 'plantilla': pl, 'caption': caption},
                  open(os.path.join(AQ, rid + '.tmp'), 'w'), ensure_ascii=False, indent=1)
        os.replace(os.path.join(AQ, rid + '.tmp'), os.path.join(AQ, rid + '.json'))
        d = sum(q['n'] for q in sg) / 2; gancho = tx[0]['t'].replace('\n', ' ').replace('*', '')
        fichas += [f'## {pos:02d}. {rid} · {d:g} s', '', f'**Gancho:** {gancho}  ', f'**Prueba:** {pl} · {"caja blanca" if est else "letra limpia"} · CTA «{cta}»', '', '```', caption, '```', '']
        print(rid, f'{d:g} s', len(sg), 'planos')
    open(os.path.join(AQ, 'FICHAS.md'), 'w').write('\n'.join(fichas))
