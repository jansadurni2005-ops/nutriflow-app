"""monta.py REEL ver k k k…  |  monta.py REEL final : plano intacto + 3D + polvo + Jan delante + texto + sonido -> HEVC HLG + Dolby Vision"""
import sys,os,math,subprocess; from acabado import *; import guiones20 as Gg; from nucleo import *; from base20 import rampa; import re
def lineas(txt,tam,peso,maxw=800,col='#FFFFFF',am='#FFD84A'):
    o=[]
    for l in txt.split('|'):
        tr=[(q,i%2) for i,q in enumerate(l.split('*')) if q]; w=sum(ancho(q,peso,tam) for q,_ in tr); z=int(tam*min(1,maxw/w)); o.append([(q,peso,z,am if a else col) for q,a in tr])
    return o
def intermedio(R,k):
    """fotograma intermedio calculado por inter.py (cámara lenta sin repetir fotogramas)"""
    f=f'm/i_{R.clip}/{k:04d}'; return f if hasattr(R,'frac') and os.path.exists(f+'.npz') else None
def con_inter(R,k,yuv):
    f=intermedio(R,k)
    if not f: return yuv
    z=np.load(f+'.npz'); return z['y'],z['u'],z['v']
class Montaje:
    def __init__(s,rid):
        s.rid=rid; s.R=R=Gg.carga(rid); s.NF=R.NF; s.g=sorted(R.golpes(),key=lambda q:q['t']); mg=1+2*R.margen; s.mg=mg; s.cache={}; s.ds=0.; s.nit=s.nitidez() if hasattr(R,'dibuja') and not isinstance(R,Gg.Discos) and R.clip!='c080' else None
    def nitidez(s):
        """desenfoque (px) del plano real en cada fotograma, para que el 3D se difumine igual cuando la cámara se mueve"""
        R=s.R; f=f'pts/N_{R.clip}_{R.I[0]}_{R.I[-1]}_{len(R.I)}.npy'
        if os.path.exists(f): return np.load(f)
        D={i:cv2.Laplacian(y.astype(np.float32),cv2.CV_32F).std() for i,y,u,v in lee(R.clip,sorted(set(map(int,R.I))),(540,960))}; v=np.array([D[int(i)] for i in R.I]); ref=np.array([np.percentile(v[max(0,k-45):k+46],80) for k in range(len(v))]); q=np.clip(ref/np.maximum(v,1e-3)-1.12,0,2.5)*5.; np.save(f,q); return q
    def textos(s,k):
        t=k/30; bs=[]
        for q in s.R.TX:
            t0,t1,txt,y,tam=q[:5]; peso=q[5] if len(q)>5 else 'ExtraBold'
            if not t0<=t<t1: continue
            tt=txt(t) if callable(txt) else txt; 
            if not tt: continue
            tp=q[6](t) if len(q)>6 and callable(q[6]) else t0; cxx,mw=(q[7],q[8]) if len(q)>8 else (540,800); bs.append((lineas(tt,tam,peso,mw),y,1. if t0<=0 else sale(t,t0,.10),pop(t,tp) if tp>0 or t0>0 else 1.,cxx))
        return [b for b in bs if b[2]>.02]
    def temblor(s,t):
        dx=dy=0.
        for j,q in enumerate(s.g):
            u=t-q['t']
            if 0<=u<.55: a=q.get('f',1.)*10*math.exp(-u*9); dx+=a*.5*math.sin(u*70+j); dy+=a*math.cos(u*62)
        return dx,dy
    def cg(s,k,cp):
        if hasattr(s.R,'dibuja'):
            s.ds=float(s.nit[k]) if s.nit is not None else 0.
            Tk=s.R.T[k] if s.R.T is not None else np.eye(3); mv=s.R.mueve(k/30); n=max(1,min(7,int(mv/7)+1)) if mv>1.5 else 1; o=None
            for j in range(n):
                q=s.pinta((k+(j-(n-1)/2)/max(n,1)*.5)/30,cp,Tk)
                if q is not None: o=q/n if o is None else o+q/n
            return o
        f=f'r/{s.rid}/{cp}/{k:04d}.exr'
        if not os.path.exists(f):
            if os.path.exists(f[:-4]+'.npy'): return None
            return None if not s.estricto else (_ for _ in ()).throw(FileNotFoundError(f))
        ch=OpenEXR.File(f).channels(); a=ch['RGBA'].pixels if 'RGBA' in ch else np.stack([ch[c].pixels for c in 'RGBA'],-1); a=np.asarray(a,np.float32); h,w=a.shape[:2]; e=W*s.mg/w; M=np.array([[e,0,-W*(s.mg-1)/2+(e-1)/2],[0,e,-H*(s.mg-1)/2+(e-1)/2],[0,0,1]]); 
        if s.R.T is not None: M=s.R.T[k]@M
        ys=np.where(a[...,3].max(1)>.002)[0]
        if not len(ys): return None
        o=cv2.warpPerspective(a,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT); o[...,3]=np.clip(o[...,3],0,1); return np.maximum(o,0)
    estricto=True
    def pz(s,n,i,c):
        q=(n,i,c)
        if q not in s.cache:
            f=f'r/{s.rid}/p/{n}_{i:02d}_{c}.npz'; 
            if not os.path.exists(f): s.cache[q]=None
            else: z=np.load(f); s.cache[q]=(z['a'].astype(np.float32),float(z['ax']),float(z['ay']),float(z['esc']))
        return s.cache[q]
    def pinta(s,t,capa,Tk):
        """capa RGBA premultiplicada (lineal 709) con todas las piezas en el instante t (continuo)"""
        R=s.R; C=np.zeros((H,W,3),np.float32); A=np.zeros((H,W),np.float32); usa=False
        for d in R.dibuja(t):
            if d.get('capa','tras')!=capa: continue
            n,i=d['n'],int(d.get('i',0)); ax,ay=d['a']; z=d.get('z',0.); g=d.get('s',1.)
            for c in ('s','o'):
                P=s.pz(n,0 if c=='s' else i,c)
                if P is None or (c=='s' and d.get('som',1.)<=0): continue
                a,px_,py_,es=P; k=g/es; sx,sy=(d.get('sx',1.),d.get('sy',1.)) if c=='o' else (1+.25*z,1+.25*z); ro=d.get('rot',0.) if c=='o' else 0.; sh=d.get('sh',0.) if c=='o' else 0.; tx,ty=(ax+d.get('dx',0.),ay-d.get('alt',0.)) if c=='o' else d.get('as',(ax,ay)); cr,sr=math.cos(ro),math.sin(ro)
                B=np.array([[cr,-sr],[sr,cr]])@np.array([[k*sx,sh*k],[0,k*sy]]); M=np.eye(3); M[:2,:2]=B; M[:2,2]=np.array([tx,ty])-B@np.array([px_,py_]); 
                if 'gira' in d and c=='o': an_,cy_,hc=d['gira']; qx,qy=px_,py_-hc*es; c_,s_=math.cos(an_),math.sin(an_); E_=np.array([[c_,-s_*cy_],[s_/cy_,c_]]); M=M@np.array([[1,0,qx],[0,1,qy],[0,0,1.]])@np.vstack([np.c_[E_,[0,0]],[0,0,1]])@np.array([[1,0,-qx],[0,1,-qy],[0,0,1.]])
                M=Tk@M if 'M' not in d else d['M'](a,es); h_,w_=a.shape[:2]; e=M@np.array([[0,w_,w_,0],[0,0,h_,h_],[1,1,1,1.]]); e=e[:2]/e[2]; x0,x1=max(0,int(e[0].min())-1),min(W,int(e[0].max())+2); y0,y1=max(0,int(e[1].min())-1),min(H,int(e[1].max())+2)
                if x1-x0<2 or y1-y0<2: continue
                M=np.array([[1,0,-x0],[0,1,-y0],[0,0,1.]])@M; src=a
                if 'mas' in d and c=='o': src=d['mas'](a,px_,py_,es)
                ch=(abs(k)*min(sx,sy)); 
                if ch<.6: f=max(1,int(round(1/ch*.8))); src=cv2.blur(src,(f,f))
                b=cv2.warpPerspective(src,M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); db=max(d.get('des',0.),s.ds if c=='o' else 0.)
                if db>.6: b=cv2.GaussianBlur(b,(0,0),db)
                q=(slice(y0,y1),slice(x0,x1)); usa=True
                if c=='s': al=np.clip(b,0,1)*d.get('som',1.)*math.exp(-1.3*z); C[q]*=(1-al)[...,None]; A[q]=A[q]*(1-al)+al
                else: al=np.clip(b[...,3],0,1); pe=d.get('peso',1.); al=al*pe; C[q]=C[q]*(1-al)[...,None]+b[...,:3]*d.get('luz',1.)*pe; A[q]=A[q]*(1-al)+al
        return np.dstack([C,A]) if usa else None
    def mate(s,k):
        m=cv2.imread(intermedio(s.R,k)+'.png',0) if s.R.mat_jan and intermedio(s.R,k) else cv2.imread(f'm/{s.R.clip}/{s.R.I[k]:05d}.png',0) if s.R.mat_jan else None
        if m is None: return np.zeros((H,W,1),np.float32)
        if m.shape[1]!=W: m=cv2.resize(m,(W,H),interpolation=cv2.INTER_CUBIC)
        return m[...,None].astype(np.float32)/255
    def compon(s,k,yuv,con_texto=True):
        R=s.R; t=k/30; y,u,v=con_inter(R,k,yuv); E0=yuv2rgb(y,u,v); L0=lin(E0); al=s.mate(k); al=R.corrige(k,al,E0) if hasattr(R,'corrige') else al; L=L0.copy(); tin=getattr(R,'tinte',(1,.97,.94))
        o=s.cg(k,R.capas[0])
        if o is not None: L=sobre(L,o,R.G,tin)
        if hasattr(R,'vara'): v_,so_=R.vara(k,'tras'); L=L*(1-so_); L=L*(1-v_)+L0*v_
        if hasattr(R,'pega'): L=R.pega(k,L,s)
        for j,q in enumerate(s.g):
            if not q.get('polvo'): continue
            w=t-q['t']
            if not 0<=w<1.6: continue
            X,Y,Z=q['p']; cx,cy,d=R.px(X,Y,Z,k) if R.T is None else R.px(X,Y,Z)
            if R.T is not None: h=R.T[k]@np.array([cx,cy,1.]); cx,cy=h[0]/h[2],h[1]/h[2]
            a=q['polvo']; Rr=(.35+1.5*(1-math.exp(-3.2*w)))*R.F/d*q.get('r',1.); al2=.30*a*math.exp(-2.4*w)*min(1,w*14)
            for e,(ox,oy,r) in enumerate(((-.6,-.05,.75),(.6,-.05,.75),(0,-.10,1.))): nube(L,cx+ox*Rr,cy+oy*Rr-Rr*.10*w,Rr*r,Rr*r*.5,al2,q.get('col',R.polvo_col),j*3+e)
        L=L*(1-al)+L0*al
        if len(R.capas)>1:
            o=s.cg(k,R.capas[1])
            if o is not None: L=sobre(L,o,R.G,tin)
            if hasattr(R,'vara'): v_,so_=R.vara(k,'del'); L=L*(1-so_*o[...,3:]) if o is not None else L; L=L*(1-v_)+L0*v_
        toca=cv2.dilate((np.abs(L-L0).max(-1)>4e-4).astype(np.uint8),np.ones((3,3)))[...,None]; ry=np.where(toca.any((1,2)))[0]; E=E0.copy();
        if len(ry): z_=slice(ry[0],ry[-1]+1); E[z_]=np.where(toca[z_]>0,hlg(L[z_]),E0[z_])
        dx,dy=s.temblor(t); E=mueve(E,dx,dy); cj=None
        if con_texto:
            B=E; bs=s.textos(k); E,cj=pon_texto(B,bs,R.nits,R.halo) if bs else (B,None)
            if cj and getattr(R,'jan_delante_texto',True) and al[:int(max(c[3] for c in cj))].any(): ja=mueve(np.repeat(al,3,2),dx,dy); E=E*(1-ja)+B*ja
        return E,cj
