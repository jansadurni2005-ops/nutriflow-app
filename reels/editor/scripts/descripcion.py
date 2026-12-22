"""Descripción de los reels: la 1ª línea dice QUÉ se lleva quien comenta (según el tema) y después la lista de lo que hay en El Protocolo.
Solo promete cosas que están de verdad en la biblioteca (módulos revisados el 22/12/2026).
  from descripcion import descripcion; descripcion('agua', valor)
  python3 descripcion.py   -> rehace las descripciones de B31-B100 (temas en TEMAS)"""
import glob, json, os, re

DENTRO = {
    'geles': ('el plan de geles km a km para tu maratón (3h, 3h30 o 4h)', '🏁 Geles km a km para maratón de 3h, 3h30 y 4h'),
    'hidratos': ('la tabla de cuántos hidratos comer según lo que entrenas cada día', '🍚 Cuántos hidratos comer según lo que entrenas ese día'),
    'agua': ('el test para saber cuánto sudas y cuánto tienes que beber', '💧 El test para saber cuánto sudas y cuánto beber'),
    'horario': ('qué comer antes, durante y después según la hora a la que entrenas', '⏰ Qué comer antes, durante y después según tu horario'),
    'proteina': ('cuánta proteína necesitas y cómo repartirla para recuperar mejor', '💪 Cuánta proteína necesitas y cómo repartirla'),
    'suplementos': ('los 5 suplementos que sí funcionan, con su dosis y cuándo tomarlos', '☕ 5 suplementos que sí funcionan, con dosis y momento'),
    'previa': ('qué comer los días antes de tu maratón y qué desayunar ese día', None),
}
TAGS = '#running #corredores #nutriciondeportiva'

def descripcion(tema, valor):
    lista = '\n'.join(l for k, (_, l) in DENTRO.items() if l and k != tema)
    return (f'Comenta PROTOCOLO y te mando GRATIS {DENTRO[tema][0]} 👇\n\n{valor.strip()}\n\n'
            f'Y dentro también tienes:\n{lista}\n\nEscribe PROTOCOLO y te lo mando por DM 📩\n\n{TAGS}')

def valor(cap):
    """Saca la parte de valor de una descripción antigua o nueva."""
    c = cap.split('\n\n', 1)[1]
    return re.split(r'\n\n(?:👇 Solo escribe PROTOCOLO|Y dentro también tienes:)', c)[0]

TEMAS = {**{n: 'horario' for n in (31, 33, 35, 47, 48, 49, 56, 67, 69, 71, 73, 74, 77, 83, 89, 91, 97, 100)},
         **{n: 'hidratos' for n in (32, 36, 39, 53, 54, 57, 58, 62, 65, 72, 75, 78, 80, 82, 85, 87, 93, 96)},
         **{n: 'proteina' for n in (34, 37, 40, 42, 43, 45, 46, 51, 55, 60, 61, 63, 70, 76, 79, 81, 86, 90, 92, 94, 98)},
         **{n: 'geles' for n in (38, 41, 52, 95, 99)}, 66: 'agua',
         **{n: 'previa' for n in (44, 50, 59, 64, 68, 84, 88)}}

if __name__ == '__main__':
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'dias', '2026-12-21')
    fichas = open(os.path.join(base, 'FICHAS.md')).read(); n = 0
    for f in glob.glob(os.path.join(base, 'guiones', 'B*.json')):
        d = json.load(open(f)); k = int(re.match(r'B(\d+)', d['id'])[1]); viejo = d['caption']
        d['caption'] = descripcion(TEMAS[k], valor(viejo)); n += viejo in fichas
        fichas = fichas.replace(viejo, d['caption']); json.dump(d, open(f, 'w'), ensure_ascii=False, indent=1)
    open(os.path.join(base, 'FICHAS.md'), 'w').write(fichas); print('fichas actualizadas:', n)
