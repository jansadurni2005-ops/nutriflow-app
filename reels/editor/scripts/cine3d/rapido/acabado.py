"""Montaje final: plano real intacto + 3D + polvo + Jan delante + temblor + texto -> HEVC HLG + Dolby Vision + sonido."""
import sys, os, json, math, subprocess; from comp import *; from PIL import Image,ImageDraw,ImageFont,ImageFilter; from functools import lru_cache
REP='/home/user/nutriflow-app/reels/editor/scripts'; sys.path.insert(0,REP); import dolby
OTF='/usr/share/fonts/opentype/inter/InterDisplay-%s.otf'
@lru_cache(None)
def fuente(p,t): return ImageFont.truetype(OTF%p,t)
def M2020(nits): return nits/1000
KL=(.2627,.6780,.0593)
def sdr2hlg(rgb,nits=300):
    c=np.asarray(rgb,np.float32)/255; c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)@M709.T*(nits/1000); l=np.maximum(c@np.array(KL,np.float32),1e-6); e=c*l[...,None]**(-1/6); return hlg(e)
def ancho(t,p,z): return fuente(p,z).getlength(t)
def bloque(lineas,y,cx=540,alfa=1.,esc=1.,inter=1.16):
    """lineas=[[(texto,peso,tam,color),...],...] centradas; devuelve RGBA (float 0..1) con sombra suave"""
    S=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(S); yy=y; caja=[W,H,0,0]
    for ln in lineas:
        tam=max(t[2] for t in ln); w=sum(ancho(t[0],t[1],t[2]) for t in ln); x=cx-w/2; base=yy+tam*.93
        for t,p,z,c in ln: d.text((x,base),t,font=fuente(p,z),fill=c,anchor='ls'); caja=[min(caja[0],x),min(caja[1],yy),max(caja[2],x+ancho(t,p,z)),max(caja[3],base+tam*.24)]; x+=ancho(t,p,z)
        yy+=tam*inter
    return S,caja
def capa(bs):
    """bs=[(lineas,y,alfa,escala)] -> color HLG 0..1 y alfa, con sombra"""
    C=np.zeros((H,W,3),np.float32); A=np.zeros((H,W),np.float32); So=np.zeros((H,W),np.float32); cajas=[]
    for ln,y,al,es,*cx0 in bs:
        if al<=0: continue
        S,cj=bloque(ln,y,*cx0); cajas.append(cj)
        if es!=1:
            cx,cy=(cj[0]+cj[2])/2,(cj[1]+cj[3])/2; S=S.transform((W,H),Image.AFFINE,(1/es,0,cx-cx/es,0,1/es,cy-cy/es),Image.BICUBIC)
        q=np.asarray(S,np.float32)/255; a=q[...,3]*al; so=np.maximum(cv2.GaussianBlur(a,(0,0),5)*.75,np.clip(cv2.GaussianBlur(a,(0,0),22)*1.35,0,.62)); so=np.roll(so,3,0); So=1-(1-So)*(1-so); C=C*(1-a[...,None])+q[...,:3]*a[...,None]; A=A*(1-a)+a
    C=C/np.maximum(A,1e-4)[...,None]; return C,A,So,cajas
_MC={}
def capa_(bs):
    k=repr(bs)
    if k not in _MC:
        if len(_MC)>8: _MC.clear()
        _MC[k]=capa(bs)
    return _MC[k]
def pon_texto(E,bs,nits=300,halo=0.):
    """E señal HLG rgb; oscurece con la sombra y pone la letra"""
    if not bs: return E,None
    C,A,So,cj=capa_(bs); y0,y1=max(0,int(min(c[1] for c in cj))-90),min(H,int(max(c[3] for c in cj))+90); z=slice(y0,y1); c=sdr2hlg(C[z]*255,nits); E=E.copy(); E[z]=E[z]*(1-halo*np.clip(cv2.GaussianBlur(A[z],(0,0),9)*1.9,0,1)[...,None]) if halo else E[z]; E[z]=E[z]*(1-So[z][...,None]*.82); E[z]=E[z]*(1-A[z][...,None])+c*A[z][...,None]; return E,cj
def sale(t,a,d=.22):   # 0..1 con frenada
    u=np.clip((t-a)/d,0,1); return float(1-(1-u)**3)