def lector(c,I):
    """fotogramas de salida en orden (k, yuv)"""
    it=lee(c,sorted(set(map(int,I)))); act=None; 
    if all(a<=b for a,b in zip(I,I[1:])):
        for k,i in enumerate(I):
            while act is None or act[0]<i: n=next(it); act=(n[0],tuple(a.copy() for a in n[1:]))
            yield k,act[1]
    else:
        D={n[0]:tuple(a.copy() for a in n[1:]) for n in it}
        for k,i in enumerate(I): yield k,D[int(i)]
def aac(wav):
    """AAC sin pasarse de pico: baja el limitador hasta que el pico real queda por debajo de -1"""
    o=wav[:-4]+'.m4a'
    med=lambda f: (lambda r: (float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+)',r)[-1])))(subprocess.run(['ffmpeg','-hide_banner','-nostdin','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr); g=0.; l=.9
    for _ in range(7):
        subprocess.run(['ffmpeg','-v','error','-nostdin','-y','-i',wav,'-af',f'aresample=192000,volume={g:.2f}dB,alimiter=limit={l:.3f}:attack=1:release=50:level=disabled,aresample=48000','-c:a','aac','-b:a','256k',o],check=True); lu,pk=med(o)
        if pk<=-1. and lu>=-15.2: break
        if pk>-1.: l*=10**((-1.3-pk)/20)
        if lu<-15.: g+=min(2.5,-14.6-lu)
    print('aac',round(g,1),round(l,2),pk,lu); return o
