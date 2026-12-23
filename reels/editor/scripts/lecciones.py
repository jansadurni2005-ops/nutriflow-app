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
    'agua': 'Consenso de hiponatremia 2015, BJSM (49/22/1432): el exceso de líquido es la causa principal.'}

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
        f, = glob.glob(f'{base}/2026-12-2*/*/{rid}-*.json'); d = json.load(open(f)); viejo = d['caption']
        try: cap = clase(rid)
        except AssertionError as e: mal.append(str(e)); continue
        fi = os.path.join(os.path.dirname(f), 'FICHAS.md'); t = open(fi).read(); assert viejo in t, rid
        open(fi, 'w').write(t.replace(viejo, cap)); d['caption'] = cap; d['fuente'] = fuente(rid); json.dump(d, open(f, 'w'), ensure_ascii=False, indent=1)
        l1 = cap.split('\n')[0]; print(rid, len(cap.encode('utf-16-le')) // 2, 'caracteres · 1ª línea', len(l1))
    print('\n'.join(mal) or 'todas caben')
