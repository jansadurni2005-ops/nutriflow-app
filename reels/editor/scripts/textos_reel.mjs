// Textos de los reels de competición: un PNG con transparencia por cada estado distinto.
// Uso: node textos_reel.mjs estados.json <dir_salida>    estados.json: {alto, estados: [{t, tam, estilo, pill, vuelta, cta, lista, vis, check, k, kc, y}]}
// Todo queda centrado en la misma altura (los ojos no se mueven) y ninguna línea pasa de 820 px (788 + rebote de entrada): si no cabe, baja el tamaño.
import {createRequire} from 'module';
import fs from 'fs';
import path from 'path';
import {fileURLToPath} from 'url';
const {chromium} = createRequire(import.meta.url)('playwright');
const [, , est, dir] = process.argv;
const {alto, estados} = JSON.parse(fs.readFileSync(est));
const aqui = path.dirname(fileURLToPath(import.meta.url));
const b64 = (f) => fs.readFileSync(path.join(aqui, '../src/fonts', f)).toString('base64');
const fuente = (n, f, w, s = 'normal') => `@font-face{font-family:${n};font-weight:${w};font-style:${s};src:url(data:font/woff2;base64,${b64(f)})}`;
const html = `<style>${fuente('Inter', 'inter-latin-700-normal.woff2', 700)}${fuente('Inter', 'inter-latin-800-normal.woff2', 800)}${fuente('Edit', 'instrument-serif-latin-400-italic.woff2', 400, 'italic')}${fuente('Gruesa', 'source-serif-4-latin-700-normal.woff2', 700)}${fuente('Roma', 'tinos-latin-400-normal.woff2', 400)}
*{margin:0;box-sizing:border-box}body{width:1080px;height:${alto}px;overflow:hidden;font-family:Inter;color:#fff}
#b{position:absolute;left:130px;width:820px;text-align:center}
#m{position:relative;display:inline-block;white-space:pre;font-weight:800;letter-spacing:-.035em;line-height:1.15;text-shadow:0 0 3px rgba(0,0,0,.8),0 1px 9px rgba(0,0,0,.8),0 0 24px rgba(0,0,0,.75),0 0 60px rgba(0,0,0,.6)}
#m i{font-family:Edit;font-weight:400;font-size:1.32em;letter-spacing:-.004em;line-height:.76;-webkit-text-stroke:.036em currentColor}
.caja #m{text-shadow:none;color:#111;line-height:1.36;letter-spacing:-.03em;font-weight:700}.caja #m span.f{background:#fff;padding:.05em .3em .09em;border-radius:.22em;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.caja #m i{line-height:.7}
#p{position:absolute;left:0;right:0;bottom:100%;margin-bottom:26px}#p>span{display:inline-flex;align-items:center;gap:18px;background:#E3202B;border-radius:99px;padding:11px 28px;font-weight:800;font-size:35px;letter-spacing:.01em}
#p u{display:inline-flex;gap:8px;text-decoration:none}#p u b{width:14px;height:14px;border-radius:9px;background:rgba(255,255,255,.38)}#p u b.s{background:#fff}
#c{position:absolute;left:0;right:0;top:100%;margin-top:20px;font-weight:800;font-size:48px;letter-spacing:-.02em;white-space:nowrap;text-shadow:0 0 3px rgba(0,0,0,.8),0 0 9px rgba(0,0,0,.8),0 0 24px rgba(0,0,0,.7)}
.caja #c{margin-top:14px}
.l{display:flex;align-items:center;gap:24px;text-align:left;margin:13px 0;line-height:1.1}.l s{flex:none;text-decoration:none;width:1.16em;height:1.16em;border-radius:50%;background:#E3202B;color:#fff;font-size:.86em;display:flex;align-items:center;justify-content:center;letter-spacing:0;text-shadow:none}
.l.no{opacity:1}.l.no span{visibility:hidden}.l.no s{background:rgba(255,255,255,.92);color:#111}.l.no svg{display:none}.caja .l span{background:#fff;padding:.05em .3em .09em;border-radius:.22em}
/* claro (Jan 22/12: «quiero que sea fácil de leer», sin cajas blancas): un solo tipo de letra, un solo tamaño, contorno fino y sombra que despega el texto del fondo */
.claro #q{filter:drop-shadow(0 0 5px rgba(0,0,0,.7)) drop-shadow(0 0 16px rgba(0,0,0,.6)) drop-shadow(0 0 40px rgba(0,0,0,.45))}
.claro #m{font-weight:700;letter-spacing:-.018em;line-height:1.26;-webkit-text-stroke:10px rgba(0,0,0,.8);paint-order:stroke fill;text-shadow:none}
.claro #m div{text-align:left}.claro #m div.no{visibility:hidden}
.claro #c{font-weight:700;font-size:46px;margin-top:30px;letter-spacing:-.012em;-webkit-text-stroke:9px rgba(0,0,0,.8);paint-order:stroke fill;text-shadow:none}
/* ig (Jan 2/1/2027: «que se vean mucho más naturales»): como el texto que se pone en la app, solo contorno fino, sin halo oscuro alrededor */
.ig #q{filter:drop-shadow(0 1px 2px rgba(0,0,0,.35)) drop-shadow(0 0 11px rgba(0,0,0,.32))}
.ig #m{font-weight:700;letter-spacing:-.008em;word-spacing:.07em;line-height:1.24;-webkit-text-stroke:8px rgba(0,0,0,.9);paint-order:stroke fill;text-shadow:none}
.ig #c{font-weight:700;font-size:46px;margin-top:30px;letter-spacing:-.004em;word-spacing:.07em;-webkit-text-stroke:7px rgba(0,0,0,.88);paint-order:stroke fill;text-shadow:none}
.ig #m i{font:inherit;letter-spacing:inherit;color:#E3262B;-webkit-text-stroke:11px #fff} /* *hueco* de la plantilla en rojo */
/* las letras de los reels de Jan que funcionaron (registro.md, 17/12): serif blanca («Qué comer antes de correr»), roja con contorno blanco («limitar el azúcar») y «5 ERRORES» (1ª línea serif roja, el resto en mayúsculas blancas) */
.serif #q,.rojo #q,.errores #q{filter:drop-shadow(0 0 5px rgba(0,0,0,.65)) drop-shadow(0 0 18px rgba(0,0,0,.5))}
.serif #m{font-family:Gruesa;font-weight:700;letter-spacing:-.012em;line-height:1.17;-webkit-text-stroke:7px rgba(0,0,0,.6);paint-order:stroke fill;text-shadow:none}
.rojo #m{font-weight:700;color:#E3262B;letter-spacing:-.015em;line-height:1.3;-webkit-text-stroke:13px #fff;paint-order:stroke fill;text-shadow:none}.rojo #q{filter:drop-shadow(0 1px 5px rgba(0,0,0,.45))}
.errores #m{font-weight:800;letter-spacing:-.01em;line-height:1.16;-webkit-text-stroke:8px rgba(0,0,0,.75);paint-order:stroke fill;text-shadow:none}
.errores #m b{display:block;font-family:Roma;font-weight:400;font-size:1.95em;line-height:1.05;letter-spacing:.03em;color:#EE3A33;-webkit-text-stroke:5px rgba(0,0,0,.6)}
</style><div id=b><div id=q style="position:relative"><div id=p></div><div id=m></div><div id=c></div></div></div>
<script>const rico=(t)=>t.replace(/\\*([^*]+)\\*/g,'<i>$1</i>');const esc=(k)=>[.86,.95,1.03,1.01,1][Math.min(k??4,4)];
window.pinta=(e)=>{const g=(i)=>document.getElementById(i),m=g('m');document.body.className=e.estilo||'';
 g('p').innerHTML=e.pill?'<span>'+e.pill+(e.vuelta?'<u>'+[1,2,3,4,5].map(n=>'<b class="'+(n<=e.vuelta?'s':'')+'"></b>').join('')+'</u>':'')+'</span>':'';
 g('c').innerHTML=e.cta?rico(e.cta):'';g('c').style.transform='scale('+esc(e.kc)+')';
 if(e.lista&&e.estilo=='claro')m.innerHTML=e.lista.map((x,i)=>'<div class="'+(i<e.vis?'':'no')+'">'+(i+1)+'. '+x+'</div>').join('');
 else if(e.lista)m.innerHTML=e.lista.map((x,i)=>'<div class="l'+(i<e.vis?'':' no')+'" style="transform:scale('+(i==e.vis-1?esc(e.k):1)+')"><s>'+(e.check?'<svg width=".62em" height=".62em" viewBox="0 0 20 20"><path d="M3 11l5 5L17 4" fill="none" stroke="currentColor" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/></svg>':i+1)+'</s><span>'+rico(x)+'</span></div>').join('');
 else if(e.estilo=='errores')m.innerHTML=e.t.replace(/^([^\\n]+)\\n/,'<b>$1</b>');
 else m.innerHTML=e.estilo=='caja'?'<span class=f>'+rico(e.t)+'</span>':rico(e.t);
 const fijo=['claro','ig','serif','rojo','errores'].includes(e.estilo);m.style.transform=e.lista||fijo?'':'scale('+esc(e.k)+')';if(fijo)g('c').style.transform='';let s=e.tam;m.style.fontSize=s+'px';while(m.offsetWidth>788&&s>30){s--;m.style.fontSize=s+'px'}
 const b=g('b');b.style.top=(e.y-m.offsetHeight/2)+'px';return s}</script>`;
fs.mkdirSync(dir, {recursive: true});
const nav = await chromium.launch(); const tam = [];
await Promise.all([0, 1, 2].map(async (k) => {
  const pg = await nav.newPage({viewport: {width: 1080, height: alto}});
  await pg.setContent(html); await pg.evaluate(() => Promise.all([document.fonts.load('800 50px Inter'), document.fonts.load('700 50px Inter'), document.fonts.load('italic 50px Edit'), document.fonts.load('700 50px Gruesa'), document.fonts.load('400 50px Roma')]));
  for (let i = k; i < estados.length; i += 3) {
    tam[i] = await pg.evaluate((e) => window.pinta(e), estados[i]);
    await pg.screenshot({path: path.join(dir, `${String(i).padStart(4, '0')}.png`), omitBackground: true});
  }
}));
await nav.close(); fs.writeFileSync(path.join(dir, 'tam.json'), JSON.stringify(tam));