def pop(t,a,d=.16): u=np.clip((t-a)/d,0,1); return float(1+.10*(1-u)**2)
# polvo: nubes de ruido fractal que se abren y se apagan
def _nube(seed,n=256):
    r=np.random.default_rng(seed); o=np.zeros((n,n),np.float32); a=1.
    for k in range(6): o+=a*cv2.resize(r.random((2**(k+1)+2,)*2).astype(np.float32),(n,n),interpolation=cv2.INTER_CUBIC); a*=.6
    o=(o-o.min())/(o.max()-o.min()); y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j]; rr=np.sqrt(x*x+y*y); return np.clip(o*1.5-.35,0,1)*np.clip(1-rr,0,1)**.8
NUB=[_nube(i) for i in range(10)]
def nube(L,cx,cy,rx,ry,al,col,j,luz=1.):
    """suma una nube de polvo (lineal)"""
    if al<.004 or rx<2: return
    s=cv2.resize(NUB[j%10],(max(2,int(2*rx)),max(2,int(2*ry))),interpolation=cv2.INTER_LINEAR); x0,y0=int(cx-rx),int(cy-ry); a0,b0=max(0,x0),max(0,y0); a1,b1=min(W,x0+s.shape[1]),min(H,y0+s.shape[0])
    if a1<=a0 or b1<=b0: return
    m=(s[b0-y0:b1-y0,a0-x0:a1-x0]*al)[...,None]; L[b0:b1,a0:a1]=L[b0:b1,a0:a1]*(1-m)+np.array(col,np.float32)*luz*m
def limpia_alfa(c):
    """quita el grano de los bordes movidos (pocas muestras): mediana donde el alfa es intermedio"""
    a=c[...,3]; m=cv2.medianBlur(a,5); z=cv2.dilate(((a>.03)&(a<.97)).astype(np.uint8),np.ones((3,3)))>0
    if not z.any(): return c
    g=cv2.GaussianBlur(c,(0,0),1.6); ga=g[...,3]; u=g[...,:3]/np.maximum(ga,1e-3)[...,None]; am=np.where(z,.5*m+.5*ga,a); return np.dstack([np.where(z[...,None],u*am[...,None],c[...,:3]),am])
def mueve(E,dx,dy):
    if abs(dx)+abs(dy)<.05: return E
    return cv2.warpAffine(E,np.float32([[1,0,dx],[0,1,dy]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def codifica(nombre,n,cuadro,src,tiempos,wav):
    """cuadro(k)->(Y,U,V) uint16; src original; tiempos = instante del original de cada fotograma (para su Dolby Vision)"""
    from concurrent.futures import ThreadPoolExecutor; cv2.setNumThreads(1); os.makedirs('fin',exist_ok=True); v=f'fin/{nombre}.hevc'; dur=n/30; vbv=str(int(min(20,29*8/dur*.93-.4)*1000)); tag=['-color_primaries','bt2020','-color_trc','arib-std-b67','-colorspace','bt2020nc','-color_range','tv']
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p10le','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx265','-preset','medium','-crf','17','-pix_fmt','yuv420p10le','-profile:v','main10','-x265-params',f'colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:log-level=error:aud=1:bframes=0:vbv-maxrate={vbv}:vbv-bufsize={vbv}',*tag,'-f','hevc',v],stdin=subprocess.PIPE)
    with ThreadPoolExecutor(3) as ex:
        for i in range(0,n,6):
            for q in ex.map(cuadro,range(i,min(n,i+6))): p.stdin.write(b''.join(a.astype('<u2').tobytes() for a in q))
    p.stdin.close(); assert p.wait()==0
    F=dolby.Fuente(src,min(tiempos),max(tiempos)); dolby.inyectar(v,v+'.dv',[F.en(t) for t in tiempos]); f=f'fin/{nombre}.mp4'
    subprocess.run(['ffmpeg','-v','error','-y','-f','hevc','-r','30','-i',v+'.dv','-i',wav,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-tag:v','hvc1',*tag,'-t',f'{dur:.4f}',f],check=True); dolby.anadir_cajas(f,dolby.cajas_dovi(src)); os.remove(v); os.remove(v+'.dv'); print(f,round(dur,2),'s',round(os.path.getsize(f)/1e6,1),'MB')
