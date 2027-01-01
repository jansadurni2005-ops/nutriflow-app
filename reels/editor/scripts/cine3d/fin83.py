from acabado import *; from cam83 import *
NITS=480; z=np.load('sim83.npz'); q=z['q']; T0,TC,TBk,g1,g2=[int(a) for a in z['T']]; P=Placa('a83'); BG=np.load('a83/bg.npy').astype(np.float32); G=.31; BL='#FFFFFF'; AM='#FFD84A'
def dup(k): return None if k<7 else 16 if 12<=k<95 else 104 if 103<=k<111 else 122 if 120<=k<125 else k
def textos(k):
    t=k/30; tb=TBk/30; bs=[]
    if t<2.35: bs.append(([[('Más de 4 de cada 10','Black',74,AM)],[('maratonianos se estrellan','ExtraBold',62,BL)],[('contra esto','ExtraBold',62,BL)]],262,1,1))
    elif t<tb: bs.append(([[('No te fallan las piernas:','ExtraBold',62,BL)],[('se te acaba el glucógeno','ExtraBold',62,AM)]],300,1,pop(t,2.35)))
    elif t>tb+1.05:
        a=tb+1.05; bs.append(([[('El muro se rompe comiendo:','ExtraBold',56,BL)]],262,sale(t,a,.15),pop(t,a)))
        if t>a+.75: bs.append(([[('60-90 g de hidratos','Black',74,AM)],[('cada hora de maratón','ExtraBold',62,BL)]],338,sale(t,a+.75,.12),pop(t,a+.75)))
        if t>a+2.3: bs.append(([[('¿En qué km te chocaste tú?','ExtraBold',54,BL)]],524,sale(t,a+2.3,.2),1))
    return bs
def temblor(t):
    dx=dy=0.
    for g,a,c in ((TC,20,6),(g1,5,11),(g2,9,10),(TBk,17,4.5)):
        u=t-g/30
        if 0<=u<1.2: e=a*math.exp(-u*c); dx+=e*.5*math.sin(u*64+g); dy+=e*math.cos(u*58)
    return dx,dy
xi=-.43
def polvo(D,k):
    C=(.33,.285,.25)
    def una(x,y,zz,rx,ry,al,j,c=C):
        X,Y,d=px(x,y,zz); nube(D,X,Y,rx*F/d,ry*F/d,al,c,j)
    u=(k-TC)/30
    if 0<=u<2.2:
        for j in range(9): x=-1.9+j*.48; R=.25+.75*(1-math.exp(-3.5*u)); una(x+(x-.1)*.18*u,ZW-.25-.5*(1-math.exp(-3*u)),.10+R*.28+.10*u,R,R*.55,.55*math.exp(-1.9*u)*min(1,u*20+.3),j)
    for g,a in ((g1,.35),(g2,.55)):
        u=(k-g)/30
        if 0<=u<1.2:
            for j in range(4): R=(.15+.5*(1-math.exp(-4*u))); una(xi+(-.35,.3,-.1,.15)[j],ZW-.3,1.1+(.3,.1,-.4,.55)[j],R,R*.8,a*math.exp(-3*u)*min(1,u*20+.4),j+3)
    if k>=TBk:
        u=(SRC[k]-SRC[TBk])/30
        for j in range(14):
            r=np.random.default_rng(j+50); dx,dz=r.normal(0,.55),r.normal(0,.6); R=.3+(.9+.5*r.random())*(1-math.exp(-3.2*u)); una(xi+dx*(1+1.3*(1-math.exp(-3*u))),ZW-.1-r.uniform(0,1.0)*(1-math.exp(-3*u)),max(.15,1.1+dz-.35*u),R,R*.8,.34*math.exp(-1.15*u)*min(1,u*9+.25),j)
def placa(k):
    c=f'a83/out/c{k:04d}.png'; a=f'a83/out/a{k:04d}.png'; al=cv2.imread(a,0).astype(np.float32)/255 if os.path.exists(a) and SRC[k]<396 else np.zeros((H,W),np.float32)
    return (cv2.imread(c,-1).astype(np.float32)/65535+BG*(1-al[...,None]) if os.path.exists(c) and SRC[k]<396 else P.rgb(int(round(SRC[k])))),al