def final(rid):
    from concurrent.futures import ThreadPoolExecutor; cv2.setNumThreads(1); s=Montaje(rid); R=s.R; n=s.NF; os.makedirs('fin',exist_ok=True); nom=R.nombre; v=f'fin/{rid}.hevc'; dur=n/30; vbv=str(int(min(20,28*8/dur*.93-.4)*1000)); tag=['-color_primaries','bt2020','-color_trc','arib-std-b67','-colorspace','bt2020nc','-color_range','tv']
    import sonido; M=sonido.Mezcla(dur,int(rid[1:])); R.sonido(M); wav=f'fin/{rid}.wav'; M.fin(wav)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p10le','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx265','-preset','fast','-crf','17','-pix_fmt','yuv420p10le','-profile:v','main10','-x265-params',f'colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:log-level=error:aud=1:bframes=0:vbv-maxrate={vbv}:vbv-bufsize={vbv}',*tag,'-f','hevc',v],stdin=subprocess.PIPE); f=lambda a: rgb2yuv(s.compon(*a)[0])
    with ThreadPoolExecutor(3) as ex:
        lote=[]
        def suelta():
            for q in ex.map(f,lote): p.stdin.write(b''.join(a.astype('<u2').tobytes() for a in q))
            lote.clear()
        for it in lector(R.clip,R.I):
            lote.append(it)
            if len(lote)==6: suelta()
        suelta()
    p.stdin.close(); assert p.wait()==0; src=ruta(R.clip); T=pts(R.clip); ti=[float(T[i]) for i in R.I]; Fd=dolby.Fuente(src,min(ti),max(ti)); dolby.inyectar(v,v+'.dv',[Fd.en(t) for t in ti]); out=f'fin/{rid}-{nom}.mp4'
    subprocess.run(['ffmpeg','-v','error','-y','-f','hevc','-r','30','-i',v+'.dv','-i',aac(wav),'-map','0:v','-map','1:a','-c:v','copy','-c:a','copy','-tag:v','hvc1',*tag,'-t',f'{dur:.4f}',out],check=True); dolby.anadir_cajas(out,dolby.cajas_dovi(src)); os.remove(v); os.remove(v+'.dv'); print(out,round(dur,2),'s',round(os.path.getsize(out)/1e6,1),'MB',flush=True)
if __name__=='__main__':
    rid=sys.argv[1]
    if sys.argv[2]=='final': final(rid)
    else:
        s=Montaje(rid); s.estricto=False; ks=[min(s.NF-1,int(k)) for k in sys.argv[3:]]; o=[]; D=dict((i,(y.copy(),u.copy(),v.copy())) for i,y,u,v in lee(s.R.clip,sorted({int(s.R.I[k]) for k in ks})))
        for k in ks: E,cj=s.compon(k,D[int(s.R.I[k])]); im=(np.clip(E,0,1)*255).astype(np.uint8)[...,::-1].copy(); z=int(os.environ.get('Z','432')); im=cv2.resize(im,(z,z*16//9),interpolation=cv2.INTER_AREA); cv2.putText(im,f'{k}',(6,z*16//9-8),0,.7,(0,0,255),2); o.append(im)
        cv2.imwrite(f'hojas/v_{rid}.jpg',np.hstack(o),[1,90]); print(rid,s.NF,'fot',round(s.NF/30,2),'s')
