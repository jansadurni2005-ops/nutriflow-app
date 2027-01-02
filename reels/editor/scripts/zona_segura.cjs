// Comprueba que los textos de los guiones BÁSICOS caben en la zona segura de Reels.
// Uso: node editor/scripts/zona_segura.cjs dias/<fecha>/guiones   (desde reels/)
// Zona segura: y 250-1350 (de 1920) y cada línea ≤ 820 px de ancho (márgenes laterales).
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{const dir=process.argv[2];const fd=path.join(__dirname,'../src/fonts');
const b=await chromium.launch();const p=await b.newPage();
const f=(n,file,w)=>`@font-face{font-family:${n};src:url(data:font/woff2;base64,${fs.readFileSync(path.join(fd,file)).toString('base64')});font-weight:${w}}`;
await p.setContent(`<style>${f('IGSans','inter-latin-700-normal.woff2',700)}${f('IGSans','inter-latin-800-normal.woff2',800)}${f('IGSerif','source-serif-4-latin-700-normal.woff2',700)}${f('IGSerif','source-serif-4-latin-600-normal.woff2',600)}${f('IGTimes','tinos-latin-400-normal.woff2',400)}</style><span id=s style="white-space:pre">x</span>`);
await p.evaluate(()=>document.fonts.ready);
const FAM={sans:'IGSans',serif:'IGSerif',times:'IGTimes'};
for(const file of fs.readdirSync(dir).filter(x=>/^B\d+.*\.json$/.test(x)).sort()){const g=JSON.parse(fs.readFileSync(path.join(dir,file)));
 for(const [i,t] of g.textos.entries()){let mx=0;for(const line of t.text.split('\n')){const w=await p.evaluate(([l,fam,sz,wt,tr])=>{const s=document.getElementById('s');s.textContent=l;s.style.fontFamily=fam;s.style.fontSize=sz+'px';s.style.fontWeight=wt;s.style.letterSpacing=(tr||0)+'px';return s.getBoundingClientRect().width},[line,FAM[t.font],t.size,t.weight||(t.font==='times'?400:700),t.tracking]);mx=Math.max(mx,w)}
 const h=t.text.split('\n').length*t.size*(t.lineHeight??1.16)/2;const top=Math.round(t.y-h),bot=Math.round(t.y+h);
 console.log(file.slice(0,3),i,`size ${t.size}`,`ancho ${Math.round(mx)}`,`y ${top}-${bot}`,(mx>820?'· ANCHO: baja size a '+Math.floor(t.size*820/mx)+' ':'')+(top<250||bot>1350?'· FUERA DE ZONA (y 250-1350)':''))}}
await b.close()})();
