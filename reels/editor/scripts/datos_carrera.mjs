// Capa de datos estilo app de running (distancia, ritmo, tiempo y recorrido) en PNG con transparencia, un fotograma por imagen.
// Uso: node datos_carrera.mjs estados.json <dir_salida>
// estados.json: {alto, fotos: [{km, ritmo, tiempo, u (vueltas hechas 0-5), fin (0-1: tarjeta final), g (golpe 0-1)}]}
import {createRequire} from 'module';
import fs from 'fs';
import path from 'path';
import {fileURLToPath} from 'url';
const {chromium} = createRequire(import.meta.url)('playwright');
const [, , est, dir] = process.argv;
const {alto, fotos} = JSON.parse(fs.readFileSync(est));
const aqui = path.dirname(fileURLToPath(import.meta.url));
const fuente = (p) => `@font-face{font-family:Inter;font-weight:${p};src:url(data:font/woff2;base64,${fs.readFileSync(path.join(aqui, `../src/fonts/inter-latin-${p}-normal.woff2`)).toString('base64')})}`;
const html = `<style>${[600, 700, 800].map(fuente).join('')}
*{margin:0;box-sizing:border-box}body{width:1080px;height:${alto}px;font-family:Inter;color:#fff;overflow:hidden;font-feature-settings:"tnum";text-align:center}
.g{position:absolute;left:130px;width:820px;transform-origin:50% 40%}
.l{font-weight:700;letter-spacing:-.01em;text-shadow:0 0 6px rgba(0,0,0,.7),0 0 18px rgba(0,0,0,.65),0 0 34px rgba(0,0,0,.4)}
.v{font-weight:800;letter-spacing:-.045em;white-space:nowrap;text-shadow:0 0 8px rgba(0,0,0,.6),0 0 26px rgba(0,0,0,.6),0 0 54px rgba(0,0,0,.4)}
#fila{top:256px}#fila .r{display:flex;justify-content:space-between}#fila .l{font-size:36px}#fila .v{font-size:78px;line-height:1.14}#fila small{font-size:40px;letter-spacing:-.03em;margin-left:-8px}
#fila .c1{width:262px}#fila .c2{width:272px}#fila .c3{width:286px}
#tar{top:258px}#tar .l{font-size:46px;margin-top:20px}#tar .l:first-child{margin-top:0}#tar .v{font-size:148px;line-height:1.04}
svg{display:block;margin:0 auto;overflow:visible;filter:drop-shadow(0 0 12px rgba(0,0,0,.38))}
#fila svg{margin-top:22px}#tar svg{margin-top:40px}</style>
<div class=g id=fila><div class=r><div class=c1><div class=l>Distancia</div><div class=v data-k=km></div></div><div class=c2><div class=l>Ritmo</div><div class=v data-k=ritmo></div></div><div class=c3><div class=l>Tiempo</div><div class=v data-k=tiempo></div></div></div>
<svg width=440 height=220 viewBox="0 0 330 165"><polyline class=b /><polyline class=t /><circle r=10 /></svg></div>
<div class=g id=tar><div class=l>Distancia</div><div class=v data-k=km></div><div class=l>Ritmo</div><div class=v data-k=ritmo></div><div class=l>Tiempo</div><div class=v data-k=tiempo></div>
<svg width=560 height=280 viewBox="0 0 330 165"><polyline class=b /><polyline class=t /><circle r=8 /></svg></div>
<script>
// Pista de 200 m vista desde arriba: recta de meta abajo, sentido antihorario; cada vuelta entra 9,5 px para que se vean las cinco.
const P=(u)=>{const d=4+9.5*u,L=165,R=82.5-d,cy=82.5,x0=82.5,x1=x0+L,per=2*L+2*Math.PI*R;let s=((u%1)*per+L*.9)%per;
 if(s<L)return[x0+s,cy+R];s-=L;const a=Math.PI*R;if(s<a){const t=s/R;return[x1+R*Math.sin(t),cy+R*Math.cos(t)]}s-=a;if(s<L)return[x1-s,cy-R];s-=L;const t=s/R;return[x0-R*Math.sin(t),cy-R*Math.cos(t)]};
const pts=(u)=>{const o=[];for(let i=0;i<=u*160;i++)o.push(P(Math.min(i/160,4.9999)));o.push(P(Math.min(u,4.9999)));return o.map(p=>p.map(v=>v.toFixed(2)).join()).join(' ')};
document.querySelectorAll('polyline').forEach(e=>{e.setAttribute('fill','none');e.setAttribute('stroke-linejoin','round');e.setAttribute('stroke-linecap','round')});
document.querySelectorAll('.b').forEach(e=>{e.setAttribute('points',pts(5));e.setAttribute('stroke','rgba(255,255,255,.45)');e.setAttribute('stroke-width',2.5)});
document.querySelectorAll('.t').forEach(e=>{e.setAttribute('stroke','#FC4C02');e.setAttribute('stroke-width',6)});
document.querySelectorAll('circle').forEach(e=>{e.setAttribute('fill','#fff');e.setAttribute('stroke','#FC4C02');e.setAttribute('stroke-width',5)});
window.pinta=(f)=>{const und=(v)=>v.replace(/ (km|\\/km)$/,' <small>$1</small>');
 for(const [id,o] of [['fila',1-f.fin],['tar',f.fin]]){const e=document.getElementById(id);e.style.opacity=o;e.style.display=o>0?'block':'none';if(o<=0)continue;
  e.style.transform='scale('+(id=='tar'?1+.10*f.g:1)+')';
  e.querySelectorAll('[data-k]').forEach(v=>v.innerHTML=id=='fila'?und(f[v.dataset.k]):f[v.dataset.k]);
  e.querySelector('.t').setAttribute('points',pts(f.u));const [x,y]=P(Math.min(f.u,4.9999));const c=e.querySelector('circle');c.setAttribute('cx',x);c.setAttribute('cy',y)}}
</script>`;
fs.mkdirSync(dir, {recursive: true});
const nav = await chromium.launch();
await Promise.all([0, 1, 2].map(async (k) => {
  const pg = await nav.newPage({viewport: {width: 1080, height: alto}});
  await pg.setContent(html); await pg.evaluate(() => document.fonts.ready);
  for (let i = k; i < fotos.length; i += 3) {
    await pg.evaluate((f) => window.pinta(f), fotos[i]);
    await pg.screenshot({path: path.join(dir, `${String(i).padStart(4, '0')}.png`), omitBackground: true});
  }
}));
await nav.close();
