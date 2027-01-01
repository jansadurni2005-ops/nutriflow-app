from acabado import *; from cam22 import *; from cam22t import *
P=Placa('a22'); G=.31; BL='#FFFFFF'; AM='#FFD84A'; TI=KI/30; NITS=560; w_=z_['w']
def textos(k):
    t=k/30; bs=[]
    if t<2.5: bs.append(([[('Todo el hidrato que cabe','ExtraBold',62,BL)],[('en tu cuerpo, en golosinas','ExtraBold',62,BL)]],266,1 if t<2.35 else 1-(t-2.35)/.15,1))
    a=TI+.30
    if t>=a:
        bs.append(([[('85','Black',190,AM),(' nubes','ExtraBold',100,BL)]],240,1,pop(t,a,.2)))
        if t>=a+.55: bs.append(([[('= 500 g: tu depósito lleno','ExtraBold',54,BL)]],478,sale(t,a+.55,.12),pop(t,a+.55)))
        if t>=a+1.75: bs.append(([[('Por eso se come corriendo','ExtraBold',58,AM)]],552,sale(t,a+1.75,.12),pop(t,a+1.75)))
    return bs
def temblor(t):
    u=t-TI-.14
    if not 0<=u<.9: return 0.,0.
    e=15*math.exp(-u*5.5); return e*.45*math.sin(u*55),e*math.cos(u*47)
YY,XX=np.mgrid[0:H,0:W].astype(np.float32)
def rodante(c,src):
    """el móvil lee la imagen fila a fila: inclina el 3D igual que el plano"""
    w=w_[int(np.clip(round(src)-A0,0,len(w_)-1))]; s=(YY/H-.5)*TAU; X=(XX-540)/F; Y=(YY-960)/F; cx=w[1]*1-w[2]*Y; cy=w[2]*X-w[0]*1; cz=w[0]*Y-w[1]*X; zz=1-s*cz; u=F*(X-s*cx)/zz+540; v=F*(Y-s*cy)/zz+960; return cv2.remap(c,u.astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def sombra(k,x):
    s=exr(f'r/ns/{k:04d}.exr')[...,3]; f=f'r/ns2/{k:04d}.exr'
    if os.path.exists(f):
        u=px(np.array([[-.62,2.95,0],[-.1,2.95,0],[-.1,4.3,0],[-.62,4.3,0]]),min(x,270.))[:,:2]; m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(u).astype(np.int32)],255); m=cv2.GaussianBlur(cv2.dilate(m,np.ones((13,13))),(0,0),2.5).astype(np.float32)/255; s=s*(1-m)+exr(f)[...,3]*m
    return s[...,None]
def compon(k,con_texto=True):
    x=SRC[k]; i=int(min(270,round(x))); E0=P.rgb(i); m=mate(x).astype(np.float32)[...,None]/255
    if abs(x-i)>1e-6: E0=cv2.warpPerspective(E0,Hom(i,x),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    E=E0; f=f'r/no2/{k:04d}.exr' if k>=165 else f'r/no/{k:04d}.exr'
    if k>=45:
        L0=lin(E0); s=np.clip(cv2.GaussianBlur(rodante(exr(f'r/ns/{k:04d}.exr'),x)[...,3:],(0,0),1.5),0,1)[...,None]; o=rodante(limpia_alfa(exr(f)),x); L=sobre(L0*(1-np.minimum(s*1.12,.95)*(1-m)),o,G,(1,1,1)); u=k/30-TI-.16
        if 0<=u<1.6:   # azúcar en polvo que salta con el golpe
            J=px(np.array([[-1.45,6.1,.5]]),x)[0]
            for j in range(9): r=np.random.default_rng(j+9); R=.25+1.05*(1-math.exp(-3*u))*r.uniform(.7,1.2); q=px(np.array([[-1.45+r.normal(0,.45)*(1+2*u),5.9-r.uniform(0,.9),.55+r.uniform(0,.8)*(1-math.exp(-3*u))]]),x)[0]; nube(L,q[0],q[1],R*F/q[2],R*.8*F/q[2],.26*math.exp(-2.3*u)*min(1,u*14),(.34,.34,.37),j)
        dif=np.abs(L-L0).max(-1); toca=cv2.dilate((dif>4e-4).astype(np.uint8),np.ones((3,3)))[...,None]; E=np.where(toca>0,hlg(L),E0)
    d=temblor(k/30); E=mueve(E,*d); cj=None
    if con_texto: E,cj=pon_texto(E,textos(k),NITS)
    return E,cj,d
def cuadro(k): return rgb2yuv(compon(k)[0])
if __name__=='__main__':
    if sys.argv[1]=='ver':
        o=[]
        for k in map(int,sys.argv[2:]):
            E,cj,_=compon(k); o.append((np.clip(E,0,1)*255).astype(np.uint8)[...,::-1]); print(k,[[int(a) for a in c] for c in cj or []])
        cv2.imwrite('v.jpg',np.hstack(o),[1,92])
    else:
        R='/tmp/claude-0/s/068651428803/scratchpad/raw/18beX5o5Rq2f1nTE-FymdZAOkQ4LqImep__IMG_3165.MOV'; pts=[float(a) for a in open('a22/pts.txt')]; n=int(sys.argv[2]) if len(sys.argv)>2 else NF; codifica('B319-todo-el-hidrato-en-golosinas'+('-prueba' if n<NF else ''),n,cuadro,R,[pts[int(min(270,round(x)))] for x in SRC[:n]],'son22.wav')
