"""Descripciones que ENSEÑAN (Jan, 23/12: «que dentro de cada descripción aprendan el máximo, que vean que soy muy bueno haciendo lo que hago»).
Cada una es una mini clase: una 1ª línea que ya enseña algo, el porqué, los números con un ejemplo de 65 kg, cómo hacerlo y el detalle que casi nadie cuenta.
PROTOCOLO sale dos veces y en corto (tras la 1ª línea y al final). Límite de Instagram: 2.200 caracteres.
LECCIONES[id] = (tema de descripcion.DENTRO, 1ª línea, clase, referencias que se ven, hashtags extra, comprobación interna)
Datos: El Protocolo (Jan) y los estudios de FUENTES. Raciones para sumar: pan 60 g = 30 g de hidratos (Protocolo); plátano 25; dátil medjool 18; tortita de arroz 7; cucharada de miel 17; 100 g de arroz crudo 78; 100 g de pasta cruda 73; huevo 6 g de proteína; huevo frito 6,8 g de grasa.
  python3 lecciones.py   -> reescribe las descripciones de los planes de LECCIONES y comprueba la longitud"""
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from descripcion import DENTRO, TAGS

CORTO = {'geles': 'los geles km a km para maratón', 'hidratos': 'cuántos hidratos comer cada día', 'agua': 'el test para saber cuánto sudas', 'horario': 'qué comer según tu horario',
         'proteina': 'cuánta proteína necesitas', 'suplementos': 'los 5 suplementos que sí funcionan'}

FUENTES = {
    'resaca': 'Más del 90 % del alcohol lo elimina el hígado, a un ritmo fijo por hora; por aliento, orina y sudor sale como mucho un 5-10 % (Duke, módulo APEP; NIAAA Alcohol Alert 35; revisiones dan 1-5 %). Verster 2020, J Clin Med (PMC7019771): caminata de 16 km en Samaria; con resaca, lo que más pesó fue cansancio, sueño y dolor de cabeza. No se ha encontrado ningún ensayo de resaca en una carrera: no dar porcentajes de rendimiento.',
    'tre': '16:8 en corredores: Brady 2021, MSSE (pubmed 32796255), 23 corredores de medio fondo y fondo, 8 semanas, sin efecto en economía de carrera ni lactato. Tovar 2021, Nutrients (PMC8469445), corredores entrenados, 4 semanas, mismo tiempo en 10 km. Los dos vieron menos masa corporal o grasa: no usarlo como reclamo (Jan no habla de adelgazar).',
    'londres': 'Atkinson 2011, Int J Sports Med (doi 10.1055/s-0031-1273739): 257 corredores del maratón de Londres 2009; con más de 7 g/kg de hidratos el día antes corrieron más rápido y aguantaron mejor el ritmo. Observacional: no prueba causa.',
    'respuesta': 'Syrotuik y Bell 2004, J Strength Cond Res (pubmed 15320650): respondieron más a la creatina quienes partían con menos en el músculo. El «20-30 % no responde» NO está en el resumen: no darlo.',
    'keniatas': 'Onywera 2004, IJSNEM (pubmed 15657475): 10 corredores keniatas de élite, 7 días de entreno intenso; 76,5 % de la energía en hidratos (10,4 g/kg), 13,4 % grasa, 10,1 % proteína (1,3 g/kg); 2.987 kcal comidas frente a 3.605 gastadas; ~1,2 l de té al día. Alimentos: pan, arroz, patata, gachas, col, alubias, ugali. Fudge 2006, Br J Nutr: 67,3 %. El azúcar NO se ha podido confirmar: no darlo.',
    'boston': 'Almond 2005, NEJM (pubmed 15829535): Boston 2002, 488 corredores analizados; 13 % con sodio bajo (<=135) y 0,6 % crítico (<=120); asociado a ganar peso en carrera, tardar mucho y pesos extremos; no al tipo de bebida.',
    'esfuerzo': 'Posición conjunta AND/DC/ACSM 2016 (pubmed 26917108): sin glucógeno baja el ritmo y sube la sensación de esfuerzo; 0,4-0,8 l/h como orientación de bebida.',
    'tortita_usda': 'Tortita de arroz integral de 9 g: 7,3 g de hidratos (USDA). Pasta en seco: 73 g por 100 g.',
    'bagel': 'Bagel mediano: 56 g de hidratos y 11 g de proteína (USDA).',
    'efsacafe': 'EFSA 2015, opinión sobre la cafeína: un expreso de 60 ml ~80 mg, una taza de filtro de 200 ml ~90 mg; hasta 200 mg por toma y 400 mg al día sin problemas en adultos sanos.',
    'pan': 'Pan blanco: 48-58 g de hidratos por 100 g según la tabla (MAPA 58; otras 48-52). Barra de 250 g: ~130 g.',
    'pizza': 'Pizza margarita: 204-259 kcal y 28-40 g de hidratos por 100 g (etiquetas: Lidl, Dia, Hacendado, Prozis). 400 g: ~1.000 kcal y ~120 g.',
    'tortilla': 'Huevo de 50 g: 6,3 g de proteína (USDA). Patata cruda: 18 g de hidratos y 2,5 g de proteína por 100 g (MAPA).',
    'bascula': 'Revisión (PMC9724109 y otras): con poca energía disponible el peso puede no moverse porque baja el gasto en reposo.',
    'sudorhora': 'Pérdidas habituales de ~0,5-1,9 l/h según intensidad y calor; ejemplo de 1 l/h en 4 h de maratón (revisiones PMC5634236 y PMC6682880). Baker 2017 (PMC5371639): la forma más sencilla y precisa de medirlo es el cambio de peso.',
    'rehidrata': 'Posición conjunta AND/DC/ACSM 2016: reponer el 125-150 % de lo perdido, con sodio.',
    'cuatrogramos': 'Wasserman 2009, Am J Physiol (PMC2636990): ~4 g de glucosa en sangre, ~100 g de glucógeno en el hígado y ~400 g en el músculo en una persona de 70 kg.',
    'etiquetas': 'Reglamento (CE) 1924/2006 (AESAN): «alto contenido de proteínas», al menos el 20 % del valor energético; «fuente», el 12 %; «sin azúcares», 0,5 g por 100 g o 100 ml como mucho.',
    'roscon': 'Roscón sin relleno 45-54 g de hidratos por 100 g; con nata 37-43 g (etiquetas de supermercado).',
    'obra24': 'Burd 2011, J Nutr (pubmed 21289204): 15 hombres; tras fuerza hasta el fallo, el músculo responde más a la proteína al menos 24 h.',
    'batido': 'Amiri 2019, Eur J Clin Nutr (pubmed 29921963): 12 estudios; leche con cacao, +0,78 min hasta el agotamiento frente a placebo; pruebas limitadas.',
    'noquis': 'Ñoquis de patata envasados: 35-39 g de hidratos por 100 g (etiquetas).',
    'carga': 'Bussau 2002 (pubmed 12111292): depósito lleno en 1 día con ~10 g/kg y descanso. Agua: 3-4 g por g de glucógeno (Sedlock).',
    'burke': 'Burke 2017, J Physiol (pubmed 28012184): marchistas de élite, 3 semanas; 10 km +6,6 % con hidratos altos, sin mejora con muy pocos hidratos; más oxígeno al mismo ritmo.',
    'estomago': 'de Oliveira 2014, Sports Med (PMC4008808): 30-50 % de deportistas con molestias; menos riego al intestino. Runners: fibra, grasa y proteína cerca de correr (PMC7288429, PMC10255300). Fibra baja previa: revisión 2024 (pubmed 39599638). Comida previa baja en grasa y fibra: ADA/DC/ACSM.',
    'intestino': 'Martinez 2023, Sports Med (s40279-023-01841-0): 2 semanas practicando, -47 % de molestias de media (2 estudios).',
    'dosis': 'Jeukendrup 2014, Sports Med (PMC4008807): una sola fuente ~60 g/h; mezcla glucosa+fructosa hasta ~90 g/h.',
    'rebote': 'Jeukendrup y Killer 2010 (pubmed 21346333): el bajón de azúcar por comer 30-60 min antes existe en algunos, y casi nunca empeora el rendimiento.',
    'higado': 'PMC7696145: ~40 % menos glucógeno en el hígado tras la noche; el del músculo no baja.',
    'cafeina': 'Guest 2021, JISSN (PMC7777221): 3-6 mg/kg; 9 mg/kg más efectos secundarios sin más beneficio; respuesta individual. Sueño: Drake 2013 (PMC3805807), 6 h antes todavía lo empeora.',
    'creatina': 'Hultman 1996, J Appl Physiol: 3 g/día, +20 % en 28 días, igual que con carga; vuelve al punto de partida ~30 días después de dejarla. Antonio 2021, JISSN (PMC7871530): agua los primeros días, creatinina, riñón sano. Forbes 2023, JISSN (PMC10132248): cambios de ritmo y sprint final. Otras formas no superan al monohidrato: PMC8912867. Vegetarianos responden más: pubmed 14600563, 12432177. Resistencia pura sin mejora clara: pubmed 36877404.',
    'calambres': 'Garrison 2020, Cochrane CD009402: ningún ensayo de magnesio en calambres por ejercicio. Nelson y Churilla 2016 (pubmed 27159592): fatiga neuromuscular; estirar es lo que mejor corta uno. Magnesio: EFSA 2015 (350/300 mg). Alimentos: USDA (garbanzos 48 mg/100 g, pan integral 23 mg/rebanada). Suplemento: SCF/BfR, diarrea como efecto límite por encima de 250 mg/día.',
    'gasto': 'Fletcher 2013 (PMC3970734): ~1,0-1,1 kcal por kg y km. Hambre: Schubert 2014 (pubmed 24174308), la grelina baja un poco tras el ejercicio.',
    'reds': 'Mountjoy 2023, BJSM, consenso COI (pubmed 37752011): efectos de comer de menos y descartarlo antes de hablar de sobreentrenamiento.',
    'plato': 'Athlete\'s Plate (USOC y Univ. de Colorado; validación Reguant-Closa 2019, IJSNEM).',
    'agua': 'Consenso de hiponatremia 2015, BJSM (49/22/1432): el exceso de líquido es la causa principal.',
    'previo': 'Posición conjunta AND/DC/ACSM 2016 (pubmed 26917108): 5-10 ml/kg de líquido 2-4 h antes (leído en un resumen de Today\'s Dietitian).',
    'cafe': 'Killer 2014, PLoS One (PMC3886980): 50 hombres que ya tomaban café; en cantidad moderada hidrata parecido al agua.',
    'muro': 'Rapoport 2010, PLoS Comput Biol (PMC2958805): modelo; más de 2 de cada 5 corredores de maratón sufren una falta grave de hidratos. Smyth 2021 (PMC8133477): la caída de ritmo suele llegar pasado el km 30-32.',
    'reparto': 'Mamerow 2014, J Nutr (PMC4018950): 30/30/30 g frente a 10/15/65 g, ~25 % más de síntesis muscular en 24 h; 8 adultos, corto plazo.',
    'sudor': 'Baker 2016, J Sports Sci (pubmed 26070030): 506 deportistas, media 35,9 mmol/l de sodio en sudor (~825 mg/l), de 18,2 a 70,8 (~420-1.630 mg/l).',
    'comida': 'Cramer 2015, IJSNEM (pubmed 25811308): 11 hombres, comida rápida frente a productos deportivos tras vaciar el depósito; mismo glucógeno y mismo tiempo en 20 km de bici.',
    'ayunas': 'Aird 2018, Scand J Med Sci Sports (pubmed 29315892): 46 estudios; comer antes mejora el ejercicio aeróbico prolongado, no el corto.',
    'nitrato': 'Shannon 2022, consenso de expertos, Sports Med (PMC9474378): 8-16 mmol, última dosis 2-4 h antes; menos efecto en muy entrenados. Enjuague: Govoni 2008 (pubmed 18793740). 1 mmol = 62 mg.',
    'bicarbonato': 'Grgic 2021, posición ISSN (PMC8427947): 0,2-0,3 g/kg, 60-180 min antes, esfuerzos de 30 s a 12 min; molestias digestivas, menos a ~180 min y con comida rica en hidratos. El bicarbonato es un 27 % sodio.',
    'sales': 'Sodio durante el ejercicio: revisión sistemática de la Univ. de Monash (un solo estudio con mejora) y Veniamakis 2022 (PMC8955583).',
    'datil': 'Dátil medjool de 24 g: ~18 g de hidratos y 1,6 g de fibra (USDA).',
    'nubes': 'Nubes ~80 g y cereal de arroz con chocolate ~75-86 g de hidratos por 100 g (etiquetas).',
    'nubes85': 'Nube de golosina normal: 7,2 g, 5,85 g de hidratos (USDA, vía University Hospitals y FatSecret). 500 / 5,85 = 85.',
    'tendon': 'Shaw 2017, AJCN (pubmed 27852613): 15 g de gelatina con vitamina C (48 mg) 1 h antes de 6 min de comba, el doble de un marcador de síntesis de colágeno en sangre; 8 hombres sanos.',
    'enjuague': 'Carter, Jeukendrup y Jones 2004 (pubmed 15570147): enjuague con hidratos, +2,9 % en ~1 h de contrarreloj en bici; se repite durante toda la prueba.',
    'alcohol': 'Parr 2014, PLoS One (PMC3922864): alcohol tras entrenar, -24 % de síntesis muscular con proteína y -37 % con hidratos, frente a proteína sola; 8 hombres, dosis alta. Resaca y deshidratación son cosas distintas (revisión 2024, revista Alcohol).',
    'flato': 'Morton y Callister 2015, Sports Med (PMC4281377): evitar comidas y bebidas grandes al menos 2 h antes, sobre todo azucaradas.',
    'fosfocreatina': 'Sprint de 5-6 s: fosfocreatina y glucólisis, <10 % aeróbico (Gastin 2001, pubmed 11547894).',
    'doblesesion': 'Burke 2004 y 2011: con menos de 8 h entre sesiones, 1-1,2 g/kg/h las primeras 4 h, empezando cuanto antes.',
    'turron': 'Turrón de Jijona/Alicante: ~46 % hidratos, 29-31 % grasa, 13 % proteína (Distribución y Consumo, MAPA 2006).'}

LECCIONES = {
'B168': ('horario', '2 tortitas de arroz, 2 dátiles y 1 cucharada de miel: unos 65 g de hidratos en dos minutos.', """🧠 Por qué funciona
• Casi todo son hidratos, lo que más gastas cuando aprietas.
• Lleva muy poca grasa y poca fibra, que son las que retrasan la digestión.
• La miel y el dátil mezclan glucosa y fructosa. Entran por vías distintas del intestino, así que se absorben mejor juntas.

⏱ Cuánto, según el tiempo que te quede
• 1 hora: la ración entera. Con 65 kilos es 1 g de hidratos por kilo.
• 30 minutos: la mitad.
• 10 minutos: un dátil o la cucharada de miel, con un sorbo de agua.
• 3 horas: se queda corto. Haz una comida completa.

🏃 Cuándo la necesitas
• Series, tirada larga o más de una hora: sí.
• Rodaje suave de 40 minutos y ya has comido hace poco: te la puedes ahorrar.

💡 El detalle que casi nadie cuenta
A algunas personas, el azúcar media hora antes les da flojera en los primeros minutos. Es un bajón de azúcar pasajero y casi nunca afecta al rendimiento. Si te pasa, tómala justo antes de salir o calentando.

Pruébala primero en un entreno, nunca el día de la carrera.

📚 Jeukendrup y Killer, 2010""", '', ('rebote', 'dosis')),

'B163': ('horario', 'Ninguna de estas 5 comidas es mala. Justo antes de correr, todas te frenan.', """1️⃣ Fritos y embutido graso. La grasa es lo que más tarda en salir del estómago.
2️⃣ Legumbres. Su fibra fermenta y da gases, justo cuando más se te mueve el intestino.
3️⃣ Ensalada grande. Mucho volumen, mucha fibra y casi nada de energía.
4️⃣ Queso curado, nata y salsas. Con poca cantidad ya es mucha grasa.
5️⃣ Picante. Puede dar ardor, y corriendo se nota el doble.

🧠 Qué pasa dentro
Al correr, la sangre se va a las piernas y al intestino le llega menos. Lo que está a medio digerir se queda ahí, botando contigo. Entre el 30 y el 50 % de los deportistas de resistencia tiene molestias de este tipo.

🔁 Cámbialas por
• Frito → a la plancha o al horno.
• Legumbre → arroz, pasta o patata.
• Ensalada → un poco de verdura cocida.
• Queso curado → pavo o huevo cocido.
• Salsa de nata → tomate.

⏱ ¿Y cuándo sí? Después de entrenar, o el día que descansas. Las legumbres y la verdura te hacen falta: solo cambia la hora.

💡 Encuentra TU culpable
Una semana, tres notas en el móvil: qué comiste, cuántas horas antes y cómo fue el estómago (del 1 al 5). Suele ser uno o dos alimentos, no diez.

¿Cuál te la ha jugado a ti?

📚 de Oliveira y col., Sports Medicine, 2014""", '', ('estomago',)),

'B169': ('hidratos', 'Tu depósito de hidratos da para unos 90-120 minutos a ritmo alto. Si sales a medias, mucho menos.', """🧠 Por qué te hundes
De grasa tienes reservas para horas, pero da energía despacio. Para ir rápido mandan los hidratos, y se guardan en dos sitios:
• En el músculo: mueven las piernas.
• En el hígado: mantienen el azúcar en sangre, que es lo que alimenta la cabeza.
Por eso en una pájara fallan las piernas y también las ganas.

✅ Cómo salir con el depósito lleno
• 3-4 horas antes: 1-3 g de hidratos por kilo. Con 65 kilos, 100 g de arroz (en crudo) y un plátano ya son unos 100 g.
• 30-60 minutos antes: un plátano o una tostada con miel.
• Si pasas de la hora: 30-60 g de hidratos por hora, desde el minuto 30.
• Al acabar: hidratos y proteína.

🆘 Si ya te ha dado
1. Baja el ritmo.
2. Toma 30 g de hidratos rápidos: un gel o medio litro de isotónica.
3. Dale 10-15 minutos.
Te levanta para llegar a casa, pero no rellena el depósito. Por eso se come antes.

💡 El detalle: los hidratos no se guardan para siempre. Lo que comiste el domingo ya no está el miércoles si has entrenado en medio. Se rellena cada día, según lo que gastas.

Etiqueta a quien sale siempre sin comer 😅""", '', ()),

'B161': ('previa', 'La cena de antes de la carrera cuenta menos que lo que comes los dos días de antes.', """🧠 Por qué
El músculo se llena en un día entero, no en una cena. Un plato gigante a las diez de la noche solo te da mala noche.
• Media o maratón: 2-3 días subiendo hidratos, hasta 8-10 g por kilo al día. Con 65 kilos, 520-650 g.
• 10K o menos: come normal. Tu depósito ya te llega de sobra.

🍽 La cena, con medidas
• Arroz o pasta: 100 g en crudo.
• Pollo o pescado blanco: 120-150 g. O 2 huevos.
• Verdura: poca y cocida.
• Pan blanco y un plátano.
• Pronto, para acostarte con el estómago tranquilo.

❌ Hoy no
• Fritos, nata y quesos curados: digestión lenta.
• Legumbres, integral y ensalada grande: gases mañana.
• Picante y alcohol: peor sueño y peor estómago.
• Lo que no hayas cenado nunca antes de entrenar. El japonés nuevo, otro día.

💡 Dos cosas que asustan y son buena señal
• Pesas algo más: cada gramo de hidrato se guarda con 3-4 g de agua. Es depósito lleno.
• Te notas lleno. Se pasa. Para que sea menos, reparte en 4-5 comidas en vez de 2 enormes.

Haz un ensayo: cena esto antes de tu próxima tirada larga y apunta cómo te sienta.

📚 Bussau y col., 2002""", '', ('carga',)),

'B170': ('proteina', 'Esa «suerte» son seis cosas que se hacen los días que nadie mira.', """1️⃣ Desayunar con proteína: 25-30 g. Es la comida en la que casi todo el mundo se queda corto. Ejemplo: 2 huevos, pavo y un yogur.

2️⃣ Hidratos y proteína en el mismo plato. Unos rellenan el depósito, la otra repara el músculo.

3️⃣ Fuerza, 2 días por semana, aunque lo tuyo sea correr. Es lo que aguanta tus piernas cuando subes kilómetros.

4️⃣ Merendar 1-2 horas antes de las series. Llegar con seis horas sin comer es regalar el entreno.

5️⃣ Comer al acabar: hidratos y 20-40 g de proteína. Sin correr al vestuario: tienes margen de 1-2 horas.

6️⃣ Dormir 7-9 horas. El entreno rompe, el sueño arregla. No hay batido que lo cambie.

🧮 Tu número de proteína
Tu peso × 1,6-1,8 g. Con 65 kilos: 105-117 g al día, en 4 tomas de unos 30 g.
Mejor así que casi todo de golpe en la cena.

💡 Cómo empezar sin agobiarte
No cambies las seis a la vez. Elige la más fácil para ti y repítela dos semanas. Cuando salga sola, suma la siguiente. En tres meses las tienes todas.

¿Cuál te falta a ti? Dime el número.""", '', ()),

'B165': ('hidratos', 'Mismo entreno, menos hidratos: en un estudio con marchistas de élite, los que los quitaron no mejoraron nada.', """🔎 El estudio
Tres semanas de entreno duro. Los que comían muchos hidratos mejoraron un 6,6 % en 10 km. Los que casi los eliminaron, nada.

🧠 Por qué
Sin hidratos quemas más grasa, sí. Pero la grasa pide más oxígeno para ir al mismo ritmo. O sea: el mismo esfuerzo te lleva más despacio.

🔢 Cuántos necesitas al día
• Descanso o suave: 3-5 g por kilo.
• 1 hora de entreno: 5-7 g por kilo.
• 1-3 horas duras: 6-10 g por kilo.

🍽 Qué son 520 g (65 kilos, día de tirada larga)
• Desayuno: 120 g de pan, 2 cucharadas de miel y un plátano → 120 g
• En la tirada: 2 geles → 50 g
• Comida: 120 g de arroz en crudo, pan y fruta → 140 g
• Merienda: 4 tortitas de arroz con mermelada y un plátano → 80 g
• Cena: 120 g de pasta en crudo, pan y fruta → 130 g

Parece mucho porque casi nadie lo cuenta. Prueba a sumarlo un día: lo normal es quedarse corto.

💡 El detalle: el error contrario también existe. Ese mismo corredor, en descanso, necesita unos 260 g. La mitad. Se come según lo que toca ese día.

📚 Burke y col., Journal of Physiology, 2017""", '', ('burke',)),

'B176': ('previa', 'La fibra es buenísima casi todo el año. Los dos días antes de una carrera, no.', """🧠 Qué hace la fibra
No la digieres: llega entera al intestino, retiene agua, da volumen y fermenta. Un martes cualquiera, perfecto. Corriendo fuerte, con menos sangre en el intestino y botando 160 veces por minuto, acaba en gases o buscando un baño.

🔁 Cambia esto 24-48 horas antes
• Pan integral → pan blanco
• Arroz y pasta integrales → blancos
• Ensalada → calabacín o zanahoria cocidos, sin piel
• Manzana con piel → plátano maduro
• Legumbres → patata o arroz
• Granola → cereales de maíz

✅ Un día entero de ejemplo
• Desayuno: pan blanco con miel, plátano y yogur.
• Comida: arroz con pollo y zanahoria cocida.
• Merienda: tortitas de arroz con mermelada.
• Cena: pasta con tomate y pescado blanco.

💡 Tres detalles de profesional
• No la quites toda la semana: tu intestino la necesita para funcionar bien.
• ¿Te cuesta ir al baño? Baja la fibra solo el último día y bebe bien.
• Ensáyalo antes de una tirada larga. Cada intestino es un mundo.

Y al cruzar la meta, toda la ensalada que quieras 🥗

¿A quién le ha pasado lo del baño en plena carrera? 😅

📚 de Oliveira y col., Sports Medicine, 2014""", '', ('estomago',)),

'B172': ('horario', 'Cuánto esperar para correr depende de cuatro cosas: grasa, fibra, cantidad y ritmo.', """⏱ Guárdate la tabla
• 3-4 horas: plato completo. 1-3 g de hidratos por kilo, algo de proteína y poca grasa. Ejemplo: 100 g de arroz (en crudo) con pollo.
• 1-2 horas: 2 tostadas con miel, o yogur con plátano.
• 30-60 minutos: 2 tortitas de arroz con miel, un plátano o 2 dátiles.
• 5-10 minutos: un gel o una cucharada de miel, con agua.

🧠 Qué alarga la espera
1. Grasa: es lo que más retrasa el estómago.
2. Fibra: integral, legumbre, verdura cruda.
3. Cantidad: medio plato sale antes que uno entero.
4. Sólido: lo líquido sale antes. ¿No te entra nada? Bébetelo.

🏃 Y el ritmo manda
Para un rodaje suave puedes esperar menos. Para series necesitas más margen: cuanto más fuerte corres, menos sangre le llega al estómago.

💡 Encuentra tu tiempo en 3 semanas
• Semana 1: come lo de siempre y espera lo que dice la tabla.
• Semana 2: recorta 20-30 minutos, solo en rodajes suaves.
• Semana 3: si va bien, recorta otra vez. Si repite o pesa, vuelve atrás.
Ese es tu número. Apúntalo: el día de la carrera se usa ese, no el de tu amigo.

¿Cuánto esperas tú?""", '', ('estomago',)),

'B178': ('geles', 'Si tardas más de hora y media en tu media maratón, el desayuno solo se te queda corto.', """🧠 La cuenta
Tu depósito da para 90-120 minutos a ritmo alto. En dos horas de carrera, el final te pilla en la reserva. Ahí es donde se pierden los minutos.

📅 2-3 días antes: hidratos en todas las comidas y menos fibra.

🌅 3 horas antes: el desayuno de siempre. Ejemplo: 120 g de pan blanco, 2 cucharadas de miel y un plátano. Unos 120 g de hidratos.

🏁 En carrera, según tu tiempo
• 1h30: gel en el minuto 30 y en el 55. Salen 33 g por hora.
• 2 horas: gel en el 30, 55 y 80. Salen 38 g por hora.
• Más de 2 horas: suma otro sobre el 105.
Con geles de 25 g. El objetivo es quedarse entre 30 y 60 g por hora. En los últimos 15 minutos ya casi no da tiempo a que haga efecto.

💧 Cada gel, con unos sorbos de agua. Con isotónica a la vez es demasiado azúcar.

💡 Lo que separa a quien llega bien
Entrenar el estómago. Practicar dos semanas con hidratos corriendo redujo las molestias casi a la mitad en los estudios. Así que 2-3 tiradas largas con el mismo gel, a los mismos minutos.

Pon una alarma en el reloj. Comer por sensaciones es comer tarde.

📚 Martinez y col., Sports Medicine, 2023""", '#mediamaraton', ('intestino',)),

'B171': ('hidratos', 'Cargar hidratos no va de una cena gigante. Son sumas pequeñas durante todo el día.', """🔢 Cuánto
El día antes de una tirada larga, 6-8 g de hidratos por kilo. Con 65 kilos: 390-520 g.

➕ Sumas fáciles (gramos de hidratos)
• 2 tortitas de arroz: 15
• 1 cucharada de miel: 17
• 1 vaso de zumo: 20
• 1 plátano: 25
• 2 rebanadas de pan (60 g): 30
• 2 dátiles grandes: 35
Una de cada, repartidas en el día, son unos 140 g extra sin tocar tus platos.

🧠 Por qué repartir gana
• Mucho volumen de golpe te deja pesado y durmiendo mal.
• En 4-5 tomas pequeñas entra más sin darte cuenta.
• La tortita de arroz es la reina de esto: hidratos sin apenas fibra ni grasa. Llena poco y suma.

✅ Las otras tres reglas del día
• Menos fibra y menos grasa que un día normal.
• Bebe a sorbos, no dos litros por la noche.
• Cena conocida, normal y pronto.

💡 Dos detalles
• Si mañana la báscula sube, es agua: cada gramo de hidrato se guarda con 3-4. Vas a usarla.
• ¿Tirada de una hora suave? No hace falta nada de esto. Come normal.

Mándaselo a quien corre contigo mañana 🏃""", '', ('carga',)),

'B164': ('geles', 'Si te hundes al final, muchas veces el fallo estuvo horas antes. Revisa estos 5.', """1️⃣ Cenar poco
→ Que el arroz, la pasta o la patata sean medio plato.

2️⃣ Salir con un café y ya
Mientras duermes, el hígado gasta cerca del 40 % de sus reservas.
→ 3 horas antes, desayuno. Con 1 hora, un plátano o una tostada con miel.

3️⃣ Tomar el primer gel cuando ya tienes hambre
→ Minuto 30, y luego uno cada 20-30. Con alarma.

4️⃣ Solo agua en más de hora y media
→ 30-60 g de hidratos por hora y algo de sodio (300-700 mg por litro).

5️⃣ Comer lo mismo todos los días
→ Descanso: 3-5 g de hidratos por kilo. Tirada larga: 6-10 g. Con 65 kilos puedes pasar de 260 a 520 g. El doble.

🧮 Ejemplo: tirada de 2 horas
3 geles de 25 g y 250 ml de isotónica: 90 g, unos 45 g por hora. Justo en el centro.

💡 ¿Cuál es el tuyo? Mira CUÁNDO te hundes
• Antes de la hora: suele ser cena, desayuno o salir demasiado rápido.
• Pasada la hora y media: suele ser que no comes corriendo.
• Casi todas las semanas, a cualquier hora: comes poco para lo que entrenas.

Dime tu número 👇""", '', ('higado',)),

'B173': ('geles', '15 km a 5:30 son 1 hora y 22 minutos. Se aguantan comiendo antes de necesitarlo.', """🧮 El plan para esos 15 km
• Minuto 30: 25-30 g de hidratos.
• Minuto 55: otros 25-30 g.
Son unos 40 g por hora, dentro de lo recomendado (30-60 g por hora si pasas de 60 minutos).

🧠 Por qué antes de tener hambre
Lo que comes tarda un rato en llegar de la boca al músculo. Cuando notas el bajón, ese bocado llega tarde: ya estás corriendo en reserva.

🍬 Qué son 30 g de hidratos
• 1 gel (mira la etiqueta: suelen llevar 20-30 g).
• 40 g de gominolas.
• 1 plátano grande y 2 dátiles.
• Medio litro de isotónica.
• 60 g de pan.

✅ Cómo hacerlo sin que te siente mal
• A bocados pequeños, en 3-4 minutos.
• Con sorbos de agua, no con isotónica a la vez.
• Aprovecha una bajada o un tramo fácil.
• Empieza con la mitad y sube cada semana.

💡 El detalle: el estómago se entrena, igual que las piernas. Lo que hoy te pesa, en unas semanas de práctica te entra solo.

¿Vas suave y tardas menos de una hora? Con agua te basta.

¿Qué llevas tú en el bolsillo? 👇""", '', ('dosis', 'intestino')),

'B179': ('suplementos', 'La cafeína no llena el depósito: te tapa el cansancio. Y muchos la toman cuando ya no sirve.', """🧠 Cómo funciona
Al correr se acumula adenosina, que le dice al cerebro «estás cansado». La cafeína se sienta en su sitio y ese aviso no llega. El mismo ritmo te parece más fácil.

🔢 Cuánta
• 3-6 mg por kilo. Con 65 kilos, empieza por unos 200 mg.
• Más no es mejor: con 9 mg por kilo suben los efectos malos y no rindes más.
• Tope: 400 mg sumando todo el día. Un café, unos 100 mg (varía mucho). En el gel, mira la etiqueta.

⏱ Cuándo
• 10K y media: 45-60 minutos antes de salir.
• Maratón: antes de salir, o en los geles del km 15 y 25. El del km 35 hace su pico cuando ya has cruzado la meta.

💡 Lo que casi nadie te dice
• Los hidratos siguen bajando aunque no lo notes. Cafeína sin comer es ir en reserva con la luz tapada.
• No a todos les hace lo mismo: en parte es genética. Si te da taquicardia o te manda al baño, no es para ti.
• Tomada 6 horas antes de dormir todavía empeora el sueño. Si entrenas a las ocho, piénsatelo.

Pruébala en 2-3 entrenos fuertes antes de una carrera. Embarazo o problemas de corazón: pregunta antes a tu médico.

📚 Guest y col., JISSN, 2021 · Drake y col., 2013""", '', ('cafeina',)),

'B162': ('horario', 'Mientras duermes, tu hígado gasta cerca del 40 % de sus reservas. El desayuno va de eso.', """✅ Si tienes 3 horas
1-3 g de hidratos por kilo. Con 65 kilos, por ejemplo:
• 120 g de pan blanco, 2 cucharadas de miel y un plátano: unos 120 g.
• Algo de proteína: yogur, pavo o un huevo.

✅ Si tienes 1 hora
• Un plátano, o una tostada con miel. Y ya.

✅ Si tienes 15 minutos
• Medio plátano o un gel, y empieza a comer antes: hacia el minuto 20-30.

❌ Qué evitar
• Salir solo con un café: te despierta, pero no te da energía.
• Bacon, queso curado o medio aguacate: la grasa se queda horas en el estómago.
• Integral, avena en cantidad y fruta con piel: fibra que se nota en el km 12.
• Estrenar algo ese día.

☕ El café, bien usado
Si lo tomas siempre, adelante. A mucha gente le activa el intestino: tómalo con tiempo de pasar por el baño ANTES de salir.

🥤 ¿No te entra nada recién levantado?
Bébetelo: un zumo con una cucharada de miel, o isotónica. Lo líquido sale antes del estómago.

💡 El detalle que más vale
Cada tirada larga es un ensayo. Desayuna lo mismo y a la misma hora que el día de tu carrera, 3 o 4 veces. Ese día no habrá nada que decidir.

📚 El 40 %: revisión en Nutrients, 2020""", '', ('higado',)),

'B174': ('proteina', 'Correr gasta cerca de 1 kcal por kilo y kilómetro: 10 km con 65 kilos son unas 650. Normal que tengas hambre.', """🧠 Por qué llega de golpe y tarde
Tras un entreno fuerte, la hormona del hambre (grelina) baja un poco durante un rato. Acabas y no te apetece nada. Horas después vuelve todo junto, y suele pillarte delante de la nevera.

✅ Cómo adelantarte
• En las 2 horas de después: hidratos y 20-40 g de proteína, aunque no tengas hambre. Un bocadillo de tortilla de 3 huevos ya son unos 25 g.
• ¿No te entra sólido? Yogur con plátano y miel, o un batido.
• Proteína en cada comida, 25-40 g: repara y sacia.
• Merienda los días de series y de tirada, 1-2 horas antes.
• Los días duros, más hidratos que los suaves. Si comes igual todos los días, el hambre se acumula.

🚨 Cuándo el hambre avisa de algo más
Hambre a todas horas, más cansancio, más resfriados y peor sueño: comes poco para lo que entrenas. Más fuerza de voluntad no lo arregla. Más comida sí.

💡 El detalle: el hambre del día SIGUIENTE a la tirada larga también es normal. Sigues reponiendo. Ese día no es para compensar comiendo menos, es parte del entreno.

Etiqueta a quien siempre tiene hambre 😅""", '', ('gasto', 'reds')),

'B166': ('proteina', 'De 30 a 50 km por semana gastas unas 1.300 kcal más. Si comes igual, ese hueco sale de ti.', """🧮 La cuenta (65 kilos)
20 km más × 65 kilos = 1.300 kcal a la semana. Son unas 190 al día: un plátano y un yogur. Parece nada, pero semana tras semana se nota.

🧠 De dónde recorta tu cuerpo
Si el hueco se alarga, de lo que no es urgente: recuperación, defensas, hormonas y huesos. Sigues entrenando, pero ya no mejoras.

🚨 Señales de que comes poco
• Cansancio que no se va con un día libre.
• Duermes peor.
• Te resfrías cada dos por tres.
• Molestias que no se curan.
• Se te va la regla o te baja la libido.
• Entrenas más y corres igual.

✅ Qué subir, en este orden
1. Hidratos antes y después de entrenar. Es donde antes se nota.
2. Una merienda los días fuertes.
3. Proteína: 1,6-1,8 g por kilo al día, en tomas de 25-40 g.

💡 El detalle que cambia el diagnóstico
Mucha gente cree que está sobreentrenada. El Comité Olímpico recomienda descartar primero que no estés comiendo poco: los síntomas son casi los mismos.

Si has perdido la regla o encadenas lesiones de hueso, ve al médico. Eso no se arregla con un batido.

¿Cuántas de esas señales tienes tú?

📚 Consenso del COI sobre RED-S, 2023""", '', ('gasto', 'reds')),

'B177': ('horario', '3 huevos fritos llevan unos 20 g de grasa. Gran desayuno, mal compañero para salir en media hora.', """🧠 Qué pasa
La grasa le dice al estómago que vaya despacio. Sales a correr, la sangre se va a las piernas y ese plato se queda a medias. Lo notas como peso, ardor o náuseas.

🔁 El mismo desayuno, según la hora
• 3-4 horas antes: entero. Huevos, tostadas, arándanos y plátano.
• 2 horas antes: 1 huevo cocido, tostadas y plátano.
• 1 hora antes: tostada con miel y medio plátano. Sin huevos.
• 30 minutos antes: solo el plátano, o 2 dátiles.
• Al volver: entero otra vez. Los 3 huevos dan unos 19 g de proteína para reparar, y el pan y la fruta recargan.

✅ Regla para cualquier plato
Antes de correr, hazte tres preguntas:
1. ¿Lleva mucha grasa?
2. ¿Lleva mucha fibra?
3. ¿Es mucha cantidad?
Tres noes: tienes vía libre. Con cada sí, dale más tiempo.

Haz la prueba con lo que sueles tomar tú. El aguacate, la crema de cacahuete y la granola sorprenden a mucha gente: sanísimos, y lentos.

💡 El detalle: hacerlos cocidos ayuda menos de lo que crees. Cada yema ya lleva unos 5 g de grasa. Lo que cambia todo es cuántos comes y a qué hora.

¿Qué desayunas tú antes de correr? 👇""", '', ('estomago',)),

'B180': ('agua', 'La isotónica es comida líquida: medio litro lleva unos 30 g de hidratos y sal. Úsala cuando toque eso.', """✅ Cuándo sí
• Más de 60-90 minutos.
• Mucho calor o mucho sudor.
• Dos entrenos el mismo día.

❌ Cuándo te sobra
• Rodaje suave de menos de una hora: agua.
• Junto con el gel: demasiado azúcar de golpe. El gel, con agua.

🔢 Cuánto
• Fresco o suave: 400-500 ml por hora.
• Calor o fuerte: 600-800 ml por hora.
• A sorbos cada 10-15 minutos, no medio bidón de un trago.
• Que lleve 300-700 mg de sodio por litro. Está en la etiqueta.

🧂 ¿Cercos blancos en la camiseta? Sudas salado: puedes necesitar 1.000 mg por litro o más.

🏠 La casera
1 litro de agua, 60 g de azúcar, 1,5 g de sal y zumo de limón. Salen 30 g de hidratos por medio litro y unos 600 mg de sodio.

💡 Mide cuánto sudas (1 hora)
Pésate sin ropa antes y después. Kilos perdidos + litros bebidos = lo que sudas por hora. Pierdes 0,8 kg y bebiste 0,5 litros: sudas 1,3 litros.

⚠️ Y al revés: si acabas pesando MÁS que al salir, has bebido de más. Diluye el sodio de la sangre, y eso sí es peligroso.

📚 Consenso internacional de hiponatremia, 2015""", '', ('agua',)),

'B175': ('hidratos', 'No te faltan recetas. Te falta un plato que cambie según lo que entrenas ese día.', """🍽 Tu plato, por partes
• Día suave o descanso: ½ verdura, ¼ hidrato, ¼ proteína.
• Día normal (1 hora): más o menos un tercio de cada.
• Día fuerte o tirada: ½ hidrato, ¼ proteína, ¼ verdura.
Es la misma idea que usan con deportistas olímpicos en Estados Unidos. Sin pesar nada.

📋 Un día fuerte, listo para copiar
🌅 Yogur con fruta, avena y crema de cacahuete.
🍽 Ñoquis, arroz o pasta, con pollo y ensalada.
🥖 Tostadas con aceite y dátiles, 1-2 horas antes de entrenar.
🌙 Patata o arroz, pescado o huevos, y verdura.

🛒 La compra que te quita de pensar
Elige cada semana:
• 3 hidratos: arroz, pasta, patata.
• 3 proteínas: huevos, pollo, pescado (o tofu y legumbre).
• 3 verduras: las que te gusten.
Son 27 platos distintos con 9 cosas en la nevera.

💡 Tres detalles que marcan la diferencia
• Cambia el hidrato, no la proteína: esa va igual todos los días, 25-40 g por comida.
• Cocina arroz y patata para dos días. Cuando llegas con hambre, gana lo que ya está hecho.
• La ensalada enorme, lejos del entreno.

¿Qué comida del día te cuesta más? 👇

📚 Athlete's Plate, Universidad de Colorado""", '', ('plato',)),

'B167': ('horario', 'Comes a las dos, entrenas a las ocho y en medio nada. Puede que tus series no salgan por eso.', """🧠 Qué pasa en esas 6 horas
Lo que comiste ya está digerido y guardado. Llegas sin energía reciente, te cuesta entrar en ritmo y la última serie se te hace eterna. La gente lo llama «hoy no tenía el día».

🥪 La merienda que lo arregla
1-2 horas antes, 30-60 g de hidratos y poca grasa:
• 2 tostadas con miel: unos 45 g.
• Yogur, plátano y una cucharada de miel: unos 45 g.
• Bocadillo pequeño de pavo: unos 40 g.
• Plátano y 2 tortitas de arroz con mermelada: unos 50 g.

⏱ ¿Solo te quedan 30 minutos? Un plátano o 2 dátiles.

🎒 ¿Sales directo del trabajo? Deja en la mochila cosas que no necesitan nevera: plátano, dátiles, tortitas de arroz, una barrita.

🧪 Compruébalo tú
Dos semanas, la misma sesión de series: una sin merienda y otra con ella. Compara la ÚLTIMA serie con la primera. Si se acercan más, ya sabes qué era.

🌙 ¿Y la cena, si acabas a las nueve y media?
Hidratos y proteína, sin miedo a la hora. Lo que cuenta es el total del día, y mañana entrenas con lo que cenes hoy.

💡 El detalle: esto va para series y tiradas. Si es un rodaje suave de 40 minutos, no hace falta.

¿A qué hora entrenas tú?""", '', ()),

'B181': ('suplementos', '¿Magnesio para los calambres de correr? No hay ni un ensayo clínico que demuestre que funciona.', """🔎 Qué se sabe
Una revisión Cochrane de 2020 buscó ensayos de magnesio en calambres por ejercicio. No encontró ni uno.

🧠 Entonces, ¿por qué te dan?
La explicación con más apoyo es la fatiga: el músculo se cansa y el nervio se queda «encendido». Por eso salen al final y a ritmos que no entrenas.

✅ Qué hacer
• Cuando te da: para y estira ese músculo hasta que afloje. Es lo que mejor lo corta.
• En carrera: no salgas más rápido de lo que has entrenado.
• En casa: fuerza de gemelo e isquios, 2 días por semana.
• Antes: hidratos suficientes. Vacío te fatigas antes.

🔢 Cuánto magnesio necesitas
Unos 350 mg al día si eres hombre y 300 si eres mujer. Con comida:
• 30 g de pipas de calabaza: unos 150 mg.
• 30 g de almendras: unos 80 mg.
• Un plato de garbanzos (170 g cocidos): unos 80 mg.
• 2 rebanadas de pan integral: unos 45 mg.
Ya son 355. Sin bote.

💡 ¿Cuándo sí tiene sentido?
Si te falta de verdad, y eso lo dice un profesional viendo tu dieta y tu caso. Dato útil: en suplemento, si te pasas de dosis, puede dar diarrea. Mala idea antes de correr.

Si te lo ha pautado tu médico, sigue con él.

📚 Garrison y col., Cochrane, 2020 · Nelson y Churilla, 2016""", '', ('calambres',)),

'B137': ('geles', 'Un gel con medio litro de isotónica: más de 50 g de azúcar de golpe. Ahí empiezan los problemas.', """🧠 Por qué sienta mal
Tu intestino absorbe unos 60 g de glucosa por hora. Lo que no entra se queda dentro y atrae agua: hinchazón, náuseas o baño.

🔢 Cuántos hidratos por hora
• Menos de 60 minutos: 0. Con agua vale.
• De 1 hora a 2 y media: 30-60 g.
• Más: hasta 90 g, con geles que mezclen glucosa y fructosa (2:1). Usan vías distintas y cabe más.

⏱ Tu reloj
• Primer gel: minuto 30.
• Después: uno cada 20-30 minutos.
• Con alarma. Si esperas a tener hambre, vas tarde.

💧 Con cada gel, unos sorbos de agua: 150-250 ml. La isotónica, en otro momento.

🔍 Lo que hay que mirar en la etiqueta
1. Gramos de hidratos, no los del sobre.
2. Si lleva cafeína.
3. Si pone que no necesita agua. Entonces, sigue el envase.

💡 ¿Te falta o te sobra?
• Bajón, piernas vacías, mal humor: te falta.
• Eructos, hinchazón, náuseas: te sobra gel o te falta agua.

🏋️ Y se entrena: practicar dos semanas redujo las molestias casi a la mitad en los estudios. Dos o tres tiradas largas con TU gel antes de la carrera.

📚 Jeukendrup, 2014 · Martinez y col., 2023""", '', ('dosis', 'intestino')),

'B140': ('previa', 'Para un 10K no hace falta cargar hidratos. Hace falta no fastidiarla las últimas 24 horas.', """🧠 Por qué
Tu depósito da para 90-120 minutos a ritmo alto. Un 10K cabe dentro. Lo que lo estropea son los nervios, la intensidad y un estómago con algo que no conoce.

📅 Tu plan
• La semana: come como siempre.
• El día antes: hidratos en todas las comidas, menos fibra y menos grasa. Cena conocida.
• 3 horas antes: desayuno probado, 1-2 g de hidratos por kilo. Ejemplo: 2 tostadas grandes con miel y un plátano, unos 80 g.
• 45-60 minutos antes: café, solo si ya lo tomas entrenando.
• En la salida: último pis y a sorbos. Beberte medio litro ahí solo te hará parar.

🏁 Durante
• Menos de una hora: nada. Ni gel ni isotónica.
• Más de una hora: un gel hacia el minuto 30, con agua, si ya lo has probado.

🥪 Después: hidratos y 20-40 g de proteína en las 2 horas siguientes.

🎭 El ensayo general
Unos 10 días antes, en tu entreno más fuerte: misma hora, mismo desayuno, mismas zapatillas, mismo café. Si todo va bien, copia y pega el día D.

💡 El detalle: lo que regalan en la feria del corredor se prueba el lunes. Nunca la víspera.

Guárdatelo para la semana de tu carrera.""", '#10k', ('carga', 'estomago')),

'B144': ('suplementos', 'La creatina no te da más kilómetros. Te da más chispa cuando toca cambiar de ritmo.', """🧠 Qué hace
En esfuerzos de pocos segundos, el músculo tira de una reserva rapidísima: la fosfocreatina. Con más creatina, esa reserva es mayor y se rellena mejor entre series.

🔎 Qué dicen los estudios, sin adornos
• Series, cuestas, fuerza y sprint final: ayuda.
• Rodaje largo a ritmo estable: no hay una mejora clara.

🔢 Cómo tomarla
• 3-5 g al día, todos los días. También los de descanso.
• La hora da igual. Con agua, yogur o lo que quieras.
• Sin fase de carga: con 3 g al día llenas el músculo en unas 4 semanas. Con carga llegas antes, al mismo sitio.
• Monohidrato, el de siempre. Las versiones caras no han demostrado ser mejores.

⚖️ Lo que nadie te avisa
• Al principio puedes pesar un poco más: es agua. No la empieces a dos semanas de tu carrera. Mejor lejos de competir.
• Si comes poca carne y pescado, seguramente la notes más.
• En la analítica puede subir la creatinina sin que pase nada. Dile a tu médico que la tomas.
• Si la dejas, en un mes vuelves al punto de partida.

En personas sanas, a dosis normales, no hay pruebas de que dañe el riñón. Si tienes un problema renal, pregunta antes.

📚 Hultman, 1996 · Antonio, 2021 · Forbes, 2023""", '', ('creatina',)),

'B182': ('horario', 'En 10 km no te quedas sin depósito. Te hunde el menú de las tres, o llegar con seis horas sin comer.', """⏱ El 31, hora a hora (si corres por la tarde)
• Desayuno: normal. Pan con miel, fruta y lo de siempre.
• 3-4 horas antes: arroz o pasta (100 g en crudo), 120 g de pollo o pescado blanco, pan y un plátano. Son unos 130 g de hidratos.
• 1 hora antes: 2 tortitas de arroz con miel, o medio plátano.
• Café, si lo tomas siempre: 45-60 minutos antes.
• Durante: agua si tienes sed. Para menos de una hora no necesitas geles.

❌ Lo que mejor dejas para la cena
• Marisco con salsas, fritos y embutido: la grasa sale muy despacio del estómago.
• Turrón justo antes: casi un tercio es grasa.
• Legumbres y ensalada grande: gases con el dorsal puesto.
• El vino del mediodía.

🧠 Por qué
Tu depósito de hidratos da para unos 90-120 minutos a ritmo alto. Un 10K no lo vacía. No hace falta cargar: hace falta salir con el estómago tranquilo.

💡 El detalle que casi nadie cuenta
La cena de Nochevieja es tu recuperación. Proteína del plato principal, pan o patata, y agua entre copa y copa. Y las uvas también son hidratos 🍇

¿Corres este año? Dime ciudad y hora de salida.""", '#sansilvestre #10k', ('estomago',)),

'B183': ('proteina', '¿Vuelves a entrenar en menos de 8 horas? Come ya. ¿Es mañana? Tienes más margen del que te han contado.', """🧠 Qué necesita tu cuerpo al parar
1️⃣ Hidratos, para rellenar el depósito.
2️⃣ Proteína, para reparar: 20-40 g en las dos horas siguientes.
3️⃣ Líquido: 1,25-1,5 litros por cada kilo que hayas perdido sudando.
4️⃣ Dormir. Sin eso, lo demás se queda a medias.

🍽 Tres platos que lo cumplen
• 100 g de arroz en crudo, 120 g de pollo y fruta.
• 2 tostadas grandes, 4 huevos y un plátano.
• Bocadillo de atún y un vaso de leche con cacao, si no tienes hambre.

⏱ Si doblas sesión el mismo día
1-1,2 g de hidratos por kilo cada hora, las primeras horas. Con 65 kilos: 65-78 g por hora. Un plátano, pan con miel y una isotónica te lo solucionan.

❌ Qué evitar
• Solo un batido de proteína: repara, pero no rellena.
• Solo una ensalada: ni repara ni rellena.
• No comer hasta la noche porque «no me entra nada». Bebe la comida: leche, yogur líquido, zumo.
• La cerveza como única bebida.

💡 El detalle: cuanto más duro fue el entreno, menos hambre tendrás justo al acabar. Pasa mucho. No esperes a que llegue: ponte la comida delante.

📚 Schubert, 2014 (hambre después del ejercicio)""", '#recuperacion', ('gasto',)),

'B184': ('horario', 'Una serie fuerte tira sobre todo de hidratos. Si llegas vacío, la cuarta ya no sale como la primera.', """⏱ Qué comer según el tiempo que te quede
• 3 horas: comida completa. Arroz o pasta, pollo o pescado, poca verdura.
• 1-2 horas: pan con miel y un plátano. Unos 70 g de hidratos.
• 30 minutos: un plátano, o dos dátiles.
• 10 minutos: un sorbo de isotónica o una cucharada de miel.

❌ Qué evitar
• Legumbres, ensalada grande o pan muy integral en la comida de ese día: la fibra se queda ahí, fermentando.
• Frutos secos a puñados, aguacate o queso curado en la merienda: mucha grasa.
• La barrita de proteína como merienda. Suele llevar pocos hidratos, y hoy tocan hidratos.
• Llegar con seis horas sin comer.

🧠 ¿Por qué en las series molesta más que en un rodaje?
Cuanto más aprietas, menos sangre le llega al intestino. Lo que en un trote no notas, en un 400 sale disparado.

☕ El extra: cafeína 45-60 minutos antes. Un café son unos 100 mg. Si entrenas a las ocho de la tarde, piénsatelo: te puede costar el sueño.

💡 El detalle
¿Náuseas en las series? Antes de culpar a la forma, mira la hora de tu última comida fuerte. Pásala a 3 horas antes y deja solo algo ligero cerca. Pruébalo dos semanas.

📚 de Oliveira, Sports Medicine, 2014""", '#series #atletismo', ('estomago', 'cafeina')),

'B185': ('horario', 'A las 6:30 nadie digiere un desayuno de hotel. Y tampoco te hace falta.', """🧠 Qué ha pasado mientras dormías
El hígado ha gastado cerca del 40 % de sus reservas. El músculo no: sigue tan lleno como lo dejaste anoche. Por eso tu desayuno empieza en la cena.

✅ Según lo que toque a las 7
• Rodaje suave de menos de una hora: agua y a correr. Si te apetece, medio plátano.
• Series o ritmo: 20-30 minutos antes, un plátano o una tostada con miel. Entre 25 y 45 g de hidratos.
• Tirada de más de hora y media: lo mismo y, desde el minuto 30, 30-60 g de hidratos por hora.

❌ Qué evitar a esa hora
• Huevos, aguacate o tostada con mucho aceite: sanísimos, pero lentos.
• Cereales integrales y fruta con piel: fibra que se despierta en el km 3.
• Estrenar algo que no hayas probado.

🍽 La noche de antes
80-100 g de arroz o pasta en crudo y 120 g de pollo o pescado. Es el truco que hace que madrugar funcione.

🍳 Al volver
Ahora sí, el desayuno bueno: pan, huevos y fruta, con 25-30 g de proteína.

💡 El detalle: ¿no te entra nada sólido? Bébetelo. Medio vaso de zumo o de isotónica cuenta igual que la tostada.

¿Eres de las 7 de la mañana o de las 9 de la noche?""", '#madrugar', ('higado', 'dosis')),

'B186': ('agua', 'Beber un litro justo antes de salir no te hidrata mejor. Solo te hace parar en el primer árbol.', """🔢 Cuánto y cuándo
• 2-4 horas antes: 5-10 ml por kilo. Con 65 kilos, entre 325 y 650 ml.
• Última media hora: solo sorbos, si tienes sed.
Así te da tiempo a absorberla y a pasar por el baño.

✅ Qué beber
• Agua, casi siempre.
• Isotónica, si hace mucho calor o vas a pasar de hora y media.
• Café, si ya lo tomas. En un estudio con 50 bebedores habituales hidrató igual que el agua. Lo de que deshidrata, a esas dosis, no se sostiene.

❌ Qué evitar
• Un litro de golpe al salir de casa.
• Gel e isotónica a la vez: mucho azúcar junto.
• Una bebida energética que no hayas probado entrenando.
• Alcohol la noche de antes.

🚽 Cómo saber si vas bien
Mira el color del pis unas horas antes. Pajizo claro: perfecto. Color zumo de manzana: bebe algo más. Transparente como el agua: puedes parar.

💡 El detalle que casi nadie cuenta
Beber de más también es un problema. Demasiada agua diluye el sodio de la sangre, y eso sí es peligroso. Más no es mejor.

Haz la prueba en tu próxima tirada: medio litro dos horas antes y luego, sorbos.

📚 Academy of Nutrition, Dietitians of Canada y ACSM, 2016 · Killer, 2014""", '#hidratacion', ('previo', 'cafe', 'agua')),

'B187': ('hidratos', 'Entrenar más y comer igual también cuenta como comer poco. Tu cuerpo avisa antes de romperse.', """1️⃣ Vas a peor entrenando lo mismo. Ritmos que salían solos ahora cuestan.

2️⃣ Te lesionas una y otra vez. Sobre todo si es hueso: una fractura por estrés no es mala suerte.

3️⃣ Te pones malo cada dos por tres. Y cada resfriado dura más.

4️⃣ Duermes mal, estás irritable y piensas en comida todo el día.

5️⃣ Se te va la regla, o te desaparece el deseo. No es «normal porque entreno mucho». Es motivo de consulta.

🧠 Qué está pasando
Cuando no llega energía para todo, el cuerpo recorta: hormonas, huesos, defensas, recuperación. Y sigues entrenando con las sobras.

🔢 Hazte la cuenta
Correr gasta cerca de 1 kcal por kilo y kilómetro. Con 65 kilos y 40 km por semana, unas 370 kcal más cada día. Eso es una merienda de verdad: pan con miel, un plátano y un vaso de leche.

✅ Por dónde empezar esta semana
• Desayuna siempre, también el día de descanso.
• Merienda antes de entrenar.
• Hidratos en la comida y en la cena.
• No dejes pasar toda la tarde sin comer después de una tirada.

💡 El detalle: antes de culpar al sobreentrenamiento, hay que descartar esto. Se confunden muchísimo.

¿Te reconoces en dos o más? Habla con tu médico y con un dietista-nutricionista.

📚 Consenso del Comité Olímpico Internacional, 2023""", '#reds', ('reds', 'gasto')),

'B188': ('geles', 'La maratón no te espera en el km 30. La preparas dos días antes y con el primer gel.', """1️⃣ Una cena gigante en vez de dos días.
El músculo se llena en 24-48 horas, no en un plato. Dos o tres días a 8-10 g de hidratos por kilo. Con 65 kilos, 520-650 g al día.

2️⃣ Estrenar algo.
El gel de la feria, el desayuno del hotel, la isotónica de la organización. Si no lo has probado en una tirada, hoy no existe.

3️⃣ Tomar el primer gel cuando ya vas mal.
Tarda en hacer efecto. El primero, entre el km 5 y el 7. Después, uno cada 5 km.

4️⃣ Gel con isotónica.
Demasiado azúcar junto. El gel, con agua: 150-250 ml en cada avituallamiento.

5️⃣ Llevar los geles justos.
A 60 g por hora, son unos 7. Lleva uno de más: alguno se cae siempre.

🧠 Por qué importa tanto
Tu depósito da para 90-120 minutos a ritmo alto. Una maratón dura el doble o más. Un modelo publicado en 2010 calculó que más de 2 de cada 5 corredores se quedan casi sin hidratos.

✅ Tu lista para la semana de antes
• Plan de geles escrito en la mano o en el dorsal.
• Desayuno decidido: 3 horas antes, el de tus tiradas.
• Menos fibra y menos grasa las últimas 48 horas.

💡 El detalle: ensaya el plan entero en tres tiradas largas. A la tercera ya no tienes que pensar.

📚 Rapoport, 2010 · Bussau, 2002""", '#maraton', ('muro', 'carga', 'dosis')),

'B189': ('horario', 'El mejor desayuno para correr lo elige el reloj: cuánto falta para que salgas.', """1️⃣ Pan, plátano y miel → 1 hora antes
Unos 72 g de hidratos y casi nada de grasa. El más rápido de todos.

2️⃣ Pan con dátiles → 1 hora y media o 2 antes
Dos rebanadas y 4 dátiles son unos 100 g. Para tiradas largas.

3️⃣ Açaí con frutos rojos, plátano y chocolate → 3 horas antes
Rico, pero con más fibra y algo de grasa. Necesita tiempo.

4️⃣ Huevos con pan, arándanos y plátano → después de correr
3 huevos son unos 18 g de proteína. Es el de recuperar, no el de salir.

5️⃣ Tortitas de arroz con dátiles → 2-3 horas antes
5 y 5 son unos 125 g. El de los días de muchos kilómetros.

🔢 Tu cantidad
• 3-4 horas antes: 1-3 g de hidratos por kilo. Con 65 kilos, de 65 a 195 g.
• 1 hora antes: alrededor de 1 g por kilo.
• 30 minutos: un plátano y ya.

🧠 La regla que lo resume
Cuanto más cerca de salir, menos grasa, menos fibra y menos cantidad.

💡 El detalle: no busques el desayuno perfecto. Elige dos que te sienten bien, uno para «voy con prisa» y otro para «tengo tiempo», y repítelos. El día de la carrera eliges el que ya conoces.

¿Cuál es el tuyo? Dime el número.""", '#desayuno', ('estomago', 'rebote')),

'B190': ('horario', 'La merienda no es un capricho: es lo último que comes antes de entrenar.', """1️⃣ 2 tortitas de arroz y 2 dátiles: unos 50 g de hidratos. Ideal 1 hora antes.

2️⃣ Una tostada grande con 2 dátiles: unos 65 g. Mejor 90 minutos antes.

3️⃣ Bol de fruta con chocolate: 2 horas antes o más. Tiene fibra y algo de grasa.

4️⃣ Bocadillo de plátano y miel: unos 72 g. Para series o tirada larga.

5️⃣ 3 tortitas con una cucharada de miel: unos 38 g. Cuando solo tienes media hora.

🔢 ¿Cuánto te toca a ti?
Una hora antes, alrededor de 1 g de hidratos por kilo. Con 65 kilos, 65 g. ¿Rodaje suave y corto? Con la mitad te sobra.

❌ Parecen meriendas de deportista, pero aquí no
• Un puñado grande de frutos secos: mucha grasa, pocos hidratos.
• Solo un batido de proteína: hoy no toca reparar, toca gasolina.
• Un café a secas: te despierta, no te alimenta.

🎒 Para que pase de verdad
Déjala preparada por la mañana. Tortitas, dátiles y plátano aguantan todo el día en la mochila, sin nevera.

💡 El detalle que casi nadie cuenta
A algunas personas les da un pequeño bajón de azúcar si comen dulce 30-60 minutos antes. Casi nunca empeora el rendimiento. Si te pasa, tómalo justo antes de calentar.

Guárdatelo para el próximo día de series 📌

📚 Jeukendrup y Killer, 2010""", '#merienda', ('rebote',)),

'B191': ('hidratos', 'Lo que cenas esta noche ya es parte del entreno de mañana por la mañana.', """🧠 Por qué
Durante la noche, el hígado gasta cerca del 40 % de sus reservas. El músculo, no. Lo que le metas en la cena sigue ahí cuando suena el despertador.
Si mañana corres temprano, el desayuno llega tarde. La cena, no.

🍽 El plato, con medidas
• 80-100 g de arroz, pasta o cuscús en crudo.
• 120 g de pollo, 130 g de pescado o 3-4 huevos.
• Verdura cocida. Un puñado, no una montaña.
• Pan y fruta si vienes de entrenar.

🔁 Cámbialo según lo que toque mañana
• Series o tirada larga: el plato entero y pan.
• Rodaje suave: con 60 g de arroz vas bien.
• Descanso: más verdura y menos hidratos. Proteína, la misma.

❌ Tres cenas que se notan en la pista
• Ensalada y a dormir: mañana sales a medio llenar.
• Pizza y fritos a las once: digestión pesada y peor noche.
• Nada, porque «he llegado tarde»: la peor de las tres.

🌙 El extra de quien entrena fuerte
30-40 g de proteína antes de dormir (requesón, yogur, leche) ayudan a reparar durante la noche.

💡 El detalle: no hace falta que sea caliente ni bonito. Arroz de bolsa, lata de atún y tomate son cuatro minutos y cumplen con todo.

¿Qué cenas hoy? Te digo si le falta algo 👇

📚 Revisión sobre glucógeno del hígado y ejercicio, 2020""", '#cena', ('higado',)),

'B192': ('hidratos', 'El plato de un día de descanso y el de un día de 20 km no pueden ser el mismo plato.', """🔢 Hidratos al día (con 65 kilos)
• Descanso o suave: 3-5 g por kilo → 195-325 g
• 1 hora de entreno: 5-7 g por kilo → 325-455 g
• 1-3 horas duras: 6-10 g por kilo → 390-650 g

🍚 Traducido a arroz (en crudo, por comida)
• Descanso: 60 g.
• 1 hora: 90 g.
• Tirada larga: 120 g, y además pan.
Lo demás del plato casi no cambia: tu proteína y tu verdura. Solo se mueve el arroz.

🧠 Por qué
Al subir kilómetros gastas más hidratos cada día. Si no los repones, mañana empiezas con el depósito a medias. Pasado, un poco menos. Tres semanas después dices que estás «plano».

✅ Cómo subir sin acabar harto de arroz
• Añade una comida más en vez de platos enormes.
• Alterna: pasta, patata, pan, cuscús, ñoquis.
• Bebe una parte: zumo o leche con cacao.
• En tiradas de más de hora y media, come durante. Eso también suma.

💡 El detalle que casi nadie cuenta
El día clave no es solo el de la tirada. Es también el de antes, que es cuando llenas, y la comida de después, que es cuando repones. Tres comidas alrededor de cada entreno largo y lo tienes hecho.

¿Cuántos kilómetros haces por semana? Te leo 👇""", '#arroz', ('burke', 'plato')),

'B193': ('hidratos', '60 g de pan llevan los mismos hidratos que un gel. Y al gel no le tienes miedo.', """🔎 Las cuentas
• 60 g de pan: unos 30 g de hidratos.
• 1 gel: entre 25 y 30.
• 1 barra entera de 250 g: unos 125.

Con 65 kilos y una hora de entreno, necesitas entre 325 y 455 g al día. Ni con una barra entera llegas a la mitad.

🧠 Qué pasa cuando lo quitas
No quitas «pan». Quitas la forma más fácil de llegar a tus hidratos. Y como a casi nadie le da por doblar el arroz, el depósito baja. Y lo notas en el ritmo.

📊 En un estudio con marchistas de élite, tras tres semanas de entreno duro, los que comían muchos hidratos mejoraron un 6,6 % en 10 km. Los que casi los quitaron, nada.

✅ Qué pan y cuándo
• Antes de correr: blanco. Menos fibra, digestión más rápida.
• El resto del día: integral o de masa madre, el que más te guste.
• Dos días antes de una carrera larga: blanco otra vez.
• Al acabar: el que haya, con huevos, atún o pavo.

❌ Lo que sí te frena
Miedo a cenar pan, tostadas de «solo una y finita» y llegar a las series con una ensalada.

💡 El detalle: haz la prueba. Dos semanas con pan en tres comidas y apunta tus ritmos. No me creas a mí, mira tu reloj.

📚 Burke, Journal of Physiology, 2017""", '#pan', ('burke',)),

'B194': ('horario', 'La última serie no sale por orgullo. Sale por lo que merendaste a media tarde.', """🧠 Qué pasa dentro
A ritmo de series tiras sobre todo de hidratos. Las primeras salen con lo que haya. Las últimas dependen de cuánto habías guardado. Por eso el entreno se te cae siempre en el mismo sitio.

⏱ Tu merienda, según la hora
• Entrenas a las 18:00 → merienda a las 16:30
• A las 19:30 → a las 18:00
• A las 21:00 → a las 19:30 y cena al volver

🔢 Cuánto
• 1-2 horas antes: alrededor de 1 g de hidratos por kilo. Con 65 kilos: un bocadillo pequeño con miel y un plátano.
• ¿Solo media hora? Un plátano o dos dátiles.

🎒 Aguantan en la mochila
Plátano, dátiles, tortitas de arroz, pan con mermelada. Sin nevera y sin excusas.

❌ Los clásicos que no cuentan
• «Me tomé un café.»
• «Comí bien al mediodía.» Hace seis horas.
• «Un puñado de almendras.» Grasa y poca gasolina.

📝 Hazlo medible
Mismo entreno, dos semanas. Una sin merendar y otra merendando. Apunta el tiempo de la primera y de la última serie. Si la diferencia entre las dos se hace pequeña, ya sabes de qué era.

💡 El detalle: si llegas con hambre, llegas tarde. Pon una alarma. Suena ridículo y es lo que mejor funciona.

¿A qué hora entrenas tú? 👇""", '#series #merienda', ('dosis', 'rebote')),

'B195': ('hidratos', 'Una cucharada de miel son unos 17 g de hidratos: más de medio gel, en el armario de tu cocina.', """🧠 Por qué le tienes miedo
Porque te han repetido que el azúcar es malo. Y en el sofá, a todas horas, no es la mejor idea. Pero corriendo la historia cambia: tu músculo la gasta casi según entra.

Además, la miel mezcla glucosa y fructosa. Cada una entra por una puerta distinta del intestino, así que juntas se absorben mejor.

⏱ Cuándo te hace correr mejor
• 1 hora antes: dos rebanadas de pan con una cucharada. Unos 47 g de hidratos.
• Justo antes de salir: una cucharada y un sorbo de agua.
• Durante, en tiradas de más de hora y media: en el bidón.
• Al acabar: con leche, yogur o pan.

🏠 Tu isotónica en 1 minuto
500 ml de agua, 2 cucharadas de miel, una pizca de sal y limón. Unos 34 g de hidratos, parecido a un gel. Agítala bien y pruébala antes en un rodaje.

❌ Cuándo no
• Rodaje suave de 40 minutos y recién comido: no te hace falta.
• A cucharadas toda la tarde sin moverte.
• Si tienes diabetes, consulta antes con tu médico.

💡 El detalle: el problema de la mayoría de corredores que entrenan fuerte no es un poco de miel antes de las series. Es llegar a las series sin nada.

¿Miel, mermelada o dátiles? 👇

📚 Jeukendrup, Sports Medicine, 2014""", '#miel', ('dosis',)),

'B196': ('geles', 'Dos ingredientes, una olla y sin horno: cada barrita lleva casi los hidratos de un gel.', """📝 Receta (10 barritas)
• 200 g de nubes de azúcar
• 130 g de cereales de arroz con chocolate
• 1 cucharadita de mantequilla o aceite, para que no se pegue

👨‍🍳 Cómo se hace
1️⃣ Funde las nubes a fuego bajo, sin parar de remover.
2️⃣ Fuera del fuego, echa los cereales y mezcla rápido.
3️⃣ Aplasta todo en un molde con papel de horno.
4️⃣ Una hora de reposo, corta 10 trozos y envuélvelos uno a uno.

🔢 Qué lleva cada una
Unos 26 g de hidratos, casi sin grasa ni fibra. Calculado con unos 80 g de hidratos por cada 100 g de nubes y de cereales: mira tu etiqueta.

⏱ Cómo usarlas
• Tiradas de más de hora y media: una cada 30-40 minutos, con agua.
• Muerde trozos pequeños y mastica bien. Mejor a ritmo cómodo que en series.
• Primera vez: en un entreno, nunca en carrera.

🧠 ¿Y por qué no una de avena y frutos secos?
Es más completa para merendar. Pero corriendo, la grasa y la fibra se quedan en el estómago. Aquí buscas justo lo contrario: simple y rápido.

💡 El detalle: con mucho calor se ablandan y se pegan. En verano, mejor dátiles o gominolas.

Guárdate la receta para la próxima tirada larga 📌

📚 Jeukendrup, Sports Medicine, 2014""", '#receta #barritascaseras', ('dosis', 'nubes', 'estomago')),

'B197': ('horario', 'Pan, plátano y miel: unos 72 g de hidratos, casi nada de grasa y listo en tres minutos.', """🧠 Qué pone cada uno
• Pan (60 g): 30 g de hidratos. La base.
• Plátano: 25 g. Blando, fácil y no necesita nevera.
• Miel (1 cucharada): 17 g. Lo más rápido de los tres.

Es la misma idea que hay detrás de un buen gel: mezclar glucosa y fructosa para que el intestino absorba más sin protestar. Aquí, con comida.

⏱ Cuánto y cuándo
• 1 hora - hora y media antes: el bocadillo entero. Con 65 kilos es algo más de 1 g por kilo.
• 30-45 minutos: medio.
• 3 horas antes: entero y añade algo de proteína, como pavo o un yogur.

🏃 Para qué días
Series, ritmo, competición y tiradas largas. Para un rodaje suave de 40 minutos, con el plátano vas de sobra.

🔧 Tres ajustes que cambian mucho
• Pan blanco si lo tomas cerca de salir. Integral, si es para otro momento.
• Plátano maduro, con puntitos: se digiere mejor.
• Sin crema de cacahuete antes de correr. Está buenísima, pero es casi la mitad grasa.

💡 El detalle: en tirada de más de dos horas, esto es el principio, no el plan entero. A partir del minuto 30, 30-60 g de hidratos por hora.

¿Con qué lo haces tú? 👇

📚 Jeukendrup, Sports Medicine, 2014""", '#desayunorunner', ('dosis', 'estomago')),

'B198': ('suplementos', 'Lo que más notas de un preentreno es la cafeína. Un café también la lleva, y con pan y dátiles sumas gasolina.', """🔎 Qué hace cada cosa
• Café: unos 100 mg de cafeína. Hace que el mismo ritmo te cueste menos.
• Pan (60 g): 30 g de hidratos.
• 2 dátiles: unos 36 g más, de los rápidos.
Total: unos 66 g. Con 65 kilos, justo 1 g por kilo.

⏱ El orden importa
• 60-75 minutos antes: pan y dátiles.
• 45-60 minutos antes: el café, que tarda en hacer efecto.
• 10 minutos antes: un sorbo de agua y a calentar.

🔢 ¿Cuánta cafeína?
En los estudios funciona con 3-6 mg por kilo. Con 65 kilos, 195-390 mg. Pero empieza por poco: hay a quien un café le basta y con dos va temblando. Más de 400 mg al día, no.

❌ Cuándo no
• Por la tarde-noche. Tomada seis horas antes de acostarte todavía empeora el sueño, y dormir te hace más rápido que cualquier café.
• Si te acelera el corazón o el intestino en los entrenos.

🧪 Si aun así usas uno de bote
Busca la dosis exacta de cada cosa en la etiqueta y el sello Informed Sport. Si pone «mezcla patentada» sin cantidades, déjalo en la tienda.

💡 El detalle: el café sin comida te despierta, pero no te llena el depósito. Sensación de energía y energía no son lo mismo.

¿Café antes de entrenar: sí o no?

📚 Guest y col., JISSN, 2021""", '#cafeina #preentreno', ('cafeina',)),

'B199': ('horario', 'Una onza de chocolate no te hunde un entreno. Media tableta veinte minutos antes, puede que sí.', """🧠 Por qué depende del reloj
El chocolate negro lleva hidratos, sí, pero también mucha grasa: alrededor del 40 %. Y la grasa es lo que más tarda en salir del estómago. No es malo. Es lento.

⏱ Tu semáforo
🟢 3 horas antes: dentro de un bol con fruta y pan, sin problema.
🟡 1 hora antes: una onza y que lo demás sean hidratos fáciles, como plátano o pan.
🔴 Menos de 30 minutos: mejor un dátil o una cucharada de miel.
🟢 Después: cuando quieras. Leche con cacao y un bocadillo es una recuperación muy digna.

🔢 Para que te hagas una idea
• 1 onza (10 g): unos 4 g de grasa. Nada.
• Media tableta (50 g): más de 20 g. Como tres huevos fritos.

❌ El error típico
Merendar solo chocolate antes de las series porque «da energía». Te da un poco de azúcar y bastante grasa. Para lo que viene, faltan hidratos.

✅ El cambio fácil
Pan con plátano y una onza rallada por encima. Mismo capricho y muchos más hidratos.

💡 El detalle: cuanto más fuerte vayas a entrenar, más tiempo necesita. Lo que en un rodaje ni notas, en un 10K te sube por la garganta.

¿Eres de negro, con leche o blanco? Sin juzgar 😅

📚 de Oliveira, Sports Medicine, 2014""", '#chocolate', ('estomago',)),

'B200': ('proteina', 'Una tostada con dátiles lleva unos 5 g de proteína. Te faltan otros 20 para que cuente.', """🧠 Que no se me malinterprete
Pan con dátiles es de lo mejor que puedes comer ANTES de correr. Pero si es tu desayuno entero, el músculo se queda esperando hasta la hora de comer.

🔢 Tu número
• Al día: 1,6-2,2 g por kilo. Con 65 kilos, entre 104 y 143 g.
• Por comida: 25-40 g, en 3-4 comidas.

🍳 Qué son 25-30 g de verdad
• 4 huevos
• 120 g de pollo
• 130 g de pescado
• 3 huevos, pan y un vaso de leche
• 30 g de proteína en polvo

🌱 ¿No comes carne? También se puede. Junta legumbre y cereal a lo largo del día: garbanzos con cuscús, lentejas con arroz, hummus con pan.

✅ El orden que mejor funciona
1️⃣ Antes de entrenar: hidratos. Pan, dátiles, plátano.
2️⃣ Después: proteína con más hidratos. Huevos, pan y fruta.
No es una cosa o la otra. Es cada una a su hora.

📊 Un dato
En un estudio pequeño, repartir la misma proteína en tres comidas iguales dio cerca de un 25 % más de síntesis muscular que dejarla casi toda para la cena.

💡 El detalle: el desayuno es la comida que casi siempre falla. Arregla solo esa y ya habrás cambiado el día.

¿Cuánta llevaba el tuyo de hoy? Haz la suma 👇

📚 Mamerow, Journal of Nutrition, 2014""", '#proteina', ('reparto',)),

'B201': ('hidratos', '4 tortitas de arroz y 4 dátiles grandes. En un día de tirada larga necesitas unos cinco platos como este.', """🔢 La cuenta
• 4 tortitas de arroz: 28 g de hidratos
• 4 dátiles medjool: 72 g
Total: 100 g. Y cabe en un plato de postre.

🍽 Otras formas de llegar a 100 g
• 130 g de arroz en crudo
• 140 g de pasta en crudo
• 200 g de pan
• 4 plátanos
• 6 cucharadas de miel (no hace falta que lo intentes)

📅 ¿Cuántos «platos de 100» te tocan hoy? Con 65 kilos:
• Descanso: entre 2 y 3
• 1 hora de entreno: entre 3 y 4 y medio
• Tirada larga o día muy duro: entre 4 y 6 y medio

🧠 Para qué te sirve saber esto
Casi nadie se queda corto por no saber que necesita hidratos. Se queda corto porque calcula a ojo, y el ojo ve un plato lleno de verdura y dice «he comido un montón». Volumen no es energía.

✅ El ejercicio de esta semana
Elige un día. Apunta solo los hidratos, con esta lista. Cinco minutos, una vez. Vas a descubrir en qué comida se te caen: suele ser el desayuno o la merienda.

💡 El detalle: cuando el número es alto, no lo hagas todo con arroz integral y fruta con piel. Acabas lleno de fibra antes que de hidratos. Esos días tiran mejor el pan blanco, la miel y el dátil.

Guárdalo como chuleta 📌""", '#hidratos', ('burke', 'datil')),

'B202': ('agua', 'Tu báscula y el color del pis te dicen más que cualquier regla de «dos litros al día».', """🧪 El test (solo tienes que hacerlo una vez por estación)
1️⃣ Pésate sin ropa justo antes de correr una hora.
2️⃣ Apunta cuánto bebes.
3️⃣ Sécate y pésate otra vez al volver.
4️⃣ Suma: kilos perdidos + litros bebidos = lo que sudas por hora.

Ejemplo: sales con 70,0 y vuelves con 69,3. Has bebido 0,4 litros. Sudas 1,1 litros por hora.

🔢 Qué haces con ese número
• No tienes que reponerlo todo mientras corres. Basta con no perder más del 2 % de tu peso. Con 65 kilos, 1,3 kg.
• Con fresco suelen bastar 400-500 ml por hora. Con calor, 600-800.
• Al acabar: 1,25-1,5 litros por cada kilo perdido, a lo largo de las horas siguientes.

🚽 El otro chivato
• Pajizo claro: bien.
• Zumo de manzana: te falta líquido.
• Transparente todo el día: seguramente bebes de más.
Ojo: las vitaminas del grupo B lo tiñen de amarillo fuerte y no significa nada.

⚠️ Si vuelves pesando MÁS que al salir, has bebido demasiado. En pruebas largas puede ser peligroso, porque baja el sodio de la sangre.

💡 El detalle: haz el test un día de frío y otro de calor. Te van a salir números muy distintos. Un mismo plan de agua para todo el año no tiene sentido.

¿Cuánto sudas tú por hora? 👇

📚 Consenso internacional de hiponatremia, 2015""", '#hidratacion', ('agua',)),

'B203': ('horario', 'Una ensalada grande te llena el estómago y deja el depósito casi igual que estaba.', """🧠 Qué ha pasado
Lechuga, tomate y pepino son agua y fibra. Buenísimos para casi todo, menos para lo que viene esta tarde: ritmo fuerte, que tira de hidratos. Llegas lleno y sin gasolina. La peor combinación.

🆘 Ya te la has comido. ¿Y ahora?
• Quedan 2 horas: pan con miel y un plátano. Unos 72 g de hidratos.
• Queda 1 hora: 2 tortitas y 2 dátiles. Unos 50 g.
• Quedan 15 minutos: un dátil, un sorbo de agua, y cambia las series por un rodaje si no vas.

🥗 La ensalada que SÍ vale para un día de series
• 80 g de arroz o pasta en crudo como base (no como adorno)
• 120 g de pollo, atún o 3 huevos
• Tomate, zanahoria y maíz
• 1 cucharada de aceite
• Pan al lado
Son unos 90 g de hidratos. Y acábala 3-4 horas antes.

❌ Lo que mejor quitas ese día
Col, garbanzos, pepitas a puñados y queso curado. Fibra y grasa que se quedan contigo hasta la segunda serie.

💡 El detalle: el orden en el plato lo dice todo. Si la verdura ocupa tres cuartas partes, es un plato de día de descanso. En día de series, la mitad del plato son hidratos.

Pásaselo a tu compi de «hoy algo ligerito» 😅

📚 Athlete's Plate, comité olímpico de EE. UU. · de Oliveira, 2014""", '#series #ensalada', ('plato', 'estomago')),

'B204': ('horario', 'Saltarte el desayuno en una tirada de dos horas es salir con el depósito del hígado a medias.', """🧠 Qué pasa mientras duermes
El hígado mantiene tu azúcar en sangre toda la noche y gasta cerca del 40 % de sus reservas. El músculo sigue lleno. En un rodaje corto no pasa nada. A partir de la hora y pico, ese hueco se nota: piernas huecas, cabeza espesa y un ritmo que no reconoces.

⏱ Qué desayunar según el tiempo que tengas
• 3 horas: 120 g de pan con miel, un plátano y un yogur.
• 1 hora - hora y media: 60 g de pan con miel y un plátano.
• 20 minutos: un plátano, o un vaso de zumo y a la calle.

😩 «Es que a esa hora no me entra nada»
• Empieza por beberlo: isotónica o zumo.
• Tres salidas con medio plátano. Las siguientes, uno entero. El estómago también se acostumbra.
• Si un día no puede ser, adelanta el primer gel al minuto 15-20.

🏃 Y durante
A partir de la hora y media, el desayuno solo no llega: 30-60 g de hidratos por hora, empezando en el minuto 30.

📊 Una revisión de 46 estudios lo resume: comer antes mejora los esfuerzos largos. En los cortos, casi ni se nota.

💡 El detalle: no estrenes desayuno el día de la tirada más larga del plan. Úsalas para ensayar el de la carrera.

Etiqueta a quien siempre dice «he salido sin nada, ya comeré luego» 👀

📚 Aird, 2018""", '#tiradalarga', ('higado', 'ayunas')),

'B205': ('geles', 'Cuando las piernas se apagan «de repente», el fallo suele tener una hora: el gel que no te tomaste.', """🧠 Qué ha pasado
Guardas hidratos para unos 90-120 minutos a ritmo alto. Mientras hay, todo va genial. Cuando quedan pocos, el cuerpo tira más de grasa, que da energía más despacio. Tú empujas igual y el reloj dice otra cosa.

🚨 Las señales, por orden
1️⃣ El mismo ritmo empieza a costar.
2️⃣ Te pones de mal humor o dejas de hablar.
3️⃣ Hambre, frío o piernas de corcho.
4️⃣ Mareo. Aquí se para, no se discute.

🆘 Qué hacer si ya estás ahí
• Camina un minuto y toma 30-40 g de hidratos rápidos: un gel, 40 g de gominolas o dos dátiles. Con agua.
• Espera 10-15 minutos a que haga efecto.
• Vuelve suave. Hoy ya no se recupera el tiempo, se llega.
• ¿Mareo o confusión que no se van? Pide ayuda.

✅ Para que no vuelva a pasar
• Desayuna: 1-3 g de hidratos por kilo, 3-4 horas antes.
• Primera toma en el minuto 30, sin hambre.
• Después, 30-60 g por hora. Pon una alarma en el reloj.
• Sal más despacio: si te aceleras los primeros kilómetros, gastas el depósito antes.

💡 El detalle: el hambre llega tarde. Si esperas a tener ganas de comer, ya vas con media hora de retraso.

¿En qué kilómetro te ha pasado a ti? 👇

📚 Rapoport, PLoS Computational Biology, 2010""", '#tiradalarga', ('muro', 'dosis')),

'B206': ('geles', 'Un corredor comiendo nubes en el km 20 no se ha vuelto loco. Está haciendo justo lo que toca.', """🧠 La lógica
En casa buscas fibra, proteína y grasa buena. Corriendo, durante un rato, buscas lo contrario: hidratos fáciles que salgan rápido del estómago. Por eso funcionan cosas que en una mesa parecen de cumpleaños.

🍬 Cuánto es una ración (unos 30 g de hidratos)
• Nubes de azúcar: 35-40 g
• Miel: 2 cucharadas
• Dátiles: 1 y medio de los grandes
• Gominolas: 40 g
• Pan blanco: 60 g

⏱ Cómo usarlo
• Menos de una hora: agua. No hace falta nada de esto.
• De 60 a 150 minutos: una ración cada 30-60 minutos.
• Más de dos horas y media: hasta 90 g por hora, mezclando glucosa y fructosa y con el estómago entrenado.
Siempre con agua.

✅ Para acertar
• Algo que mastiques bien a tu ritmo. En suave, casi todo. En rápido, gel o bebida.
• Porciones ya cortadas, en una bolsita.
• Dos sabores. En la hora tres lo dulce cansa mucho.

❌ Raro que NO funciona
Frutos secos a puñados, media tableta de chocolate o barritas de proteína en plena tirada. Mucha grasa o proteína, poca gasolina.

💡 El detalle: lo que decide no es si parece sano. Es cuánto hidrato lleva, cuánta grasa y cuánta fibra. Con esas tres cosas eliges tú.

¿Qué es lo más raro que has comido corriendo? Quiero leerlo 👇

📚 Jeukendrup, Sports Medicine, 2014""", '#comidarunner', ('dosis', 'nubes', 'datil')),

'B207': ('agua', 'Hay deportistas que pierden casi cuatro veces más sal que otros en el mismo litro de sudor.', """📊 El dato
Midieron el sudor de 506 deportistas. La media era de unos 825 mg de sodio por litro. Pero iba de unos 420 a más de 1.600. Tu compañero y tú podéis hacer el mismo entreno y necesitar cosas muy distintas.

👕 Señales de que sudas salado
• Cercos blancos en la camiseta, la gorra o los tirantes.
• La piel te rasca al secarte.
• El sudor te pica en los ojos.
• Después de una tirada larga matarías por algo salado.

✅ Qué haces con eso
• Menos de una hora: agua y comes normal. Ya la repones en la comida.
• Más de 90 minutos o con calor: bebida con 300-700 mg de sodio por litro.
• Si sudas muy salado: 1.000 mg por litro o algo más.
• Al acabar: comida con sal de verdad. Pan con jamón, arroz con huevo, un caldo.

🏷 Mira la etiqueta
Si pone «sal», divídelo entre 2,5 y tienes el sodio. 1 g de sal son 400 mg de sodio.

⚠️ Lo que NO significa
• No significa que sudes mal ni que estés deshidratado.
• No es la causa segura de tus calambres: los estudios apuntan más a la fatiga del músculo.
• Si tienes la tensión alta, consúltalo antes de añadir sal.

💡 El detalle: con camiseta blanca no se ve. Haz una tirada con una negra y mira la espalda al secarse.

¿Quién más parece un bacalao al acabar? 🐟

📚 Baker, Journal of Sports Sciences, 2016""", '#sudor', ('sudor', 'calambres')),

'B208': ('proteina', 'Acabas tarde, no hay ganas de cocinar y mañana madrugas. Estas tres cenas se hacen en 15 minutos.', """🥉 Huevos con pan y plátano
3 huevos, 2 rebanadas grandes de pan y un plátano. Más de 25 g de proteína y unos 85 g de hidratos. La de la nevera vacía.

🥈 Ñoquis con pollo y ensalada
120 g de pollo a la plancha: 25-30 g de proteína. Los ñoquis se cuecen en 2-3 minutos. La ensalada, de acompañante, no de plato principal.

🥇 Ñoquis con carne y setas
Hidratos, proteína y verdura cocinada en el mismo plato. La que mejor sienta tarde y con el estómago cansado.

🧠 Por qué esta cena cuenta doble
Repara lo que acabas de entrenar y llena para lo de mañana. Entre que acabas y desayunas pasan diez horas. Es mucho tiempo para dejar al músculo esperando.

🔢 Lo que tiene que llevar
• Hidratos: el equivalente a 80-100 g de arroz en crudo.
• Proteína: 25-40 g.
• Agua: 1,25-1,5 litros por kilo perdido, repartidos.

❌ Lo que te quita sueño
• Fritos y picante a las once.
• Alcohol «para relajar».
• Acostarte con hambre: también te despierta.

😴 ¿Llegas sin hambre?
Un bol de cereales con leche y un plátano. No es la cena ideal, pero gana a no cenar.

💡 El detalle: deja la cena decidida antes de salir a entrenar. A las diez de la noche no se decide bien nada.

¿Cuál harías hoy? 1, 2 o 3 👇""", '#cenasaludable', ()),

'B209': ('previa', 'Cargar hidratos no es cenar un plato gigante de pasta. Son dos días a unos 520 g si pesas 65 kilos.', """🧠 Qué estás haciendo
Llenar el músculo hasta arriba para que el depósito dure más. En un estudio lo consiguieron en un solo día, con unos 10 g por kilo y descanso. No hace falta una semana ni vaciarte antes.

🔢 La dosis: 8-10 g por kilo al día, los 2 días de antes

🍽 Un día de unos 520 g
• Desayuno: 120 g de pan, 2 cucharadas de miel y un plátano → 119 g
• Media mañana: 4 tortitas y 2 dátiles → 64 g
• Comida: 130 g de arroz en crudo y 60 g de pan → 131 g
• Merienda: pan con plátano y miel → 72 g
• Cena: 120 g de pasta en crudo y 60 g de pan → 118 g
• Un vaso de zumo con una comida → unos 20 g
Con algo de pollo, huevo o pescado en comida y cena.

🔁 La parte que casi todos olvidan
No es comer más de TODO. Suben los hidratos y bajan la grasa y la fibra. Si añades pasta con nata, pizza y ensalada enorme, llegas pesado y medio lleno.

✅ ¿Para quién?
• Media y maratón: sí.
• 10 km o menos: no. Tu depósito ya llega.

⚖️ Vas a pesar algo más: cada gramo de hidrato se guarda con 3-4 g de agua. Es normal y te viene bien.

💡 El detalle: reparte en 5-6 tomas. 520 g en dos comidas es una indigestión. En seis, es un día normal con más pan.

Guárdalo para tu próxima carrera 📌

📚 Bussau, 2002""", '#cargadehidratos #maraton', ('carga',)),

'B210': ('geles', '2 dátiles grandes llevan unos 36 g de hidratos. Un gel suele llevar entre 25 y 30.', """⚖️ Dátil contra gel, sin trampas

Gana el dátil en:
• Precio.
• Sabor, si los geles te cansan.
• Ingredientes: uno.

Gana el gel en:
• Ritmo alto. Masticar a 4:00 el kilómetro no tiene gracia.
• Fibra: el gel no lleva. Cada dátil, algo más de 1 g y medio.
• Comodidad: no pegajoso, sin hueso.

⏱ Cuándo usar cada uno
• Rodaje largo suave, trail o caminata: dátil.
• Competición o ritmo de carrera: gel.
• Tirada de más de dos horas: mezcla. Dátil al principio, gel al final.

🔢 Cuánto
• De 60 a 150 minutos: 30-60 g por hora. Son 2-3 dátiles.
• Uno cada 20-25 minutos, mejor que tres de golpe.
• Con agua, siempre.

🎒 Cómo llevarlos
1️⃣ Quita el hueso en casa.
2️⃣ Pártelos por la mitad.
3️⃣ Una pizca de sal si vas a sudar mucho.
4️⃣ A una bolsita con cierre.

❌ Si el estómago se te revuelve fácil en carrera, no te pases de 3 o 4 en toda la tirada: la fibra suma.

💡 El detalle: que sean medjool y blandos. Los pequeños y secos llevan bastante menos y se te hacen bola.

¿Dátil o gel? 👇

📚 Jeukendrup, Sports Medicine, 2014""", '#datiles #geles', ('dosis', 'datil')),

'B211': ('horario', 'El mismo desayuno puede ser el primero o el último de la lista. Lo decide la hora a la que sales.', """Con 1 hora por delante y un entreno exigente:

4️⃣ Ninguno
Sales con el hígado a medias después de toda la noche. En un rodaje corto y suave, pasa. En series, no.

3️⃣ Huevos fritos
3 llevan unos 20 g de grasa. Siguen en el estómago cuando tú ya vas por el segundo kilómetro.

2️⃣ Bol de fruta y chocolate
Tiene hidratos, pero también fibra y algo de grasa. Si te sienta bien, adelante. En pequeño.

1️⃣ Pan con plátano y miel
Unos 72 g de hidratos, casi sin grasa y con poca fibra. Justo lo que pide una hora.

🔄 Ahora con 3 horas por delante
Cambia todo. El bol y los huevos con pan pasan a ser un desayunazo: te da tiempo a digerirlos y aguantas mejor.

🔄 Y después de correr
Los huevos, los primeros. Con pan y fruta tienes proteína e hidratos en el mismo plato.

🧠 La regla
Pregúntate cuánto falta. Menos de una hora: solo hidratos fáciles. Dos horas: añade algo. Tres o más: comida completa.

💡 El detalle que casi nadie cuenta
No hay desayunos malos, hay desayunos a deshora. Antes de borrar un alimento de tu lista, prueba a tomarlo dos horas antes.

¿En qué puesto está el tuyo? 👇

📚 Revisión sobre glucógeno del hígado y ejercicio, 2020 · de Oliveira, 2014""", '#desayuno #ranking', ('higado', 'estomago')),

'B212': ('hidratos', 'Fuerza a la una y series a las ocho se puede. Con un yogur entre medias, no.', """🧠 Dónde está el problema de verdad
La fuerza también gasta hidratos. Si acabas, comes una ensalada y te plantas en la pista, haces series con lo que sobró. Y le echas la culpa a la sentadilla.

🔢 Con menos de 8 horas entre sesiones
• 1-1,2 g de hidratos por kilo y hora, las primeras horas. Con 65 kilos: 65-78 g cada hora.
• 20-40 g de proteína al acabar la primera.
• Bebe hasta que el pis vuelva a ser clarito.

🕐 Un día real
• 13:00 fuerza
• 14:15 comida: 120 g de arroz en crudo, 120 g de pollo y fruta
• 16:00 tortitas de arroz con miel
• 18:30 un plátano
• 20:00 series
• 21:30 cena: pasta, huevos o pescado, y pan

📋 El orden también ayuda
• Primero lo que más te importa ese día.
• Si toca calidad en la pista, que la fuerza no sea a reventar piernas.
• Cuantas más horas entre una y otra, mejor.

✅ La ventaja que nadie dice
Juntar lo duro en un día te deja el siguiente para descansar de verdad. Dos sesiones de fuerza por semana son suficientes para un corredor.

💡 El detalle: ese día es de los que más comida pide de toda la semana. Trátalo como una tirada larga, no como un día de gimnasio.

¿Tú los juntas o los separas? 👇""", '#fuerza #entrenamientohibrido', ()),

'B213': ('geles', 'Se calcula que más de 2 de cada 5 corredores de maratón se quedan casi sin hidratos antes de la meta.', """🧠 Qué es exactamente
Llevas dos depósitos. El de hidratos es pequeño y rápido: 90-120 minutos a ritmo alto. El de grasa es enorme, pero da la energía despacio.
El muro es el momento en que se acaba el primero y te quedas con el segundo. No es la cabeza ni la falta de ganas. Es gasolina.

📍 Por qué siempre hacia el km 30-32
Es donde más se cae el ritmo. Con lo que guardas y lo poco que muchos comen por el camino, la reserva da más o menos hasta ahí.

✅ Las 4 cosas que lo alejan
1️⃣ Salir lleno: 2-3 días a 8-10 g de hidratos por kilo.
2️⃣ Desayunar 3 horas antes: 1-3 g por kilo.
3️⃣ Comer desde el principio: unos 60 g por hora. Primer gel entre el km 5 y el 7, y luego uno cada 5 km.
4️⃣ Salir a tu ritmo. Los primeros 10 km demasiado rápidos gastan hidratos que echarás de menos en el 35.

❌ Lo que no lo quita
• Un gel en el km 30. Llega tarde.
• Beber solo agua.
• «Echarle huevos.»

🔎 ¿Muro o piernas rotas?
Si comes un gel y a los 15 minutos vuelves un poco, probablemente era depósito. Si no cambia nada, seguramente es músculo: te falta tirada larga y fuerza.

💡 El detalle: no todo el mundo choca. Con plan y ensayo, hay quien pasa el 32 sin enterarse.

¿Lo has conocido ya? ¿En qué kilómetro? 👇

📚 Rapoport, 2010 · Smyth, 2021""", '#maraton #elmuro', ('muro', 'dosis')),

'B214': ('proteina', 'En un estudio, una hamburguesa con patatas recuperó igual que las barritas y las bebidas de deporte.', """🔎 El estudio, sin exagerar
11 hombres hicieron 90 minutos de ejercicio duro. Un día recuperaron con productos deportivos y otro con comida rápida, con cantidades parecidas de hidratos. El músculo se rellenó igual y rindieron igual en la prueba siguiente.
No es permiso para vivir de hamburguesas. Es la prueba de que tu cuerpo quiere nutrientes, no marcas.

🍽 Qué tiene que llevar tu plato
• Hidratos: ñoquis, arroz, pasta, patata o pan. La mitad del plato si has entrenado fuerte.
• Proteína: 120 g de carne o pollo, 130 g de pescado o 4 huevos. Son 25-30 g.
• Verdura y algo de aceite.
• Agua.

🥤 Cuándo sí tiene sentido un batido
• Sales de entrenar y no comes en más de dos horas.
• No te entra nada sólido.
• Entrenas otra vez en unas horas.
• Te cuesta llegar a tu proteína (1,6-2,2 g por kilo al día).

🔢 La equivalencia
30 g de proteína en polvo = 120 g de pollo. Ni más ni menos. No tiene nada mágico: es comida cómoda.

❌ El error caro
Batido de proteína solo, y a dormir. Reparas, pero no rellenas: faltan los hidratos. Añade un plátano y pan, o cena.

💡 El detalle: el batido no recupera mejor. Recupera ANTES si la alternativa es no comer nada en tres horas.

¿Eres de batido o de tupper? 👇

📚 Cramer, IJSNEM, 2015""", '#recuperacion #batido', ('comida',)),

'B215': ('hidratos', '«Comes muchísimo.» No: comes lo que entrenas. Y casi nadie en tu mesa entrena como tú.', """🔢 La cuenta que nadie hace
Correr gasta cerca de 1 kcal por kilo y kilómetro. Con 65 kilos y 10 km, unas 650 kcal. Solo para quedarte igual tienes que comer eso de más.

🍽 Un día con 1 hora de entreno (65 kilos, unos 385 g de hidratos)
• Desayuno: 120 g de pan, miel y plátano → 102 g
• Comida: 110 g de arroz en crudo, pollo y pan → 116 g
• Merienda: 4 tortitas y 2 dátiles → 64 g
• Cena: 100 g de pasta en crudo, huevos y pan → 103 g
Más 105-140 g de proteína repartida, verdura y fruta.

🧠 Por qué no es negociable
Si sigues comiendo como quien no entrena, al principio no se nota. Luego llegan el cansancio que no se va, las lesiones que se repiten y los ritmos que no salen.

🗣 Respuestas para la mesa de estas fiestas
• «¿Otra vez arroz?» → Mañana corro 15.
• «¿Todo eso te vas a comer?» → Y el postre.
• «Te va a sentar mal.» → Me sienta mal no comérmelo.

📅 Y no todos los días igual
Descanso: menos hidratos, la misma proteína. Tirada larga: más de todo lo que lleve almidón.

💡 El detalle: el hambre no siempre avisa. Después de un entreno duro muchas veces baja. Por eso hay que saber tu número y no fiarse solo de las ganas.

¿Qué es lo que más te dicen a ti? 👇

📚 Fletcher, 2013 · Schubert, 2014""", '#comidarunner', ('gasto', 'reds')),

'B216': ('proteina', 'Pasar de 2,2 g de proteína por kilo no te hace correr más. Y ocupa el sitio de lo que sí.', """🧠 El problema no es la proteína
Es muy buena, llena mucho y la necesitas. En personas sanas, comer bastante no daña los riñones. El problema es que tu hambre tiene un límite. Si lo gastas en pollo, ya no cabe el arroz.

🔢 Tus dos números (con 65 kilos)
• Proteína: 1,6-2,2 g por kilo → 104-143 g al día
• Hidratos, con una hora de entreno: 5-7 g por kilo → 325-455 g al día
Unas tres veces más hidratos que proteína. Mira tu plato y dime si se parece.

🚨 Señales de que te has pasado al otro lado
• Dices de memoria tu proteína, pero no tus hidratos.
• Merienda de antes de entrenar: un batido.
• Cena: 250 g de pollo y tres hojas de lechuga.
• Tus rodajes van bien y tus series cada vez peor.

🔁 Cómo se arregla
• Deja la proteína en 25-40 g por comida.
• Lo que quites de ahí, ponlo en arroz, pasta, pan o patata.
• Antes de entrenar, hidratos. Después, las dos cosas.

📊 Qué pasa sin hidratos
En marchistas de élite, tres semanas de entreno duro con muy pocos hidratos: ninguna mejora en 10 km. Los que comieron muchos mejoraron un 6,6 %.

💡 El detalle: «alto en proteína» en la etiqueta no lo convierte en comida de corredor. Dale la vuelta y mira también los hidratos.

¿Tú qué cuentas, proteína o hidratos? 👇

📚 Burke, Journal of Physiology, 2017""", '#proteina', ('burke',)),

'B217': ('horario', 'Los ñoquis se hacen en dos minutos. Tardas más en decidir qué pedir a domicilio.', """📝 Para 1 persona con entreno hecho
• Medio paquete de ñoquis
• 120-150 g de carne en tiras (ternera, pollo o pavo)
• Un buen puñado de setas o champiñones
• 1 cucharada de aceite, sal, pimienta y ajo

👨‍🍳 En 10 minutos
1️⃣ Agua a hervir.
2️⃣ Sartén fuerte: carne 3-4 minutos. Aparta.
3️⃣ En la misma sartén, setas y ajo, 4 minutos.
4️⃣ Ñoquis al agua. Cuando flotan, están.
5️⃣ Todo a la sartén un minuto con un poco del agua de cocer. Hace salsa sola.

🧠 Por qué es tan buena después de correr
• Ñoquis: hidratos fáciles, para rellenar.
• Carne: 25-30 g de proteína, para reparar. Y si es ternera, también hierro.
• Setas: sabor y volumen sin caer pesado.

🔁 Ajústala a mañana
• ¿Tirada larga o series? Paquete casi entero y pan.
• ¿Descanso? Menos ñoquis y más setas.
• ¿Sin carne? Garbanzos o tofu, y listo.

❌ Lo que la estropea
Medio brik de nata y un puñado de queso. Está riquísimo, pero es mucha grasa a las diez de la noche. Guárdalo para el domingo.

💡 El detalle: compra dos paquetes y ten siempre uno en la nevera. La diferencia entre cenar bien o cualquier cosa suele ser lo que hay cuando llegas.

Guárdala para hoy 📌""", '#receta #cena', ()),

'B218': ('horario', 'No cambies tu dieta entera el lunes. Prueba siete días con una sola merienda antes de entrenar.', """🧠 Por qué este y no otro
Porque se nota esa misma tarde. Casi todos los cambios de alimentación tardan semanas en dar la cara. Este lo ves en la última serie.

✅ El reto, paso a paso
1️⃣ Mira tus entrenos de esta semana y resta hora y media. Esa es la hora de merendar.
2️⃣ Pon una alarma en el móvil. Sin alarma no pasa.
3️⃣ Elige UNA merienda y repítela toda la semana.
4️⃣ Prepárala la noche antes y métela en la mochila.
5️⃣ Al acabar, apunta del 1 al 5 cómo han ido las piernas al final.

🍯 Elige una
• 2 tortitas de arroz con dátiles y miel: unos 65 g de hidratos
• Pan con plátano y miel: unos 72 g
• Plátano y un puñado de cereales: si vas con prisa

🔢 Para tu peso
Alrededor de 1 g de hidratos por kilo si falta una hora. La mitad si falta media.

❌ Cómo se fastidia el reto
• Cambiar de merienda cada día: no sabrás qué te ha funcionado.
• Compensarlo cenando menos. No. La cena se queda igual.
• Juzgarlo por un solo entreno malo.

💡 El detalle: un hábito aguanta si es aburrido y fácil. Nadie falla por no saber qué comer. Falla porque a las seis no tiene nada a mano.

¿Te apuntas? Escribe «7 DÍAS» y dime cuál eliges 👇""", '#habitos #reto', ('rebote',)),

'B219': ('hidratos', 'Tu músculo no lleva reloj: guarda los hidratos de la cena igual que los del mediodía.', """🧠 De dónde sale el mito
De mirar la hora y no el día entero. Tu cuerpo no tira a la basura lo que comes a partir de las ocho. Si has entrenado por la tarde, a esa hora es justo cuando más lo aprovecha.

✅ Qué hacen esos hidratos por ti
• Rellenan lo que has gastado hoy.
• Dejan el depósito listo para mañana.
• Evitan que te acuestes con hambre, que también quita sueño.

🔢 Cuánto poner esta noche
• Vienes de series o mañana tienes tirada: 100 g de arroz o pasta en crudo, y pan.
• Mañana, rodaje suave: 60-80 g.
• Hoy y mañana descanso: un puñado, y más verdura. Menos, pero no cero.
Siempre con 25-40 g de proteína.

❌ Lo que SÍ te estropea la noche
• Fritos y salsas de nata: siguen en el estómago al acostarte.
• Picante y alcohol: duermes peor.
• Cenar poco y levantarte a las tres a por galletas.

📉 El que se los quita
Entrena por la tarde, cena ensalada, corre a la mañana siguiente y dice que «es lento por las mañanas». No es lento. Va vacío.

💡 El detalle: ¿cenas muy tarde? Mejor arroz blanco, ñoquis o patata que legumbre o integral. Mismos hidratos, menos trabajo para el estómago.

Mándaselo a quien te mira raro cuando cenas pasta 😄

📚 Bussau, 2002 (cuánto se puede llenar el músculo en un día)""", '#cena #mitos', ('carga',)),

'B220': ('geles', 'El estómago también se entrena: dos semanas practicando quitaron cerca de la mitad de las molestias.', """🧠 Por qué te sientan mal
Al correr llega menos sangre al intestino. Le metes de golpe un azúcar concentrado y no sabe qué hacer con él. No es que «no valgas para geles». Es que no lo ha ensayado.

📅 El plan
Semana 1 → medio gel en el minuto 30 de un rodaje suave, con 150 ml de agua.
Semana 2 → medio en el 30 y medio en el 50.
Semana 3 → uno entero en el 30, y otro 40 minutos después.
Semana 4 → lo mismo, pero en una tirada con ritmo de carrera.
¿Una semana va mal? Repítela. No pasa nada.

🔢 A dónde quieres llegar
• De 60 a 150 minutos: 30-60 g de hidratos por hora.
• Más de dos horas y media: hasta 90, si mezcla glucosa y fructosa.

❌ Los 4 fallos de siempre
• Tomarlo sin agua.
• Tomarlo con isotónica.
• Estrenarlo en carrera.
• Empezar por uno con cafeína: a algunos les acelera el intestino.

🔁 Si aun así no hay manera
40 g de gominolas o dos dátiles llevan parecido. Prueba también otra marca: la textura cambia muchísimo de una a otra.

📊 Sin exagerar: ese dato viene de solo 2 estudios. Pero es barato de probar y a mucha gente le funciona.

💡 El detalle: mira qué comiste ANTES. Muchas veces el culpable no es el gel, es la tostada integral con aguacate de hora y media antes.

¿Qué te pasa a ti con los geles? 👇

📚 Martinez, Sports Medicine, 2023""", '#geles', ('intestino', 'dosis')),

'B221': ('horario', 'Ese plato son unos 125 g de hidratos. Para tus 10 km, con la mitad sales servido.', """🧠 Por qué te sobra
Guardas hidratos para unos 90-120 minutos a ritmo alto. Tus 10 km duran menos. No tienes que «llenar para la carrera»: tienes que salir con energía fresca y el estómago vacío de cosas lentas.

🔢 Para 10 km
• 2-3 horas antes: desayuno o comida normal, con pan, arroz o pasta.
• 1 hora antes: 2 tortitas, 2 dátiles y un poco de miel. Unos 60 g.
• Durante: agua, si hace calor.
• Después: come con hidratos y 20-40 g de proteína.

📏 ¿Y para otras distancias?
• 5 km: medio plátano si hace horas que no comes.
• Media maratón: el plato entero, 2-3 horas antes. Y uno o dos geles si vas a tardar más de hora y media.
• Maratón: el plato entero 3 horas antes, después de dos días de carga. Y unos 60 g por hora durante.

❌ Lo que se ve en cualquier carrera
Gente con cinturón de geles, dos bidones y sales para un 10K. Y al lado, gente saliendo a una tirada de dos horas con un café. Los dos lo tienen al revés.

🧪 Haz la prueba
Dos sábados, mismo circuito. Uno con el plato entero una hora antes y otro con la mitad. Apunta estómago y piernas.

💡 El detalle: comer de más antes de un esfuerzo corto no da más energía. Da más peso en el estómago.

¿Qué comes tú antes de un 10K? 👇""", '#10k', ('dosis', 'datil')),

'B222': ('suplementos', 'La remolacha puede ayudarte a correr un poco mejor. Pero solo si haces bien tres cosas.', """1️⃣ La hora
Sus nitratos tienen que transformarse en tu cuerpo. Eso tarda 2-3 horas. Si te la bebes en el calentamiento, te hará efecto en la ducha.

2️⃣ La boca
Las bacterias de tu lengua hacen parte del trabajo. El enjuague antibacteriano las barre, y con ellas buena parte del efecto. Ese día, cepillo y ya.

3️⃣ La dosis
En los estudios funcionan unos 8-16 mmol de nitrato: entre 500 y 1.000 mg. Un par de rodajas en la ensalada no llegan con seguridad, porque el contenido cambia mucho de una a otra. Por eso se usa zumo concentrado. Busca los mg de nitrato en la etiqueta. Si no los pone, no la compres para esto.

📅 Cómo probarla
• Antes de un entreno de ritmo, no de la carrera.
• Una toma, 2-3 horas antes, con tu comida normal.
• También sirve tomarla varios días seguidos antes de competir.

⚖️ Para quién merece la pena
La mejora es pequeña. Y cuanto más entrenado estás, menos se nota. Si aún no desayunas bien ni comes en las tiradas largas, empieza por ahí: ganarás mucho más.

⚠️ Para que no te asustes
• El pis y las heces pueden salir rosas. Es normal.
• A algunos les revuelve el estómago.
• Si tomas medicación para la tensión, pregunta antes a tu médico.

💡 El detalle: de los cinco suplementos con pruebas, este es de los últimos que añadiría. Primero comida, luego cafeína y creatina.

¿La has probado?

📚 Consenso de expertos, Sports Medicine, 2022 · Govoni, 2008""", '#remolacha #nitratos', ('nitrato',)),

'B223': ('proteina', 'Misma proteína al día, mejor repartida: cerca de un 25 % más de síntesis muscular en un estudio.', """🔎 Qué hicieron
Un grupo comió 30 g en cada comida. El otro, 10 en el desayuno, 15 en la comida y 65 en la cena. Mismo total. El primero fabricó más músculo a lo largo del día. Eran solo 8 personas, así que no es la Biblia, pero encaja con lo que se recomienda.

🧠 Por qué
El músculo aprovecha una cantidad cada vez. Si le das casi toda por la noche, se pasa el día entero esperando.

🔢 Tu reparto con 65 kilos (unos 120 g al día)
• Desayuno: 3 huevos, pan y un vaso de leche → unos 30 g
• Comida: 120 g de pollo con arroz → unos 30-35 g
• Después de entrenar o merienda: atún, pavo o 30 g de proteína en polvo → unos 25 g
• Cena: 130 g de pescado y pan → unos 30 g

✅ El cambio más fácil
Arregla el desayuno. Tostada con mermelada y café son unos 5 g. Añade huevos, pavo, queso fresco o leche y ya estás en el grupo bueno.

🌙 ¿Entrenas muy fuerte?
30-40 g antes de dormir ayudan a reparar por la noche. Requesón, yogur o leche.

❌ Lo que no hace falta
• Comer proteína cada dos horas.
• Pasar de 2,2 g por kilo al día.
• Quitar arroz para meter más pollo. Los hidratos siguen siendo tu gasolina.

💡 El detalle: piensa en enchufes. Tres o cuatro cargas al día, no una sola por la noche.

¿Cuánta llevaba tu desayuno de hoy? 👇

📚 Mamerow, Journal of Nutrition, 2014""", '#proteina', ('reparto',)),

'B224': ('geles', 'Una maratón de 4 horas son unos 7 geles. Si sales con dos en el bolsillo, ya sabes cómo acaba.', """📅 2 días antes
8-10 g de hidratos por kilo. Con 65 kilos, 520-650 g al día. Arroz, pasta, pan blanco, zumo y miel. Menos fibra y menos grasa.

🌅 Esa mañana
Desayuno 3 horas antes, el mismo de tus tiradas: pan con miel, plátano y tu café. Entre 1 y 3 g de hidratos por kilo.

🏃 En carrera (4 horas)
• Minuto 30: primer gel. Todavía te sentirás genial. Ese es el momento.
• Después, uno cada media hora: 1h, 1h30, 2h, 2h30, 3h y 3h30.
• Total: 7. Llévate 8.
• Con agua en cada avituallamiento, 150-250 ml. Nunca con isotónica.
• Entre 50 y 60 g de hidratos por hora, según tu gel.

🧠 Por qué tan pronto
Tu depósito da para 90-120 minutos a ritmo alto. No comes para el kilómetro en el que estás, comes para el que viene dentro de media hora.

✅ Tres cosas que haría si fuera tu primera
1️⃣ Ensayar el plan completo en tres tiradas largas.
2️⃣ Escribir los minutos de cada gel en la mano.
3️⃣ Caminar mientras bebes en los avituallamientos. Pierdes segundos y ganas estómago.

❌ Y una que no: nada nuevo ese día. Ni gel, ni desayuno, ni zapatillas.

💡 El detalle: pon la alarma del reloj cada 30 minutos. En el km 28 ya no se piensa bien.

¿Cuál va a ser la tuya? Dime ciudad y fecha 👇

📚 Rapoport, 2010 · Jeukendrup, 2014""", '#primeramaraton', ('muro', 'dosis', 'carga')),

'B225': ('geles', 'En montaña, 10 km pueden ser una hora o pueden ser dos y media. Por eso no se come por kilómetros.', """⏱ Come por reloj
• Menos de una hora: agua.
• De 1 a 2 horas y media: 30-60 g de hidratos por hora.
• Más de dos horas y media: sube poco a poco hacia 90, si ya lo has entrenado.
Alarma cada 20-30 minutos y una toma pequeña cada vez.

⛰ Cuándo comer en cada terreno
• Subida andando: el mejor momento. Vas lento y masticas bien.
• Llano: geles y bebida.
• Bajada: el estómago bota. Traguito y bocado pequeño, pero no te saltes la toma.

🎒 Qué llevar
• Dulce: gel, dátiles, gominolas, membrillo.
• Salado: bocadillitos de pan blanco con pavo, patata cocida con sal.
Pasadas tres horas de dulce, lo salado salva carreras.

➕ Lleva para una hora más de lo previsto
Te puedes perder, puede cambiar el tiempo o puedes tardar más. Un gel de sobra casi no pesa. Una pájara a dos horas del coche, muchísimo.

💧 Agua
400-800 ml por hora según el calor. Mira ANTES dónde hay fuentes. Con 300-700 mg de sodio por litro si pasas de hora y media.

💡 El detalle que casi nadie cuenta
Practica abrir y tragar con el chaleco puesto y las manos frías. Suena tonto hasta que llevas veinte minutos peleándote con un gel a 1.800 metros.

Nada nuevo el día de la carrera. En casa todo parece fácil.

¿Dulce o salado en el monte? 👇

📚 Jeukendrup, Sports Medicine, 2014""", '#trailrunning', ('dosis',)),

'B226': ('horario', 'Tus primeras series no se ganan a base de sufrir. Se ganan con la merienda y con no salir a muerte.', """⏱ Antes
• 3 horas antes: comida normal con arroz o pasta. Poca fibra y poca grasa.
• 1-2 horas antes: plátano y pan. Unos 55 g de hidratos.
• 15 minutos: un sorbo de agua y a calentar bien.

💧 Durante
Agua entre series si hace calor. No necesitas geles: entre calentar y acabar suele ser poco más de una hora.

🍽 Después
En las dos horas siguientes, un plato de verdad: hidratos y 20-40 g de proteína. Ñoquis con pollo, arroz con huevo o bocadillo de atún. No tiene más misterio.

🤢 «Me dan ganas de vomitar»
Nos ha pasado a casi todos. Suele ser una de tres:
1️⃣ Comiste hace menos de hora y media algo pesado.
2️⃣ No comiste nada en seis horas.
3️⃣ Saliste a hacer la primera como si fuera la última.
Las dos primeras las arregla la comida. La tercera, el reloj: que la última salga igual que la primera.

🧠 Por qué la comida importa más aquí que en un rodaje
A ritmo alto tiras sobre todo de hidratos. En un trote suave hay margen para salir justo. En las series no.

❌ No te compres todavía
Preentreno, beta-alanina ni sales. Primero dos meses merendando y durmiendo 7-9 horas.

💡 El detalle: elige siempre la misma merienda en día de series. Así, si un día sale mal, sabrás que no fue la comida.

¿Cuándo son tus primeras? 👇""", '#series #empezaracorrer', ('estomago',)),

'B227': ('geles', '40 g de gominolas llevan unos 30 g de hidratos. Lo mismo que muchos geles y bastante más baratas.', """🧠 Qué son en realidad
Azúcar y jarabe de glucosa. Casi sin grasa y sin fibra. En la mesa de la oficina eso es un problema. En el km 15 es exactamente lo que buscas.

✅ Cuándo sí
• Tiradas de más de hora y media.
• Entrenos de bici o montaña largos.
• Entre dos sesiones del mismo día, cuando no te entra comida.

❌ Cuándo no aportan
• Rodaje de 40 minutos. Agua.
• Tarde de sofá. Un día no pasa nada, pero no las llames «recuperación».
• Como merienda diaria: la fruta y el pan te dan lo mismo y algo más.

🔢 Cómo usarlas
• 60 a 150 minutos: 30-60 g de hidratos por hora. Son 40-80 g de gominolas.
• Tres o cuatro cada 10-15 minutos, mejor que el puñado entero.
• Con agua. Pegadas al paladar no hacen nada.

⚖️ Gominola contra gel
• A ritmo suave: empate.
• A ritmo de carrera: gel. Masticar y respirar fuerte a la vez no se lleva bien.
• Con mucho frío se ponen duras. Con calor se funden. Pruébalas antes.

🏷 Mira la etiqueta
Busca unos 75-80 g de hidratos por 100 g. Y que no sean «sin azúcar»: llevan polialcoholes, y tu intestino se va a enterar en el peor momento.

💡 El detalle: pésalas una vez en casa y cuenta cuántas son 40 g. Ya no tendrás que volver a pesarlas nunca.

¿Cuál es tu favorita? 😄

📚 Jeukendrup, Sports Medicine, 2014""", '#gominolas', ('dosis',)),

'B228': ('horario', '46 estudios comparados: comer antes mejora los esfuerzos largos. En los cortos, casi no cambia nada.', """🧠 Qué pasa en ayunas
Tu hígado ha gastado cerca del 40 % de sus reservas por la noche. El músculo sigue lleno. Por eso un trote de 40 minutos sale bien y una tirada de dos horas acaba fatal.
Usas más grasa como combustible ese rato, sí. Pero eso no se ha traducido en correr más rápido.

✅ Cuándo está bien
• Rodaje suave de menos de una hora.
• Si te sienta mejor así o vas justo de tiempo.
• Si anoche cenaste con hidratos.

❌ Cuándo no
• Series, ritmo o cuestas.
• Tirada larga.
• Si doblas sesión ese día.
• Si vienes de lesión, estás muy cansado o se te ha ido la regla. Ahí sobra cualquier hueco sin comer.

🍌 El punto medio que casi nadie prueba
Medio plátano o un vaso de zumo. No es un desayuno, no pesa y ya no sales de cero.

🍳 Al volver
Que no se te haga mediodía. Desayuno completo en la hora siguiente: pan o avena, fruta y 25-30 g de proteína.

📅 Una regla sencilla
Uno o dos días por semana, los suaves. Los días importantes se desayuna.

💡 El detalle: correr en ayunas no te hace más duro ni mejor corredor. Es una opción de agenda. Si te gusta, bien. Si lo haces por obligación, te lo puedes ahorrar.

¿Team ayunas o team tostada? 👇

📚 Aird, Scandinavian Journal of Medicine & Science in Sports, 2018""", '#ayunas', ('ayunas', 'higado')),

'B229': ('suplementos', 'El bicarbonato de la cocina puede mejorarte un 800. También puede dejarte en el baño a la hora de la salida.', """🧠 Qué hace
En esfuerzos muy intensos el músculo se vuelve ácido. El bicarbonato ayuda a sacar esa acidez y aguantas un poco más antes de que las piernas se bloqueen.

✅ Dónde funciona
Esfuerzos a tope de entre 30 segundos y 12 minutos: 400, 800, 1.500, un 3.000 rápido, series cortas o remo.

❌ Dónde no
Maratón, media, trail o rodajes. Ahí te frena quedarte sin hidratos, no la acidez.

🔢 Cómo se usa en los estudios
• 0,2-0,3 g por kilo. Con 65 kilos, 13-20 g. Es bastante.
• Entre 1 y 3 horas antes.
• Para que siente mejor: unas 3 horas antes, repartido y con una comida rica en hidratos.

🚽 El precio
Hinchazón, náuseas, vómitos o diarrea. Le pasa a mucha gente. Por eso se prueba en un entreno, cerca de un baño, y empezando por la dosis baja.

⚠️ Mejor que no
• Si tienes la tensión alta o problemas de riñón: 13 g ya llevan más de 3,5 g de sodio.
• Si compites en tres días y no lo has probado nunca.

📋 Antes de pensar en esto
¿Meriendas antes de las series? ¿Duermes 7-9 horas? ¿Usas bien la cafeína? Las tres te dan más y no te mandan corriendo a ningún sitio.

💡 El detalle: si no compites en distancias cortas, ya puedes olvidarte de él. Y eso también es una buena noticia.

¿Lo has probado? Cuenta sin vergüenza 😅

📚 Grgic, posición de la ISSN, 2021""", '#bicarbonato #atletismo', ('bicarbonato',)),

'B230': ('hidratos', 'El turrón no se paga corriendo. Se disfruta, y mañana entrenas con el depósito lleno.', """🎄 Lo que NO tienes que hacer
• Correr «para gastarlo». Correr es tu deporte, no un castigo.
• Saltarte el desayuno del día siguiente.
• Pasar dos días a ensalada.
Entrenar sin gasolina no arregla nada: solo entrenas peor.

✅ Dale la vuelta
Una cena de fiesta lleva pan, patata, postre y buena proteína. Es bastante parecido a una carga de hidratos con familia. Aprovéchala.

📅 Así lo haría
• El día de la cena: rodaje suave por la mañana y merienda. No llegues a la mesa con hambre de lobo.
• Al día siguiente: tirada larga con el depósito lleno, sin prisa y a la hora que quieras.
• ¿Has dormido poco? Pásala un día y haz 40 minutos tranquilos.
• El 31, San Silvestre si te apetece.

🍽 En la mesa
• Marisco, carne o pescado: tu proteína.
• Pan, patata o pasta: tus hidratos.
• 30 g de turrón son unos 14 g de hidratos y 9 de grasa. Un trozo no cambia nada.
• Agua entre copa y copa. El alcohol te estropea el sueño, y eso sí se nota al correr.

🌅 A la mañana siguiente
Pan con miel y un plátano, aunque cenaras mucho. Y dale una hora antes de salir.

💡 El detalle: dos semanas de fiestas no estropean un año de entreno. Un enero a base de restricciones, sí puede.

¿Sales a correr estos días? ¿Cuándo? 👇

📚 Composición del turrón: Distribución y Consumo, 2006""", '#navidad #navidadrunner', ('turron',)),

'B231': ('agua', 'Te tomas la cápsula de sales por los calambres. Y lo que mejor corta un calambre es estirar.', """🧠 Qué dicen los estudios
El calambre del corredor apunta sobre todo a un músculo cansado que se queda enganchado, no a que te falte sal. Estirarlo y bajar el ritmo es lo que más ayuda en el momento. Entrenar el ritmo de carrera y la fuerza, a la larga.

✅ Para qué sí sirven
• Más de hora y media con calor.
• Si sudas muy salado: cercos blancos en la ropa.
• Para retener mejor lo que bebes y que te apetezca beber.

🔢 Cuánto
• 300-700 mg de sodio por litro de bebida.
• 1.000 o algo más si sudas muy salado.
• En un vaso de medio litro, entre 150 y 350 mg.

❌ Cuándo te sobran
• Rodaje de una hora: agua.
• Con isotónica que ya lleva sodio.
• En seco, sin agua: te sentarán fatal.

🏷 Dale la vuelta al bote
Hay pastillas con mucha vitamina y magnesio y muy poco sodio. Mira los mg de SODIO por pastilla y calcula cuántas necesitas por litro.

⚠️ Lo más importante
Las sales no te protegen si bebes de más. El sodio de la sangre baja sobre todo por exceso de líquido. Bebe según tu sudor, no «todo lo que puedas».

📊 Y sin exagerar: cuando se ha medido, tomar sodio durante la carrera casi nunca ha mejorado el tiempo.

💡 El detalle: apunta cuándo te dan los calambres. Si es siempre al final y a ritmo de carrera, el bote de sales no es tu solución. El entrenamiento, sí.

¿En qué kilómetro te dan? 👇

📚 Nelson y Churilla, 2016 · Consenso de hiponatremia, 2015""", '#calambres #sales', ('calambres', 'sales', 'agua')),

# ---------- 27/12: 5 formatos nuevos (B232-B246) ----------
'B232': ('horario', 'A 60 minutos de salir, a tu estómago solo le va bien una cosa: hidratos fáciles.', """✅ Qué sí
• Pan con miel: 60 g de pan y 2 cucharadas. Unos 64 g de hidratos.
• 4 tortitas de arroz y 2 dátiles. Otros 64 g.
Con 65 kilos es 1 g de hidratos por kilo, justo lo que buscas a esa hora.

❌ Qué evitar (ahora, no siempre)
• Huevos fritos: 3 llevan unos 20 g de grasa. La grasa frena el estómago.
• Ñoquis con carne: tienen hidratos, sí, pero también grasa y mucha cantidad. Es un platazo para 3 horas antes.

🔎 Truco para decidir sin mirar etiquetas
1. ¿Brilla de grasa?
2. ¿Es integral o lleva muchas semillas?
3. ¿Llena el plato entero?
Con un solo sí, déjalo para después de correr.

⏱ ¿Y si queda menos?
• 30 minutos: la mitad de la ración.
• 15 minutos: un dátil y un sorbo de agua.

🏃 Cuándo te lo puedes saltar
Rodaje suave de 40 minutos y comiste hace tres horas. Sal tranquilo.

💡 El detalle: si nunca comes antes de correr, no estrenes la ración entera en un día de series. Empieza con media tostada en un rodaje suave y sube poco a poco. El estómago también se acostumbra.

¿Qué tomas tú una hora antes? 👇

📚 de Oliveira, Sports Medicine, 2014""", '#antesdecorrer', ('estomago', 'intestino')),

'B233': ('horario', 'Los huevos fritos son un gran desayuno. A una hora de salir a correr, son el peor de los cuatro.', """🔎 Los 4 platos, uno a uno
1️⃣ Pan con 2 dátiles: unos 66 g de hidratos, casi sin grasa. ✅
2️⃣ 4 tortitas y 3 dátiles: unos 82 g. Muy fácil de digerir. ✅
3️⃣ 3 huevos fritos: unos 20 g de grasa y casi nada de hidratos. ❌
4️⃣ Tostada con plátano y miel: unos 72 g. ✅

🧠 Qué pasa con el 3
La grasa sale despacio del estómago. Empiezas a correr, la sangre se va a las piernas y el huevo se queda donde estaba. Resultado: peso, ardor o flato… y la gasolina sin llegar.

🔁 ¿Y si te encantan los huevos?
• 3-4 horas antes: adelante, con pan y fruta.
• 2 horas antes: uno, cocido, con más pan.
• Después de correr: pasan a ser el número 1. Unos 19 g de proteína para reparar y pan para recargar.

🏃 ¿Importa siempre?
En un rodaje muy suave quizá ni lo notes. Cuanto más aprietas, más se nota.

💡 El detalle: la crema de cacahuete y el aguacate juegan en el equipo del huevo. Son sanísimos y lentos. Mucha gente culpa al gel, y era la tostada de aguacate.

¿Habías acertado? Dime tu número 👇

📚 de Oliveira, Sports Medicine, 2014""", '#desayuno', ('estomago',)),

'B234': ('hidratos', 'Quitar los hidratos no se nota el primer día. Se nota el día que quieres apretar.', """🔢 Haz la cuenta de «solo he quitado un poco»
• El pan de la comida (60 g): -30 g
• El arroz de la cena (80 g en crudo): -62 g
• El plátano de media mañana: -25 g
• La merienda, 2 tortitas y 2 dátiles: -50 g
Total: unos 167 g menos.

Con 65 kilos y una hora de entreno necesitas entre 325 y 455 g al día. Te acabas de quitar entre un tercio y la mitad.

🧠 Qué hace el cuerpo
Tira más de la grasa. Suena bien, pero la grasa pide más oxígeno para ir al mismo ritmo. O sea, el mismo esfuerzo te lleva más despacio.

📊 La prueba
Marchistas de élite, tres semanas de entreno duro. Con muchos hidratos mejoraron un 6,6 % en 10 km. Con casi ninguno, nada.

🔁 Cómo los devuelves
1️⃣ Primero, la merienda de antes de entrenar.
2️⃣ Después, la base de la cena: que sea la mitad del plato.
3️⃣ Por último, el pan y la fruta.
Cambia uno cada tres o cuatro días y apunta cómo van las piernas.

💡 El detalle: en un día de descanso sí necesitas menos, 3-5 g por kilo. El fallo no es comer menos un martes libre. Es comer igual de poco el jueves de series.

¿Cuál quitaste tú primero? 👇

📚 Burke, Journal of Physiology, 2017""", '#hidratos', ('burke',)),

'B235': ('horario', 'Comes a las dos y entrenas a las ocho: seis horas sin repostar. La merienda es la parada.', """🍽 El plato del vídeo
4 tortitas de arroz, 2 dátiles y 1 cucharada de miel: unos 80 g de hidratos en tres minutos. Con 65 kilos, tómalo entre 60 y 90 minutos antes.

🔢 Ajústalo
• Falta 1 hora: alrededor de 1 g de hidratos por kilo.
• Falta media hora: la mitad.
• Toca rodaje suave y corto: con 2 tortitas y miel vas bien.

🧠 ¿De verdad se nota tanto como en el vídeo?
No, ahí está exagerado 😅 Nadie pasa de tumbado a volar por una tortita. Lo que sí cambia es el final: la última serie se parece más a la primera, porque queda gasolina.

🎒 Tres meriendas que aguantan en la mochila
• Tortitas y dátiles en un táper.
• Bocadillo de plátano y miel.
• Plátano y una bolsita de cereales.

❌ Lo que no cuenta como merienda para entrenar
• Un café a secas.
• Un puñado de almendras.
• Solo un batido de proteína.
Son buenas cosas, pero apenas llevan hidratos.

💡 El detalle: si comes tarde, a las cuatro, y entrenas a las siete, no necesitas otra comida. Con un plátano media hora antes tienes de sobra. Cuenta horas, no meriendas.

¿A qué hora comes y a qué hora entrenas? Te digo qué haría 👇

📚 Jeukendrup y Killer, 2010""", '#merienda', ('rebote',)),

'B236': ('suplementos', 'El café te tapa el cansancio. No te llena el depósito. Por eso solo café se queda a medias.', """🔎 Quién hace qué
• Cafeína: hace que el mismo ritmo te cueste menos.
• Pan con dátiles: pone la gasolina para mantenerlo.
Uno es el pie en el acelerador. El otro, lo que hay en el tanque.

🌅 Por qué importa más por la mañana
Mientras duermes, tu hígado gasta cerca del 40 % de sus reservas. Con café te sientes despierto, pero sales igual de vacío.

✅ Cómo lo haría
• 60-75 minutos antes: una tostada (60 g de pan) con 2 dátiles. Unos 66 g de hidratos.
• 45-60 minutos antes: el café.
• Al salir: un sorbo de agua.
¿Madrugas mucho? Un dátil y el café. Ya es mejor que nada.

🔢 Cuánta cafeína
En los estudios funciona con 3-6 mg por kilo. Con 65 kilos son 195-390 mg, y un café lleva unos 100. Empieza por uno y prueba en entrenos.

🏃 Cuándo sí te vale solo el café
Rodaje suave de menos de una hora. En esfuerzos cortos, comer antes casi no cambia nada. En los largos, sí.

❌ Y cuándo te sobra: si entrenas por la tarde-noche. Seis horas antes de dormir todavía te empeora el sueño.

💡 El detalle: si el café te manda al baño, tómalo antes, no lo quites. Con 90 minutos de margen, muchos sustos pasan en casa.

📚 Guest, 2021 · Aird, 2018""", '#cafe #cafeina', ('cafeina', 'higado', 'ayunas')),

'B237': ('horario', 'Ñoquis con carne a las cinco son gasolina para las ocho. A las siete, son una piedra.', """🧠 Por qué cambia tanto
Ese plato lleva hidratos, proteína, grasa y bastante cantidad. Todo bueno, pero necesita tiempo. Si sales antes, la sangre se va a las piernas y la digestión se queda a medias.

⏱ Cuánto tiempo pide cada cosa
• Plato completo: 3-4 horas.
• Plato pequeño, con poca grasa: 2 horas.
• Pan con miel o tortitas con dátiles: 1 hora.
• Un dátil o una cucharada de miel: 15 minutos.

📅 Llévalo a tu día
Entrenas a las 7:00 → la comida completa es la cena de ayer. Al levantarte, algo pequeño.
Entrenas a las 14:00 → desayuno fuerte a las 10:00 y un plátano a las 13:30. Comes al volver.
Entrenas a las 20:00 → comida a las 14:00 y merienda a las 18:45. O el plato de ñoquis a las 16:30.

🔢 ¿Cuánto en ese plato grande?
Entre 1 y 3 g de hidratos por kilo. Con 65 kilos, de 65 a 195 g. La parte baja para un día normal y la alta para tirada larga o carrera.

❌ Ojo con esto: quitarle los ñoquis y dejar la carne no lo hace más ligero. Le quitas justo la gasolina.

💡 El detalle: antes de culpar a un alimento, cámbialo de hora. Muchos «esto me sienta mal» son en realidad «esto me lo comí tarde».

Pásaselo a quien siempre corre con flato 😅

📚 de Oliveira, Sports Medicine, 2014""", '#digestion', ('estomago',)),

'B238': ('horario', 'El pan con miel va rápido y los huevos van lentos. Los dos son buenos, pero a horas distintas.', """🚦 El semáforo de antes de correr

🟢 Menos de 1 hora
Pan blanco, tortitas de arroz, miel, mermelada, plátano maduro, dátiles.

🟡 Unas 2 horas
Yogur con cereales, avena, bocadillo de pavo, un huevo cocido con pan.

🔴 3 horas o más
Huevos fritos, aguacate, queso curado, frutos secos a puñados, legumbres, ensalada grande.

Rojo no es malo. Rojo es «dale tiempo».

🧠 Qué decide el color
• Grasa: la que más frena el estómago.
• Fibra: genial todo el año, incómoda con el trote.
• Cantidad: hasta el arroz blanco pasa a rojo si te comes una fuente.

🔢 Cuánto, con 65 kilos
• 1 hora antes: unos 65 g de hidratos. Son 60 g de pan y 2 cucharadas de miel.
• 3 horas antes: entre 65 y 195 g, según lo que toque.

🏃 Y según el entreno
Series o ritmo fuerte: respeta el semáforo. Rodaje suave: tienes más margen, porque al estómago le llega más sangre.

🔁 Después de correr se le da la vuelta
Los rojos ya son bienvenidos. Huevos, aguacate, garbanzos: aquí suman proteína y energía.

💡 El detalle: tu semáforo puede ser algo distinto al mío. Hay quien desayuna avena una hora antes y va perfecto. Si a ti te funciona en series, no lo toques.

Guárdatelo y míralo antes del próximo entreno 📌

📚 de Oliveira, Sports Medicine, 2014""", '#antesdecorrer', ('estomago',)),

'B239': ('hidratos', '4 tortitas, 4 dátiles y miel: unos 117 g de hidratos. Mucha gente les tiene miedo. Tus piernas, no.', """🔢 ¿Es mucho?
Con 65 kilos y una hora de entreno necesitas entre 325 y 455 g al día. Ese plato es entre una cuarta y una tercera parte. Visto así, ya no asusta.

🧠 ¿Y el azúcar?
Para tu músculo, el del dátil, el de la miel y el del gel acaban siendo lo mismo: gasolina. Lo que cambia es el momento.
• Antes, durante y al acabar un entreno fuerte: juega a tu favor.
• Un domingo de sofá: mejor fruta entera, avena, patata y legumbre.

📊 Qué pasa si los limitas entrenando duro
En marchistas de élite, tres semanas con casi nada de hidratos: gastaban más oxígeno al mismo ritmo y no mejoraron en 10 km. Los que sí comieron hidratos mejoraron un 6,6 %.

✅ Dónde ponerlos primero
1️⃣ Antes de entrenar: 1 g por kilo, una hora antes.
2️⃣ Durante, si pasas de hora y media: 30-60 g por hora.
3️⃣ Al acabar: en la siguiente comida, medio plato de arroz, pasta o patata.
El resto del día se llena casi solo.

❌ Limitar no siempre es a propósito
Mucho entreno y cenas «ligeras» también es limitar, aunque no lo llames así.

💡 El detalle: el día de descanso baja la cantidad, no a cero. 3-5 g por kilo. Ese día es cuando rellenas lo de ayer.

¿Qué hidrato te da más miedo? Te digo cuándo lo pondría 👇

📚 Burke, 2017 · Jeukendrup, 2014""", '#hidratos', ('burke', 'dosis')),

'B240': ('horario', 'Al despertar, tu hígado tiene cerca de un 40 % menos de reservas. Salir así a apretar es ir en desventaja.', """⏱ Qué tomar según los minutos que tengas
• 10 minutos: un dátil o una cucharada de miel. Unos 18 g de hidratos.
• 30 minutos: un plátano. Unos 25 g.
• 1 hora: 4 tortitas y 2 dátiles. Unos 64 g.
No hace falta madrugar más. Hace falta dejarlo hecho la noche antes.

😵 «Es que por la mañana no me entra nada»
Bébetelo:
• 300 ml de zumo: unos 30 g de hidratos.
• Medio litro de isotónica: otros 30 g.
Y cena un poco mejor. Lo que no entra a las seis entra a las nueve de la noche.

🧠 Qué se queda vacío y qué no
El depósito del músculo no baja mientras duermes. El del hígado, sí, y es el que mantiene el azúcar en sangre. Por eso sales bien y te apagas a mitad.

🏃 ¿Siempre hay que comer antes?
No. Revisando 46 estudios, comer antes mejora los esfuerzos largos y apenas cambia los cortos.
• Rodaje suave de menos de una hora: puedes salir en vacío.
• Series, tirada larga o competición: come algo.

❌ El error típico: salir en vacío, ir a rastras y pensar que te falta forma.

💡 El detalle: empieza por la dosis más tonta, una cucharada de miel, durante dos semanas. Cuando el estómago la acepte, pasa al plátano. Casi nadie falla si empieza así de fácil.

¿Tú sales en vacío o con algo? 👇

📚 Aird y col., 2018""", '#desayuno', ('higado', 'ayunas')),

'B241': ('hidratos', 'El entreno de mañana empieza en la cena de hoy. El desayuno solo lo remata.', """⏪ Marcha atrás, paso a paso

🏃 Sales a correr
Aquí ya no hay nada que arreglar. Lo que llevas es lo que hay.

⏪ 1 hora antes
2 tortitas de arroz, 2 dátiles y 1 cucharada de miel: unos 65 g de hidratos. Rellena lo que tu hígado ha gastado durmiendo.

⏪ La noche antes
Aquí llenas las piernas. El plato, por partes:
• La mitad, hidratos: ñoquis, arroz, pasta o patata.
• Un cuarto, proteína: carne, pescado o huevos.
• Un cuarto, verdura. Poca si madrugas para apretar.

⏪ Ayer al acabar de entrenar
Sí, también cuenta. Esa comida empezó a rellenar lo de hoy.

🔧 ¿Ha fallado un paso? Plan B
• Cenaste poco: haz un desayuno más grande y dale 2-3 horas.
• No te da tiempo a desayunar: un dátil al salir y otro a los 30 minutos.
• Fallaron los dos: cambia las series por un rodaje. No pasa nada.

📅 No todos los días son iguales
Mañana toca suave → cena normal.
Mañana toca series o tirada larga → esta cena manda.

💡 El detalle: cenar mucho una noche no arregla una semana de comer poco. El depósito se llena con varias comidas seguidas, no con una sola gigante.

¿Qué cenas la noche antes de una tirada larga? 👇

📚 Revisión sobre glucógeno del hígado y ejercicio, 2020 · Athlete's Plate""", '#cena', ('higado', 'plato', 'carga')),

'B242': ('horario', 'Acabar tirado en el suelo no siempre es haberlo dado todo. A veces es no haber comido.', """1️⃣ Dos horas sin comer nada
Tu depósito da para unos 90-120 minutos a ritmo alto.
✅ Si vas a pasar de hora y media, 30-60 g de hidratos por hora: un gel o 2 dátiles cada 30-40 minutos, desde el principio.

2️⃣ Salir sin desayunar
El hígado amanece con cerca de un 40 % menos de reservas.
✅ Con una hora, pan con miel. Con diez minutos, un dátil. Algo siempre es mejor que nada si toca apretar.

3️⃣ Cenar poco la noche antes
Una crema y un yogur no llenan las piernas para mañana.
✅ La mitad del plato, hidratos. Con 65 kilos, unos 80-100 g de arroz o pasta en crudo.

🔍 ¿Cuál es el tuyo? Mira cuándo te hundes
• Vas bien y te apagas pasada la hora y media → el 1.
• Vas pesado desde el primer kilómetro → el 2 o el 3.
• Vas mal toda la semana, también en los suaves → comes poco en general.

🧪 Compruébalo
Cambia solo una cosa en la próxima tirada, la que más te suene, y deja lo demás igual. Así sabrás cuál era.

🩺 Si comes y duermes bien y llevas semanas arrastrándote, no lo tapes con geles. Pide una analítica.

💡 El detalle: el cansancio bueno se va en un día. Si el miércoles sigues pagando la tirada del domingo, mira primero el plato.

¿Cuál de los 3 te ha pasado? 👇

📚 Jeukendrup, Sports Medicine, 2014""", '#tiradalarga', ('dosis', 'higado', 'plato', 'reds')),

'B243': ('horario', '15 minutos: un dátil. 1 hora: pan con plátano y miel. 3 horas: un plato completo. Guárdatelo.', """🔢 Las cantidades, con 65 kilos

🕒 3 horas antes: de 65 a 195 g de hidratos
Ejemplo: 100 g de arroz en crudo, pan y una fruta, unos 133 g. Más pollo, pescado o huevos. Poca grasa y poca verdura.

🕐 1 hora antes: unos 65 g
60 g de pan, medio plátano y 1 cucharada y media de miel. O 4 tortitas y 2 dátiles.

⏳ 15 minutos antes: unos 18 g
Un dátil o una cucharada de miel, con un sorbo de agua.

🧩 No son tres comidas. Elige
• Comiste hace 3 horas y vas a rodar: no necesitas más.
• Comiste hace 3 horas y tocan series: suma solo el dátil.
• Llevas 5 o 6 horas sin comer: la de 1 hora es obligatoria.
• Acabas de levantarte: la de 1 hora si puedes, y si no, el dátil.

📅 Ejemplo, entreno a las 19:00
Plato completo a las 16:00, o comida a las 14:00 y pan con miel a las 18:00.

⚠️ ¿Te da un bajón al empezar?
A algunas personas les pasa si toman algo dulce entre 30 y 60 minutos antes. Se va en unos minutos y casi nunca empeora el rendimiento. Prueba a tomarlo justo antes de calentar.

💡 El detalle: cuanto menos falta, más pequeño y más simple. Si dudas entre dos opciones, quédate con la más aburrida.

¿A qué hora entrenas tú? 👇

📚 Jeukendrup y Killer, 2010 · de Oliveira, 2014""", '#antesdecorrer', ('rebote', 'estomago', 'previo')),

'B244': ('geles', 'El depósito de hidratos no avisa con tiempo. Cuando notas que se acaba, ya vas tarde.', """🔋 Los 5, con su arreglo

1️⃣ Series en ayunas
El ritmo fuerte tira de hidratos y el hígado amanece a medias.
✅ Un plátano 30 minutos antes. O pan con miel una hora antes.

2️⃣ Cenar poco
✅ La mitad del plato, arroz, pasta o patata. Sobre todo si mañana aprietas.

3️⃣ El primer gel en el km 30
Un gel no es un botón: tarda en llegar a las piernas. Y el depósito da para 90-120 minutos a ritmo alto.
✅ El primero, sobre el minuto 30. Después, uno cada media hora.

4️⃣ Dos horas solo con agua
El agua hidrata, no alimenta.
✅ 30-60 g de hidratos por hora: gel, 2 dátiles o 40 g de gominolas cada 30-40 minutos.

5️⃣ Acabar y no comer nada
✅ Come en la siguiente comida, con hidratos y 25-40 g de proteína. ¿Vuelves a entrenar en menos de 8 horas? Entonces, cuanto antes.

🔢 ¿Cuánto gastan de verdad?
No son iguales. En un rodaje suave de 40 minutos ninguno te arruina el día. En una tirada larga, el 3 y el 4 se pagan esa misma mañana.

💡 El detalle: casi nadie comete los cinco. Pero dos juntos, cenar poco y salir en ayunas, se notan más que cualquier zapatilla.

¿Cuántos has hecho este mes? Sé sincero 👇

📚 Jeukendrup, Sports Medicine, 2014""", '#5errores', ('dosis', 'higado', 'muro')),

'B245': ('hidratos', 'Con descanso y muchos hidratos, tu depósito puede llenarse en un solo día. Con ensalada, no.', """🔋 ¿Con cuánta batería sales tú?

🔴 En reserva
Llevas dos días entrenando fuerte con cenas ligeras. Las piernas pesan ya en el calentamiento.

🟡 A medias
Cenaste bien, pero sales sin desayunar. Vas bien hasta que toca apretar.

🟢 Llena
Hidratos en la cena de ayer, algo una hora antes y el día anterior suave.

🔢 Cuánto carga cada día (con 65 kilos)
• Descanso o suave: 3-5 g por kilo → 195-325 g
• 1 hora de entreno: 5-7 g por kilo → 325-455 g
• 1-3 horas duras: 6-10 g por kilo → 390-650 g

🏁 Para una maratón, al 100 %
En un estudio, con unos 10 g por kilo y descanso, los músculos se llenaron en 24 horas. Yo me daría dos días, que es más cómodo para el estómago.

📈 ¿La báscula sube un poco esos días?
Normal. Cada gramo de hidratos se guarda con 3 o 4 de agua. No es un problema, es gasolina.

❌ Lo que no carga la batería
• El café: te despierta, no te llena.
• La proteína: repara, pero no es la gasolina del ritmo fuerte.

💡 El detalle: cargar batería es comer y también aflojar. Si la víspera haces 15 km «para soltar», gastas lo que estás metiendo.

¿Rojo, amarillo o verde? Dime cómo llegas hoy 👇

📚 Bussau, 2002 · Burke, 2017""", '#hidratos', ('carga', 'burke')),

'B246': ('geles', 'En una tirada de 2 horas, comer algo cada 30 minutos te da unos 45 g de hidratos por hora.', """⏱ El plan del vídeo
• Minuto 30: 2 dátiles grandes → unos 36 g
• 1 hora: 1 gel → unos 25 g
• 1 hora y media: 40 g de gominolas → unos 30 g
Total: unos 91 g. Siempre con unos sorbos de agua.

🧠 ¿Por qué empezar tan pronto, si todavía voy bien?
Porque no comes para ahora. Comes para dentro de media hora. Si esperas a notar el bajón, llega cuando ya no lo arreglas.

🔁 Cámbialo por lo que te guste (25-30 g cada uno)
• 1 plátano
• 60 g de pan con un poco de miel
• 400-500 ml de isotónica

❌ Tres fallos
• Gel e isotónica a la vez: demasiado azúcar de golpe.
• Gel sin agua.
• Estrenarlo el día de la carrera.

🏃 ¿Cuándo no hace falta?
Si corres menos de 75 minutos y has comido antes, con agua vas bien.

📈 Si ahora no tomas nada
Tirada 1: solo la del minuto 30.
Tirada 2: suma la de 1 hora.
Tirada 3: las tres.
Practicar dos semanas redujo cerca de la mitad las molestias de estómago en los estudios.

💡 El detalle: mezcla dulce y neutro. A la hora y media de solo geles, mucha gente ya no puede con el sabor. Un trozo de pan salva el plan.

¿Tú qué llevas en el bolsillo? 👇

📚 Jeukendrup, 2014 · Martinez, 2023""", '#tiradalarga', ('dosis', 'intestino', 'datil', 'nubes')),

# ---- B247-B266 (28/12): formatos mejorados ----
'B247': ('geles', '4 tortitas de arroz llevan los hidratos de 1 gel. Ponles 4 dátiles y miel y casi llegas a 5.', """
🔢 Las respuestas (1 gel = 25 g de hidratos)
1️⃣ 4 tortitas de arroz: 28 g → 1 gel
2️⃣ 60 g de pan y 4 dátiles grandes: 102 g → 4 geles
3️⃣ 60 g de pan, un plátano y una cucharada de miel: 72 g → casi 3
4️⃣ 4 tortitas, 4 dátiles y una cucharada de miel: 117 g → casi 5

🤔 Entonces, ¿para qué sirve un gel?
Para cuando no puedes masticar. Va en un bolsillo, casi no lleva fibra y se toma en diez segundos a ritmo de carrera. No es mejor comida: es comida más cómoda.

⏱ Cuándo gana cada uno
• Antes de entrenar: el plato. Sacia más y cuesta mucho menos.
• Rodaje largo y suave: dátil, plátano o gominolas.
• Ritmo de competición: gel con agua.

📏 Tus 25 g, sin báscula
• 1 plátano
• 50 g de pan
• 1 cucharada y media de miel
• 1 dátil y 1 tortita

⚠️ Ojo con el dátil en carrera
4 dátiles llevan unos 6 g de fibra. Desayunando ni lo notas. Corriendo a tope, puede que sí.

💡 El detalle: mira la etiqueta de tu gel. Los hay de 20 g y los hay de 40. Contar «geles» sin leer eso es contar vasos sin saber el tamaño.

¿Cuántas acertaste? Sin trampas 👇""", '#geles', ('dosis', 'datil')),
'B248': ('horario', 'Tu plato favorito no está mal. Igual solo está mal puesto en el reloj.', """
🍽 Las respuestas
1️⃣ Bol de fruta, crema y chocolate → 2 horas antes
Lleva hidratos, pero la crema y el chocolate suman grasa y la fruta suma fibra. Dale margen.
2️⃣ Tortitas con dátiles → 1 hora antes
Hidratos y poco más. Con 65 kilos te basta con 4 tortitas y 2 dátiles: unos 64 g.
3️⃣ Huevos con pan y plátano → al acabar
Unos 24 g de proteína para reparar, y pan y fruta para rellenar.
4️⃣ Ñoquis con carne y setas → 3 horas antes
Mucha gasolina, pero es un plato grande. Necesita tiempo.

🔧 Cómo adelantar un plato en el reloj
¿Te apetece el bol y solo queda una hora? Quita la crema, quita el chocolate y ponte la mitad. Menos grasa, menos fibra y menos cantidad: ya puede ir más cerca de correr.

🕖 Ejemplo si entrenas a las 19:00
• 14:00 comida normal
• 18:00 tortitas con dátiles
• 20:30 cena con huevos, pan y fruta
No hace falta usar los cuatro. Con dos bien puestos, cumples.

💡 El detalle: el ritmo también mueve la hora. Lo que te sienta bien antes de un rodaje suave puede repetirte en unas series. Cuanto más fuerte, más margen.

¿Cuál elegiste? Dime el número y a qué hora entrenas 👇

📚 de Oliveira, Sports Medicine, 2014""", '#antesdecorrer', ('estomago',)),
'B249': ('horario', '3 platos para tres horas antes, 3 para una hora antes y 3 para cuando acabas. Guárdatelo.', """
🕒 3 horas antes: plato grande
• Ñoquis con carne y setas
• Bol de açaí con plátano, frutos rojos, crema de cacahuete y chocolate
• Tostada con plátano y canela

🕐 1 hora antes: hidratos fáciles
• 4 tortitas de arroz con 2 dátiles
• Pan con plátano y miel (en ración completa, 72 g)
• Pan con dátiles: 60 g de pan y 2 dátiles, unos 66 g

🔁 Al acabar: hidratos y proteína
• Pollo con ñoquis y ensalada
• Huevos con pan, plátano y arándanos
• Sushi de salmón (sí, cuenta: arroz y pescado)

🧠 La regla que hay detrás
Antes, cuanto menos falta, más simple. Después, cuanto más completo, mejor. Si entiendes esto, puedes cambiar los nueve platos por los tuyos.

🔢 Con 65 kilos
• 3 horas antes: 65-195 g de hidratos
• 1 hora antes: unos 65 g
• Al acabar: 20-40 g de proteína en las dos horas siguientes, y hidratos

🛒 La compra que los hace casi todos
Pan, tortitas de arroz, dátiles, plátanos, miel, ñoquis, huevos y pollo. Ocho cosas.

💡 El detalle: no necesitas nueve. Elige uno de cada fila, repítelos tres semanas y deja de pensar cada tarde qué te toca.

¿Cuál de los nueve te comías ahora mismo? 👇

📚 de Oliveira, Sports Medicine, 2014""", '#recetasfitness', ('estomago', 'datil')),
'B250': ('proteina', 'Al acabar de correr te faltan dos cosas: hidratos y proteína. Un café no lleva ninguna.', """
🏆 Los cuatro, puntuados
☕ Café: ni rellena ni repara. Tómalo por gusto, no como recuperación.
🥣 Bol de fruta con chocolate: rellena, pero va corto de proteína.
🍯 Tortitas, dátiles y miel: rellena muy bien. Repara poco.
🍗 Pollo, ñoquis y ensalada: rellena y repara.

🔢 Qué buscas
• 20-40 g de proteína en las dos horas siguientes. 120 g de pollo ya son unos 25-30 g.
• Hidratos: si hoy ya no entrenas más, los de tu comida normal. Si repites en menos de 8 horas, 1-1,2 g por kilo cada hora al principio.

🔧 ¿Elegiste otro? Se arregla
• Café → con un bocadillo de atún al lado.
• Bol → añade yogur griego o un vaso de leche.
• Tortitas → con 3 o 4 huevos, o un batido de proteína.

😶 «Es que al acabar no tengo hambre»
Es normal: el ejercicio puede quitarla un rato. No te fíes del hambre, fíate de la hora. Empieza por algo que se beba: leche con cacao, yogur líquido.

❌ El fallo que más se repite
Entrenar a las ocho, llegar a las diez y cenar una ensalada porque «es tarde». Justo el día que más hacía falta.

💡 El detalle: prepara el plato ANTES de salir a correr. Con la ducha dada y el plato hecho, no negocias con nadie.

¿Qué número elegiste tú? 👇

📚 Schubert, 2014""", '#recuperacion', ('gasto',)),
'B251': ('proteina', '3 huevos: 19 g de proteína y 20 g de grasa. Al acabar te ayudan. Justo antes, te frenan.', """
🧠 Por qué cambia tanto
Antes de correr, tu estómago tiene prisa y la grasa es lo que más tarda en salir de él. Además, la proteína no es la gasolina del ritmo fuerte.
Después ya no hay prisa. Ahora sí quieres proteína para reparar, y la grasa deja de molestar.

🍳 El plato del vídeo, sumado
• 3 huevos: 19 g de proteína
• 60 g de pan: 30 g de hidratos y unos 5 g de proteína
• 1 plátano: 25 g de hidratos
Total: unos 24 g de proteína y 55 g de hidratos. Está en el rango de 20-40 g que buscas al acabar.

⏱ ¿Cuándo puedo comer huevos antes?
• 3 horas o más: sin problema.
• 2 horas: uno cocido, con pan.
• 1 hora: mejor pan con miel, y los huevos te esperan.

📈 Si has entrenado muy fuerte
Sube el pan, no los huevos. Otra rebanada y un vaso de zumo rellenan más que un cuarto huevo.

🕘 ¿Entrenas a primera hora?
Es el orden perfecto: un plátano al salir y este plato al volver. Mismo desayuno, partido en dos.

💡 El detalle: fritos, a la plancha o cocidos llevan la misma proteína. Lo que cambia es el aceite. Si solo tienes dos horas, cocidos o a la plancha.

¿Tú los tomas antes o después? 👇

📚 de Oliveira, Sports Medicine, 2014""", '#huevos', ('estomago', 'reparto')),
'B252': ('hidratos', 'De un día de descanso a uno de 20 km, tus hidratos pueden doblarse. Tu proteína, no.', """
🔢 Con 65 kilos
• Descanso: 3-5 g de hidratos por kilo → 195-325 g
• 20 km: 6-10 g por kilo → 390-650 g
• Proteína: 104-143 g, los dos días igual

➕ De dónde salen 210 g más sin comer raro
1. Desayuno, 2-3 horas antes: 60 g de pan, plátano y miel → 72 g
2. Durante (unas 2 horas): 45 g por hora → 90 g
3. Al llegar: 60 g de pan y un vaso de zumo → 50 g
Y la comida y la cena, como siempre. Ya está el doble.

🧠 Por qué no hace falta más carne
Lo que gastas de más corriendo a buen ritmo son sobre todo hidratos. Más filete no rellena ese hueco.

⚠️ Si tu descanso es justo la víspera
Come por arriba del rango, o un poco más. El depósito de mañana se llena hoy. Descansar y cenar ensalada es el combo que hace pesada la tirada del domingo.

🔁 Y el día después
Tampoco vuelvas al mínimo de golpe. Tus músculos siguen rellenándose. Come como un día de entreno normal.

❌ El error típico
Comer igual los siete días y «compensar» con un gel. Un gel son 25 g. Aquí faltaban 200.

💡 El detalle: mira tu semana y marca los dos días más duros. Cambia solo esos dos. No hace falta complicarse los otros cinco.

¿Qué día te toca la larga? 👇""", '#tiradalarga', ('gasto',)),
'B253': ('geles', 'Llegar vacío al km 30 no se arregla con un gel. Tu intestino tiene un límite por hora.', """
🧠 El límite que casi nadie conoce
De un solo tipo de azúcar absorbes unos 60 g por hora. Mezclando glucosa y fructosa, y con práctica, hasta unos 90. Da igual cuánta prisa tengas: no entra más.

🔢 Haz la cuenta (maratón en 4 horas, 60 g por hora)
• Empiezas en el minuto 30: te da tiempo a meter unos 210 g.
• Empiezas en el km 30, sobre las 2 h 50: unos 70 g.
Diferencia: 140 g, más de 5 geles. Eso ya no lo recuperas.

⏱ Un plan que se recuerda corriendo
• Primer gel: minuto 30.
• Después: uno cada 25-30 minutos.
• Siempre con agua, 150-250 ml.
• Pon una alarma en el reloj. En el km 25 nadie se acuerda de nada.

🙅 «Es que en el minuto 30 voy genial»
Justo por eso. Con el estómago tranquilo y el ritmo controlado, entra bien. En el km 30, con el cuerpo al límite, sienta mucho peor.

🏃 ¿Y si corro una media?
Más de hora y media: misma idea, con 1 o 2 geles. Menos de 75 minutos: con agua y un buen desayuno vas bien.

💡 El detalle: ensáyalo en tus tiradas largas a la misma hora y con el mismo gel. En los estudios, dos semanas practicando quitaron cerca de la mitad de las molestias.

¿En qué km te tomas tú el primero? 👇

📚 Jeukendrup, 2014 · Martinez, 2023""", '#maraton', ('dosis', 'intestino', 'muro')),
'B254': ('horario', '«Sano» no significa «bueno para correr dentro de una hora». Pregúntale al reloj, no a la etiqueta.', """
🥣 El bol
Fruta, crema y chocolate. Comida de la buena. Pero lleva grasa y fibra, y las dos hacen que el estómago vaya despacio. A una hora de correr, viaja contigo.

🍞 El pan con miel
Tiene peor fama y hoy gana. Casi todo son hidratos, casi nada de grasa y muy poca fibra. 60 g de pan y 2 cucharadas de miel: unos 64 g.

🕵️ Sanos que te la juegan antes de correr
• Aguacate
• Frutos secos a puñados
• Legumbres
• Pan con muchas semillas
• Ensalada grande

😴 Aburridos que funcionan
• Pan blanco
• Arroz blanco
• Miel y mermelada
• Plátano maduro
• Tortitas de arroz

🧠 Qué pasa ahí dentro
Al correr fuerte, la sangre se va a las piernas y al estómago le llega menos. Entre un 30 y un 50 % de los deportistas de resistencia tiene molestias alguna vez. Cuanto menos trabajo le dejes, mejor.

✅ No hay que elegir bando
El bol, 3 horas antes o cuando vuelvas. El pan con miel, una hora antes. Los dos caben el mismo día.

💡 El detalle: la fibra y las grasas buenas son para el resto del día. No son el problema. El problema es la hora.

¿Cuál es ese «sano» que a ti te sienta fatal corriendo? 👇

📚 de Oliveira, Sports Medicine, 2014""", '#antesdecorrer', ('estomago',)),
'B255': ('horario', 'En el km 15 se nota quién ha desayunado. A veces, más que quién ha entrenado más.', """
🧠 Qué pasa por dentro
Mientras duermes, el hígado gasta cerca del 40 % de sus reservas. El músculo sigue cargado, pero el hígado es el que mantiene tu azúcar en sangre. Si sales sin comer, los primeros kilómetros engañan. Los últimos, no.

🔎 Qué dicen los estudios
Una revisión de 46 trabajos vio que comer antes mejora los esfuerzos largos. En los cortos, casi no cambia nada. Por eso para 30-40 minutos suaves puedes salir sin desayunar.

🍞 Tu desayuno para 15 km (con 65 kilos)
• 2-3 horas antes: 90 g de pan, plátano y 2 cucharadas de miel. Unos 104 g de hidratos.
• 1 hora antes: 4 tortitas y 2 dátiles. Unos 64 g.
• 15 minutos antes: un dátil o media isotónica.

🧪 Compruébalo tú
Dos domingos, mismo recorrido y mismo ritmo. Uno sin desayunar y otro desayunado. Apunta en el km 5, 10 y 15 dos cosas: pulso y esfuerzo del 1 al 10. Compara los del km 15.

⏱ 15 km a 5:30 son 1 hora y 22 minutos
Estás en la frontera. Si vas a ritmo fuerte, lleva un gel para el minuto 40.

💡 El detalle: si por la mañana no te entra nada, bébetelo. Un vaso de zumo y un yogur líquido cuentan. Y cena bien la noche antes, que es medio desayuno hecho.

¿Tú sales desayunado o en ayunas? 👇

📚 Aird, 2018""", '#tiradalarga', ('higado', 'ayunas')),
'B256': ('horario', 'Comer lo mismo para 40 minutos que para 2 horas es pasarte un día y quedarte corto el otro.', """
📏 Tu tabla (con 65 kilos)

🟢 40 minutos suaves
Nada especial. Si comiste hace 3 o 4 horas, sal. Agua y listo.

🟡 1 hora fuerte
4 tortitas y 2 dátiles, una hora antes: 64 g de hidratos.

🟠 2 horas
60 g de pan, plátano y miel, dos o tres horas antes: 72 g. Y durante, 30-60 g por hora desde el minuto 30.

🔴 Maratón
Dos días de carga: 8-10 g por kilo al día, unos 520-650 g. El desayuno solo termina el trabajo.

⚖️ ¿Pesas otra cosa?
Una hora antes, cuenta 1 g de hidratos por kilo:
• 55 kilos → 55 g
• 75 kilos → 75 g

🧠 Por qué manda la duración
Tu depósito aguanta unos 90-120 minutos a ritmo alto. Si vas a gastar un trozo pequeño, no hay nada que rellenar. Si lo vas a vaciar, sales lleno y repones por el camino.

❌ Los dos fallos de siempre
• Gel y barrita para un rodaje de 40 minutos.
• Un café para una tirada de dos horas.

💡 El detalle: suave y fuerte no gastan lo mismo. Si tus 40 minutos son series, súbete al escalón de «1 hora fuerte».

¿Qué te toca mañana? Dímelo y te digo escalón 👇

📚 Bussau, 2002 · Jeukendrup, 2014""", '#nutriciondeportiva', ('carga', 'dosis')),
'B257': ('hidratos', '¿Entrenas más que nunca y vas igual? Antes de sumar otro día, mira qué estás cenando.', """
🔍 Señales de que falta comida, no entreno
• Las series no salen y antes sí.
• Duermes mal y te levantas cansado.
• Te lesionas o te resfrías cada dos por tres.
• De noche arrasas con la despensa.
• Si tienes la regla: se retrasa o desaparece.

🔢 La cuenta que casi nadie hace
Cada 10 km de más a la semana gastan unas 650 kcal con 65 kilos. Si subiste de 30 a 50 km y comes igual, ese hueco lo pagan tu descanso y tus músculos.

🍽 Una cena que entrena contigo
• 90 g de pasta o arroz en crudo, o un buen plato de ñoquis
• 120 g de carne o pollo, 130 g de pescado o 4 huevos
• Verdura cocinada y un chorro de aceite
• Fruta o yogur

🧪 Prueba de 14 días
1. No subas ni un kilómetro.
2. Añade hidratos a la cena los días de entreno.
3. Apunta cada mañana sueño y ganas, del 1 al 10.
Si la nota sube, ya sabes qué faltaba.

⚠️ Y si no mejora
Cansancio de meses, lesiones repetidas o sin regla: consulta con un profesional. Comer de menos hay que descartarlo antes de hablar de sobreentrenamiento.

💡 El detalle: entrenar no te hace mejor. Te hace mejor recuperarte de lo que entrenas. Y eso empieza en el plato.

¿Qué cenaste ayer? Cuéntamelo sin filtros 👇

📚 Consenso del COI, 2023""", '#recuperacion', ('reds', 'gasto')),
'B258': ('hidratos', 'La noche antes de una tirada larga, cenar «ligero» es salir mañana con menos gasolina.', """
🍽 Cómo se monta el plato
• La mitad: ñoquis, arroz, pasta, patata o pan
• Un cuarto: pollo, pescado, huevos o tofu
• Un cuarto: verdura, mejor cocinada
• Un poco de aceite, sin pasarte

🔢 Para 65 kilos
100-120 g de arroz o pasta en crudo y una rebanada de pan. Unos 95-110 g de hidratos en una sola comida.

🌙 4 cenas de víspera
1. Arroz con pollo y calabacín
2. Pasta con atún y tomate
3. Tortilla de patata con pan
4. Ñoquis con pavo

🧠 Por qué importa tanto esta cena
Es la última comida grande antes de correr. Durante la noche, el hígado gasta cerca del 40 % de sus reservas. Si además cenaste una ensalada, empiezas la mañana en desventaja.

🚫 Lo que esa noche mejor no
• Fritos y salsas de nata
• Legumbres
• Crudités a kilos
• Ese restaurante que nunca has probado

🕘 ¿Cenas tarde?
Quita verdura y grasa, y deja el arroz. Es lo que antes se digiere.

💡 El detalle: ¿no te entra tanto? Repártelo. Un plato más pequeño y, de postre, un plátano con miel: 42 g de hidratos que no pesan nada.

¿Qué cenas tú la víspera? Te digo si cambiaría algo 👇

📚 Athlete's Plate, Reguant-Closa, 2019""", '#tiradalarga', ('higado', 'plato')),
'B259': ('previa', 'Si tu San Silvestre sale a las seis, lo importante pasa entre las dos y media y las cinco.', """
⏪ Marcha atrás (salida a las 18:00)
• 17:00 → medio plato como el del vídeo: 2 tortitas, 2 dátiles y un poco de miel. Unos 60 g de hidratos.
• 14:30 → plato completo con poca grasa: 100 g de arroz en crudo o ñoquis, 120 g de pollo, pan y fruta.
• Entre las 14:00 y las 16:00 → agua a sorbos, entre 325 y 650 ml con 65 kilos.
• Mañana → desayuno normal. El tuyo.

🕐 ¿Tu salida es a otra hora?
• 10:00 → desayuno a las 7:00 y un plátano a las 9:00.
• 17:00 → comida a la una y media, tortitas a las 16:00.
• 20:00 → comida a las 14:00, pan con miel a las 17:30 y un dátil a las 19:30.

🎒 En la mochila
Tortitas, un par de dátiles, agua y algo de abrigo para el cajón.

❌ Tres clásicos del 31
• Vermut con patatas a la una.
• Llegar a las seis sin nada desde el desayuno.
• Llevar geles para un 10K. No los necesitas.

🍇 Después de meta
En las dos horas siguientes, 20-40 g de proteína e hidratos. El primer plato de la cena ya te sirve. Y las uvas también suman.

💡 El detalle: sal los dos primeros kilómetros más lento de lo que te pide el cuerpo. Con música y disfraces, todo el mundo sale volando.

¿A qué hora sales tú? Te digo cuándo comer 👇""", '#sansilvestre #10k', ('previo', 'estomago')),
'B260': ('geles', 'El muro no aparece en el km 30. Llevas desde el 5 corriendo sin repostar.', """
⏪ Rebobinando
• Km 30: el ritmo se cae. En los estudios, la caída suele llegar pasado el 30-32.
• Km 20: todavía vas bien. Es lo que más engaña.
• Km 10: «no tengo hambre, luego».
• Km 5: aquí tocaba el primero.

⏱ ¿En qué km es tu minuto 30?
• A 5:00 por km → km 6
• A 6:00 por km → km 5
• A 7:00 por km → km 4
Desde ahí, repite cada 30 minutos.

📍 Ejemplo a 6:00 por km
Km 5, 10, 15, 20, 25, 30 y 35. Siete geles de 25-30 g, siempre con agua. Son unos 50-60 g por hora.

🧠 Por qué te hundes
A ritmo alto, tu depósito dura unos 90-120 minutos. Una maratón, el doble o más. Lo que falta lo tienes que ir metiendo tú.

🆘 ¿Ya estás en el muro?
1. Baja el ritmo o camina el avituallamiento.
2. Gel con agua, o isotónica. Las dos cosas a la vez, no.
3. Dale un rato antes de volver a apretar.
No es magia, pero suele salvar la meta.

🧪 Antes del día
Haz al menos tres tiradas con este mismo plan. El estómago también se entrena.

💡 El detalle: escribe los kilómetros de tus geles en el brazo o en el dorsal. En el 25, el cerebro ya no hace cuentas.

¿En qué km te hundiste tú? 👇

📚 Smyth, 2021 · Jeukendrup, 2014""", '#maraton', ('muro', 'dosis', 'intestino')),
'B261': ('horario', 'Antes de culpar a tus piernas, rebobina 24 horas. Muchas veces el fallo está en el menú.', """
🕵️ El interrogatorio (5 preguntas)
1. ¿Qué comiste en las 3 horas de antes?
Solo café → la próxima, pan con miel una hora antes.
2. ¿Hubo hidratos a mediodía?
Ensalada y poco más → añade 80 g de arroz o pasta en crudo.
3. ¿Qué cenaste ayer?
Nada o casi nada → empezaste a medias.
4. ¿Qué entrenaste ayer?
Pierna en el gimnasio → es fatiga normal. No es que hayas empeorado.
5. ¿Cómo dormiste?
Menos de lo normal → baja el ritmo, no la comida.

📓 El diario de 4 líneas
Al acabar cada entreno apunta: qué comiste antes, qué cenaste, horas de sueño y nota del 1 al 10. En tres semanas compara tus tres mejores y tus tres peores. Casi seguro que ves un patrón.

✅ El menú que repite un buen día
• Comida: arroz, pollo y fruta
• 1 hora antes: 4 tortitas y 2 dátiles
• Después: huevos, pan y yogur

⚠️ ¿Un mal día? Normal
Uno suelto no significa nada. Tres semanas seguidas, sí: come más, descansa y, si sigue, consulta.

🙅 Lo que no arregla un mal entreno
Repetirlo mañana para «quitarte la espina». Con el depósito igual de vacío, sale igual o peor.

💡 El detalle: apunta también los días buenos. Copiar lo que hiciste bien es mucho más fácil que descubrir qué hiciste mal.

¿Cuál de las cinco te pilla a ti? 👇""", '#entrenamiento', ('higado', 'reds')),
'B262': ('previa', 'El domingo corres con lo que comiste viernes y sábado. El desayuno solo termina el trabajo.', """
📅 Tu agenda (con 65 kilos)

VIERNES: empieza la carga
8-10 g de hidratos por kilo, unos 520-650 g. Más pan, arroz y fruta madura. Menos ensalada, integral y fritos.

SÁBADO: igual, pero más fácil
• 8:30 pan con miel y plátano
• 11:30 tortitas y dátiles
• 14:00 arroz o pasta con pollo
• 17:30 pan con mermelada y zumo
• 20:30 cena normal y temprano: ñoquis o patata con pescado
Trote muy corto o descanso.

DOMINGO: rematas
• 3 horas antes: 60-90 g de pan, plátano y miel. Entre 72 y 90 g de hidratos.
• 2-4 horas antes: 325-650 ml de agua, a sorbos.
• Minuto 30 de carrera: primer gel.

🧠 Por qué no vale todo el sábado por la noche
520 g en una cena no caben. En cinco o seis comidas durante dos días, casi ni te das cuenta.

🧳 Si viajas, llévalo contigo
Pan de molde, miel, plátanos, tortitas y tus geles. La feria y el hotel no son sitio para probar cosas.

⚖️ Te verás algo hinchado
Cada gramo de hidratos se guarda con 3 o 4 de agua. Es señal de que está funcionando.

💡 El detalle: haz un ensayo de sábado y domingo antes de tu tirada más larga. Así, el día de la carrera solo repites.

¿Cuál es tu próxima maratón? 👇

📚 Bussau, 2002""", '#maraton', ('carga', 'previo')),
'B263': ('hidratos', 'Cada dátil grande suma 18 g. Con cuatro ya tienes los hidratos de 90 g de arroz en crudo.', """
➕ La suma del vídeo
• 4 tortitas de arroz → 28 g
• 4 dátiles grandes → 72 g
• 1 cucharada de miel → 17 g
Total: 117 g de hidratos

📋 Apréndete estos y sumas cualquier merienda
• 1 tortita de arroz → 7 g
• 1 dátil grande → 18 g
• 1 cucharada de miel → 17 g
• 1 plátano → 25 g
• 1 rebanada de pan de 30 g → 15 g
• 1 vaso de zumo → 20 g
• 100 g de arroz en crudo → 78 g

⏱ ¿Cuándo te comes 117 g?
Con 65 kilos, unas dos horas antes de una tirada larga.
• Si falta una hora: la mitad, unos 60 g.
• Si solo ruedas 45 minutos suaves: con un par de tortitas te sobra.

🧮 Tu turno: pan, plátano y miel
2 rebanadas (30) + 1 plátano (25) + 1 cucharada (17) = 72 g. ¿Ves? Sin app.

🧠 Por qué te sirve saber sumar
Porque dejas de comer «sano» a ojo y empiezas a comer para el entreno que toca. La misma merienda es corta para dos horas y demasiado para treinta minutos.

💡 El detalle: pesa tu cucharada de miel y tu trozo de pan UNA vez. Hay cucharadas de 10 g y cucharadas de 30. Después ya vas a ojo toda la vida.

Suma tu merienda de hoy y déjame el número 👇

📚 Datos de composición: USDA""", '#hidratos', ('datil',)),
'B264': ('geles', 'Comer en carrera no llena el depósito. Hace que dure más. Por eso se empieza con él casi lleno.', """
🔋 De dónde sale tu gasolina
• Músculo: el depósito grande.
• Hígado: el pequeño. Mantiene tu azúcar en sangre.
• Lo que comes corriendo: el refuerzo.
A ritmo alto, los dos primeros dan para unos 90-120 minutos. Más suave, bastante más.

⏱ Cuánto refuerzo necesitas
• Menos de 75 minutos: nada.
• De 75 minutos a 2 horas y media: 30-60 g por hora.
• Más de 2 horas y media: hasta 90, mezclando glucosa y fructosa, y con práctica.

🥤 Qué son 60 g en una hora
• 2 geles con agua
• 1 litro de isotónica
• 2 dátiles grandes y 1 gel
• 80 g de gominolas

🐢 ¿Tu estómago protesta?
Empieza con 30 g por hora y suma 10 cada semana. En los estudios, dos semanas de práctica redujeron las molestias cerca de la mitad.

🔌 ¿Y cómo se recarga?
Comiendo hidratos ese día y el siguiente. Con unos 10 g por kilo y descanso se ha visto lleno en 24 horas. Con una ensalada y un filete, no.

❌ Lo que no es gasolina
• Agua con sales sin hidratos
• Café
• Un gel «zero»
Léelo en la etiqueta: si no pone hidratos, no empuja.

💡 El detalle: el ritmo vacía más que los kilómetros. Salir 10 segundos por km más rápido se paga en la batería mucho antes que en las piernas.

¿Cuánto dura tu tirada más larga? 👇

📚 Jeukendrup, 2014 · Bussau, 2002""", '#geles', ('dosis', 'intestino', 'carga')),
'B265': ('horario', '¿Sales en una hora? Huevos fritos en rojo, bol con chocolate en ámbar y tortitas en verde.', """
🚦 Meriendas de siempre, a 60 minutos de correr

🟢 Tira
• Tortitas de arroz con dátiles y miel
• Pan con mermelada
• Plátano maduro
• Galletas tipo María y un vaso de zumo

🟡 Media ración
• Bol de fruta con chocolate
• Bocadillo pequeño de pavo
• Yogur con cereales
• Pan con tomate y poco aceite

🔴 Guárdalo para después
• Huevos fritos
• Cruasán o bollería
• Un puñado grande de frutos secos
• Bocadillo de chorizo o queso curado

🧠 Cómo se decide el color
Grasa, fibra y cantidad. Con mucho de una de las tres, frena. Con las tres a la vez, ni lo intentes.

🔧 Cómo pasar de ámbar a verde
• Bol: sin crema, sin chocolate y la mitad.
• Bocadillo de pavo: quédate el pan y añade miel.
• Yogur con cereales: más cereal y menos yogur.

🔢 Cuánto verde necesitas
Con 65 kilos, unos 65 g de hidratos: 4 tortitas y 2 dátiles. Para un rodaje suave, con la mitad basta.

🏃 Excepción
Si comiste bien hace dos horas, puede que no te haga falta merendar nada.

💡 El detalle: ten siempre algo verde en el cajón del trabajo o en el coche. Las malas meriendas no se eligen: se encuentran.

Dime tu merienda y te digo el color 👇

📚 de Oliveira, Sports Medicine, 2014""", '#merienda', ('estomago',)),
'B266': ('previa', 'Llenar el depósito para una media no es una cena enorme. Son unos 520 g de hidratos en 6 tomas.', """
📊 La suma del vídeo (65 kilos, 8 g por kilo)
• Desayuno: 120 g de pan, 2 cucharadas de miel y un plátano → 119 g
• Media mañana: 4 tortitas y 2 dátiles → 183 g
• Comida: 130 g de arroz en crudo y 60 g de pan → 314 g
• Merienda: 60 g de pan, plátano y miel → 386 g
• Cena: 120 g de pasta en crudo, 60 g de pan y un vaso de zumo → 524 g
En comida y cena, algo de pollo, pescado o huevo.
Puedes cambiar arroz o pasta por ñoquis o patata.

⚖️ Tu número
• 55 kilos → 440 g
• 65 kilos → 520 g
• 75 kilos → 600 g

🧠 ¿Basta con un día?
En un estudio, unos 10 g por kilo y descanso llenaron el músculo en 24 horas. Para una media, un día bien hecho te deja muy bien. Para una maratón, dos.

🤏 ¿Y si acabas en menos de hora y cuarto?
No hace falta llegar a tanto. Un día normal con hidratos en la cena te vale.

❌ Dónde se tuerce
• Suben los hidratos y también la grasa: pizza, nata, helado.
• Ensaladón y pan integral: te llenas antes de llegar.
• 15 km «para soltar» la víspera: gastas lo que metes.

💡 El detalle: si al mediodía vas por debajo de 250 g, no lo arregles con la cena. Añade una merienda más.

¿Qué media tienes en el calendario? 👇

📚 Bussau, 2002""", '#mediamaraton', ('carga',)),
'B267': ('suplementos', 'Un salto de pértiga y tu sprint final tiran de lo mismo: fosfocreatina. Y ese depósito se puede llenar.', """
⚡ Tus 3 gasolinas
• Fosfocreatina → esfuerzos de segundos: un salto, un cambio de ritmo, los últimos 50 metros.
• Glucógeno → series, umbral, 10K y maratón.
• Grasa → rodajes suaves.
En un sprint de 5-6 segundos, menos del 10 % de la energía viene del oxígeno.

💊 Qué hace la creatina
Llena el primer depósito. Corriendo la notas en las cuestas, los cambios de ritmo y el sprint final. En tu ritmo de crucero, poco.

📋 Cómo tomarla
• 3-5 g de monohidrato al día, entrenes o no.
• Sin fase de carga. En unas 4 semanas llegas al mismo sitio.
• A la hora que menos se te olvide. Con el desayuno, por ejemplo.

⚖️ Dos avisos
• Los primeros días puedes subir algo de peso. Es agua dentro del músculo. Si tienes una maratón en dos semanas, no la estrenes ahora.
• Puede subir la creatinina en una analítica. Avisa de que la tomas. Si tienes un problema de riñón, habla antes con tu médico.

🥦 ¿Eres vegetariano?
Sueles partir con menos creatina en el músculo, así que lo normal es que respondas mejor.

💡 El detalle: la creatina no arregla un sprint sin gasolina. Si llegas al último kilómetro sin hidratos, no hay nada que rematar.

¿La tomas ya? ¿Desde cuándo? 👇

📚 Forbes, 2023""", '#creatina #pertiga', ('creatina', 'fosfocreatina')),
'B268': ('suplementos', 'Para que el colágeno le sirva a tu tendón, importa la hora: 1 hora antes de cargarlo.', """
🔬 Qué se vio
Tomaron 15 g de gelatina con vitamina C, y 1 hora después saltaron 6 minutos a la comba. Un marcador de fabricación de colágeno en sangre se duplicó.

⚠️ Lo que no demuestra
Eran 8 hombres sanos y se midió sangre, no lesiones. No sabemos si evita o cura una tendinitis. Es barato y seguro para probar, y poco más se puede prometer.

📋 Cómo probarlo
• 15 g de gelatina neutra, la del súper, disuelta en agua caliente. El colágeno hidrolizado en polvo es lo mismo ya troceado.
• Vitamina C: con una naranja o un kiwi tienes suficiente.
• 1 hora antes de saltos, pliometría o fuerza de gemelo.
• Los días de rodaje suave no hace falta.

🏋️ Lo que de verdad cambia un tendón
La carga. Fuerza pesada, poco a poco, semana tras semana. El colágeno acompaña a ese trabajo, no lo sustituye.

🍗 No lo cuentes como proteína
Le falta un aminoácido esencial, y tu músculo lo aprovecha mal. Los 20-40 g de proteína de después siguen siendo de huevo, carne, pescado, lácteos o legumbre.

💡 El detalle: comer poco también lo paga el tendón. Antes de comprar un bote, mira si desayunas.

¿Aquiles, rodilla o fascia? ¿Qué te molesta a ti? 👇

📚 Shaw, 2017""", '#tendon #colageno', ('tendon',)),
'B269': ('horario', 'Entre dos pruebas con 2 horas de margen, tu mejor comida cabe en una mano.', """
⏱ Las 2 horas, por partes (65 kilos)
• Al acabar → agua con un poco de sal y 2 rebanadas de pan blanco con miel. 47 g de hidratos.
• A los 45 minutos → un plátano y 2 tortitas. 39 g más.
• 30 minutos antes de la siguiente → un dátil y dos sorbos. 18 g.
Total: unos 100 g, sin llenarte.

🍝 ¿Por qué no pasta con carne?
La grasa y la proteína tardan en salir del estómago. Ese plato necesita unas 3 horas, y tú tienes 2. Guárdalo para cuando acabes.

🕐 Si el descanso es otro
• 30-60 minutos → dátil, gel o isotónica. Nada que masticar mucho.
• 4 horas → arroz con pollo al acabar y pan con miel 1 hora antes.
• 8 horas o más → come normal. Ya manda el total del día.

🧠 La cifra
Con menos de 8 horas entre sesiones se recomienda 1-1,2 g de hidratos por kilo cada hora, al principio. Con 65 kilos, 65-78 g por hora. Con solo 2 horas, llega hasta donde tu estómago te deje.

🏃 Te sirve también si…
• Doblas sesión.
• Corres series clasificatorias, relevos o cross.
• Juegas un torneo.

💡 El detalle: lleva la comida hecha de casa. En los estadios hay bocadillo de lomo y refresco.

¿Cuál es tu descanso más corto entre pruebas? 👇

📚 Burke, 2011""", '#decatlon #atletismo', ('doblesesion', 'comida')),
'B270': ('geles', 'En el km 9 de un 10K, el gel ya no llega a tus piernas. A tu cabeza, sí.', """
⏳ Por qué no llega
Tiene que pasar por el estómago, el intestino y la sangre. Te quedan unos 5 minutos. Cuando esté listo, tú estarás en el avituallamiento.

🧠 Por qué algo notas
La boca detecta los hidratos y avisa al cerebro de que viene energía. En un estudio con ciclistas, enjuagarse con una bebida con hidratos y escupirla mejoró casi un 3 % una contrarreloj de 1 hora. Sin tragar nada.

👅 Cómo se hace
• Un trago de isotónica.
• 5-10 segundos en la boca.
• Traga o escupe, como prefieras.

⚠️ Sin vender humo
En el estudio lo repitieron durante toda la hora. En el último kilómetro espera un empujón pequeño, no un milagro.

📏 ¿Cuándo sí necesitas un gel?
• 5K y 10K → no, si has comido bien.
• 10K de más de 1 hora → opcional, en el minuto 30.
• Media → sí. El primero, en el minuto 30.
• Maratón → uno cada 30 minutos.

🍞 Lo que sí decide tu 10K
• La cena de la noche antes, con hidratos.
• El desayuno, 3 horas antes.
• Un café, si ya lo tomas siempre.

💡 El detalle: el gel de tu bolsillo te rinde más el domingo que viene, en la tirada larga, entrenando el estómago.

¿Tú llevas gel en un 10K? 👇

📚 Carter, 2004""", '#10k #gel', ('enjuague', 'dosis')),
'B271': ('hidratos', 'Si tu maratón es el domingo, el km 30 se decide en los platos del viernes y el sábado.', """
📊 El número
8-10 g de hidratos por kilo al día, los 2 días de antes.
• 55 kilos → 440-550 g
• 65 kilos → 520-650 g
• 75 kilos → 600-750 g

🔁 Cómo llegar sin comer el doble
• Pan en las tres comidas. 60 g son 30 g de hidratos.
• 100 g de pasta o arroz en crudo, al mediodía y por la noche. 73-78 g cada plato.
• Un zumo o una isotónica en vez de agua en dos comidas.
• Tortitas, plátano y dátiles entre horas.
• Miel en todo lo que se deje.

✂️ Para que quepa
Baja la verdura cruda, la legumbre, el aceite y las salsas. Solo esos 2 días. El resto del año, bienvenidos.

⚖️ Te vas a pesar y te vas a asustar
Cada gramo de glucógeno se guarda con 3-4 g de agua. Subir uno o dos kilos es normal. Es la gasolina del domingo.

🧱 Qué evitas
En los estudios, la caída de ritmo suele llegar pasado el km 30-32. Salir con el depósito lleno la retrasa. Y los geles hacen el resto.

❌ La cena típica del viernes
«Algo ligero, que el domingo corro»: ensalada, pechuga y a dormir. Quedan muy lejos los 520 g.

💡 El detalle: la cena grande, el viernes. La del sábado, normal y pronto, para dormir bien.

¿Qué cenas tú dos días antes? 👇

📚 Bussau, 2002""", '#maraton', ('carga', 'muro')),
'B272': ('horario', 'El propósito que más se nota en tus series no es sumar kilómetros. Es dejar de hacerlas en ayunas.', """
🔬 Qué se sabe
Una revisión de 46 estudios vio que comer antes mejora el ejercicio aeróbico largo. En esfuerzos cortos cambia poco. Pero suma: calentamiento, series, pausas y vuelta a la calma. Casi siempre pasas de una hora.

🕐 Qué comer según lo que te quede
• 1 hora → 60 g de pan, plátano y miel. Unos 70 g de hidratos.
• 30 minutos → un plátano.
• 10 minutos → un dátil y un sorbo de agua.

📆 Enero, por semanas
• Semana 1 → medio plátano antes de salir.
• Semana 2 → el plátano entero.
• Semana 3 → añade una tostada con miel.
• Semana 4 → el desayuno completo, 1 hora antes.
Tu estómago también se entrena. Dale un par de semanas.

🏃 ¿Y en ayunas nunca?
Un rodaje suave de menos de una hora, si te sienta bien, sin problema. Series, umbral y tirada larga, con gasolina.

🌙 La noche de antes
• Deja el pan cortado y el plátano encima.
• Cena con hidratos. Si te levantas muy pronto, medio trabajo ya está hecho.

❌ Los clásicos de enero
• Doblar kilómetros y comer menos a la vez.
• Quitar el pan de la cena.
• Estrenar tres suplementos el mismo lunes.

💡 El detalle: no te propongas «comer mejor». Propón «desayunar antes de las series». Eso se puede cumplir.

¿Cuál es tu propósito de correr para 2027? 👇

📚 Aird, 2018""", '#propositos2027 #series', ('ayunas', 'intestino')),
'B273': ('hidratos', 'El plato de un día de descanso y el de un día de tirada larga no pueden ser el mismo.', """
📊 Tus hidratos, según el día (65 kilos)
• Descanso o suave → 3-5 g por kilo: 195-325 g
• Una hora de calidad → 5-7 g por kilo: 325-455 g
• De 1 a 3 horas duras → 6-10 g por kilo: 390-650 g

🧮 ¿Y si entrenas 6 días?
Correr gasta cerca de 1 kcal por kilo y kilómetro. 60 km a la semana con 65 kilos son unas 3.900 kcal. Es más de un día entero de comida. Si no las añades, alguien las paga.

🚩 Quién las paga
• Tus piernas: pesadas desde el calentamiento.
• Tu sueño: te despiertas con hambre.
• Tu ritmo: entrenas más y no mejoras.
• Tus defensas: un resfriado detrás de otro.
• En mujeres, la regla: si se retrasa o desaparece, consulta. No es «normal por entrenar».

🍽 Cómo sumar sin pensar
Mismo plato de siempre, y el día que corres fuerte:
1. Pan en la comida y en la cena.
2. Medio puño más de arroz, pasta o patata.
3. Merienda antes: 2 tortitas, plátano y miel. Unos 55 g.

❌ El error de la semana buena
Subes de 40 a 60 km, y el plato se queda en los de 40.

💡 El detalle: el hambre llega tarde. Tras entrenar fuerte puedes no tenerla. Come por horario y no esperes a que avise.

¿Cuántos días entrenas? Te digo tu número 👇

📚 Consenso del COI, 2023""", '#entrenamiento', ('gasto', 'reds')),
'B274': ('horario', 'Un café solo lleva 0 g de hidratos. Tus piernas han hecho 15 km con lo que quedaba de la cena.', """
📱 Lo que te están diciendo
• «Vamos pesadas» → poca gasolina.
• «El ritmo de siempre cuesta el doble» → poca gasolina.
• «Me ha dado un bajón de golpe» → muy poca gasolina.

🧮 La cuenta de 15 km
Con 65 kilos son unas 975 kcal. Y durante la noche el hígado ya ha gastado cerca del 40 % de su reserva. Sales con menos de lo que crees.

🍌 Qué contestarles
• 1 hora antes → 60 g de pan, plátano y miel. Unos 70 g.
• 30 minutos antes → un plátano.
• Sin tiempo → un dátil y a correr.
Y el café, al lado. Ayuda de verdad: 3-6 mg de cafeína por kilo funcionan. Pero acompaña al desayuno, no lo sustituye.

⏱ Si pasas de 75 minutos
Primer gel o dos dátiles en el minuto 30. Después, cada 30.

🆘 Si ya te ha pasado hoy
• Baja el ritmo ahora, no en el km 18.
• Gel o isotónica, lo que tengas.
• Al llegar, hidratos y 20-40 g de proteína en las 2 horas siguientes.

❌ Lo que no funciona
«Me lo como al volver». Lo de después repara. No te devuelve el km 15.

💡 El detalle: ¿no te entra nada a las 7? Bébetelo: un vaso de leche con cacao o un zumo. Empieza por medio.

¿Qué te escribirían hoy tus piernas? 👇

📚 Guest, 2021""", '#tiradalarga', ('gasto', 'higado', 'cafeina')),
'B275': ('proteina', 'Un yogur natural son unos 5 g de proteína. Después de entrenar buscas entre 20 y 40.', """
🍽 Cómo llegar a 20 g
• 3 huevos
• 100 g de pollo o pavo
• Una lata grande de atún
• 250 g de queso fresco batido
• 4 yogures, si te ves capaz

🍚 Y falta la otra mitad
La proteína repara. Los hidratos rellenan. Una cena de solo proteína te deja sin gasolina para mañana: 80-100 g de arroz en crudo, patata o pan.

⏱ 3 cenas de 10 minutos
• Tortilla de 3 huevos, pan con tomate y fruta.
• Arroz de vasito, lata de atún y tomate.
• Bocadillo de pavo con queso fresco y un plátano.

🧠 ¿Tiene que ser nada más acabar?
No. Tienes un par de horas de margen. Pero si entrenas a las nueve de la noche, esa cena es tu última oportunidad hasta el desayuno.

📊 El día entero manda más
• 1,6-2,2 g por kilo. Con 65 kilos: 104-143 g al día.
• Repartidos en 3-4 comidas de 25-35 g.
En un estudio, repartirla subió cerca de un 25 % la síntesis muscular frente a dejarla casi toda para la cena.

❌ «Es tarde, ceno ligero»
Acostarte sin cenar después de entrenar fuerte es entrenar mañana con las piernas de hoy.

💡 El detalle: ¿no tienes hambre? Hazlo líquido. Leche, plátano, avena y queso fresco batido. Un minuto.

¿Qué cenaste después de tu último entreno? 👇

📚 Mamerow, 2014""", '#cena #recuperacion', ('reparto',)),
'B276': ('horario', 'Mientras duermes, tu hígado gasta cerca del 40 % de su reserva. El desayuno es para él.', """
🌙 Qué pasa de noche
El hígado mantiene tu azúcar en sangre mientras duermes. Tira de su glucógeno. El del músculo casi no se toca: tus piernas siguen con lo que cenaste.

🏃 Por qué te importa
Corriendo, ese hígado sigue dando azúcar a la sangre. Si sales a mitad de reserva, el bajón llega antes. En 30 minutos suaves no lo notas. En la tirada larga, sí.

🍞 El desayuno del vídeo
2 tostadas con dátiles y café.
• 60 g de pan → 30 g de hidratos
• 4 dátiles medjool → 72 g
Unos 100 g. Con 65 kilos es 1,5 g por kilo. Buen desayuno para correr en 2 horas.

⏱ Ajusta la cantidad
• En 3 horas → ese desayuno y algo más.
• En 1 hora → una tostada y 2 dátiles.
• En 30 minutos → 1 o 2 dátiles.
• Descanso → el que quieras, sin mirar el reloj.

☕ ¿Y el café?
Perfecto, con el desayuno. Solo, despierta la cabeza y no rellena nada.

❌ Desayunos que le llegan tarde
• Solo proteína: huevos y pavo, sin pan.
• Mucho aguacate, queso o frutos secos justo antes de salir.

💡 El detalle: si madrugas mucho, adelanta trabajo. Cena con hidratos y deja un plátano en la mesilla. A las 6 no se cocina, se mastica.

¿Qué desayunas antes de entrenar? 👇

📚 Glucógeno del hígado tras la noche: revisión de 2020""", '#desayuno', ('higado', 'datil')),
'B277': ('horario', 'Un plátano, 30 minutos. Pan con miel, 1 hora. Ñoquis con carne, 3 horas. Huevos fritos, 3 horas.', """
🧠 Qué decide la espera
1. La grasa: es lo que más tarda.
2. La cantidad: un plato lleno espera más que una tostada.
3. La fibra: legumbre, integral y ensalada van lentas.
4. La proteína: tarda más que los hidratos.
El azúcar y el almidón blanco son los que salen antes.

📋 La tabla completa
• 10 minutos → un dátil, miel, un gel.
• 30 minutos → plátano, 2 tortitas.
• 1 hora → pan con miel, tortitas con dátiles.
• 2 horas → tostadas con pavo, bol pequeño de avena.
• 3 horas → arroz con pollo, ñoquis con carne, huevos.
• 4 horas → la comida del domingo en casa de tu madre.

🏃 Según lo que corras
• Rodaje suave: puedes acortar la espera.
• Series o cuestas: respétala entera. A más intensidad, menos sangre en el estómago.

🔬 ¿Y el flato?
Aparece más con comidas y bebidas grandes en las 2 horas de antes, sobre todo azucaradas. Si te pasa mucho, baja el volumen, no los hidratos.

❌ El error más común
Comer a las tres un menú completo y salir a las cuatro y media.

💡 El detalle: estos tiempos son un punto de partida. Resta o suma 30 minutos según te vaya, y apúntalo. En tres semanas tienes tu propia tabla.

¿Cuánto esperas tú? 👇

📚 Morton y Callister, 2015""", '#digestion', ('estomago', 'flato')),
'B278': ('agua', 'El agua no te quita la resaca. Te quita la sed. Para volver a correr bien hace falta un poco más.', """
🥴 Qué te pasa hoy
• Has dormido poco y mal, aunque hayan sido 9 horas.
• Has bebido alcohol y has orinado más de lo normal.
• Seguramente cenaste mucho y tarde.
Resaca y deshidratación suelen venir juntas, pero no son lo mismo.

✅ Tu día 1, por horas
• Al levantarte → un vaso de agua con una pizca de sal, o caldo. A sorbos.
• Desayuno → pan, huevos y fruta. Los hidratos rellenan el hígado.
• Mediodía → arroz o pasta con algo de proteína.
• Tarde → paseo de 30 minutos. Si te apetece trotar, muy suave.
• Noche → cena normal y a dormir pronto. Es lo que más te va a ayudar.

🚫 Hoy no
• Series, cuestas o tirada larga.
• «Sudarlo». No se suda, se espera.
• Café tras café con el estómago vacío.

🔬 Por qué ayer no fue buen día para recuperar
En un estudio con 8 hombres, beber mucho alcohol tras entrenar bajó un 24 % la síntesis muscular, y eso tomando proteína. Con copas y sin proteína, un 37 %.

📆 El plan de vuelta
• Día 2 → rodaje suave.
• Día 3 → ya puedes apretar, si has dormido.

💡 El detalle: un día no te quita la forma. Encadenar uno de fiesta con uno de series, quizá sí te quite la semana.

¿Tú hoy corres o sofá? Se acepta sofá 👇

📚 Parr, 2014""", '#1deenero #añonuevo', ('alcohol',)),
'B279': ('geles', 'Media en 1 h 30: 2 geles. En 2 horas: 3. Más de 2 horas: 4. Y el primero siempre en el minuto 30.', """
⏱ Tu horario
• 1 h 30 → minutos 30 y 55
• 2 h → minutos 30, 55 y 80
• Más de 2 h → minutos 30, 55, 80 y 105
Con geles de 25 g. Si el tuyo lleva 40, necesitas menos. Mira la etiqueta.

🧮 ¿Cuánto es eso por hora?
Entre 30 y 45 g, dentro de lo recomendado: 30-60 g por hora.

💧 Con qué
150-250 ml de agua. Hazlo coincidir con el avituallamiento: abre el gel 100 metros antes. Con isotónica no, que es demasiado azúcar junto.

🧠 ¿Por qué en el 30, si voy bien?
Porque tarda en llegar. El gel que te tomas cuando te notas vacío va para dentro de un rato. Y tu carrera se decide en ese rato.

🏋️ Practícalo
• Hoy: 1 gel en la tirada.
• La semana que viene: 2.
• 15 días antes: el plan completo, a ritmo de carrera.
Con unas 2 semanas de práctica bajan las molestias.

❌ Lo que falla en cada media
• El primero en el km 15.
• Estrenar el que regalan en la feria.
• Guardar uno «por si acaso» y cruzar la meta con él.

🍬 ¿No te gustan los geles?
Un gel son 25 g: un plátano, o un dátil y medio.

💡 El detalle: escríbete los minutos en la mano. Pasado el km 12, nadie se acuerda.

¿Qué tiempo buscas? Te digo tus minutos 👇

📚 Jeukendrup, 2014""", '#mediamaraton #geles', ('dosis', 'intestino')),
'B280': ('hidratos', 'Si has bajado 3 dedos o más, lo primero que cambiaría no es tu entreno. Es tu plato.', """
🖐 Dedo a dedo
1. Solo un café → 0 g de hidratos. Arreglo: un plátano al lado.
2. Ensalada antes de la tirada larga → mucho volumen y poca gasolina. Arreglo: arroz, pasta o patata, y la ensalada pequeña.
3. Te hundes en la última serie → si las primeras salen bien, suele ser gasolina. Arreglo: 1 g de hidratos por kilo, 1 hora antes.
4. Primer gel en el km 15 → llega tarde. Arreglo: minuto 30.
5. Te despiertas con hambre → tu cuerpo te pasa la factura del día. Arreglo: más comida al mediodía y una cena de verdad.

📊 Tu resultado
• 5 dedos arriba → sigue así.
• 3 o 4 → un par de ajustes y lo notas en dos semanas.
• 2 o menos → comes para otra persona, una que no entrena.

🧮 Tu número de cada día (65 kilos)
• Suave → 195-325 g de hidratos
• Una hora de calidad → 325-455 g
• Tirada larga → 390-650 g

🚩 Si además…
Llevas semanas con cansancio, te lesionas mucho o se te ha retirado la regla, no lo arregles con un reel. Pide ayuda a un profesional.

💡 El detalle: no cambies los cinco a la vez. Empieza por el desayuno. Es el que más se nota y el más fácil.

¿Cuántos dedos te quedan? Dime cuál te ha dolido más 👇

📚 Consenso del COI, 2023""", '#retorunner', ('reds', 'estomago')),
'B281': ('geles', 'Si te quedan 5 dedos arriba, no eres runner. Si te quedan 0, bienvenido. Vamos a arreglar un par.', """
🖐 Los cinco, con solución
1. Estrenaste un gel en carrera 😬
→ Pruébalo 3 veces en tirada larga, a ritmo de carrera. Si sale bien las tres, va al dorsal.

2. Medio gel pegado en el bolsillo 🍯
→ El gel es entero. Si no te entra de golpe, en dos tragos separados por 5 minutos, y con agua.

3. Cenas dos veces tras la tirada 🍝🍝
→ Bien hecho. 25 km con 65 kilos son más de 1.600 kcal. Mejor aún: come fuerte al llegar y la segunda cena será opcional.

4. Conoces todos los baños 🚽
→ Entre el 30 y el 50 % de los deportistas de resistencia tiene molestias. Baja fibra y grasa en la comida de antes, y deja 3 horas. Si ves sangre o te pasa siempre, al médico.

5. Gominolas «por si acaso» 🍬
→ No es ninguna tontería: 100 g llevan unos 75-80 g de hidratos. Un puñado de 35 g cada media hora, con agua, equivale a un gel. Que no sean «sin azúcar».

🧠 La regla que lo arregla casi todo
Primer bocado en el minuto 30, 30-60 g por hora y nada nuevo el día de la carrera.

🏅 Dedo extra
Has hablado de tu desayuno con alguien que no corre. Y te ha preguntado.

💡 El detalle: tu estómago se entrena igual que tus piernas. Un par de semanas de práctica y se queja menos.

¿Cuántos te quedan? Etiqueta a quien haya perdido 👇

📚 de Oliveira, 2014""", '#humorrunner #retorunner', ('estomago', 'intestino', 'gasto')),
'B282': ('proteina', 'La gente ve 3 segundos de salto. Detrás hay 5 comidas ese mismo día.', """
🍽 El día entero (65 kilos, un entreno)
1. Desayuno → 2 tostadas con dátiles, y huevos o yogur. Rellena lo que gasta la noche.
2. 1 hora antes → pan con plátano y miel. Unos 70 g de hidratos.
3. Merienda → 4 tortitas con dátil. Un puente hasta la cena.
4. Después → bol con fruta, avena y queso fresco batido. Aquí entran 20-40 g de proteína.
5. Cena → ñoquis o arroz, pollo o pescado, y verdura.

📊 Qué suma
• Hidratos: 325-455 g, si es un día de calidad.
• Proteína: 104-143 g, en 3-4 tomas de 25-35 g.

🧠 ¿Por qué repartir?
Tu músculo aprovecha mejor la proteína en varias tomas. En un estudio, repartirla subió cerca de un 25 % la síntesis frente a dejarla casi toda para la noche.

⏰ ¿Entrenas a otra hora?
El orden cambia, las piezas no. Coloca primero el entreno. Luego, una comida 1 hora antes y otra en las 2 horas de después. El resto se reparte solo.

❌ El día que no luce
Café, ensalada, entreno, cena enorme. Mismas calorías, quizá. Muy distinto entrenar así.

💡 El detalle: cocina una vez y come tres. Un kilo de arroz y dos pechugas el domingo te quitan la excusa hasta el miércoles.

¿Cuántas veces comes tú el día que entrenas? 👇

📚 Mamerow, 2014""", '#pertiga #diadeentreno', ('reparto', 'datil')),
'B283': ('horario', 'Strava apunta el ritmo. Lo que cenaste ayer no lo apunta nadie, y también explica ese ritmo.', """
🧾 Lo que falta en tu Strava
• La cena de ayer → rellena el músculo.
• El pan de las 7:30 → rellena el hígado, que de noche gasta cerca del 40 %.
• El café de antes → ayuda, si no va solo.
• El sudor → pésate antes y después. Cada kilo menos es cerca de 1 litro.
• El bol de después → 20-40 g de proteína e hidratos.

📓 Hazlo tú: 4 líneas en la descripción de la actividad
1. Qué cené.
2. Qué comí antes, y cuánto rato antes.
3. Qué tomé corriendo, y en qué minuto.
4. Cómo acabé, del 1 al 10.
Diez entrenos y ves el patrón: tus mejores días suelen parecerse en la mesa.

🧮 Así se vería (ejemplo)
• Día A: ensalada, café solo, 16 km. Nota: 5.
• Día B: arroz con pollo, pan con miel 1 hora antes, 2 geles, 16 km. Nota: 8.
El entreno es el mismo. Cambia lo que llevabas dentro.

💧 Con el sudor
Si pierdes más de un 2 % de tu peso, en la siguiente bebe un poco más. Con 65 kilos son 1,3 kilos. Si llegas pesando más que al salir, has bebido de más.

💡 El detalle: las calorías que marca el reloj son una estimación. No comas para cuadrarlas. Come para llegar bien al siguiente entreno.

¿Qué pondría hoy tu Strava en «cena de ayer»? 👇

📚 Consenso de hiponatremia, 2015""", '#strava #diariorunner', ('higado', 'agua')),
'B284': ('suplementos', 'El café no te deshidrata, el plátano no quita calambres y tu estómago sí se entrena. Los tres, explicados.', """
☕ «El café te deshidrata» → FALSO
50 hombres que ya tomaban café bebieron café o agua en cantidad moderada durante días. Hidrataron parecido. Tu café de antes de correr cuenta como líquido.

🍌 «El plátano quita los calambres» → FALSO
El calambre corriendo se explica mejor por fatiga: el músculo no sabe parar. Lo que mejor lo corta es estirar. El plátano te da 25 g de hidratos, que ya es buen motivo para comerlo.
Para prevenirlos:
• No salgas más rápido de lo que has entrenado.
• Come durante la carrera.
• Haz fuerza de gemelo e isquio.

🏋️ «El estómago se entrena» → VERDADERO
En dos estudios, tomar hidratos en los entrenos durante 2 semanas redujo cerca de la mitad las molestias. Empieza con 30 g por hora y sube poco a poco.

🎯 Tres más, para nota
• «Sin sudar no quemas»: falso. Sudar es enfriarte.
• «El magnesio evita los calambres»: en deportistas no hay ningún ensayo que lo demuestre.
• «Hay que cenar poco antes de una carrera»: falso. Cena normal, con hidratos y pronto.

🧠 Cómo reconocer un mito
Promete mucho, no dice cuánto ni cuándo, y te lo contó alguien en el vestuario.

💡 El detalle: aunque sea falso, si a ti el plátano te da tranquilidad, cómetelo. No hace daño y lleva gasolina.

¿Cuántas has acertado? ¿Qué otro mito reviso? 👇

📚 Killer, 2014 · Martinez, 2023""", '#mitos', ('cafe', 'calambres', 'intestino')),
'B285': ('geles', 'El gel, con agua. Con isotónica juntas más de 50 g de azúcar, y sin nada lo dejas espeso en el estómago.', """
A · Agua → la buena
150-250 ml. Diluye el gel para que salga del estómago y se absorba. Más o menos, un vaso de avituallamiento.

B · Isotónica → no a la vez
Un gel son 25 g y medio litro de isotónica, unos 30. Tu intestino absorbe unos 60 g de glucosa por hora. Si se lo das todo de golpe, lo que sobra se queda dentro y atrae agua. Resultado: hinchazón, náuseas o baño.

C · Nada → tampoco
Un gel sin agua es un jarabe muy concentrado. Tarda más en salir y puede dar náuseas. Si no hay agua cerca, espera al siguiente puesto.

📍 Cómo cuadrarlo
1. Mira en qué km están los puestos.
2. Abre el gel 100 metros antes.
3. Coge el vaso, píllalo por arriba y bebe en 3 o 4 tragos.
4. Si hace falta, camina 10 segundos. Los recuperas.

🔁 ¿Solo hay isotónica?
Entonces la isotónica es tu gel. Bebe medio vaso y deja el otro para el siguiente puesto.

🧪 Existen geles más líquidos
Algunos están pensados para tomarse sin agua. Lo pone en el envoltorio. Aun así, pruébalos antes.

💡 El detalle: calor y muchas horas cambian el plan. Ahí la isotónica entra entre geles, con 20 minutos de separación.

¿Eras A, B o C? Sinceridad 👇

📚 Jeukendrup, 2014""", '#geles #test', ('dosis', 'estomago')),
'B286': ('hidratos', '2 dátiles medjool llevan 36 g de hidratos. Más que un gel de 25 g y más que un plátano.', """
🏆 El ranking del vídeo
1. 2 dátiles grandes → 36 g
2. 1 gel → 25 g (los hay de 20 a 40, mira el tuyo)
3. 1 plátano → 25 g

🤔 Entonces, ¿tiro los geles?
No. Cada uno tiene su momento.
• Gel: se abre, se traga y listo. Para ritmo de carrera, el más cómodo.
• Dátil: rico y barato, pero hay que masticar y lleva 1,6 g de fibra por pieza. Mejor en la tirada larga suave o 1 hora antes.
• Plátano: lo mejor para 30 minutos antes. Corriendo, ocupa y se aplasta.

📋 Más cosas de 25-30 g
• 60 g de pan → 30 g
• 4 tortitas de arroz → 28 g
• Cucharada y media de miel → 25 g
• Medio litro de isotónica → 30 g

🏃 Para qué te sirve saberlo
Corriendo buscas 30-60 g por hora. Eso son 2-3 dátiles, o 1-2 geles, o un gel y un plátano. Mézclalo como te guste, con agua.

🔬 ¿Rinde igual la comida normal?
En un estudio pequeño con ciclistas, tras vaciar el depósito, recuperaron igual con comida normal que con productos deportivos. Lo que contaba era la cantidad.

❌ El fallo
Llevar 6 dátiles enteros, con hueso, en un bolsillo. Quítales el hueso en casa y envuélvelos de dos en dos.

💡 El detalle: cambia de sabor en las tiradas largas. A las 2 horas, lo que se cansa es la boca.

¿Qué habías votado: A, B o C? 👇

📚 Cramer, 2015""", '#datiles #test', ('datil', 'dosis', 'comida')),
# ---- 30/12 · 30 reels (B287-B316) ----
'B287': ('horario', 'En 2027 no te hacen falta más entrenos. Te hace falta llegar comido a los que ya haces.', """
❌ FUERA
• Series en ayunas. Tras dormir, al hígado le falta cerca del 40 % de su depósito. En un rodaje suave de 40 minutos da igual. En series largas, no.
• El primer gel en el km 15. Si esperas a notar el bajón, ya vas tarde.
• Cenar poco el viernes. La tirada del domingo se prepara dos noches, no una.

✅ DENTRO
• Pan con miel, 1 hora antes: 60 g de pan y 1 cucharada de miel son 47 g de hidratos.
• El primer gel, en el minuto 30. Después, otro cada 25-30 minutos.
• Arroz las dos noches: 100 g en crudo llevan 78 g de hidratos.

📅 Ejemplo: tirada de 2 horas el domingo a las 9:00
• Viernes y sábado: cena con arroz, pasta o patata, y pollo, huevo o pescado.
• Domingo, 8:00: pan con miel y café si te sienta bien.
• Corriendo: gel en el minuto 30, en el 55 y en el 80, con agua.
• Al llegar: 20-40 g de proteína e hidratos.

🎯 Por dónde empezar
Cambia solo uno esta semana. Si entrenas por la mañana, el desayuno. Si haces más de 90 minutos, el gel. Si llegas al domingo con piernas pesadas, las cenas.

💡 El detalle: apunta cómo acabas cada entreno, del 1 al 10. En 3 semanas sabrás qué cambio te funciona a ti.

¿Qué dejas tú en 2026? 👇

📚 Aird, 2018 · Jeukendrup, 2014""", '#2027 #propositos', ('higado', 'ayunas', 'dosis')),
'B288': ('horario', 'Un café solo son unas 2 kcal. Te despierta, pero no te da nada con lo que correr.', """
❌ FUERA
• Salir solo con un café. La cafeína ayuda, pero el motor quema hidratos y de esos lleva cero.
• El aguacate a última hora. Es buena comida, con mucha grasa y fibra. Las dos tardan en salir del estómago.

✅ DENTRO
• Pan, dátiles y café: 60 g de pan y 4 dátiles grandes son 102 g de hidratos.
• 1 hora para digerirlo. Si tienes menos, come menos.

⏱ Ajusta la ración a tu reloj (65 kg)
• 1 hora antes: 1 g por kilo, unos 65 g. Es el pan con 2 dátiles.
• 30 minutos: 1 plátano, 25 g.
• 10 minutos: 1 dátil, 18 g, con un sorbo de agua.
• 3 horas: el plato del vídeo entero, y algo de proteína.

☕ El café, bien puesto
• Unos 60 minutos antes.
• La dosis estudiada es de 3-6 mg por kilo: con 65 kilos, desde unos 195 mg. Empieza por menos.
• Si te manda al baño, tómalo antes y no lo estrenes el día de la carrera.

🥑 ¿Y dónde pongo el aguacate?
En la comida o en la cena, o en el desayuno del día que no corres.

💡 El detalle: el mejor desayuno de carrera es el que ya has probado 4 o 5 veces en tiradas. Si te ha sentado bien siempre, no lo cambies por uno «mejor».

¿Qué desayunas tú antes de correr? 👇

📚 Guest, 2021 · de Oliveira, 2014""", '#desayuno #2027', ('cafeina', 'estomago', 'datil')),
'B289': ('proteina', 'Entrenas a las 20:00, te duchas, te sientas… y a las 22:30 aún no has cenado. Cámbialo este año.', """
❌ FUERA
• Ducha, sofá y ya cenaré. Si mañana vuelves a entrenar, cada hora sin comer es una hora sin rellenar.
• Ensalada tras las series. Una ensalada sola casi no lleva hidratos ni proteína, justo lo que acabas de gastar y lo que repara.

✅ DENTRO
• Arroz con pollo, sin esperar: 100 g de arroz en crudo son 78 g de hidratos, y una pechuga, unos 30 g de proteína.
• Agua y algo salado. Has perdido las dos cosas sudando.

🍽 Tu cena de después (65 kg)
1. Hidratos: 65-80 g. Arroz, pasta, patata o ñoquis.
2. Proteína: 20-40 g. Pollo, huevos, pescado o tofu.
3. Color: la ensalada, sí, pero al lado.
4. Líquido: cada kilo que pierdes corriendo es cerca de 1 litro.

⏰ ¿Cuánta prisa hay?
• Doblas o entrenas antes de 8 horas: come nada más acabar.
• Entrenas mañana por la tarde: en 1-2 horas vas bien. Lo que manda es el total del día.
• ¿No te entra? Bébetelo: leche, cacao y plátano mientras se hace el arroz.

💡 El detalle: deja el arroz hecho antes de salir a entrenar. Con hambre y a las 22:00, cenas lo que haya en la mesa.

¿Qué cenas tú después de las series? 👇

📚 Burke, 2011 · Mamerow, 2014""", '#recuperacion #2027', ('doblesesion', 'reparto', 'agua')),
'B290': ('previa', 'Tu 2026 en comida: café solo, flato en el km 3 y «ya comeré» a las cinco de la tarde.', """
☕ Tu desayuno más repetido: el café solo
Lleva cafeína y casi nada más. Añade 60 g de pan y 1 cucharada de miel, y pasas de 0 a unos 47 g de hidratos.

🎤 Tu artista del año: el flato
Suele aparecer con comidas o bebidas grandes, sobre todo muy azucaradas, en las 2 horas de antes. Come antes o come menos, y bebe a sorbos.
Si te da: baja el ritmo, sopla largo y aprieta la zona con la mano.

🗣 Tu frase más dicha: «ya comeré»
Después de entrenar, el músculo aprovecha la proteína durante horas, pero necesita que llegue. 20-40 g por comida, 4 veces al día.

📈 Tu 2027 en comida
• Lunes a viernes: algo de hidratos antes de cada entreno de más de 1 hora.
• Tiradas de más de 90 minutos: 30-60 g de hidratos por hora.
• Después: comida de verdad en 1-2 horas.
• Dos noches antes de competir: arroz, pasta o patata.

🧮 ¿Cuánto es «antes»?
• 3-4 horas: plato completo.
• 1 hora: pan con miel.
• 30 minutos: 1 plátano.
• 10 minutos: 1 dátil.

💡 El detalle: pon el pan al lado de la cafetera. Vas a ir igual a por el café, y así ves los dos.

¿Cuál fue tu artista del año: el flato, el baño o el muro? 👇

📚 Morton y Callister, 2015 · Mamerow, 2014""", '#wrapped #2026', ('flato', 'reparto', 'dosis')),
'B291': ('proteina', '4 entrenos a la semana son 208 al año. Y 208 veces decides qué comes antes y qué comes después.', """
🧮 La cuenta
4 entrenos × 52 semanas = 208.
Son 208 desayunos o meriendas de antes, y 208 comidas de después. Más de 400 ocasiones de rendir mejor sin entrenar ni un minuto más.

🥖 Los 208 de antes
• Objetivo 1 hora antes: 1 g de hidratos por kilo. Con 65 kilos, 65 g.
• Son 60 g de pan, 1 cucharada de miel y 1 dátil.
• Rodaje suave de 40 minutos y has comido hace poco: puedes saltártelo.

🍳 Las 208 de después
• Proteína: 20-40 g. Por ejemplo, 3 huevos (19 g) y un vaso de leche.
• Hidratos: 1 g por kilo si mañana repites. Con 65 kilos, 200 g de ñoquis.

📉 ¿Y si te saltas algunas?
Una no se nota. Una cada semana son 52 al año. Ahí empiezan las piernas pesadas y las series que no salen.

✅ Cómo no fallar
1. Mira tu semana el domingo y marca los 4 entrenos.
2. Escribe al lado qué comes antes y qué comes después.
3. Compra solo para esas 8 comidas. El resto ya te sale.

💡 El detalle: ten un comodín que no caduque. Tortitas de arroz, miel y leche en la despensa salvan el día que no hay nada hecho.

¿Cuántos días entrenas tú? Multiplícalo por 52 👇

📚 Mamerow, 2014""", '#2027 #fuerza', ('reparto', 'noquis')),
'B292': ('geles', 'Si la maratón fuera un videojuego, el gel sería la vida extra. Y casi todos la cogen demasiado tarde.', """
🎮 Cómo se juega
Empiezas con la barra llena, si has cenado y desayunado bien. A ritmo de carrera, los hidratos que llevas dentro no dan para 42 km. Hay que recargar en marcha.

⚡ La barra de gasolina
• Un gel son unos 25 g de hidratos.
• 1 cada 30 minutos son 50 g por hora. Estás dentro de los 30-60 g recomendados.
• Mucho nivel y estómago entrenado: hasta 90 g por hora, mezclando glucosa y fructosa.

💧 La barra de agua
• 150-250 ml con cada gel.
• Entre geles, sorbos según tu sed y el calor.
• Beber de más también resta. No acabes pesando más que al salir.

🗺 El mapa, si corres en 4 horas
• Gel en el minuto 30, 60, 90, 120, 150, 180 y 210. Son 7.
• Llévalos encima: 4 en el cinturón y 3 en los bolsillos.
• Mira antes en qué km hay agua y ajusta el gel a ese puesto.

🏋️ El tutorial
Practica en tus tiradas. En dos estudios, 2 semanas entrenando el estómago redujeron cerca de la mitad las molestias.

💡 El detalle: la barra baja aunque no la veas. Por eso se come por reloj, no por sensaciones.

¿En qué km cogiste tu primera vida extra? 👇

📚 Jeukendrup, 2014 · Martinez, 2023""", '#maraton #geles', ('dosis', 'intestino', 'agua')),
'B293': ('geles', 'Km 10, bien. Km 20, bien. Km 30, game over. Y no fue por falta de entreno.', """
🧱 Por qué en el km 30
Tu cuerpo guarda hidratos en el músculo y en el hígado, y ese depósito tiene un límite. Con los datos de miles de maratones, la caída de ritmo suele llegar pasado el km 30-32.
Con la barra a cero sigues avanzando, pero con grasa. Y la grasa da energía más despacio.

📉 Las señales, por orden
1. Las piernas pesan en llano.
2. El mismo ritmo cuesta mucho más.
3. Te enfadas con todo.
4. Caminas.

⏱ El plan para no llegar
• Primer gel: minuto 30. Aún no te hace falta, y por eso funciona.
• Después: uno cada 30 minutos, con 150-250 ml de agua.
• En 4 horas son 7 geles y unos 175 g de hidratos.

🍚 Lo de antes también cuenta
• 2 días antes: 8-10 g de hidratos por kilo al día. Con 65 kilos, 520-650 g.
• 3 horas antes: desayuno grande, conocido y con poca fibra.

🆘 ¿Y si ya estás en el muro?
Baja el ritmo, toma un gel con agua y dale 10-15 minutos. No recuperas todo, pero puedes acabar corriendo.

💡 El detalle: salir 10 segundos por km más rápido de lo que toca vacía antes la barra. El muro del 30 se construye en los 5 primeros.

¿En qué km fue tu game over? 👇

📚 Smyth, 2021 · Rapoport, 2010""", '#maraton #elmuro', ('muro', 'dosis', 'carga')),
'B294': ('horario', 'Corres en 1 hora: ¿ayunas, huevos fritos o tortitas con miel? Solo una llena y no pesa.', """
☕ EN AYUNAS
Ligereza a tope y gasolina casi a cero. Tras la noche, al hígado le falta cerca del 40 % de su depósito.
Sirve para: rodaje suave de menos de 1 hora.

🍳 HUEVOS FRITOS
3 huevos llevan unos 19 g de proteína, 20 g de grasa y casi 0 g de hidratos. Reparan muy bien, pero la grasa frena la digestión.
Sirve para: después de correr, con pan y plátano.

🍯 TORTITAS, DÁTILES Y MIEL → ELEGIDO
4 tortitas, 4 dátiles y 1 cucharada de miel son 117 g de hidratos, casi sin grasa.
Sirve para: tirada larga, si tienes 2 horas. Con 1 hora, come la mitad: unos 60 g.

🧮 Tu ración (1 hora antes, 1 g por kilo)
• 55 kg: 55 g → 2 tortitas, 2 dátiles y un poco de miel.
• 65 kg: 65 g → lo mismo, con la cucharada entera.
• 75 kg: 75 g → suma 1 tortita más.

🔍 Cómo leer tu despensa
Antes de correr, busca muchos hidratos y poca grasa, fibra y proteína. Pan blanco, arroz, miel, plátano, mermelada.
Después de correr entra todo, y la proteína hace falta.

💡 El detalle: si el dátil te da gases, quita 1 y pon más miel. Cada pieza lleva 1,6 g de fibra.

¿Cuál habrías elegido tú? 👇

📚 Aird, 2018 · de Oliveira, 2014""", '#desayuno #gaming', ('ayunas', 'estomago', 'datil')),
'B295': ('horario', '«Hoy iban pesadas.» Traducción: ayer cenaste ensalada. Y no es la única frase que hay que traducir.', """
🦵 «Hoy iban pesadas» → Ayer cené ensalada
Una noche sin hidratos deja el músculo a medio rellenar. Si vienes de series, más.
Arreglo: 100 g de arroz o pasta en crudo la noche de antes. Son 73-78 g de hidratos.

😖 «Me ha dado el flato» → He comido hace 20 minutos
Comer o beber mucho en las 2 horas previas lo hace más fácil, sobre todo si va muy azucarado.
Arreglo: lo grande, 3 horas antes. Lo pequeño, 30 minutos antes: 1 plátano y sorbos de agua.

⚡ «Voy bien sin geles» → Me verás andando en el km 30
En 10 km es verdad. En maratón, el depósito no llega.
Arreglo: 30-60 g de hidratos por hora desde el minuto 30.

📖 Tres más para el diccionario
• «Es que no me entra nada» → Nadie me ha dicho que se puede beber.
• «Soy de sudar poco» → No me he pesado nunca antes y después.
• «El gel me sienta mal» → Me lo tomo sin agua.

🔎 Por qué importa traducirlo
Si crees que es mala forma, entrenas más. Si es la cena, cenas. Primero mira el plato de ayer y luego toca el plan.

💡 El detalle: si vas pesado 2 semanas seguidas comiendo bien, ya no es la cena. Descansa y consúltalo con un profesional.

¿Cuál de las tres has dicho esta semana? 👇

📚 Morton y Callister, 2015 · Smyth, 2021""", '#humorrunner', ('flato', 'muro', 'reds')),
'B296': ('proteina', '«Después de correr no me entra nada.» Normal. Entonces no lo mastiques: bébetelo.', """
🤢 Por qué se te cierra el estómago
Tras un esfuerzo fuerte, el hambre baja un rato. Al correr, además, llega menos sangre al intestino. No te pasa nada raro: suele volver sola.

🥛 Lo que sí entra
Vaso de recuperación (65 kg):
• 400 ml de leche → 13 g de proteína y 19 g de hidratos.
• 1 plátano → 25 g de hidratos.
• 2 cucharadas de cacao y 1 de miel → unos 20 g más.
Total: unos 64 g de hidratos y 15 g de proteína, bebiendo.

🔬 ¿Está estudiado?
Sí. Una revisión de 12 estudios vio que la leche con cacao alargaba un poco el siguiente esfuerzo frente a un placebo. Poco: menos de 1 minuto. Es una buena opción, no magia.

⏰ El orden
1. Al llegar: agua a sorbos.
2. En 20-30 minutos: el vaso.
3. En 1-2 horas: comida de verdad, con 20-40 g de proteína.

🔁 ¿Sin lactosa o sin leche?
Bebida de soja: lleva una proteína parecida. La de avena y la de arroz llevan muy poca, así que añade yogur de soja o proteína en polvo.

💡 El detalle: déjalo hecho en la nevera antes de salir. Frío entra mucho mejor, y no tienes que decidir nada con las piernas temblando.

¿Qué es lo primero que tomas tú al llegar? 👇

📚 Amiri, 2019 · Schubert, 2014""", '#recuperacion #batido', ('batido', 'gasto', 'estomago')),
'B297': ('hidratos', '«Alto en proteínas» solo significa una cosa: al menos el 20 % de sus calorías son proteína.', """
🏷 «0 AZÚCARES»
Por ley, como mucho 0,5 g por cada 100 g o 100 ml. Perfecto para una bebida de diario. Pero una isotónica con 0 azúcares no suele llevar hidratos: refresca, y no te da gasolina para correr.

🏷 «ALTO EN PROTEÍNAS»
Significa que el 20 % de sus calorías, o más, vienen de la proteína. No te dice cuántos gramos hay.
Ejemplo: una barrita de 150 kcal con 8 g de proteína ya cumple. 3 huevos llevan 19 g sin ningún cartel.
«Fuente de proteínas» pide menos: el 12 %.

🏷 «ENERGÉTICO»
Energía son calorías, y las lleva hasta el pan. Busca de qué están hechas.

🔍 Qué mirar en 10 segundos
1. Hidratos por ración. Para correr busco 25-30 g.
2. Azúcares: dentro de la carrera, bien.
3. Grasa y fibra: antes de correr, poca. Hasta 3-5 g me vale.
4. Proteína por ración, no por 100 g. Después de entrenar busco 20 g.

⚠️ La trampa
La tabla va por 100 g y tú te comes 40. Mira cuánto pesa la ración antes de comparar.

💡 El detalle: el mismo producto puede ser bueno o malo según la hora. «0 azúcares» en la oficina, sí. En el km 25, no.

¿Qué producto de tu despensa te ha engañado? Te lo miro 👇

📚 Reglamento europeo 1924/2006""", '#etiquetas #supermercado', ('etiquetas', 'dosis')),
'B298': ('horario', 'Ranking de lo que comes 1 hora antes de correr. Los huevos con aguacate no salen bien parados.', """
🟥 S · Pan blanco con miel
60 g de pan y 1 cucharada de miel son 47 g de hidratos, casi sin grasa ni fibra. Sale rápido del estómago.

🟧 A · Plátano y tortitas
1 plátano y 3 tortitas de arroz son 46 g. Igual de bueno, algo más de fibra.

🟨 B · Avena
Buenos hidratos, pero lleva fibra y absorbe agua. Con 2-3 horas de margen sube a la S. Con 1 hora, media ración.

🟩 C · Huevos con aguacate
Mucha grasa y casi nada de hidratos. Desayuno muy bueno para después o para el día de descanso.

⬛ D · Nada
Para un rodaje suave de 40 minutos, sin problema. Para series o más de 1 hora, sales con el hígado a medias: de noche gasta cerca del 40 %.

⏱ El ranking cambia con el reloj
• 3-4 horas antes: la avena y el plato completo ganan.
• 1 hora: gana el pan con miel.
• 30 minutos: 1 plátano.
• 10 minutos: 1 dátil.

🧮 Tu cantidad
1 hora antes, 1 g de hidratos por kilo. Con 65 kilos: pan con miel y 1 dátil.

💡 El detalle: ¿avena sí o sí? Prueba copos finos, con más líquido y la mitad de cantidad. Cuanto más fino, menos trabajo para tu estómago.

¿Qué cambiarías de sitio? Defiéndelo 👇

📚 de Oliveira, 2014 · Aird, 2018""", '#ranking #tierlist', ('estomago', 'ayunas', 'higado')),
'B299': ('geles', 'Ranking de lo que comes mientras corres. La barrita de frutos secos se queda en la C.', """
🟥 S · Gel con agua
25 g en 5 segundos y sin masticar. Con 150-250 ml de agua, porque solo es muy concentrado.

🟧 A · Isotónica
Medio litro son unos 30 g de hidratos, con líquido y sodio a la vez. Pierde un puesto porque hay que cargar con ella.

🟨 B · Dátiles
18 g por pieza grande. Baratos y muy ricos. Hay que masticar y llevan 1,6 g de fibra. Mejor en ritmo suave.

🟩 C · Barrita de frutos secos
Mucha grasa y fibra: tarda en llegar al músculo. Para la montaña caminando, bien. A ritmo de media, pesa.

⬛ D · Nada
Menos de 1 hora: no pasa nada. Más de 90 minutos: aquí está tu bajón del final.

🧮 Cuánto por hora
• 1 a 2 horas y media: 30-60 g.
• Más tiempo y con el estómago entrenado: hasta 90 g, mezclando glucosa y fructosa.

📋 60 g en 1 hora, tres maneras
• 2 geles y agua (50 g), y 1 trago de isotónica.
• 1 gel, 1 dátil y 300 ml de isotónica.
• 1 litro de isotónica, si hace calor.

💡 El detalle: tu ranking personal se decide en los entrenos. Si el gel te sienta mal y el dátil no, para ti la S es el dátil.

¿Qué llevas tú en el bolsillo? 👇

📚 Jeukendrup, 2014""", '#ranking #geles', ('dosis', 'datil', 'estomago')),
'B300': ('previa', 'Ranking de la cena de antes de una carrera. La ensalada es la última, y tiene explicación.', """
🟥 S · Arroz con pollo
100 g de arroz en crudo son 78 g de hidratos. Poca grasa, poca fibra y proteína fácil. Aburrido y perfecto.

🟧 A · Pasta con tomate
100 g en crudo, 73 g. Baja un puesto solo porque se suele llenar de queso, nata o chorizo. Sin eso, empata.

🟨 B · Pizza
Tiene muchos hidratos, pero también grasa. Mejor de masa gorda, con poco queso y si ya la has cenado antes de una tirada.

🟩 C · Lentejas
Un gran plato de lunes. La víspera, su fibra fermenta y puedes acabar buscando baños en el km 8.

⬛ D · Ensalada
Mucho volumen, mucha fibra y casi nada de hidratos. Te llenas sin llenar el depósito.

🧮 Tu plato de la víspera (65 kg)
• 100-120 g de arroz o pasta en crudo.
• 120 g de pollo, pavo o pescado blanco.
• Verdura: poca y cocida.
• Pan y un plátano de postre.

📅 Una noche no basta
Para una maratón, sube los hidratos los 2 días de antes: 8-10 g por kilo al día.

💡 El detalle: cena pronto, 3 horas antes de dormir. Y no te atiborres: el trabajo de verdad lo hacen también el desayuno, la comida y la merienda de ese día.

¿Y tú qué cenas la noche de antes? 👇

📚 Bussau, 2002 · de Oliveira, 2014""", '#ranking #cena', ('carga', 'estomago')),
'B301': ('previa', '6:30 pan. 8:30 agua. 9:00 salida. 9:30 primer gel. Tu día de carrera, si el móvil supiera de nutrición.', """
🍞 6:30 · Desayuno
2 horas y media antes. Pan blanco, miel y plátano: 2 rebanadas grandes, 1 cucharada y 1 pieza son unos 100 g de hidratos. Si te sienta bien, un café.

💧 8:30 · Agua
200 ml y al baño. Lo gordo ya lo has bebido con el desayuno: 5-10 ml por kilo entre 2 y 4 horas antes. Con 65 kilos, 325-650 ml.

🏁 9:00 · Salida
Despacio. Más despacio. Salir fuerte gasta hidratos que echarás de menos al final.

⚡ 9:30 · Gel 1
No, no es pronto. Con 150-250 ml de agua. El siguiente, 25-30 minutos después.

📲 Pon tú las alarmas
• Media en 1 h 30: geles en el minuto 30 y en el 55.
• Media en 2 horas: 30, 55 y 80.
• Maratón: uno cada 30 minutos.
Muchos relojes tienen alarma de nutrición. Prográmala hoy.

🌙 La noche de antes
Deja en la mesa el pan, la miel, los geles y el dorsal. A las 6:30 no quieres pensar.

💡 El detalle: ¿tu carrera es a otra hora? Cuenta hacia atrás desde la salida: desayuno 2 h 30 o 3 horas antes, agua 30 minutos antes.

¿A qué hora te levantas tú el día de la carrera? 👇

📚 AND/ACSM, 2016 · Jeukendrup, 2014""", '#diadecarrera #mediamaraton', ('previo', 'dosis')),
'B302': ('previa', 'El día antes de tu media no se come raro ni se come poco. Se come lo de siempre, con más pan.', """
🍽 14:00 · Comida
Ñoquis, y repite: 220 g llevan unos 80 g de hidratos. Haz aquí la comida fuerte del día: te queda toda la tarde para digerirla.

🍯 17:30 · Merienda
4 tortitas, 4 dátiles y miel: 117 g. La merienda que casi todos se saltan.

🥗 20:30 · Cena
La ensalada, el lunes. Hoy arroz, pasta o patata con pollo o pescado. Cena pronto y sin acabar lleno.

😴 22:30 · A dormir
Geles en la mochila, desayuno en la mesa y dos alarmas.

🧮 ¿Cuánto en total?
• Media: 7-8 g de hidratos por kilo ese día. Con 65 kilos, 455-520 g.
• Maratón: 8-10 g por kilo, durante 2 días.
Aprovecha que ese día descansas: lo que comes se guarda.

⚖️ ¿Has subido 1 kilo en la báscula?
Buena señal. Cada gramo de hidratos se guarda con 3-4 g de agua. Es depósito lleno.

🚫 Lo que hoy no toca
• Restaurantes nuevos.
• Legumbres, mucha fibra y picante.
• Alcohol.
• Probar los geles de la bolsa del corredor.

💡 El detalle: reparte. Cuatro comidas con hidratos sientan mucho mejor que una cena gigante, y duermes mejor.

¿Qué comes tú el día antes? 👇

📚 Bussau, 2002""", '#mediamaraton #vispera', ('carga', 'noquis', 'estomago')),
'B303': ('proteina', 'Recuperar de una tirada larga no es 1 batido. Son 4 comidas, y aquí tienes un día entero.', """
💧 12:05 · Bebe
Agua y algo salado. Pésate antes y después: cada kilo menos es cerca de 1 litro. Reponlo poco a poco, no de golpe.

🍳 12:30 · Come
3 huevos, 2 rebanadas grandes de pan y 1 plátano: 85 g de hidratos y unos 27 g de proteína.

🍓 17:00 · Merienda
Bol de yogur o leche, fruta y granola. Suma hidratos y otros 15-20 g de proteína.

🍗 21:00 · Cena
Pollo y ñoquis. Unos 80 g de hidratos y 30 g de proteína. Hoy sí toca repetir.

🧮 El total del día (65 kg)
• Hidratos: 6-8 g por kilo si mañana entrenas. Son 390-520 g.
• Proteína: 1,6-2,2 g por kilo. Son 105-145 g, en 4 tomas.

🔬 Por qué repartir
En un estudio pequeño, la misma proteína repartida en 3 comidas dio cerca de un 25 % más de síntesis muscular que casi toda en la cena.

😴 ¿Mañana descansas?
Entonces no hay prisa. Come con hambre y sin saltarte ninguna. En 24 horas lo rellenas casi igual.

💡 El detalle: el hambre de verdad suele llegar por la tarde, no al acabar. Si a las 17:00 no tienes nada preparado, acabas picando lo que haya.

¿Cuántas comidas haces tú el día de la tirada larga? 👇

📚 Mamerow, 2014 · Burke, 2004""", '#tiradalarga #recuperacion', ('reparto', 'agua', 'doblesesion')),
'B304': ('hidratos', 'Tu reloj sabe tu ritmo, tus pulsaciones y cuánto has dormido. No sabe que anoche no cenaste.', """
⌚ Lo que ve el reloj
«Hoy estás menos productivo.» Y te propone descansar, o entrenar más.

🍽 Lo que no ve
Una noche sin hidratos después de un entreno fuerte. El músculo se rellena mientras duermes, si le has dado con qué. El hígado, además, gasta de noche cerca del 40 % de lo suyo.

🔁 Qué pasa al día siguiente
• El mismo ritmo cuesta más.
• Las últimas series no salen.
• Acabas con un hambre enorme por la tarde.

✅ La cena que corre mañana (65 kg)
• 80-100 g de arroz, pasta o cuscús en crudo, o 220 g de ñoquis: 60-80 g de hidratos.
• 120 g de pollo o pescado, o 3 huevos.
• Verdura y aceite, al gusto.
Si mañana toca suave o descansas, la mitad de arroz.

🚨 ¿Llegaste tarde y no hay nada?
Pan con tortilla y un plátano. 10 minutos. Mucho mejor que irte a dormir sin cenar.

📓 El dato que falta
Pon en la nota del entreno qué cenaste ayer. Tras 10 entrenos, compara los buenos y los malos.

💡 El detalle: si por la noche no tienes hambre, adelanta. Una merienda grande con hidratos a las 18:00 cuenta igual para mañana.

¿Qué cenaste anoche? Sinceridad 👇

📚 Burke, 2017""", '#reloj #garmin', ('higado', 'burke')),
'B305': ('horario', 'No siempre estás cansado. A veces estás vacío, y se arregla con pan, no con otro café.', """
🔍 ¿Cansado o vacío?
Vacío:
• Empiezas bien y te caes de golpe.
• Te irritas y te cuesta concentrarte.
• Comes algo y en 20-30 minutos vuelves a ser persona.
Cansado:
• Vas pesado desde el primer minuto.
• Comer no lo cambia.
• Llevas días durmiendo mal o entrenando mucho.

☕ Por qué el café no llena
La cafeína hace que notes menos el esfuerzo. No añade ni un gramo de hidratos. Es subir el volumen con la batería al 5 %.

🥖 Lo que sí llena
Pan, plátano y miel: 60 g de pan, 1 plátano y 1 cucharada son 72 g de hidratos. 1 hora antes y listo.
Con 30 minutos: solo el plátano. Con 10: 1 dátil.

🕐 Los tres momentos en los que te vacías
1. Por la mañana, sin desayunar.
2. A las 19:00, con la comida a las 14:00 y sin merienda.
3. Pasados los 90 minutos de tirada, sin geles.

🚩 Si comes bien y sigues agotado
Más de 2-3 semanas así, no es la merienda. Puede ser comer de menos durante meses, falta de hierro o de descanso. Consúltalo con un profesional.

💡 El detalle: deja una merienda fija en la mochila o en el coche. La de las 18:00 es la que más entrenos salva.

¿Tú qué estás hoy, cansado o vacío? 👇

📚 Guest, 2021 · Mountjoy, 2023""", '#energia #cafe', ('cafeina', 'reds', 'dosis')),
'B306': ('horario', 'Zapatillas de carbono, reloj con GPS y un café para desayunar. Falta la mejora más barata de todas.', """
💸 La mejora de menos de 1 €
Pan, plátano y miel: 60 g de pan, 1 plátano y 1 cucharada. Son 72 g de hidratos, 1 hora antes de correr.

🔬 ¿De verdad se nota?
Una revisión de 46 estudios vio que comer antes mejora el ejercicio largo. En el corto, casi no cambia. Es decir:
• Tirada larga, series o carrera: sí.
• Rodaje de 40 minutos: opcional.

🏗 El orden que yo pondría
1. Dormir y entrenar con cabeza.
2. Comer suficiente todos los días.
3. Comer antes, durante y después de lo importante.
4. Practicar los geles.
5. Cafeína y creatina, si te van bien.
6. Las zapatillas de carbono.
Las zapatillas ayudan, pero no corren los últimos 10 km por ti.

📋 Otras mejoras baratas
• Arroz la noche de antes: 100 g en crudo, 78 g de hidratos.
• 750 ml de agua, 45 g de azúcar y una pizca de sal: bebida para la tirada.
• 1 kilo de plátanos: 5 o 6 meriendas.

💡 El detalle: haz la prueba tú. Dos tiradas iguales, misma ruta y mismo ritmo, una con desayuno y otra sin. Compara los últimos 5 km.

¿Qué ha sido lo más caro que te has comprado para correr? 👇

📚 Aird, 2018""", '#zapatillas #carbono', ('ayunas', 'dosis')),
'B307': ('hidratos', 'En toda tu sangre hay unos 4 g de azúcar. Una cucharadita. Y corres con eso y lo que guardas.', """
🩸 Sangre: 4 g
Es la cantidad normal en una persona de unos 70 kilos. El cuerpo la mantiene casi fija: si baja, el cerebro protesta.

🟤 Hígado: unos 100 g
Es el que repone la sangre. De noche gasta cerca del 40 %. Por eso el desayuno importa, aunque anoche cenaras bien.

🦵 Músculo: unos 400 g
El depósito grande, con un truco: cada músculo usa el suyo. El de los brazos no se lo presta a las piernas.

⚡ Un gel: 25 g
Seis veces lo que llevas en la sangre. No entra todo de golpe: pasa poco a poco desde el intestino. Por eso se toma antes de necesitarlo.

🧮 Haz la cuenta
Correr gasta alrededor de 1 kcal por kilo y km. En una maratón con 65 kilos son unas 2.700 kcal. Los 500 g guardados son 2.000, y no puedes usarlos todos.

✅ Qué haces con esto
• Llenar músculo: 2 días con más hidratos y poco entreno.
• Llenar hígado: desayuno 3 horas antes.
• Cuidar la sangre: 30-60 g por hora si corres más de 90 minutos.

💡 El detalle: un mareo a mitad de tirada, con sudor frío, puede ser un bajón de azúcar. Para, toma azúcar y espera. Si se repite, consulta.

¿Lo sabías o te ha sorprendido? 👇

📚 Wasserman, 2009 · Fletcher, 2013""", '#fisiologia #glucogeno', ('cuatrogramos', 'higado', 'gasto', 'dosis')),
'B308': ('proteina', 'Acabas la última serie de sentadillas y empieza la obra: al menos 24 horas reparando ese músculo.', """
🏗 Qué pasa ahí dentro
Al entrenar fuerza, el músculo se queda más atento a la proteína. En un estudio con 15 hombres seguía respondiendo mejor 24 horas después de llegar al fallo. No tienes una ventana de 30 minutos: tienes el día entero.

🧱 Los ladrillos: 20-40 g, 4 veces
• Desayuno: 3 huevos y un vaso de leche → 27 g.
• Comida: 120 g de pollo → unos 28 g.
• Merienda: yogur alto en proteína y fruta → 15-20 g.
• Cena: pescado, carne magra o tofu → 25-30 g.

🧮 Tu total
1,6-2,2 g por kilo al día. Con 65 kilos, 105-145 g.

🌙 Por qué no toda en la cena
En un estudio pequeño, repartirla dio cerca de un 25 % más de síntesis muscular que comer casi toda por la noche.

🍚 A la obra también le hace falta gasolina
Sin hidratos ni calorías suficientes, parte de la proteína se gasta como energía. El arroz también construye.

🏃 ¿Y si soy runner?
Con más razón. 2 días de fuerza a la semana y proteína repartida son piernas que aguantan más km.

💡 El detalle: empieza por el desayuno. Un café con tostada se queda muy lejos de los 20 g.

¿En cuál de las 4 comidas vas más corto de proteína? 👇

📚 Burd, 2011 · Mamerow, 2014""", '#fuerza #sentadilla', ('obra24', 'reparto')),
'B309': ('horario', 'Has desayunado hace 30 minutos y dan la salida. Tu sangre se va a las piernas y el desayuno espera.', """
🩸 Qué está pasando
Al apretar, el cuerpo manda la sangre a los músculos y le quita parte al intestino. La digestión se frena. Lo que hay dentro se mueve con cada zancada, pero avanza poco.
Resultado: peso, náuseas, flato o baño. Entre el 30 y el 50 % de los deportistas de resistencia tiene molestias.

⏱ Cuánto necesita cada cosa
• 3-4 horas: plato completo o desayuno grande.
• 2 horas: pan con miel y plátano.
• 1 hora: pan con miel, 47 g de hidratos.
• 30 minutos: 1 plátano.
• 10 minutos: 1 dátil o el primer gel.

🚫 Lo que más tarda
Grasa, fibra y mucha proteína. El café con leche y el aguacate, otro día.

😰 Los nervios también cuentan
En carrera digieres peor que en un entreno. Da un margen extra de 30 minutos.

🆘 Ya has comido tarde, ¿y ahora?
1. No bebas medio litro de golpe.
2. Calienta suave y largo.
3. Sal más lento los 2 primeros km.
4. Retrasa el primer gel 10-15 minutos.

🌅 ¿Carrera a las 8:00?
Desayuna a las 5:00 y vuelve a la cama. O come menos, a las 6:30, y cena mejor.

💡 El detalle: ensaya la hora, no solo la comida. Una tirada con el horario exacto de la carrera te ahorra muchos sustos.

¿Cuánto rato antes desayunas tú? 👇

📚 de Oliveira, 2014 · Morton y Callister, 2015""", '#salida #atletismo', ('estomago', 'flato', 'previo')),
'B310': ('geles', 'El gel de la bolsa del corredor tiene un problema: tu estómago no lo conoce, y lo va a decir en el km 8.', """
💬 Por qué protesta
Corriendo le llega menos sangre al intestino. Es el peor momento para presentarle algo nuevo. Cada gel tiene su mezcla de azúcares, su textura y a veces cafeína.

🔍 Antes de estrenar uno, mira
1. Hidratos por gel: los hay de 20 a 40 g.
2. Cafeína: suele ir de 0 a 100 mg. Si no la tomas nunca, hoy no.
3. Si pide agua o no.
4. Edulcorantes acabados en -ol: a muchos les mandan al baño.

🧪 Cómo presentárselo
• Semana 1: un gel en un rodaje suave, con 150-250 ml de agua.
• Semana 2: dos geles en la tirada.
• Semanas 3 y 4: el plan de carrera entero, a ritmo de carrera.
En dos estudios, 2 semanas de práctica redujeron cerca de la mitad las molestias.

🎒 ¿Qué hago con los de la bolsa?
Guárdalos para probarlos en un entreno. Si te gustan, para la próxima.

🚻 Si ya te ha pasado
Baja el ritmo 5 minutos, bebe solo agua a sorbos y sáltate el siguiente gel. Cuando se calme, vuelve con media dosis.

💡 El detalle: mira en la web de la carrera qué marca dan en los puestos. Compra 3 y entrena con ella. Así llevas un plan B que tu estómago ya conoce.

¿Cuál es tu peor historia con un gel? 👇

📚 de Oliveira, 2014 · Martinez, 2023""", '#geles #kmdecarrera', ('estomago', 'intestino')),
'B311': ('previa', 'Si tu yo del km 30 pudiera escribirte el viernes por la noche, no te hablaría de entrenar. Te diría: come.', """
📲 Por qué el viernes
Con la carrera el domingo, el depósito del músculo se llena el viernes y el sábado. El domingo por la mañana ya solo rellenas el hígado.

🍚 Tu carga (65 kg)
8-10 g de hidratos por kilo al día, 2 días. Son 520-650 g diarios. En comida:
• Desayuno: 2 rebanadas grandes de pan, miel y plátano → 102 g.
• Media mañana: medio litro de isotónica y 2 dátiles → 66 g.
• Comida: 130 g de arroz en crudo y pan → 131 g.
• Merienda: 4 tortitas, 4 dátiles y miel → 117 g.
• Cena: 130 g de pasta en crudo y pan → 125 g.
Total: unos 540 g.

🧭 Para que te quepa
• Baja la grasa, la fibra y la ensalada.
• Bebe parte de los hidratos: zumo, isotónica.
• 5 comidas medianas mejor que 3 enormes.

⚖️ Subirás 1 o 2 kilos
Es agua, guardada con los hidratos. Te hará falta el domingo.

🏃 ¿Es una media o un 10K?
Media: con 1 día subiendo hidratos vas bien. 10K: cena normal con arroz y listo.

💡 El detalle: el viernes y el sábado se entrena poco o nada. Si comes mucho y sales a rodar 15 km, llenas y vacías a la vez.

¿Qué te diría a ti tu yo del km 30? 👇

📚 Bussau, 2002""", '#maraton #cargadehidratos', ('carga', 'muro')),
'B312': ('proteina', 'Un gel no es una comida. Tu madre lo sabe, y tu músculo también.', """
👩 Tu madre: «¿Has cenado?»
Tú: «Un gel.»
Un gel son 25 g de hidratos y 0 g de proteína. Es gasolina para el camino. No repara nada.

🍽 Lo que hay en su plato
• Ñoquis: 220 g → unos 80 g de hidratos. Rellenan el músculo.
• Carne guisada → 25-30 g de proteína y hierro. Reparan.
• Salsa y sal → parte del sodio que has sudado.
• Setas → color y sabor.
Sin mirar ni una tabla, lo ha clavado.

🧮 Tu cena después de entrenar fuerte (65 kg)
• Hidratos: 1 g por kilo, unos 65-80 g.
• Proteína: 20-40 g.
• Agua: cerca de 1 litro por cada kilo perdido.
En las 2 primeras horas, y antes si mañana entrenas.

🔁 Otros platos de madre que recuperan
• Arroz al horno.
• Macarrones con carne.
• Patatas guisadas con pescado.
• Lentejas con arroz: ya has corrido, hoy sí.

📌 Cuándo sí toca gel
Durante la carrera, a partir de 60-90 minutos: 30-60 g de hidratos por hora. En cuanto paras el reloj, cena.

💡 El detalle: llama antes de llegar. Con el plato en la mesa, cenas. Si te toca cocinar a las 22:00, acabas picando de pie.

Etiqueta a la persona que te guarda el plato 👇

📚 Mamerow, 2014 · Cramer, 2015""", '#cena #comidacasera', ('noquis', 'reparto', 'agua', 'comida')),
'B313': ('hidratos', '379 g de hidratos en 1 día. Con 65 kilos es casi 6 g por kilo: lo normal si entrenas en serio.', """
🧾 La cuenta
• Pan y 4 dátiles → 102 g
• Ñoquis con carne → 80 g
• 4 tortitas, dátiles y miel → 117 g
• Pollo y ñoquis → 80 g
Total: 379 g

📊 ¿Es mucho? Depende del día (65 kg)
• Descanso o suave: 3-5 g por kilo → 195-325 g.
• 1 hora de entreno: 5-7 g por kilo → 325-455 g.
• Más de 1 hora fuerte, o doble sesión: 6-10 g por kilo → 390-650 g.
Los días no son iguales, así que el plato tampoco.

🔧 Cómo subo o bajo sin calculadora
• Toca suave: quita la merienda de tortitas y pon yogur con fruta.
• Toca tirada larga: suma pan en la comida y geles corriendo.

❌ El error típico
Comer igual el martes de series que el lunes de sofá. Las piernas pesadas del jueves suelen venir de ahí.

🔬 ¿Y si como muchos menos hidratos?
En marchistas de élite, 3 semanas con muy pocos hidratos les hicieron gastar más oxígeno al mismo ritmo, y no mejoraron en 10 km. Los que comían muchos, sí.

💡 El detalle: cuenta 1 día, solo 1. Con pesar el arroz y el pan ya sabrás si te acercas.

¿Cuántos crees que comes tú? Di un número 👇

📚 Burke, 2017""", '#hidratos #diadeentreno', ('burke', 'noquis', 'datil')),
'B314': ('proteina', '3 huevos: 0 g de hidratos. La gasolina de este plato la ponen el pan y el plátano.', """
🧾 El ticket del plato
• 3 huevos → casi 0 g de hidratos, 19 g de proteína.
• 2 rebanadas grandes de pan → 60 g de hidratos y unos 8 g de proteína.
• 1 plátano → 25 g de hidratos.
Total: 85 g de hidratos y unos 27 g de proteína.
Los arándanos suman un poco más.

⛽ Gasolina, el pan
Lo que gastas corriendo son sobre todo hidratos. Unos huevos solos después de una tirada te dejan el depósito como estaba.

🔧 Reparación, los huevos
Su proteína es de las más completas. 3 huevos ya te acercan a los 20 g que buscas por comida.

⏰ ¿Antes o después de correr?
• Después: perfecto así.
• 3 horas antes: también, con menos aceite.
• 1 hora antes: solo el pan y el plátano. Los huevos fritos llevan unos 20 g de grasa y tardan en digerirse.

🍳 ¿Y 3 huevos no son muchos?
Para una persona sana y activa, en general no son un problema. Si tienes el colesterol alto o diabetes, háblalo con tu médico.

🔄 Mismo ticket, otro plato
• 100 g de arroz en crudo y 1 lata grande de atún.
• Patata grande y tortilla francesa.

💡 El detalle: ¿corriste poco? Quita una rebanada, no los huevos.

¿Cuántos hidratos habías dicho? 👇

📚 Mamerow, 2014""", '#huevos #desayuno', ('reparto', 'estomago')),
'B315': ('hidratos', '20 km con 65 kilos son unas 1.300 kcal. Si no las pagas hoy, te las cobra el entreno de mañana.', """
🧮 De dónde sale
Correr gasta alrededor de 1 kcal por kilo y km. 65 kg × 20 km = 1.300 kcal. El ritmo cambia poco esa cuenta.

⚡ Lo que ya has pagado
3 geles de 25 g son 75 g de hidratos: 300 kcal.
Quedan 1.000, aparte de lo que comes un día normal.

🍽 Cómo se paga hoy, en 3 comidas
1. Al llegar: vaso de leche con cacao, plátano y 2 tortitas → unas 350 kcal.
2. En la comida: 70 g más de arroz o pasta en crudo → 250.
3. Entre merienda y cena: 4 tortitas con miel y 80 g de pan → 400.
Siempre con proteína: 20-40 g en cada una.

📆 Lo que te cobra si no pagas
Mañana, piernas pesadas y series que no salen. Un día se arregla. Meses así pueden bajar el rendimiento y las defensas, y subir el riesgo de lesión.

🤔 «Pero no tengo hambre»
Normal. El hambre baja un rato tras correr y vuelve por la tarde. Empieza bebiendo.

⌚ ¿Y las calorías del reloj?
Son una estimación. No hace falta que cuadre al céntimo: come de más los días largos y listo.

💡 El detalle: lo que más pesa en esta factura son los hidratos. Si solo sumas proteína, el depósito sigue vacío.

¿Cuántos km haces tú el domingo? Te digo cuánto debes 👇

📚 Fletcher, 2013 · Mountjoy, 2023""", '#tiradalarga #20km', ('gasto', 'reds')),
'B316': ('horario', '¿Roscón y luego correr? Sí. 100 g sin nata llevan unos 50 g de hidratos: casi 2 geles, con fruta escarchada.', """
👑 Cuándo
2 horas antes. Es un bollo, así que lleva también mantequilla y huevo, y la grasa retrasa la digestión.
• 1 hora antes: medio trozo.
• 30 minutos: déjalo para la vuelta y tómate 1 plátano.

⚖️ Cuánto
Un trozo de 100 g, sin relleno: unos 50 g de hidratos. Con 65 kilos y 2 horas de margen, puedes añadir 1 dátil o un vaso de leche.

🍦 ¿Con nata?
Después de correr. Lleva bastante más grasa y te puede dar flato o pesadez.

🎁 El plan del 6 de enero
1. Desayuna roscón sin nata y café.
2. Espera 2 horas: abre los regalos.
3. Tirada larga de 80-90 minutos, suave.
4. Vuelve y come el que lleva nata. Suma proteína: un vaso de leche o yogur, y luego la comida de Reyes.

🚫 Lo que no hace falta
• Correr para «merecértelo». El roscón no se paga. Se come.
• Salir en ayunas para compensar. La tirada larga sale mejor con algo dentro.

🔍 Mira la etiqueta
Cambia según la marca: sin relleno, 45-54 g de hidratos por 100 g. Con nata, 37-43.

💡 El detalle: lo que sobra se congela muy bien en porciones. Tienes previa de tirada larga para medio enero.

¿Con nata, con crema o solo? 👇

📚 Etiquetas de roscón de supermercado · Morton y Callister, 2015""", '#roscon #reyes', ('roscon', 'flato', 'estomago')),
'B317': ('geles', 'Un maratón gasta la energía de 26 plátanos. Tranquilo: no tienes que comértelos. Esta es la cuenta real.', """
🧮 De dónde salen los 26
Correr gasta alrededor de 1 kcal por kilo y km. Con 65 kilos y 42,2 km: 2.740 kcal. Un plátano mediano tiene 105.
Tu número, rápido: tu peso × 0,4.
• 55 kg → 22 plátanos
• 70 kg → 28
• 80 kg → 32

🔋 Por qué no te los tienes que comer
Ya sales con gasolina puesta: unos 400 g de hidratos en los músculos y 100 g en el hígado. Son 2.000 kcal. Y una parte del gasto la pone la grasa.

🧱 ¿Entonces por qué se choca tanta gente?
Porque cuanto más rápido vas, más hidratos usas y menos grasa. La cuenta se queda justa pasado el km 30.

⛽ Lo que sí tienes que meter
• La víspera: arroz, pasta y pan en cada comida.
• 3 horas antes: pan, plátano y miel.
• Corriendo: unos 60 g de hidratos por hora. Si pasas de 2 h 30, hasta 90, mezclando glucosa y fructosa y con el estómago entrenado.

🍌 ¿Y si lo hago con plátanos?
60 g son más de 2 plátanos cada hora, masticando a ritmo de carrera. Por eso existen los geles: 25 g en un trago.

💡 El detalle: no esperes a notar el bajón. El primer gel va sobre el minuto 30, cuando todavía te sientes de lujo.

¿Cuántos plátanos te salen a ti? Peso × 0,4 👇

📚 Fletcher, 2013 · Wasserman, 2009 · Jeukendrup, 2014""", '#maraton #42k', ('gasto', 'cuatrogramos', 'dosis', 'muro')),
'B318': ('geles', 'El muro del km 30 no está en tu cabeza: es tu depósito de hidratos vacío. Así se rompe.', """
🧱 Qué es el muro
Guardas unos 500 g de hidratos entre músculos e hígado. Cuando casi no quedan, tu cuerpo tira de grasa, que da energía más despacio. Mismas piernas, otro ritmo.
Más de 4 de cada 10 maratonianos lo sufren.

📍 Por qué en el 30
Es cuando se juntan 2 cosas: llevas más de 2 horas gastando y has comido menos de lo que gastas. El ritmo suele caer pasado el km 30-32.

🔨 Cómo lo rompes (65 kg)
1. La víspera: hasta 10 g de hidratos por kilo, repartidos en 5 o 6 comidas. Y descansa.
2. 3 horas antes: 90 g de pan, plátano y miel.
3. Minuto 30: primer gel. Aunque no lo necesites.
4. Cada 25 minutos: otro gel de 25 g, con agua. Son 60 g por hora.
5. Si pasas de 2 h 30: hasta 90 g por hora, mezclando glucosa y fructosa.
6. Sal a tu ritmo. Cuanto más fuerte vas, más hidratos gastas.

🧪 Entrena el estómago
Practica los geles en las tiradas largas. En 2 estudios, 2 semanas de práctica bajaron las molestias casi a la mitad.

❌ El error típico
Guardarte los geles «para cuando haga falta». Cuando hace falta, ya llegan tarde.

💡 El detalle: el gel que te salva en el km 30 es el que te tomaste en el km 5.

¿En qué km te chocaste tú? 👇

📚 Rapoport, 2010 · Smyth, 2021 · Jeukendrup, 2014""", '#maraton #elmuro', ('muro', 'carga', 'dosis', 'intestino')),
'B319': ('hidratos', 'Tu cuerpo guarda unos 500 g de hidratos. En nubes de golosina son 85. Y corriendo se acaban.', """
🔋 Dónde los guardas (70 kg)
• Músculos: unos 400 g. Es lo que mueve las piernas.
• Hígado: unos 100 g. Mantiene el azúcar en sangre.
• Sangre: 4 g. Menos de 1 nube.

🍬 De dónde salen las 85
Una nube normal pesa 7 g y lleva casi 6 de hidratos. 500 entre 5,85 son 85.

⏱ Cuánto duran
Son 2.000 kcal. Un maratón con 65 kilos gasta unas 2.700. El resto sale de la grasa y de lo que comas por el camino. Por eso existen los geles.

🍚 Cómo se llena (sin nubes)
Con 1 día de 10 g por kilo y descanso, el músculo se llena. Para 65 kg son 650 g, repartidos en 5 o 6 comidas:
• 100 g de arroz en crudo → 78 g
• 60 g de pan → 30 g
• 1 plátano → 25 g
• 1 dátil medjool → 18 g

⚖️ ¿Pesas más al día siguiente?
Es agua: 3-4 g por cada gramo de hidratos guardado. Te viene bien para correr.

🌙 El truco de la mañana
Durmiendo, el hígado pierde cerca del 40 %. El músculo, no. El desayuno de carrera sirve para rellenar ese hueco.

💡 El detalle: una tirada suave de 40 minutos no vacía el depósito. Guarda la carga para el día que de verdad la gastas.

¿Con qué llenas tú el depósito la víspera? 👇

📚 Wasserman, 2009 · Bussau, 2002""", '#cargadehidratos #decatlon', ('cuatrogramos', 'nubes85', 'carga', 'gasto', 'higado', 'datil')),
    'B320': ('geles', 'Llevas años huyendo del azúcar. Y en el km 15 es justo lo que te falta.', """
🍩 El malentendido
Sentado en el sofá, el azúcar sobra. Corriendo, tu músculo lo quema casi según entra. Mismo alimento, otro momento.

📍 Por qué lo notas hacia el km 15
Tu cuerpo guarda unos 500 g de hidratos. Cuanto más fuerte corres, antes se gastan. Al bajar el depósito, bajan el ritmo y la cabeza.

🔢 Cuánto tomar mientras corres
• Menos de 1 hora: nada, o un enjuague de boca.
• De 1 h a 2 h 30: 30-60 g por hora.
• Más de 2 h 30: hasta 90 g por hora, mezclando glucosa y fructosa.

🍌 30 g son
• 1 gel de 25-30 g
• 2 dátiles sin hueso
• 1 plátano grande

🕒 Fuera de la carrera
Arroz, pan, patata, fruta y legumbre. El azúcar rápido, para antes, durante y justo después de entrenar fuerte.

❌ El error típico
Quitar los hidratos «para estar más ligero». En marchistas de élite, 3 semanas con muy pocos hidratos les quitaron la mejora que sí tuvo el otro grupo.

💡 El detalle: el dulce no te hace rápido. Te deja seguir siendo rápido más rato.

¿Qué tomas tú a partir de la hora? 👇

📚 Jeukendrup, 2014 · Burke, 2017""", '#azucar #mediamaraton', ('dosis', 'cuatrogramos', 'burke', 'enjuague', 'datil')),
    'B321': ('hidratos', 'Todo el azúcar que corre por tu sangre cabe en 1 terrón.', """
🧊 Las cuentas (persona de 70 kg)
• Sangre: 4 g. Es 1 terrón.
• Hígado: unos 100 g. Son 25 terrones.
• Músculos: unos 400 g. Son 100 terrones.

🧠 Por qué ese terrón importa tanto
Es el que usa tu cerebro. Cuando baja, llegan el mareo, la visión rara y las ganas de parar. El hígado lo va rellenando gota a gota.

🏃 Qué pasa cuando corres
Tus piernas gastan sus 100 terrones. Si se acaban, tiran del azúcar de la sangre. Y el hígado no da abasto.

🌙 El detalle de la mañana
Durmiendo, el hígado pierde cerca del 40 % de lo suyo. El músculo no. Por eso el desayuno importa más antes de una tirada larga.

🍽 Cómo mantenerlos llenos
• Día suave (1 h o menos): 3-5 g de hidratos por kilo.
• Día de series o 90 minutos: 5-7 g por kilo.
• Víspera de maratón: hasta 10 g por kilo y descanso.

❌ El error típico
Entrenar 5 días y comer hidratos 2. El depósito no se llena con una cena de pasta al mes.

💡 El detalle: cada gramo guardado se lleva 3-4 g de agua. Pesar más la víspera es buena señal.

¿Cómo llegas tú al final de las tiradas? 👇

📚 Wasserman, 2009 · Bussau, 2002""", '#glucogeno #hidratos', ('cuatrogramos', 'higado', 'carga', 'muro')),
    'B322': ('geles', 'Maratón en 3 h 30: 8 geles. Y el primero cae mucho antes de lo que crees.', """
⏱ Minuto a minuto (geles de 25 g)
30 · 55 · 1 h 20 · 1 h 45 · 2 h 10 · 2 h 35 · 3 h · 3 h 25
Son 200 g de hidratos: unos 57 g por hora.

🏁 Según tu tiempo
• 3 h: 7 geles
• 3 h 30: 8 geles
• 4 h: 9 geles

📍 Por qué el primero a los 30 minutos
Lo que tomas tarda en llegar al músculo. Si esperas a notarte vacío, vas 20 minutos por detrás.

💧 Con qué se bajan
Con agua: 3 o 4 tragos. Nunca con bebida isotónica a la vez: juntas demasiado azúcar en el estómago.

🧪 Cómo entrenar la tripa
1. Empieza con 2 geles en una tirada de 90 minutos.
2. Suma 1 cada semana.
3. Usa la misma marca y sabor del día de la carrera.
En 2 estudios, 2 semanas de práctica bajaron las molestias casi a la mitad.

⚡ ¿Quieres más?
Hasta 90 g por hora, sólo con geles de glucosa y fructosa y bien entrenado.

❌ El error típico
Llevar 3 geles «por si acaso». Para 3 h 30 son 21 g por hora: un tercio de lo que necesitas.

💡 El detalle: ponte una alarma cada 25 minutos. A partir del km 25 nadie se acuerda.

¿Cuántos llevaste en tu último maratón? 👇

📚 Jeukendrup, 2014 · Martinez, 2023""", '#maraton #geles', ('dosis', 'intestino', 'muro')),
    'B323': ('horario', '¿Qué recarga más después de vaciarte: una hamburguesa o una barrita? Empate.', """
🧪 El estudio
11 hombres vaciaron el depósito con 90 minutos de bici. Después, 4 horas de recuperación:
• Un día, productos deportivos.
• Otro día, comida rápida: hamburguesa, patatas y tortitas.
Las mismas calorías.

📊 El resultado
Mismo glucógeno en el músculo. Mismo tiempo en 20 km de bici.

🍔 Por qué
Tu músculo no lee etiquetas. Recarga con hidratos, vengan de donde vengan. El pan y las patatas cuentan igual que un polvo de 40 €.

⚠️ Lo que NO dice
Que cenes hamburguesa cada día. Es 1 comida, en gente entrenada, tras un esfuerzo largo. La fibra, las vitaminas y la grasa buena las pone el resto de la semana.

🍽 Cómo copiarlo bien (65 kg)
• 65 g de hidratos en la primera hora.
• 20-25 g de proteína.
• Agua y algo salado.
Ejemplo: hamburguesa de ternera casera, pan y patata asada.

⏰ ¿Corre prisa?
Solo si vuelves a entrenar en menos de 8 horas. Si no, tu comida normal basta.

❌ El error típico
Gastarte el dinero en el batido y saltarte la cena.

💡 El detalle: lo que más recarga es lo que te apetece comer justo al acabar.

¿Qué es lo primero que comes tú? 👇

📚 Cramer, 2015 · Burke, 2011""", '#recuperacion #hamburguesa', ('comida', 'doblesesion', 'previo')),
    'B324': ('suplementos', 'Lo que pide tu tendón antes de saltar se compra en el súper: gelatina.', """
🧪 El estudio
8 hombres sanos tomaron 15 g de gelatina con vitamina C, 1 hora antes de 6 minutos de comba. El marcador de colágeno nuevo en sangre fue el doble que sin gelatina.

🦵 Por qué tiene sentido
El tendón es casi todo colágeno y le llega poca sangre. Saltar lo exprime como una esponja. Si en ese momento hay material en la sangre, entra.

🥄 La receta
1. 15 g de gelatina neutra en polvo.
2. Un vaso de zumo de naranja: pone la vitamina C.
3. Remueve y bebe 1 hora antes.
4. Salta: 6-10 minutos de comba, multisaltos o cuestas.

📅 Cuándo
2 o 3 días por semana, antes de la fuerza o los saltos. En la tirada larga no hace falta.

⚠️ Sin venderte humo
Es un estudio pequeño y mide un marcador en sangre, no lesiones. Lo que más fortalece un tendón sigue siendo cargarlo poco a poco.

❌ El error típico
Tomar colágeno caro por la noche, sentado, y no hacer fuerza.

🍗 La base
1,6 g de proteína por kilo al día. Sin eso, la gelatina no arregla nada.

💡 El detalle: si te duele más de 2 semanas, primero un fisio.

¿Qué tendón te da guerra: Aquiles o rótula? 👇

📚 Shaw, 2017""", '#tendones #colageno', ('tendon', 'reparto')),
    'B325': ('hidratos', 'Un plato de pasta son 10 tortitas de arroz. Y una de las dos te deja correr en 1 hora.', """
🔢 Las cuentas
• 100 g de pasta en seco: 73 g de hidratos.
• 1 tortita de arroz: unos 7 g. Diez, 73 g.

⚖️ Por qué parecen tan distintas
La tortita es arroz inflado: casi todo es aire. Llenan la vista, pero 1 sola no es un desayuno. Es menos de un tercio de un plátano.

🕒 Cuándo cada una
• 3 horas antes: el plato de pasta.
• 1 hora antes: 4 tortitas con miel. Son 62 g.
• 30 minutos antes: 2 tortitas con miel. Son 31 g.
• Al acabar: las dos valen.

🍯 Cómo sumarles hidratos
• 1 cucharada de miel: +17 g
• 1 dátil medjool: +18 g
• 1 plátano: +25 g

🎯 Cuánto necesitas antes
1 g por kilo si falta 1 hora. Con 65 kilos son 65 g. Es decir: 4 tortitas con miel.

❌ El error típico
Comer 2 tortitas solas antes de 90 minutos y pensar que has desayunado. Son 14 g.

🥜 Cuidado con lo de encima
Crema de cacahuete o aguacate antes de correr: tardan más en irse del estómago. Déjalos para después.

💡 El detalle: si te cuesta comer con nervios, lo que ocupa poco y se mastica fácil gana.

¿Cuántas te comes tú? 👇

📚 USDA · ACSM, 2016""", '#tortitasdearroz #preentreno', ('tortita_usda', 'previo', 'estomago', 'datil')),
    'B326': ('suplementos', '¿La creatina es solo de gimnasio? Mira lo que hace en un corredor.', """
⚡ Qué es
Tu batería para los primeros segundos de esfuerzo: la salida, el cambio de ritmo, el sprint final, las series cortas y la fuerza.

🏃 Por qué te interesa si corres
• Más repeticiones buenas en la fuerza.
• Mejor recuperación entre series cortas.
• Ayuda a guardar glucógeno si la tomas con hidratos.

🥄 Cómo se toma
1. 3 g al día de monohidrato.
2. Todos los días, también en descanso.
3. A la hora que no se te olvide, con comida.
4. Sin carga: en 28 días el músculo llega al mismo sitio.

⚖️ ¿Vas a pesar más?
Puede que 1 kilo de agua dentro del músculo los primeros días. No es grasa.

🩺 Antes de empezar
Si tienes un problema de riñón, habla con tu médico. Y avisa en las analíticas: sube la creatinina sin que te pase nada malo.

❌ El error típico
Tomarla solo los días de gimnasio. Funciona por acumulación, no por el momento.

📉 Lo que no hace
No sube tu ritmo de maratón por sí sola. Te ayuda a entrenar mejor.

💡 El detalle: la barata vale. Busca «monohidrato» y nada más en la etiqueta.

¿La tomas o te daba miedo? 👇

📚 Hultman, 1996 · Antonio, 2021""", '#creatina #fuerzapararunners', ('creatina',)),
    'B327': ('hidratos', 'Qué hacer con la báscula si quieres correr más rápido.', """
⚖️ Por qué no sirve como jefa
• Cada gramo de hidratos guardado se lleva 3-4 g de agua. Cargar bien antes de competir sube el peso.
• Sudar lo baja. No eres más rápido: estás deshidratado.
• Puedes comer de menos durante meses y pesar lo mismo, porque el cuerpo baja el gasto para aguantar.

📏 Mide esto otro
1. Tu ritmo en la misma serie, cada 4 semanas.
2. Cómo duermes.
3. Las ganas de entrenar al levantarte.
4. Cuánto tardas en recuperar piernas.
5. Si te lesionas o te resfrías más de lo normal.

🚨 Señales de que comes poco
• Siempre tienes frío.
• Te despiertas con hambre.
• Entrenas más y vas más lento.
• Pierdes la regla o el deseo.
Con 2 o más, pide ayuda antes de entrenar más.

🍚 Por dónde empezar
Hidratos en las 2 comidas alrededor del entreno. Es el cambio que antes se nota.

✅ Cuándo sí usar la báscula
Antes y después de una tirada, para saber cuánto sudas. 1 kilo menos es cerca de 1 litro.

💡 El detalle: el récord no lo bate el que menos pesa. Lo bate el que llega entrenado, comido y entero.

¿Qué mides tú? 👇

📚 Consenso REDs del COI, 2023""", '#rendimiento #reds', ('reds', 'carga', 'bascula')),
    'B328': ('proteina', 'Cargas la barra con cuidado. ¿Y el plato?', """
🏋️ Qué pasa después de la fuerza
Tu músculo responde mejor a la proteína durante al menos 24 horas. La sesión abre la obra. La comida trae los ladrillos.

🍽 Cómo se carga un plato
• La mitad, hidratos: arroz, patata o pasta.
• Un cuarto, proteína: pollo, huevos, pescado o legumbre.
• Un cuarto, verdura.
• Una cucharada de aceite de oliva.

🔢 Cuánta proteína
1,6 g por kilo al día. Con 65 kilos son 104 g: unos 26 g en 4 comidas.

🥚 26 g de proteína son
• 4 huevos
• 110 g de pechuga de pollo
• 100 g de atún en lata
• 3 yogures griegos altos en proteína pequeños, según marca

🕒 Repartida gana
30 + 30 + 30 g dieron un 25 % más de síntesis muscular en 24 horas que 10 + 15 + 65. Misma cantidad, otro reparto.

🏃 Si al día siguiente corres
No quites los hidratos de la cena. La fuerza también gasta glucógeno.

❌ El error típico
Café en el desayuno, ensalada a mediodía y toda la proteína por la noche.

💡 El detalle: el plato se carga como la barra: un poco más cuando entrenas más.

¿Qué llevaba tu última cena de fuerza? 👇

📚 Burd, 2011 · Mamerow, 2014""", '#fuerza #proteina', ('obra24', 'reparto', 'plato')),
    'B329': ('horario', 'Gimnasio por la mañana y pista por la tarde: esto es lo que va entre medias.', """
⏳ El problema
Con menos de 8 horas entre sesiones, comer «normal» no llega. El depósito se recarga despacio y la segunda sesión la pagas tú.

🔢 Cuánto
1 g de hidratos por kilo cada hora, las 4 primeras horas. Con 65 kilos: 65 g por hora.

🥯 Un ejemplo que se puede comer
• Al acabar: 1 bagel con miel y un yogur.
• 1 hora después: 1 plátano, 2 dátiles y zumo.
• Comida: un plato grande de arroz con pollo.
• 1 hora antes de la pista: 2 tostadas con mermelada.
Un bagel mediano lleva unos 56 g.

🍗 Y la proteína
20-25 g al acabar cada sesión. El resto, en las comidas.

💧 Sal y agua
Si acabas con la camiseta blanca, come algo salado o bebe con sales.

🔁 ¿Qué va primero?
Si te importa más correr, las series antes y la fuerza después. Si no puedes, separa las dos lo máximo posible.

❌ El error típico
Batido de proteína y a esperar. La proteína repara, pero no llena el depósito.

🗓 Si entrenas 1 vez al día
Olvida las prisas. Tus comidas de siempre recargan en 24 horas.

💡 El detalle: prepara la comida de entre medias la noche antes. El día de doble sesión no hay ganas.

¿Cuántos días doblas tú? 👇

📚 Burke, 2011 · ACSM, 2016""", '#doblesesion #entrenamientohibrido', ('doblesesion', 'previo', 'datil', 'bagel')),
    'B330': ('proteina', 'La mejor cena después de la fuerza ya la hacía tu abuela: tortilla de patatas.', """
🥚 Por qué funciona
• Huevo: proteína completa, 6 g por unidad.
• Patata: hidratos para rellenar el depósito.
• Sal: lo que has sudado.
Todo en una sartén.

🍽 Tu ración (65 kg)
• 3 huevos: 19 g de proteína
• 200 g de patata: 35 g de hidratos
• 60 g de pan: 30 g de hidratos y 5 g de proteína
• 1 pieza de fruta: 15-25 g de hidratos
Total: unos 24 g de proteína y 80-90 g de hidratos.

⏰ Cuándo cenarla
En las 2 horas después de entrenar. Si te acuestas pronto, una ración más pequeña y un yogur.

🍳 El truco de la abuela 2.0
Patata cocida o en el microondas 8 minutos, y a la sartén con 1 cucharada de aceite. Menos grasa, digestión más rápida y la misma tortilla.

🏃 ¿Y antes de correr?
No. Huevo y aceite tardan 2 o 3 horas en irse. Antes, mejor pan con miel.

🔁 El músculo sigue trabajando
Después de la fuerza aprovecha mejor la proteína al menos 24 horas. El desayuno de mañana también cuenta.

❌ El error típico
Cenar solo la tortilla, sin pan, «para que siente ligera».

💡 El detalle: la fría del día siguiente, en bocadillo, es un postentreno de 10.

La pregunta importante: ¿con cebolla o sin cebolla? 👇

📚 Burd, 2011 · MAPA""", '#tortilladepatatas #concebolla', ('obra24', 'estomago', 'tortilla')),
    'B331': ('hidratos', 'Con la energía de 1 pizza correrías unos 15 km. Pero no todos se corren igual.', """
🍕 Las cuentas
• Pizza de 400 g: unas 1.000 kcal, según la marca.
• Corredor de 65 kilos: unas 65-70 kcal por km.
1.000 entre 67 son 15 km.

🧮 Tu cuenta
Tu peso es casi lo que gastas por km, en kcal. Con 75 kilos, 75-80 por km: 13 km por pizza.

⚡ El truco: no toda la pizza es gasolina rápida
De esas 1.000 kcal, unas 480 son hidratos: 120 g, lo de la masa. El queso y el aceite son energía lenta. Por eso sirve para recuperar, no para correr con ella encima.

🕒 Cuándo
• La noche antes de un rodaje: sí.
• Al acabar una tirada larga: sí, con ensalada.
• 1 hora antes de correr: no. La grasa se queda en el estómago.

🏁 ¿Y la víspera de competir?
Masa gruesa, tomate y poco queso. Nada picante.

❌ El error típico
Pensar en «compensarla» corriendo. Al revés: se come para poder entrenar, no se entrena para poder comer.

🍝 Otros 15 km en comida
• 10 dátiles y 3 plátanos
• Un plato de 200 g de pasta en seco con tomate

💡 El detalle: los días de tirada larga gastas fácil 1 pizza y media. Si cenas ensalada, la cuenta no sale.

¿De qué la pides? 👇

📚 Fletcher, 2013 · etiquetas de supermercado""", '#pizza #tiradalarga', ('gasto', 'pizza', 'estomago', 'datil')),
    'B332': ('horario', 'Sales a correr en 1 hora. Estos 5 alimentos: 3 sí y 2 no.', """
✅ Plátano
25 g de hidratos, blando y sin grasa. Cuanto más maduro, más rápido.

✅ Pan con miel
60 g de pan y 1 cucharada de miel: 47 g. El clásico que menos falla.

✅ Dátiles
18 g cada uno. Con 3 ya tienes 54 g en la mano. Si no los tomas nunca, empieza por 1: llevan fibra.

❌ Aguacate
Es muy sano. Y es grasa y fibra: tarda en irse del estómago. Para la comida de después.

❌ Hamburguesa
Grasa y proteína juntas. Con 3-4 horas por delante, vale. Con 1, la vas a notar en cada zancada.

🔢 Cuánto
1 g de hidratos por kilo si falta 1 hora. Con 65 kilos: 65 g.

🕒 Según el tiempo que tengas
• 3-4 horas: comida normal, con arroz o pasta.
• 2 horas: tostadas con mermelada y yogur.
• 1 hora: esta lista.
• 15 minutos: 1 dátil o medio gel.

🤢 Por qué molesta
Corriendo llega menos sangre al intestino. Entre el 30 y el 50 % de los deportistas tienen molestias. Lo que no se ha ido, rebota.

❌ El error típico
Estrenar desayuno el día de la carrera.

💡 El detalle: «sano» y «antes de correr» son dos listas distintas.

¿Cuál es tu infalible? 👇

📚 de Oliveira, 2014 · ACSM, 2016""", '#preentreno #desayuno', ('previo', 'estomago', 'datil')),
    'B333': ('geles', '1 trozo de roscón = 2 geles. Estos días, el mejor gel está en la pastelería.', """
👑 Las cuentas
100 g de roscón sin relleno: 45-54 g de hidratos, según la marca. Dos geles de 25 g: 50 g.

🏃 Cómo usarlo para correr
• 2 horas antes: 1 trozo de 100 g y un café.
• 1 hora antes: medio trozo.
• Al acabar: 1 trozo y un vaso de leche. Hidratos y proteína, y listo.

🍦 ¿Con nata?
Mejor después. La nata es grasa y se queda más tiempo en el estómago. Además baja a 37-43 g de hidratos.

⏱ Para qué te da
50 g son la gasolina de 1 hora corriendo a buen ritmo, si pasas de la primera hora.

📅 El plan del 6 de enero
1. Tirada por la mañana, con medio trozo antes.
2. Roscón en familia, sin cuentas.
3. Comida normal: no te la saltes para compensar.

❌ El error típico
Quitarte la cena del 5 y salir el 6 en ayunas. Así no corres mejor: corres vacío.

🎽 ¿Y en carrera?
Ahí, el gel. El roscón es incómodo de llevar, seco y pide agua.

💡 El detalle: un día de roscón no cambia tu marca. Un enero entero comiendo poco, sí.

🫘 ¿Te ha tocado el haba o el rey? 👇

📚 Etiquetas de supermercado · Jeukendrup, 2014""", '#roscondereyes #reyes', ('roscon', 'dosis', 'estomago')),
    'B334': ('previa', 'Cargar hidratos para un maratón es comerse 5 barras de pan en un día. Literal.', """
🥖 Las cuentas (65 kg)
• 10 g de hidratos por kilo: 650 g.
• 1 barra de 250 g: unos 130 g.
650 entre 130 son 5 barras.

🍝 Por eso la «cena de pasta» no basta
Un plato de 100 g en seco son 73 g. Te faltan otros 577. La carga es todo el día anterior, no la cena.

🍽 Cómo llegar sin reventar
• Desayuno: 120 g de pan, mermelada y zumo → 110 g
• Media mañana: 2 plátanos y 2 tortitas → 65 g
• Comida: 150 g de arroz en crudo, pan y fruta → 170 g
• Merienda: 4 dátiles, yogur y cereales → 120 g
• Cena: 130 g de pasta en seco, pan y fruta → 145 g
• Antes de dormir: 1 vaso de zumo y 2 tortitas → 40 g

✅ Las 3 reglas
1. Poca fibra: pan blanco, sin legumbre ni ensalada grande.
2. Poca grasa: ocupa sitio.
3. Descanso: con 1 día sin entrenar, el músculo se llena.

⚖️ Pesarás más
1 o 2 kilos. Es agua pegada a los hidratos y te viene bien.

🏁 ¿Para qué carreras?
Más de 90 minutos. Para un 10K, tu comida normal.

❌ El error típico
Probarlo por primera vez la víspera. Ensáyalo antes de una tirada larga.

💡 El detalle: bebe parte de los hidratos. Masticar 650 g cansa.

¿Te ves capaz? 👇

📚 Bussau, 2002 · MAPA""", '#cargadehidratos #maraton', ('carga', 'pan', 'datil')),
    'B335': ('suplementos', 'Te tomas el café y sales a correr. Llegas tarde: su hora es 60 minutos antes.', """
☕ Por qué 60 minutos
La cafeína tarda cerca de 1 hora en estar a tope en la sangre. Si sales con la taza en la mano, el subidón te pilla acabando.

🔢 Cuánta
3 mg por kilo ya funcionan. Con 65 kilos: 195 mg.
• 1 expreso: unos 80 mg
• 1 taza de filtro: unos 90 mg
Son 2 o 3 expresos. Con más de 6 mg por kilo no corres más: tiemblas más.

🎯 Cuándo guardarla
Para competir y para 1 o 2 entrenos clave. Si la usas para levantarte cada día, es un café, no un suplemento.

🏁 En un maratón
Parte antes y parte en un gel con cafeína hacia el km 25-30, si ya lo has probado.

🌙 ¿Entrenas por la tarde?
6 horas antes de dormir todavía te quita sueño. Entreno a las 19:00, mejor sin café. Dormir mal te frena más de lo que el café te empuja.

🚽 Aviso de corredor
También mueve la tripa. Pruébalo un martes, no el día de la carrera.

❌ El error típico
Café solo y nada más. Despierta, pero no llena el depósito. Ponle pan con miel al lado.

🩺 Si tienes arritmias, tensión alta o estás embarazada, consulta antes.

💡 El detalle: a cada uno le sienta distinto. Empieza por 1 expreso.

¿Cuántos llevas hoy? 👇

📚 Guest, 2021 · EFSA, 2015 · Drake, 2013""", '#cafe #cafeina', ('cafeina', 'efsacafe')),
    'B336': ('horario', 'Te acuestas con el hígado al 100 % y te despiertas al 60 %. Y sales sin desayunar.', """
🔋 Qué pasa mientras duermes
Tu cerebro sigue encendido y come azúcar. Se lo da el hígado, que por la mañana ha perdido cerca del 40 % de sus reservas. Los músculos siguen llenos.

🏃 Cuándo importa
• Rodaje suave de 30-45 minutos: puedes salir en ayunas sin drama.
• Series, o más de 1 hora: come algo. En 46 estudios, comer antes mejoró los esfuerzos largos.

⏰ Según los minutos que tengas
• 15: 1 dátil o medio plátano.
• 30: 1 plátano.
• 60: 2 tostadas con miel.
• 120: tostadas, yogur y fruta.

😩 «No me entra nada tan pronto»
1. Bébelo: un vaso de zumo son 20 g.
2. Empieza por medio plátano durante 1 semana.
3. Cena más hidratos la noche antes.

🏁 El día de la carrera
Desayuna 3 horas antes: 1,5-2 g por kilo. El músculo ya va lleno de la víspera. El desayuno rellena el hígado.

❌ El error típico
Series en ayunas «para adaptarse». Salen más lentas y las adaptas a ir lento.

💡 El detalle: tu móvil no saldría de casa al 60 % para todo el día. Tú tampoco, si toca tirada larga.

¿Eres de desayunar o de salir con lo puesto? 👇

📚 Aird, 2018 · PMC7696145""", '#ayunas #correrporlamañana', ('higado', 'ayunas')),
    'B337': ('proteina', 'Acabas de entrenar y tu cuerpo te pide 3 cosas. La mayoría solo le da una.', """
🍚 1. Hidratos: 1 g por kilo
65 kilos, 65 g:
• 80 g de arroz en crudo
• o 2 plátanos y 1 dátil
Llenan el depósito para mañana.

🥚 2. Proteína: 20-25 g
• 3 o 4 huevos
• o 100 g de pollo
• o 1 lata y media de atún
Repara el músculo.

💧 3. Agua y sal
Pésate antes y después. Por cada kilo perdido, 1,25-1,5 litros en las horas siguientes, con algo salado. Sin sal, la mitad se va en el baño.

⏰ ¿Hay que correr a comer?
• Vuelves a entrenar en menos de 8 horas: sí, empieza ya.
• Entrenas mañana: tienes 1 o 2 horas. Tu cena cuenta.

🍽 Las 3 en un plato
Arroz con huevos y tomate, un vaso grande de agua y fruta. 15 minutos.

🎒 Las 3 en la mochila
Bocadillo de pavo, plátano y botella de agua con una pizca de sal.

❌ El error típico
Solo batido de proteína. Repara las paredes y deja la nevera vacía: mañana las piernas pesan.

😴 La cuarta
Dormir. Ninguna comida sustituye 8 horas.

💡 El detalle: si al acabar no tienes hambre, es normal. Empieza por lo líquido: leche con cacao y un plátano.

¿Cuál de las 3 se te olvida? 👇

📚 ACSM, 2016 · Burke, 2011""", '#postentreno #recuperacion', ('doblesesion', 'previo', 'rehidrata', 'gasto')),
    'B338': ('agua', 'Lo que sudas en un maratón: 8 botellas. Y casi nadie sabe cuáles son las suyas.', """
💦 De dónde salen las 8
Sudando 1 litro por hora durante 4 horas, son 4 litros: 8 botellas de medio. Según el calor, el ritmo y tu cuerpo, puede ser la mitad o el doble.

⚖️ Tu número en 1 hora
1. Haz pis y pésate sin ropa.
2. Corre 1 hora a ritmo de carrera.
3. Sécate y vuelve a pesarte.
4. Kilos perdidos + litros bebidos = lo que sudas por hora.
Ejemplo: 0,8 kilos y 0,3 litros → 1,1 litros.

🚰 Cuánto beber
No hace falta reponerlo todo. La idea es no perder más de un 2-3 % de tu peso. Con 65 kilos, entre 1,3 y 2 kilos.

🧂 La sal también se va
De 420 a 1.630 mg de sodio por litro: 4 veces de diferencia entre personas. ¿Camiseta con cercos blancos? Eres de los salados.

⚠️ Pasarse es peor
Beber mucho más de lo que sudas puede ser grave: baja el sodio en sangre. Si acabas pesando más que al salir, has bebido de más.

📅 Repítelo
En verano y en invierno. Con 10 grados más, el número cambia.

❌ El error típico
Beber «lo que te dijeron». Tu amigo suda el doble o la mitad.

💡 El detalle: la camiseta escurrida no mide nada. La báscula, sí.

¿Cuántas botellas pierdes tú? 👇

📚 Baker, 2016 · Consenso de hiponatremia, 2015""", '#hidratacion #sudor', ('sudorhora', 'sudor', 'agua')),
    'B339': ('hidratos', '1 dátil = 1 km. Un 10K entero cabe en la palma de la mano.', """
🌴 Las cuentas
• 1 dátil medjool sin hueso (24 g): 66 kcal.
• 1 km con 65 kilos: unas 65-70 kcal.
Casi clavado: 1 dátil, 1 km.

🧮 El tuyo
• 55 kilos: 10K = 9 dátiles
• 65 kilos: 10
• 75 kilos: 12
• 85 kilos: 13

🤔 ¿Te los tienes que comer?
No. En un 10K tu depósito ya lleva de sobra: guardas unos 500 g de hidratos y gastas menos de 200. Lo importante es salir con él lleno.

🏁 Tu 10K, hora a hora
• Noche antes: un plato de arroz o pasta, como siempre.
• 3 horas antes: tostadas con miel y plátano.
• 30 minutos antes: 1 o 2 dátiles.
• Durante: nada. Agua si hace calor.
• Después: dátiles, yogur y a celebrarlo.

🍬 Por qué el dátil gusta tanto
18 g de hidratos, cabe en el bolsillo y cuesta céntimos. Lleva 1,6 g de fibra: más de 3 antes de correr puede sentarte mal.

❌ El error típico
Tomarte un gel en el km 8 de un 10K. Cuando haga efecto, estarás en la ducha.

💡 El detalle: en maratón la regla es la misma: 42 dátiles. Por eso ahí sí que se come corriendo.

¿Cuál es tu marca en 10K? 👇

📚 Fletcher, 2013 · USDA""", '#10k #datiles', ('gasto', 'datil', 'cuatrogramos')),
    'B340': ('hidratos', 'Comer sano y comer para correr no son lo mismo. Mira este plato.', """
🥗 El plato «perfecto»
Ensalada, pechuga, medio aguacate y una manzana. Sano, sí. Pero lleva unos 30 g de hidratos.

Si pesas 65 kilos y entrenas 1 hora al día, necesitas entre 325 y 455 g. Con ese plato no llegas ni al 10 %.

🔬 Qué pasa si te quedas corto
En 2017, marchistas de élite entrenaron igual 3 semanas, con dietas distintas:
• Con muchos hidratos: un 6,6 % más rápidos en 10 km.
• Con muy pocos: ninguna mejora. Y gastaban más oxígeno al mismo ritmo.

🍚 No quites nada. Añade
• Desayuno: 2 tostadas grandes con miel y un plátano → ~80 g
• Comida: 100 g de arroz o pasta en crudo → ~75 g
• Antes de entrenar: plátano y 3 tortitas de arroz → ~45 g
• Cena: 2 patatas medianas y pan → ~85 g
Con 2 piezas de fruta más, ya estás en 325 g.

Y la ensalada, al lado. No en el centro.

🚦 Señales de que te pasa
• Te apagas en las últimas series.
• Piernas pesadas en rodajes fáciles.
• Hambre feroz por la noche.

💡 El detalle: en un día de descanso bastan 3-5 g por kilo. Ahí el plato «perfecto» encaja mejor.

¿Qué has comido hoy antes de entrenar? 👇

📚 Burke, 2017""", '#atletismo #hidratos', ('burke', 'datil', 'pan')),
    'B341': ('proteina', 'Levantar pesado es la mitad del trabajo. La otra mitad va en el plato.', """
🐦 El día pajarito
Café solo. Ensalada con atún. Un yogur. Y a las nueve, hambre de lobo.

Entrenar fuerte con eso es encargar una casa y no pagar los ladrillos.

💪 Qué necesitas con 65 kilos
1,6 g de proteína por kilo al día: 104 g, en 4 tomas.

🍽 El día bestia
• Desayuno: 3 huevos con 2 tostadas → ~25 g
• Comida: 150 g de pollo con arroz → ~38 g
• Merienda: yogur griego, avena y nueces → ~12 g
• Cena: 150 g de salmón con patata → ~33 g
Total: unos 108 g.

🕒 Repartida gana
Tomar 30 g en cada comida dio un 25 % más de síntesis muscular en 24 horas que dejar casi todo para la cena.

🍚 Los hidratos también cuentan
La fuerza gasta glucógeno. Si comes poco arroz, pan o patata, tu cuerpo usa parte de la proteína como energía.

🚨 Señales de que comes poco
• Siempre tienes frío.
• Te resfrías a menudo.
• Duermes mal.
• Llevas semanas sin progresar.
Si te pasan varias, no entrenes más: come más. Y si se te retira la regla, consulta.

💡 El detalle: tu músculo aprovecha mejor la proteína al menos 24 horas. No corras al batido. Come bien todo el día.

Sé sincero: ¿bestia o pajarito? 👇

📚 Burd, 2011 · Mamerow, 2014""", '#fuerza #proteina', ('obra24', 'reparto', 'reds', 'tortilla')),
    'B342': ('hidratos', '3 de cada 4 calorías que comían eran hidratos. Y eran corredores keniatas de élite.', """
🔬 Qué vieron
En 2004 siguieron 7 días a 10 corredores keniatas de élite en pleno entreno:
• Hidratos: 76,5 % de su energía. 10,4 g por kilo al día.
• Grasa: 13,4 %.
• Proteína: 1,3 g por kilo.
Otro estudio, en 2006, encontró un 67 % de hidratos. La misma idea.

🍽 Qué había en el plato
Pan, arroz, patata, gachas, alubias, col y ugali, una masa de harina de maíz. Y más de un litro de té con leche al día.

Justo lo que aquí mucha gente se quita de la cena.

⚠️ Lo que NO significa
• No corren así solo por la comida. Hay muchos kilómetros y muchos años.
• No copies la cantidad. 10 g por kilo es para quien entrena como ellos.
• Tampoco lo hacían perfecto: comían unas 600 kcal menos de las que gastaban.

✅ Lo que sí puedes copiar (65 kilos)
• Día suave: 3-5 g por kilo → 195-325 g
• 1 hora de entreno: 5-7 g por kilo → 325-455 g
• Tirada larga: 6-10 g por kilo → 390-650 g

Un plato con 100 g de arroz en crudo lleva 78 g. Haz tu cuenta de hoy.

💡 El detalle: era comida barata y de toda la vida. Lo caro no es comer para correr. Es correr sin comer.

¿Qué hidrato te da más miedo? 👇

📚 Onywera, 2004 · Fudge, 2006""", '#kenia #hidratos', ('keniatas',)),
    'B343': ('horario', '¿Hace 4 horas que no comes y vas a correr? Mira esto antes de salir.', """
🟢 Puedes salir ya
40 minutos suaves. No te hace falta nada. En una revisión de 46 estudios, comer antes ayudó en lo largo, no en lo corto.

🔴 Todavía no
Series, más de 1 hora o competición. Ahí el depósito a medias se paga al final.

⏰ Qué tomar según lo que falte (65 kilos)
• 10 minutos: 2 dátiles → ~35 g
• 30 minutos: 1 plátano y 1 tortita de arroz → ~32 g
• 1 hora: pan con miel y medio plátano → ~60 g
• 3 horas: comida normal. Arroz o pasta, algo de pollo y poca grasa.

😰 «¿Y si me da un bajón por el azúcar?»
A algunas personas les pasa si comen 30-60 minutos antes. Casi nunca empeora el rendimiento. Pruébalo en un rodaje.

🚫 A última hora, no
• Un puñado grande de frutos secos.
• Barritas con mucha fibra.
• Queso o embutido.
Tardan más en salir del estómago.

💡 El detalle: si comes a las 14:00 y entrenas a las 19:00, van 5 horas. No te falta fuerza de voluntad. Te falta merendar.

¿Cuándo fue tu última comida? 👇

📚 Aird, 2018 · Jeukendrup, 2010""", '#series #merienda', ('ayunas', 'rebote', 'datil')),
    'B344': ('hidratos', 'El hambre de correr no llega al acabar. Llega a las once de la noche, con la nevera abierta.', """
😅 Por qué pasa
Al acabar un entreno fuerte, la grelina, la hormona del hambre, baja un poco. Por eso no te apetece nada.

Luego vuelve. Y vuelve con la cuenta.

🔢 La cuenta
Correr gasta cerca de 1 kcal por kilo y kilómetro. Con 65 kilos y 10 km, unas 650. Es, más o menos, un plato de 100 g de pasta con atún y aceite, y un plátano.

🍚 Cómo no asaltar la nevera
1. Merienda antes de entrenar, aunque no tengas hambre.
2. Come algo en la primera hora al acabar: pan, fruta, yogur. Si no te entra sólido, bébetelo: leche con cacao y un plátano.
3. Cena de verdad. Si mañana entrenas, medio plato de arroz, pasta o patata.
4. El día de tirada larga, reparte: 3 comidas y 2 meriendas.

🚦 ¿Hambre normal o aviso?
• Normal: comes, se pasa y entrenas bien.
• Aviso: hambre todo el día, frío, mal sueño y marcas estancadas. Puede que comas de menos.

💡 El detalle: tener hambre no es falta de control. Es tu cuerpo pidiendo lo que ha gastado.

Etiqueta a quien siempre se acaba tu plato 👇

📚 Schubert, 2014 · Fletcher, 2013""", '#humorrunner #hambre', ('gasto', 'reds')),
    'B345': ('horario', 'Ponle nota a tu desayuno de antes de correr. Son 5 preguntas.', """
📝 Suma 1 punto por cada sí
1️⃣ ¿Lleva hidratos? Pan, avena, arroz, fruta o miel.
2️⃣ ¿Llega a 1 g por kilo? Con 65 kilos, 2 rebanadas de pan con miel y medio plátano.
3️⃣ ¿Lleva poca grasa y poca fibra?
4️⃣ ¿Lo tomas al menos 1 hora antes?
5️⃣ ¿Lo has probado ya en un entreno?

🏁 Tu nota
• 5: sal tranquilo.
• 3-4: vas bien. Arregla lo que falla.
• 1-2: llegas justo al final.
• 0, solo café: en una tirada larga, vas a petar.

🧠 Por qué importa
Mientras duermes, el hígado gasta cerca del 40 % de su reserva. El músculo no. Por eso puedes salir suave sin desayunar, pero la tirada larga se hace cuesta arriba.

🍞 3 desayunos de 5 puntos
• Pan con miel y plátano.
• Crema de arroz con miel y fruta.
• 3 tortitas de arroz con 3 dátiles.

🥑 ¿Huevos con aguacate?
Es un buen desayuno. Antes de correr, no: poca gasolina y digestión lenta. Déjalo para después.

💡 El detalle: el café ayuda si te sienta bien, pero no lleva hidratos. Acompaña al desayuno. No lo sustituye.

Escribe tu desayuno aquí abajo y le ponemos nota 👇

📚 ACSM, 2016""", '#desayuno #desayunorunner', ('higado', 'esfuerzo', 'datil')),
    'B346': ('previa', 'Las 3 son comida normal. El problema es la hora.', """
1️⃣ Ensalada grande o legumbres
La fibra te pilla corriendo, justo cuando al intestino le llega menos sangre. Resultado: gases, retortijones y buscar un baño.
⏰ Después de correr, perfectas. Antes de competir, bájalas desde la víspera.

2️⃣ Fritos, queso curado o medio aguacate
La grasa hace más lenta la digestión. Sales con el estómago todavía lleno.
⏰ Mejor en la comida de después.

3️⃣ Algo que no has probado nunca
El gel de la feria, la barrita de un amigo, el desayuno del hotel. Puede sentarte genial. O no. Ese día no se averigua.
⏰ Primero, en un entreno.

🔢 No te pasa solo a ti
Entre el 30 y el 50 % de los deportistas de resistencia tiene molestias de estómago.

✅ Qué comer entonces
• 3-4 horas antes: arroz o pasta con pollo. Con 65 kilos, 65-195 g de hidratos.
• 1 hora antes: pan blanco con miel y medio plátano.
• 15 minutos antes, si vas a ir fuerte: un gel o 2 dátiles.

🏋️ El intestino se entrena
Practicar 2 semanas bajó las molestias un 47 % de media. Son pocos estudios, pero merece la pena.

💡 El detalle: el pan blanco, que el resto del día pierde contra el integral, aquí gana. Menos fibra, menos sustos.

¿Qué te sentó fatal corriendo? 👇

📚 de Oliveira, 2014 · Martinez, 2023""", '#precarrera #estomago', ('estomago', 'intestino')),
    'B347': ('hidratos', '4 tortitas de arroz, 4 dátiles y miel: unos 118 g de hidratos. Lo mismo que 4 o 5 geles.', """
🍯 Qué lleva
• 4 tortitas de arroz → 29 g
• 4 dátiles medjool → 72 g
• 1 cucharada de miel → 17 g
Sin horno y en 3 minutos.

🧠 Por qué funciona antes de correr
• Casi todo son hidratos: lo que más gastas cuando aprietas.
• Poca grasa, así que no se queda en el estómago.
• Junta glucosa y fructosa. El intestino las absorbe por dos puertas distintas.

⏰ Cuánto y cuándo (65 kilos)
• 3 horas antes de una tirada larga: el plato entero.
• 1 hora antes: 2 tortitas, 2 dátiles y media cucharada de miel → ~60 g
• 30 minutos antes: 1 tortita, 1 dátil y media de miel → ~33 g
• Día de descanso: no te hace falta. Busca un desayuno con más proteína.

🧂 El extra
Una pizca de sal si hace calor o sudas mucho. Además, queda mejor.

⚠️ Ojo con la fibra
4 dátiles llevan unos 6 g. Si tienes el estómago delicado, cambia 2 por un plátano.

💡 El detalle: lo que hace «malo» a este plato en el sofá es justo lo que lo hace bueno antes de correr.

Guárdalo para tu próxima tirada larga 🔖

📚 USDA · Jeukendrup, 2014""", '#tortitasdearroz #datiles', ('tortita_usda', 'datil', 'dosis')),
    'B348': ('hidratos', 'Si te pesan las piernas desde el km 1, quizá el problema empezó ayer.', """
🧠 Qué pasa
Hoy corres con lo que guardaste ayer. Si cenaste pocos hidratos tras entrenar, sales con el depósito a medias. Vas más lento y todo te parece más duro.

🍽 La cena que te da piernas
Con 65 kilos y entreno al día siguiente:
• 100 g de arroz o pasta en crudo → ~75 g
• Pan y una fruta → ~50 g
• Pollo, pescado o huevos → 25-30 g de proteína
Total: unos 125 g de hidratos.

❌ La cena que te las quita
Ensalada con atún después de unas series. Sana, rica y con 10 g de hidratos.

⏰ ¿Ya es tarde?
Arréglalo hoy: 1 hora antes de salir, pan con miel y medio plátano. No lo llena todo, pero ayuda.

🔍 Si cenas bien y sigue pasando
• Duermes poco.
• Llevas semanas sin un día suave.
• Hierro bajo: pide una analítica con ferritina.
• Te falta calentar. Los primeros minutos siempre cuestan.

💡 El detalle: llenar el músculo del todo lleva cerca de 24 horas, con muchos hidratos y descanso. Cuenta la cena de ayer. Y también la comida.

¿Qué cenaste ayer? Sin mentir 👇

📚 ACSM, 2016 · Bussau, 2002""", '#piernaspesadas #cena', ('esfuerzo', 'carga')),
    'B349': ('agua', 'Maratón de Boston, 2002: 13 de cada 100 corredores analizados acabaron con el sodio bajo.', """
🧠 Qué es eso
Si bebes más de lo que sudas, la sangre se diluye y el sodio baja. Se llama hiponatremia. Suele ser leve. A veces es grave.

🔬 A quién le pasó más
• A quien ganó peso durante la carrera.
• A quien tardó muchas horas en acabar.
El tipo de bebida no cambió nada: la isotónica no te salva si bebes de más.

💧 Cómo beber entonces
• Con sed y a sorbos. No en cada avituallamiento «por si acaso».
• No acabes pesando más que al salir.
• Como orientación, 0,4-0,8 litros por hora. Menos si hace frío o vas despacio.

⚖️ Encuentra tu número
Pésate sin ropa antes y después de 1 hora corriendo. Cada kilo que baja es cerca de 1 litro de sudor. Si has bebido, súmalo.

🚨 Alarma en carrera
Náuseas, dolor de cabeza, manos hinchadas, confusión. No bebas más y busca a los médicos.

☀️ ¿Y quedarse corto?
También te hunde, sobre todo con calor. Se trata de acertar, no de tenerle miedo al agua.

💡 El detalle: el riesgo no es del que va rápido. Es del que pasa 5 horas corriendo y para en todos los vasos.

¿Bebes por sed o por miedo? 👇

📚 Almond, 2005 · Consenso de hiponatremia, 2015""", '#hidratacion #maraton', ('boston', 'agua', 'esfuerzo')),
    'B350': ('agua', 'Correr no te quita la resaca. Te quita las ganas de correr.', """
🍺 «Salgo a sudarlo»
No funciona. Más del 90 % del alcohol lo elimina el hígado, a su ritmo y por horas. Por el sudor sale una parte mínima. Ni el café ni los kilómetros lo aceleran.

🧠 Qué te pasa de verdad
• Dormiste mal, aunque fueran 8 horas.
• Te levantaste seco.
• Quizá cenaste poco: vas con el depósito a medias.
En una caminata de 16 km, quienes iban con resaca notaron sobre todo cansancio, sueño y dolor de cabeza.

💪 Y el músculo
Beber mucho después de entrenar bajó entre un 24 y un 37 % la fabricación de músculo. Por eso la peor noche para pasarte es la del día de series o de gimnasio.

🚦 ¿Salgo o no?
• Mareo, vómitos o pulso disparado: hoy no.
• Solo cansancio: 30 minutos suaves o un paseo.
• Series o tirada larga: pásalas a otro día. No pierdes nada.

🍳 Plan de rescate
1. Agua a sorbos, con algo salado. No 2 litros de golpe.
2. Pan con huevos y fruta. O un caldo con arroz.
3. Siesta corta.
4. Cena con hidratos y a dormir pronto.

🥂 La próxima vez
Cena antes de beber, alterna con agua y deja el entreno duro para otro día.

💡 El detalle: la resaca no es solo deshidratación. Beber agua ayuda, pero no la borra.

¿Has corrido alguna vez con resaca? Cuéntame cómo acabó 👇

📚 Parr, 2014 · Verster, 2020""", '#resaca #hidratacion', ('resaca', 'alcohol')),
    'B351': ('horario', 'El ayuno intermitente no te hace más rápido. Ya lo han probado con corredores.', """
🔬 Qué vieron
• 23 corredores de medio fondo y fondo. 8 semanas comiendo en 8 horas. Corrían igual de eficientes que antes.
• Otro grupo, 4 semanas. Mismo tiempo en 10 km.
No empeoraron. Tampoco mejoraron. Son estudios cortos y con poca gente.

⚠️ El problema es otro
Si entrenas 1 hora al día y pesas 65 kilos, necesitas entre 325 y 455 g de hidratos. Meterlos en 8 horas es difícil. Y casi siempre te quedas corto justo antes o después de entrenar.

✅ Haz esto en su lugar
1. Ayuna mientras duermes: cena a las 21:00, desayuna a las 8:00.
2. Come entre 1 y 3 horas antes de lo duro.
3. Come en la primera hora al acabar.
4. Reparte la proteína en 4 tomas de unos 25 g.

🍞 Cómo queda un día
• 8:00 pan con dátiles y huevos
• 14:00 arroz con pollo
• 17:30 plátano y yogur
• 19:00 entreno
• 21:00 patata con pescado

🤝 ¿Lo llevas bien y no quieres dejarlo?
Pon el entreno dentro de la ventana, no al final del ayuno. Y guarda las mañanas sin comer para rodajes suaves.

🚫 No es para ti si…
Estás embarazada, creciendo, tienes diabetes o has tenido problemas con la comida.

💡 El detalle: el cuerpo no mira el reloj. Mira si llegas con gasolina.

¿Lo has probado corriendo? ¿Qué tal te fue? 👇

📚 Brady, 2021 · Tovar, 2021""", '#ayunointermitente #desayuno', ('tre', 'ayunas', 'reparto')),
    'B352': ('suplementos', 'Muchas veces no falla la creatina. Falla cómo la tomas.', """
❌ 5 motivos por los que no la notas
1. Te saltas días. Funciona por acumulación, no por la dosis de hoy.
2. Llevas una semana. Con 3 g al día, el músculo tarda unas 4 semanas en llenarse.
3. La pruebas en lo que no toca. Ayuda en series, cuestas, cambios de ritmo y fuerza. En un rodaje suave no vas a notar nada.
4. Ya ibas lleno. Si comes mucha carne y pescado, partes de más arriba y subes menos.
5. Pagas de más. Ninguna forma cara ha ganado al monohidrato.

✅ Cómo arreglarlo
• 3-5 g de monohidrato. Todos los días, también los de descanso.
• Con una comida que ya hagas siempre. La hora da igual.
• 4 semanas antes de opinar.
• No te hace falta fase de carga.

📏 Cómo saber si funciona
No la juzgues por el espejo. Apunta lo mismo antes y después de 4 semanas:
• Repeticiones con el mismo peso en sentadilla.
• Tiempo de la última serie de 200 o de 400.

⚖️ ¿Has subido de peso?
Los primeros días puedes ganar algo de agua dentro del músculo. Si compites en menos de 2 semanas, no empieces ahora.

🩺 Si tienes un problema de riñón, pregunta antes a tu médico.

💡 El detalle: si la dejas, en un mes vuelves al punto de partida. Un día olvidado no es un drama. Dos semanas, sí.

¿Cuánto llevas tomándola? 👇

📚 Hultman, 1996 · Syrotuik, 2004 · Forbes, 2023""", '#creatina #fuerza', ('creatina', 'respuesta')),
    'B353': ('previa', 'Un plato de pasta la noche antes no es una carga. Son 73 g y te hacen falta unos 650.', """
🧮 La cuenta
Para llenar el músculo en un día hacen falta cerca de 10 g de hidratos por kilo y descanso. Con 65 kilos, 650 g.

❌ 4 fallos típicos
1. Dejarlo todo para la cena. Acabas hinchado y a medias.
2. Cargar de salsa, queso y aceite. Eso es grasa.
3. Hacerlo con integral, legumbres y ensalada. Demasiada fibra para el día siguiente.
4. Entrenar fuerte ese día. Vacías lo que metes.

🍚 Un día de carga (65 kilos)
• Desayuno: 4 rebanadas de pan blanco con miel y plátano → ~120 g
• Media mañana: 5 tortitas de arroz con mermelada y zumo → ~90 g
• Comida: 150 g de arroz en crudo y pan → ~145 g
• Merienda: bocadillo de membrillo y plátano → ~95 g
• Cena pronto: 150 g de pasta en crudo y pan → ~140 g
• Durante el día: 1 litro de isotónica → ~60 g
Total: unos 650 g.

🏃 ¿Sirve de algo?
En el maratón de Londres, quienes tomaron más de 7 g por kilo el día antes corrieron más rápido y aguantaron mejor el ritmo.

🚦 ¿Cuándo toca?
Solo si vas a competir más de 90 minutos. Para un 10K, come normal.

⚖️ La báscula sube. Es agua que se guarda con los hidratos. Buena señal.

💡 El detalle: ensáyalo antes de una tirada larga. El estómago también tiene que aprender.

¿Qué cenas tú la noche antes? 👇

📚 Bussau, 2002 · Atkinson, 2011""", '#maraton #cargadehidratos', ('carga', 'londres', 'estomago')),
    'B354': ('horario', 'Entrenar a las 6 se gana la noche antes. En la cena.', """
🌙 La noche antes
Mientras duermes, el hígado gasta cerca del 40 % de su reserva. El músculo no. Si cenas bien, sales con las piernas llenas.
• 100 g de arroz o pasta en crudo, o 2 patatas → 55-75 g de hidratos
• Pescado, pollo o huevos
• Poca fibra y poca grasa, para no acostarte pesado
Cena pronto. No cenes menos.

⏰ 5:45. ¿Qué tomo?
• Rodaje suave de menos de 1 hora: agua y sales. Con café, si te sienta bien.
• Series o cuestas: 1 plátano o 2 dátiles → 25-36 g
• Más de 1 hora: lo mismo, y un gel o 2 dátiles a los 30 minutos.

🤢 ¿No te entra nada?
Empieza con medio plátano una semana. Después, uno entero. El estómago se acostumbra.

🍳 Al volver (con 65 kilos)
• 2 tostadas con miel y 1 plátano → ~75 g de hidratos
• 3 huevos, o yogur griego con leche → ~20 g de proteína
Si vas directo al trabajo, llévalo hecho: bocadillo, fruta y yogur para beber.

☕ Ojo con el café
Si entrenas a las 6, el último café, antes de comer. Lo que más te va a faltar es sueño.

💡 El detalle: no necesitas desayunar a las 4. Necesitas cenar bien a las 8.

Etiqueta a quien entrena contigo cuando aún es de noche 👇

📚 ACSM, 2016 · Aird, 2018""", '#madrugar #entrenarpronto', ('higado', 'ayunas', 'esfuerzo')),
}

def clase(rid):
    """Descripción completa de un reel (rid = 'B161' o 'B161-lo-que-sea')."""
    tema, gancho, leccion, tags, _ = (lambda t: t if len(t) == 5 else 1 / 0)(LECCIONES[rid.split('-')[0]])
    resto = [v for k, v in CORTO.items() if k != tema]
    cap = (f'{gancho}\n\n👉 Comenta PROTOCOLO y te mando GRATIS {DENTRO[tema][0]}.\n\n{leccion.strip()}\n\n'
           f"📩 Escribe PROTOCOLO y te mando por DM la nutrición que uso con mis atletas: {', '.join(resto[:-1])} y {resto[-1]}.\n\n{TAGS}{' ' + tags if tags else ''}")
    n = len(cap.encode('utf-16-le')) // 2
    assert n <= 2200, f'{rid}: {n} caracteres (máximo 2.200)'
    return cap

def fuente(rid): return ' · '.join(['El Protocolo'] + [FUENTES[k] for k in LECCIONES[rid.split('-')[0]][4]])

if __name__ == '__main__':
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'dias'); mal = []
    for rid in LECCIONES:
        f, = glob.glob(f'{base}/202[67]-*/*/{rid}-*.json'); d = json.load(open(f)); viejo = d['caption']
        try: cap = clase(rid)
        except AssertionError as e: mal.append(str(e)); continue
        fi = os.path.join(os.path.dirname(f), 'FICHAS.md'); t = open(fi).read(); assert viejo in t, rid
        open(fi, 'w').write(t.replace(viejo, cap)); d['caption'] = cap; d['fuente'] = fuente(rid); json.dump(d, open(f, 'w'), ensure_ascii=False, indent=1)
        l1 = cap.split('\n')[0]; print(rid, len(cap.encode('utf-16-le')) // 2, 'caracteres · 1ª línea', len(l1))
    print('\n'.join(mal) or 'todas caben')
