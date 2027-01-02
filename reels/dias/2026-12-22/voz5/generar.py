"""R12-R16: 5 guiones para voz en off de Jan (gancho en pregunta, la respuesta llega a mitad o al final, CTA con el recurso concreto).
Los datos salen de su propia biblioteca «El Protocolo» (módulos 01-04 y 07). Uso: python3 generar.py"""
import json, os, sys
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQ, '..', '..', '..', 'editor', 'scripts'))
from descripcion import descripcion
R = [
 dict(id='R12-cafeina-km-35', tema='Cafeína en maratón', tipo='Pregunta + error', plantilla='Instantáneos 6', gancho='Probablemente tomas *mal* la cafeína en carrera',
  parrafos=['¿Por qué guardarte el gel de cafeína para el kilómetro 35 es casi como tirarlo?',
   'Es un clásico. Te lo guardas para el final, para el subidón. Y tiene lógica, ¿no?',
   'Pues hay un detalle que lo cambia todo. La cafeína no te sube al momento: tarda entre 45 y 60 minutos en llegar arriba.',
   'Haz la cuenta. En el 35 te quedan treinta o cuarenta minutos. O sea, el subidón te llega… con la medalla puesta.',
   'Entonces, ¿cuándo? Antes de que empiece lo duro. Uno sobre el 15 y otro sobre el 25.',
   'Y pruébalo primero en una tirada larga, nunca el día de la carrera.',
   'Si preparas un maratón, comenta PROTOCOLO y te mando el plan de geles kilómetro a kilómetro.'],
  enfasis={'cafeína': 2, 'tirarlo': 1, '45': 2, 'medalla': 2, '15': 2, '25': 2, 'protocolo': 2}, planos=['correr', 'detalle', 'correr'], falta='tú abriendo y tomando un gel mientras corres',
  dentro='geles', valor='La cafeína tarda entre 45 y 60 minutos en hacer su máximo efecto. Si la guardas para el km 35, te llega en la meta.\n\nCómo colocarla en un maratón:\n• Un gel con cafeína sobre el km 15.\n• Otro sobre el km 25.\n• Siempre con agua.\n• Probado antes en una tirada larga.'),
 dict(id='R13-cual-de-los-tres', tema='Cuándo tomar los geles', tipo='Juego: adivina', plantilla='Pregunta directa', gancho='¿Cuál de los 3 se *hunde* en el km 30?',
  parrafos=['Tres corredores. Mismo entreno, mismo ritmo y los mismos geles en el bolsillo. Uno se va a hundir en el kilómetro 30. A ver si adivinas cuál.',
   'El primero se toma un gel en el kilómetro 5. Y tú piensas: qué exagerado.',
   'El segundo va tan bien que en el 20 todavía no ha tomado nada.',
   'Y el tercero lleva un rato tomándose uno cada 5 kilómetros, sin ganas.',
   '¿Ya lo tienes? Se hunde el segundo. El que mejor iba.',
   'Porque la energía no se repone cuando notas el bajón. Se repone antes. Cuando las piernas avisan, el gel ya llega tarde.',
   'Así que el primero, sobre el kilómetro 5. Y después, por reloj, no por sensaciones.',
   'Comenta PROTOCOLO y te mando cuántos geles llevar y en qué kilómetro tomarte cada uno.'],
  enfasis={'tres': 1, 'hundir': 2, 'adivinas': 1, 'segundo': 2, 'antes': 2, 'tarde': 1, 'reloj': 2, 'protocolo': 2}, planos=['correr'], falta='nada: uso tu carrera',
  dentro='geles', valor='¿Acertaste? Se hunde el que mejor iba, porque esperó a notar el bajón.\n\nLa pauta para no llegar tarde:\n• Primer gel sobre el km 5 o el minuto 30.\n• Después, uno cada 20-30 minutos.\n• Por reloj, no por sensaciones.\n• Cada gel, con unos sorbos de agua.'),
 dict(id='R14-tu-desayuno-no-te-deja-recuperar', tema='Proteína en el desayuno', tipo='Pregunta + prueba en directo', plantilla='Instantáneos 15', gancho='Lo que frena tu *recuperación* en silencio',
  parrafos=['¿Y si lo que no te deja recuperar no es el entreno, sino el desayuno?',
   'Haz una prueba. Piensa en lo que has desayunado hoy. ¿Café, tostadas, algo de fruta?',
   'Vale. Ahora dime dónde está la proteína.',
   'Ahí lo tienes. Muchos corredores la dejan casi toda para la cena. Pero el músculo no se repara solo por la noche. Se repara durante todo el día.',
   'Por eso aprovechas mejor la proteína en tres o cuatro comidas que toda de golpe.',
   '¿Qué cambias mañana? No quites las tostadas, que esa energía la necesitas. Ponles huevos al lado. O queso fresco. O yogur con la fruta.',
   'Y si quieres saber cuánta te toca a ti, comenta PROTOCOLO y te mando cómo calcularla y cómo repartirla.'],
  enfasis={'recuperar': 2, 'desayuno': 2, 'proteína': 2, 'cena': 1, 'día': 1, 'huevos': 1, 'yogur': 1, 'protocolo': 2}, planos=['comida', 'correr', 'recuperacion'], falta='tu desayuno con huevos o yogur, montándolo',
  dentro='proteina', valor='Si desayunas café, tostadas y fruta, te falta una pieza: la proteína.\n\nSuma una de estas a lo que ya comes:\n• Huevos.\n• Queso fresco.\n• Yogur natural o skyr.\n• Tofu revuelto, si no comes nada animal.\n\nLas tostadas se quedan: esa energía la necesitas para entrenar.'),
 dict(id='R15-cuanto-tienes-que-beber', tema='Test del sudor', tipo='Pregunta + paso a paso', plantilla='Instantáneos 14', gancho='Todo el mundo complica cuánto *beber*. Se mide en 1 hora',
  parrafos=['¿Cuánto tienes que beber cuando corres? Si has pensado «cuando tenga sed», quédate.',
   'Porque tu número es solo tuyo, y lo puedes saber esta semana con una báscula. Y no es para controlar tu peso. Es para saber cuánto sudas.',
   'Uno: pésate sin ropa justo antes de salir. Dos: corre una hora y apunta lo que bebes. Tres: sécate y vuelve a pesarte.',
   'Lo que has perdido, más lo que has bebido, es lo que sudas en una hora.',
   'Un ejemplo: pierdes 800 gramos y has bebido medio litro. Sudas 1,3 litros por hora.',
   'Ojo, no hace falta reponerlo todo mientras corres. Pero ahora ya sabes si vas corto.',
   'Comenta PROTOCOLO y te mando cuánto beber por hora y cuándo añadir sales, con frío y con calor.'],
  enfasis={'beber': 2, 'báscula': 1, 'sudas': 2, 'uno': 1, 'dos': 1, 'tres': 1, '1,3': 2, 'corto': 1, 'protocolo': 2}, planos=['correr', 'detalle'], falta='pies subiendo a una báscula y tú bebiendo de la botella',
  dentro='agua', valor='Guarda este test y hazlo esta semana:\n1. Pésate sin ropa justo antes de salir.\n2. Corre 1 hora y apunta lo que bebes.\n3. Sécate y vuelve a pesarte.\n4. Peso perdido + lo que has bebido = lo que sudas en 1 hora.\n\nEjemplo: 0,8 kg + 0,5 L = 1,3 L por hora.\n\nRepítelo un día de calor: el número cambia.'),
 dict(id='R16-por-que-desayuno-arroz', tema='Su desayuno de competición', tipo='Personal: conectar', plantilla='Pregunta en primera persona', gancho='¿*Arroz* para desayunar el día que compito?',
  parrafos=['¿Por qué el día que compito desayuno arroz?',
   'Sí, arroz. Crema de arroz, con miel, fruta y canela.',
   'Ese día no busco el desayuno más sano del mundo. Busco dos cosas: que me dé energía y que no me dé guerra en el estómago.',
   'El arroz blanco es casi todo hidrato, con muy poca fibra y muy poca grasa. Se digiere fácil. La miel suma energía rápida. ¿Y la canela? Porque está buenísima.',
   'Pero el secreto no es el arroz.',
   'El secreto es que no lo estreno ese día. Ya lo he probado antes, entrenando. Sé cómo me sienta.',
   'Puedes copiarme el desayuno, pero copia sobre todo eso.',
   'Comenta PROTOCOLO y te mando qué comer antes, durante y después, según la hora a la que entrenas.'],
  enfasis={'arroz': 2, 'compito': 1, 'energía': 2, 'estómago': 1, 'secreto': 2, 'estreno': 2, 'antes': 1, 'protocolo': 2}, planos=['comida', 'correr'], falta='tú preparando la crema de arroz (mejor aún: tú contándolo a cámara)', confirmar='que es lo que desayunas el día que compites y que lo has probado antes en entrenos',
  dentro='horario', valor='Mi desayuno el día que compito: crema de arroz con miel, fruta y canela.\n\nPor qué funciona:\n• Casi todo hidrato: energía.\n• Poca fibra y poca grasa: se digiere fácil.\n• Ya probado en entrenos: cero sorpresas.\n\nSi no te gusta el arroz, vale pan blanco con miel o mermelada y un plátano. Pruébalo antes en un entreno.'),
]
if __name__ == '__main__':
    out = ['# R12-R16 · 5 guiones para voz en off (22/12/2026)', '', 'Una nota de voz por guion. Se lee como si se lo contaras a un amigo: puedes cambiar palabras. Haz una pausa de un segundo antes de la respuesta.', '']
    for r in R:
        loc = ' '.join(r['parrafos']); n = len(loc.split())
        json.dump({**{k: v for k, v in r.items() if k not in ('parrafos', 'dentro', 'valor')}, 'locucion': loc, 'palabras': n, 'cajas': [], 'cta_ancla': 'comenta', 'palabra_clave': 'PROTOCOLO',
                   'musica': 'Fondo suave en tendencia, al 10-15 %.', 'caption': descripcion(r['dentro'], r['valor'])}, open(os.path.join(AQ, 'guiones', r['id'] + '.json'), 'w'), ensure_ascii=False, indent=1)
        out += [f"## {r['id']} · {r['tema']}", '', f"**En pantalla:** {r['gancho'].replace('*', '')}  ", f"**Formato:** {r['tipo']} · {n} palabras · unos {round(n / 2.9)} s  ", f"**Plano que ayudaría:** {r['falta']}", ''] + (['**Confirmar:** ' + r['confirmar'], ''] if r.get('confirmar') else []) + ['\n\n'.join('> ' + p for p in r['parrafos']), '', '```', descripcion(r['dentro'], r['valor']), '```', '']
        print(r['id'], n, 'palabras', round(n / 2.9), 's')
    open(os.path.join(AQ, 'FICHAS.md'), 'w').write('\n'.join(out))