def compon(k,con_texto=True):
    t=k/30; E0,al=placa(k); L0=lin(E0); L=L0; j=dup(k); vis=al[...,None]
    if j is not None:
        s=exr(f'r/ws/{j:04d}.exr'); quieto=j in (16,104,122); o=limpia_alfa(exr(f'r/{"wq" if quieto else "wo"}/{j:04d}.exr')); sh=np.clip(cv2.GaussianBlur(s[...,3],(0,0),1.5),0,1)[...,None]; ja=al[...,None]; o[...,:3]=o[...,:3]*.86+o[...,:3].mean(-1,keepdims=True)*.14; bs_=base(k,j)
        if bs_: o=o*(1-bs_[0][...,None])
        if quieto: mi=exr(f'r/wm/{min(k,62) if k<95 else k:04d}.exr'); o=mi+o*(1-np.clip(mi[...,3:],0,1))
        if bs_: zo=((yy>YBASE-32)&(yy<YBASE+14))[...,None]*bs_[2][None,:,None]; sh=np.where(zo>.01,sh*(1-zo)+zo*np.minimum(sh,.5),sh); sh=1-(1-sh)*(1-np.clip(bs_[1],0,1)[...,None])
        L=L0*(1-sh*(1-ja*(k>=TBk))); L=sobre(L,o,G,(.95,1.,1.10)); vis=ja*(1-np.clip(o[...,3:],0,1))*(k>=TBk+6)
    D=L.copy(); polvo(D,k); D=D*(1-vis)+L*vis; dif=np.abs(D-L0).max(-1); toca=cv2.dilate((dif>4e-4).astype(np.uint8),np.ones((3,3)))[...,None]; E=np.where(toca>0,hlg(D),E0); d=temblor(t); E=mueve(E,*d); cj=None
    if con_texto: E,cj=pon_texto(E,textos(k),NITS,.5)
    return E,cj,d
_z=q[40,:,2]; R0=np.where(_z<_z.min()+.02)[0]; Bd=.146; YB=YBASE=1471.
_r=np.random.default_rng(3); _n=cv2.GaussianBlur(_r.random((1,W)).astype(np.float32),(0,0),9)[0]; _n=(_n-_n.min())/(_n.max()-_n.min()); _m=cv2.GaussianBlur(_r.random((1,W)).astype(np.float32),(0,0),2.6)[0]; _m=(_m-_m.min())/(_m.max()-_m.min()); HOJ=3+13*_n+9*_m   # altura en px de la hojarasca que tapa la base
yy=np.arange(H,dtype=np.float32)[:,None]
def base(k,j):
    """columnas donde la primera hilada sigue en su sitio: hojarasca por delante y sombra de contacto"""
    if k<11: return None
    ok=np.zeros(W,np.float32); Q=q[j]; yf=ZW
    for b in R0:
        if np.linalg.norm(Q[b,:3]-q[40,b,:3])<.08:
            x0=px(Q[b,0]-Bd-.012,yf,.03)[0]; x1=px(Q[b,0]+Bd+.012,yf,.03)[0]; ok[max(0,int(x0)):max(0,int(x1)+1)]=1
    if k>=TBk:   # no recortar ladrillos sueltos que pasan por delante
        for b in np.where(np.linalg.norm(Q[:,:3]-q[40,:,:3],axis=1)>=.08)[0]:
            X,Y,d=px(*[float(a) for a in Q[b,:3]]); r=.16*F/d
            if d<ZW+.25 and abs(Y-YB)<r+40: ok[max(0,int(X-r)):max(0,int(X+r))]=0
    ok=cv2.GaussianBlur(ok[None],(0,0),3)[0]; hoja=np.clip((yy-(YBASE-HOJ[None]))/3+.5,0,1)*(yy<YBASE+3); d=yy-YBASE; som=np.where(d>-32,np.exp(-np.maximum(d,0)/46.)*.50+np.exp(-np.abs(d+HOJ[None])/5.)*.28,0); return hoja*ok[None],som*ok[None],ok
def cuadro(k): return rgb2yuv(compon(k)[0])
if __name__=='__main__':
    if sys.argv[1]=='ver':
        o=[]
        for k in map(int,sys.argv[2:]):
            E,cj,_=compon(k); o.append((np.clip(E,0,1)*255).astype(np.uint8)[...,::-1]); print(k,[[int(a) for a in c] for c in cj or []])
        cv2.imwrite('v.jpg',np.hstack(o),[1,92])
    else: codifica('B318-el-muro-del-km-30',NF,cuadro,'/tmp/claude-0/s/068651428803/scratchpad/raw/1iLeHd4ULZS5eVNpB_jx8G3-elDuyqMk0__IMG_2846.MOV',[float(x)/30 for x in SRC],'son83.wav')
