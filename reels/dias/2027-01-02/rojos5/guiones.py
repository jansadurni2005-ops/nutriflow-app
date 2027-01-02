"""B350-B354 · 5 reels con los ganchos de las capturas rojas de Jan (02/01/2027)
Pauta: frase LITERAL de `biblioteca/plantillas_ganchos.md`; solo cambia el hueco, que va en rojo (*hueco*) y tiene que ser concreto.
Formato natural: un solo plano real, sin cortes, zoom ni efectos. Sin sonido (Jan pone la canción en Instagram).
Uso: RAW=<originales> python3 guiones.py   (BORRADOR=1 mientras falten descripciones)"""
import glob, json, os, re, sys
AQ = os.path.dirname(os.path.abspath(__file__)); RE = os.path.join(AQ, '..', '..', '..'); sys.path.insert(0, os.path.join(RE, 'editor', 'scripts'))
from lecciones import LECCIONES, clase, fuente
RAW = os.environ['RAW']; CAT = {c['id']: c for c in json.load(open(os.path.join(RE, 'biblioteca', 'catalogo.json')))['clips']}
INST = open(os.path.join(RE, 'biblioteca', 'plantillas_ganchos.md')).read().split('## 1. ')[1].split('## 2. ')[0]
PL = {int(a): re.sub(r'\s*✅.*', '', b).strip() for a, b in re.findall(r'^(\d+)\. (.+)$', INST, re.M)}
R = []
def reel(n, rid, pl, clip, a, pul, v, tam, y, t, lee, tema, fps=30): R.append(dict(n=n, rid=rid, pl=pl, clip=clip, a=a, pul=pul, v=v, tam=tam, y=y, t=t, lee=lee, tema=tema, fps=fps))
# con fps=24 un clip a 30 fps sale a 0,8x sin repetir fotogramas
reel(350, 'correr-con-resaca', 3, 'c113', .05, 7, 1, 56, 354, 'Esta es la verdad que\nnadie te cuenta sobre\n*correr con resaca*.', 4, 'resaca', fps=24)
reel(351, 'ayuno-intermitente', 18, 'c043', 15.8, 12, 1, 62, 1010, 'Si estás haciendo\n*ayuno intermitente*,\nhaz esto en su lugar.', 5, 'ayuno intermitente')
reel(352, 'tu-creatina-no-funciona', 10, 'c080', 12.4, 12, 1, 62, 1150, 'Por qué tu *creatina*\nno está funcionando\n(y cómo arreglarlo).', 5, 'creatina')
reel(353, 'la-carga-de-hidratos-mal', 6, 'c017', 21.3, 11, 1, 62, 420, 'Probablemente estás\nhaciendo *la carga de\nhidratos* mal (y ni\nsiquiera te das cuenta).', 6, 'carga')
reel(354, 'entrenar-a-las-6', 2, 'c108', 12.05, 9, 1, 62, 420, 'Si eres nuevo en entrenar\n*a las 6 de la mañana*,\nnecesitas escuchar esto.', 5, 'madrugar', fps=24)
ORDEN = [350, 353, 351, 352, 354]
def literal(t, p):
    """la frase tiene que ser la plantilla palabra por palabra, salvo el hueco"""
    return re.fullmatch('.+'.join(map(re.escape, p.split('___'))), t) is not None
if __name__ == '__main__':
    malos = []; assert sorted(ORDEN) == [r['n'] for r in R]
    fi = ['# B350-B354 · 5 reels con los ganchos de las capturas rojas (02/01/2027)', '', 'Plantilla literal, hueco concreto en rojo, un solo plano real. Color original. Sin sonido: añadir canción en Instagram.', '']
    for r in sorted(R, key=lambda r: ORDEN.index(r['n'])):
        k = f"B{r['n']}"; rid = f"{k}-{r['rid']}"; c = CAT[r['clip']]; d = r['pul'] / 2 * 30 / r['fps']; pos = ORDEN.index(r['n']) + 1; g = r['t'].replace('\n', ' ').replace('*', '')
        assert r['a'] + r['pul'] / 2 * r['v'] <= c['duracion'] + .05, (rid, 'el clip no da')
        if not literal(g, PL[r['pl']]): malos.append((rid, 'no es la plantilla literal', PL[r['pl']]))
        pal = len(re.findall(r'[\wáéíóúüñ]+', g))
        if d < pal / 3.6 + .4: malos.append((rid, 'poco tiempo para leer', d, pal))
        b = {'t': r['t'], 'tam': r['tam'], 'y': r['y'], 'estilo': 'ig'}
        tx = [{**b, 'n': r['lee']}, {**b, 'n': r['pul'] - r['lee'], 'sigue': 1, 'cta': 'lee la descripción'}]
        if k not in LECCIONES and os.environ.get('BORRADOR'): cap = fu = '(pendiente)'
        else: cap, fu = clase(k), fuente(k)
        ref = f"Hooks instantáneos {r['pl']} (captura roja): «{PL[r['pl']]}»"
        sg = [{'src': glob.glob(os.path.join(RAW, c['drive_id'] + '__*'))[0], 'clip': r['clip'], 'a': r['a'], 'n': r['pul'], 'v': r['v'], 'fijo': [1, .5, .5]}]
        json.dump({'id': rid, 'orden': pos, 'src': sg[0]['src'], 'cabeza': os.path.join(RE, 'dias/2026-12-22/carrera1000/track_cabeza.json'), 'mudo': True, **({'fps_final': r['fps']} if r['fps'] != 30 else {}), 'estilo_texto': 'ig', 'y': r['y'], 'segs': sg, 'textos': tx,
                   'plantilla': f"Instantáneos {r['pl']} (literal)", 'grupo': r['tema'], 'referencia': ref, 'gancho': g, 'caption': cap, 'fuente': fu}, open(os.path.join(AQ, rid + '.json'), 'w'), ensure_ascii=False, indent=1)
        fi += [f'## {pos:02d}. {rid} · {d:g} s · {r["clip"]}', '', f'**Gancho:** {g}  ', f'**Sale de:** {ref}  ', f'**Fuente del dato:** {fu}', '', '```', cap, '```', '']
        print(f'{pos:02d} {rid} {d:g} s · {pal} palabras')
    open(os.path.join(AQ, 'FICHAS.md'), 'w').write('\n'.join(fi)); print('\n'.join(map(str, malos)) or 'todo cabe')
