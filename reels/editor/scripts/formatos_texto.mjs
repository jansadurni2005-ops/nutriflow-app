// Capa de textos y gráficos de los formatos de pantalla (render_formatos.py): un PNG 1080x1920 con transparencia por cada estado distinto.
// Uso: node formatos_texto.mjs estados.json <dir>    estados.json: {estados: [[elemento, ...], ...]}
// Elementos (x, y = centro en px): {t, w, tam, estilo, cta, k} texto · {ico: 'si'|'no', tam, k} · {bat: 0-5, fant} batería · {reloj, pasos, u} · {rew} ◀◀ · {linea} barra del deslizador
// {cuenta, pre, post, sub, u} número grande · {atras: 3-1, u} cuenta atrás · {sem: 'r'|'a'|'v'|''} semáforo
// {chat, sub, col, msgs, k, pts} conversación · {busca, cur, filas} buscador · {quiz, n, alto, u} test A/B/C con tiempo · {mano: [0-1 x5]} dedos · {sello, ok} VERDADERO/FALSO · {flecha: [x1, y1, x2, y2], u} · {marco} esquinas de cámara y pausa
// "izq": 1 = x es el borde izquierdo del texto. "lado": 'I' | 'D' recorta el elemento a su lado de la barra ("corte" = px de la barra). Devuelve tam.json con la letra final (si no cabe en w, baja).
import {createRequire} from 'module';
import fs from 'fs';
import path from 'path';
import {fileURLToPath} from 'url';
const {chromium} = createRequire(import.meta.url)('playwright');
const [, , est, dir] = process.argv;
const {estados} = JSON.parse(fs.readFileSync(est));
const aqui = path.dirname(fileURLToPath(import.meta.url));
const b64 = (f) => fs.readFileSync(path.join(aqui, '../src/fonts', f)).toString('base64');
const fuente = (n, f, w) => `@font-face{font-family:${n};font-weight:${w};src:url(data:font/woff2;base64,${b64(f)})}`;
const html = `<style>${fuente('Inter', 'inter-latin-700-normal.woff2', 700)}${fuente('Inter', 'inter-latin-800-normal.woff2', 800)}${fuente('Gruesa', 'source-serif-4-latin-700-normal.woff2', 700)}${fuente('Roma', 'tinos-latin-400-normal.woff2', 400)}
*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;overflow:hidden;font-family:Inter;color:#fff}
.c{position:absolute;inset:0}.e{position:absolute;transform:translate(-50%,-50%);text-align:center}
.t{white-space:pre;font-weight:700;letter-spacing:-.018em;line-height:1.24;-webkit-text-stroke:10px rgba(0,0,0,.8);paint-order:stroke fill;filter:drop-shadow(0 0 5px rgba(0,0,0,.7)) drop-shadow(0 0 16px rgba(0,0,0,.6)) drop-shadow(0 0 40px rgba(0,0,0,.45))}
.t small{display:block;font:700 58px/1.2 Inter;margin-top:20px;letter-spacing:-.012em;color:#fff;-webkit-text-stroke:9px rgba(0,0,0,.8)}
.serif{font-family:Gruesa;letter-spacing:-.012em;line-height:1.17;-webkit-text-stroke:7px rgba(0,0,0,.6)}
.rojo{color:#E3262B;letter-spacing:-.015em;line-height:1.3;-webkit-text-stroke:13px #fff;filter:drop-shadow(0 1px 5px rgba(0,0,0,.45))}
.errores{font-weight:800;letter-spacing:-.01em;line-height:1.16;-webkit-text-stroke:8px rgba(0,0,0,.75)}
.errores b{display:block;font-family:Roma;font-weight:400;font-size:1.95em;line-height:1.05;letter-spacing:.03em;color:#EE3A33;-webkit-text-stroke:5px rgba(0,0,0,.6)}
.palabra{font-weight:800;letter-spacing:-.045em;line-height:1.02;-webkit-text-stroke:16px rgba(0,0,0,.82)}
.palabra i{font-style:normal;color:#FFD93B}
.pila{position:absolute;left:130px;width:820px;display:flex;flex-direction:column;gap:13px;font-weight:700;letter-spacing:-.018em;filter:drop-shadow(0 4px 18px rgba(0,0,0,.45))}
.osc{background:rgba(24,25,28,.95);border:2px solid rgba(255,255,255,.16)}
.bur{max-width:690px;padding:17px 32px 19px;border-radius:46px;font-size:48px;line-height:1.22;white-space:pre}
.s{filter:drop-shadow(0 0 4px rgba(0,0,0,.75)) drop-shadow(0 0 18px rgba(0,0,0,.55))}
</style><div id=r></div><script>
const esc=(k)=>k==null?1:[.7,.92,1.1,1.04,1][Math.min(k,4)];
const pinta=(e)=>{const s='left:'+e.x+'px;top:'+e.y+'px;';
 if(e.t!=null)return '<div class="e t '+(e.estilo||'claro')+'" data-w="'+e.w+'" style="'+s+'font-size:'+e.tam+'px;transform:translate('+(e.izq?'0':'-50%')+',-50%) scale('+esc(e.k)+')'+(e.izq?';text-align:left;transform-origin:0 50%':'')+'">'+(e.estilo=='errores'?e.t.replace(/^([^\\n]+)\\n/,'<b>$1</b>'):e.t)+(e.cta?'<small>'+e.cta+'</small>':'')+'</div>';
 if(e.ico)return '<svg class="e s" style="'+s+'transform:translate(-50%,-50%) scale('+esc(e.k)+')" width="'+e.tam+'" height="'+e.tam+'" viewBox="0 0 100 100"><circle cx="50" cy="50" r="47" fill="'+(e.ico=='si'?'#1FAF54':'#E3202B')+'" stroke="#fff" stroke-width="6"/><path d="'+(e.ico=='si'?'M28 52l15 15 29-33':'M33 33l34 34M67 33l-34 34')+'" fill="none" stroke="#fff" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/></svg>';
 if(e.bat!=null){const col=(n)=>n>3?'#2FC866':n>1?'#FFC21A':'#F0323C';let q='';for(let i=0;i<5;i++)if(i<e.bat||(e.fant&&i==e.bat))q+='<rect x="'+(16+i*66)+'" y="16" width="58" height="98" rx="9" fill="'+(i<e.bat?col(e.bat):'#fff')+'"/>';
  return '<svg class="e s" style="'+s+'" width="376" height="130" viewBox="0 0 376 130"><rect x="4" y="4" width="346" height="122" rx="22" fill="rgba(0,0,0,.35)" stroke="#fff" stroke-width="8"/><rect x="354" y="42" width="18" height="46" rx="7" fill="#fff"/>'+q+'</svg>'}
 if(e.reloj){const W=700,m=(p)=>Math.round(p*W);return '<div class="e s" style="'+s+'width:'+W+'px"><div style="font-weight:800;font-size:132px;letter-spacing:-.03em;line-height:1;font-variant-numeric:tabular-nums">'+e.reloj+'</div><div style="position:relative;height:14px;margin-top:22px;border-radius:9px;background:rgba(255,255,255,.35)"><div style="position:absolute;left:0;top:0;bottom:0;width:'+m(e.u)+'px;border-radius:9px;background:#fff"></div>'
  +e.pasos.map(p=>'<div style="position:absolute;left:'+(m(p)-17)+'px;top:-10px;width:34px;height:34px;border-radius:50%;border:6px solid #fff;background:'+(e.u>=p-1e-6?'#E3202B':'#444')+'"></div>').join('')+'</div></div>'}
 if(e.rew)return '<svg class="e s" style="'+s+'" width="150" height="90" viewBox="0 0 150 90"><path d="M72 6v78L8 45zM142 6v78L78 45z" fill="#fff" stroke="#fff" stroke-width="6" stroke-linejoin="round" opacity="'+(e.rew>1?.45:1)+'"/></svg>';
 if(e.cuenta!=null)return '<div class="e t" style="'+s+'"><div style="font-weight:800;font-size:'+(e.tam||150)+'px;letter-spacing:-.035em;line-height:1;font-variant-numeric:tabular-nums;-webkit-text-stroke:14px rgba(0,0,0,.8)">'+(e.pre?'<span style="font-size:.6em">'+e.pre+'</span>':'')+e.cuenta+(e.post?'<span style="font-size:.6em">'+e.post+'</span>':'')+'</div>'+(e.sub?'<div style="font-size:50px;margin-top:12px">'+e.sub+'</div>':'')
  +(e.u!=null?'<div style="position:relative;width:600px;height:26px;margin:24px auto 0;border-radius:14px;background:rgba(0,0,0,.55);border:5px solid #fff"><div style="position:absolute;left:0;top:0;bottom:0;width:'+Math.round(e.u*590)+'px;border-radius:9px;background:#2FC866"></div></div>':'')+'</div>';
 if(e.atras)return '<svg class="e s" style="'+s+'" width="230" height="230" viewBox="0 0 230 230"><circle cx="115" cy="115" r="100" fill="rgba(0,0,0,.62)"/><circle cx="115" cy="115" r="96" fill="none" stroke="rgba(255,255,255,.3)" stroke-width="15"/><circle cx="115" cy="115" r="96" fill="none" stroke="#fff" stroke-width="15" stroke-linecap="round" stroke-dasharray="'+(603.2*e.u)+' 604" transform="rotate(-90 115 115)"/><text x="115" y="158" text-anchor="middle" font-family="Inter" font-weight="800" font-size="122" fill="#fff">'+e.atras+'</text></svg>';
 if(e.sem!=null){const L=[['r','#F0323C'],['a','#FFC21A'],['v','#2FC866']];return '<svg class="e s" style="'+s+'" width="440" height="160" viewBox="0 0 440 160"><rect x="4" y="4" width="432" height="152" rx="76" fill="#15171A" stroke="#fff" stroke-width="7"/>'+L.map((l,i)=>'<circle cx="'+(90+i*130)+'" cy="80" r="52" fill="'+(e.sem==l[0]?l[1]:'#3A3E43')+'"'+(e.sem==l[0]?' stroke="#fff" stroke-width="6"':'')+'/>').join('')+'</svg>'}
 const pop=(k)=>k==null||k>3?'':'transform:scale('+[.82,.94,1.04,1.02][k]+');';
 if(e.chat){const L=e.msgs.length-1;return '<div class="pila" style="top:'+e.y+'px"><div class="osc" style="align-self:flex-start;display:flex;align-items:center;gap:20px;padding:10px 34px 10px 12px;border-radius:52px"><div style="width:76px;height:76px;border-radius:50%;background:'+e.col+';display:flex;align-items:center;justify-content:center;font-size:44px;font-weight:800">'+e.chat.replace(/^Tus? /,'')[0].toUpperCase()+'</div><div style="font-size:42px;line-height:1.08">'+e.chat+'<div style="font-size:31px;color:#C9CDD3">'+e.sub+'</div></div></div>'
  +e.msgs.map((m,i)=>'<div class="bur'+(m[1]?'':' osc')+'" style="'+(m[1]?'align-self:flex-end;background:#0A7CFF;border-bottom-right-radius:14px;transform-origin:100% 100%;':'align-self:flex-start;border-bottom-left-radius:14px;transform-origin:0 100%;')+(i==L?pop(e.k):'')+'">'+m[0]+'</div>').join('')
  +(e.pts?'<div class="bur osc" style="align-self:flex-start;display:flex;gap:14px;padding:32px 34px">'+[1,2,3].map(n=>'<span style="width:20px;height:20px;border-radius:50%;background:rgba(255,255,255,'+(n==e.pts?1:.4)+')"></span>').join('')+'</div>':'')+'</div>'}
 if(e.busca!=null)return '<div class="pila" style="top:'+e.y+'px;gap:12px"><div class="osc" style="display:flex;align-items:center;gap:22px;height:122px;padding:0 36px;border-radius:61px;border:4px solid #fff"><svg width="54" height="54" viewBox="0 0 54 54"><circle cx="22" cy="22" r="16" fill="none" stroke="#fff" stroke-width="7"/><path d="M34 34l14 14" stroke="#fff" stroke-width="8" stroke-linecap="round"/></svg><div style="font-size:50px;white-space:pre;line-height:1">'+e.busca+'<span style="display:inline-block;width:5px;height:54px;margin-left:4px;vertical-align:-10px;background:'+(e.cur?'#4C9BFF':'transparent')+'"></span></div></div>'
  +(e.filas.length?'<div class="osc" style="border-radius:40px;padding:8px 0">'+e.filas.map((f,i)=>'<div style="display:flex;align-items:center;justify-content:space-between;height:112px;padding:0 26px 0 36px;'+(i?'border-top:2px solid rgba(255,255,255,.16)':'')+'"><span style="font-size:48px;white-space:pre">'+f[0]+'</span>'+(f[1]?'<span style="font-size:52px;font-weight:800;white-space:pre;background:#17803D;border-radius:26px;padding:8px 26px 10px;'+pop(f[2])+'">'+f[1]+'</span>':'')+'</div>').join('')+'</div>':'')+'</div>';
 if(e.quiz)return '<div class="pila" style="top:'+e.y+'px">'+e.quiz.map(o=>'<div class="osc" style="display:flex;align-items:center;gap:26px;height:'+e.alto+'px;padding:0 34px 0 16px;border-radius:'+e.alto/2+'px;'+(o[3]=='si'?'background:#17803D;border-color:#fff;':'')+pop(o[4])+'"><span style="width:'+(e.alto-32)+'px;height:'+(e.alto-32)+'px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:46px;background:'+(o[3]=='no'?'#4A4E55':'#E3202B')+(o[3]=='si'?';background:#0C5A29':'')+'">'+o[0]+'</span><span style="font-size:50px;white-space:pre;flex:1;'+(o[3]=='no'?'color:#A9AEB6;text-decoration:line-through 5px':'')+'">'+o[1]+'</span><span style="font-size:52px;font-weight:800'+(o[3]=='no'?';color:#C9CDD3':'')+'">'+o[2]+'</span></div>').join('')
  +(e.u!=null?'<div style="height:22px;border-radius:11px;background:rgba(0,0,0,.6);border:4px solid #fff;margin-top:6px"><div style="height:14px;border-radius:7px;background:#FFC21A;width:'+Math.round(e.u*812)+'px"></div></div>':'')+'</div>';
 if(e.mano){const F=[[142,86],[113,104],[84,108],[55,96]];return '<svg class="e s" style="'+s+';overflow:visible" width="'+e.tam+'" height="'+e.tam*1.12+'" viewBox="0 0 200 224"><g fill="#fff" stroke="#15171A" stroke-width="8" stroke-linejoin="round">'
  +'<rect x="52" y="'+(74+52*(1-e.mano[4]))+'" width="32" height="'+(96-52*(1-e.mano[4]))+'" rx="16" transform="rotate(-46 68 170)"/>'+F.map((f,i)=>'<rect x="'+f[0]+'" y="'+(124-f[1]*e.mano[i]*.98)+'" width="30" height="'+(40+f[1]*e.mano[i]*.98)+'" rx="15"/>').join('')+'<path d="M52 128h124v36c0 32-22 52-58 52s-66-22-66-52z"/></g>'+F.map((f,i)=>e.mano[i]<.5?'<path d="M'+(f[0]+6)+' 146h18" stroke="#15171A" stroke-width="6" stroke-linecap="round"/>':'').join('')+'</svg>'}
 if(e.sello)return '<div class="e s" style="'+s+'transform:translate(-50%,-50%) rotate(-5deg) scale('+(e.k==null?1:[1.5,1.22,.95,1.03,1][Math.min(e.k,4)])+');background:'+(e.ok?'#17803D':'#D81F2A')+';border:8px solid #fff;border-radius:24px;padding:10px 40px 14px;font-weight:800;font-size:'+(e.tam||84)+'px;letter-spacing:.01em;line-height:1.1;white-space:pre">'+e.sello+'</div>';
 if(e.flecha){const [a,b,c,d]=e.flecha,u=e.u==null?1:e.u,x=a+(c-a)*u,y=b+(d-b)*u;return '<svg class="s" style="position:absolute;inset:0" width="1080" height="1920"><path d="M'+a+' '+b+'L'+x+' '+y+'" stroke="#111" stroke-width="15" stroke-linecap="round"/><path d="M'+a+' '+b+'L'+x+' '+y+'" stroke="#fff" stroke-width="8" stroke-linecap="round"/><circle cx="'+a+'" cy="'+b+'" r="21" fill="#E3202B" stroke="#fff" stroke-width="8"/></svg>'}
 if(e.marco)return '<svg style="position:absolute;inset:0;opacity:.85" width="1080" height="1920"><path d="M60 330V180h150M870 180h150v150M1020 1500v150H870M210 1650H60v-150" fill="none" stroke="#fff" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/></svg>';
 if(e.linea!=null)return '<div style="position:absolute;top:0;bottom:0;left:'+(e.linea-4)+'px;width:8px;background:#fff;box-shadow:0 0 14px rgba(0,0,0,.55)"></div><svg class="e s" style="left:'+e.linea+'px;top:'+e.y+'px" width="104" height="104" viewBox="0 0 104 104"><circle cx="52" cy="52" r="48" fill="#fff"/><path d="M41 32L21 52l20 20M63 32l20 20-20 20" fill="none" stroke="#111" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/></svg>';
 return ''};
window.cuadro=(es)=>{document.getElementById('r').innerHTML=es.map(e=>'<div class=c style="'+(e.lado=='I'?'clip-path:inset(0 '+(1080-e.corte)+'px 0 0)':e.lado=='D'?'clip-path:inset(0 0 0 '+e.corte+'px)':'')+'">'+pinta(e)+'</div>').join('');
 return [...document.querySelectorAll('[data-w]')].map(n=>{let s=parseFloat(n.style.fontSize);const s0=s;while(n.offsetWidth>+n.dataset.w&&s>28){s--;n.style.fontSize=s+'px'}return [s0,s]})}</script>`;
fs.mkdirSync(dir, {recursive: true});
const nav = await chromium.launch(); const tam = [];
await Promise.all([0, 1, 2].map(async (k) => {
  const pg = await nav.newPage({viewport: {width: 1080, height: 1920}}); await pg.setContent(html);
  await pg.evaluate(() => Promise.all(['800 50px Inter', '700 50px Inter', '700 50px Gruesa', '400 50px Roma'].map((f) => document.fonts.load(f))));
  for (let i = k; i < estados.length; i += 3) {
    tam[i] = await pg.evaluate((e) => window.cuadro(e), estados[i]);
    await pg.screenshot({path: path.join(dir, `${String(i).padStart(4, '0')}.png`), omitBackground: true});
  }
}));
await nav.close(); fs.writeFileSync(path.join(dir, 'tam.json'), JSON.stringify(tam));
