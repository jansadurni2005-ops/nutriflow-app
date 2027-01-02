from acabado import *; from camara import *
z=np.load('sim24.npz'); SRC=z['SRC']; NF=len(SRC); P=Placa('a24'); IMP=sorted(json.load(open('imp24.json')),key=lambda q:q['t']); TI=np.array([q['t'] for q in IMP]); Hs=np.load('a24/Hs.npy'); G=.62
BL='#FFFFFF'; AM='#FFD84A'; KMn=105/65
def km(t): return float(np.interp(t,[0,*TI],[0,*(KMn*np.arange(1,27))]))
def textos(k):
    t=k/30; n=int((TI<=t).sum()); bs=[]
    if t<9.35:
        bs.append(([[('Lo que gasta tu cuerpo','ExtraBold',64,BL)],[('en un maratón, en plátanos','ExtraBold',64,BL)]],272,1,1))
        u=TI[n-1] if n else -9; bs.append(([[(str(n),'Black',150,AM),(' plátanos' if n!=1 else ' plátano','ExtraBold',78,BL)]],452,1,pop(t,u))); bs.append(([[(f'km {int(km(t))}','SemiBold',56,BL)]],622,1,1))
    else:
        bs.append(([[('Un maratón = ','ExtraBold',66,BL),('26 plátanos','Black',66,AM)]],290,1,pop(t,9.35)))
        if t>10.05: bs.append(([[('Los tuyos: tu peso × 0,4','ExtraBold',64,BL)]],404,sale(t,10.05,.12),pop(t,10.05)))
        if t>10.75: bs.append(([[('¿Cuántos te salen?','ExtraBold',64,BL)]],490,sale(t,10.75,.12),pop(t,10.75)))
    bs.append(([[('corredor de 65 kg · 1 plátano mediano = 105 kcal','SemiBold',36,'#FFFFFF')]],704 if t<9.35 else 612,.95,1)); return bs
def temblor(t):
    dx=dy=0.
    for j,q in enumerate(IMP):
        u=t-q['t']
        if 0<=u<.5: d=math.hypot(*q['p'][:2]); a=min(9,55/d)*(1.9 if j==25 else 1)*math.exp(-u*9); dx+=a*.5*math.sin(u*70+j); dy+=a*math.cos(u*62)
    return dx,dy
def proy(p,i):
    X,Y,_=px(*p) if len(px(*p))==3 else (*px(*p),1); h=Hs[i]@np.array([X,Y,1.]); return h[0]/h[2],h[1]/h[2],float(np.hypot(p[0],p[1]))
def compon(k,con_texto=True):
    t=k/30; i=int(round(SRC[k])); y,u,v=P.yuv(i); E0=yuv2rgb(y,u,v); L0=lin(E0); m=cv2.imread(f'a24/m{i:04d}.png',0); al=np.zeros((H,W,1),np.float32) if m is None else m[...,None].astype(np.float32)/255
    s=exr(f'r/s/{k:04d}.exr'); o=limpia_alfa(exr(f'r/o7/{k:04d}.exr')); sh=np.clip(cv2.GaussianBlur(s[...,3],(0,0),1.5),0,1); L=L0*(1-sh[...,None]); L=sobre(L,o,G)
    D=L.copy()
    for j,q in enumerate(IMP):
        w=(i-q['src'])/60
        if not 0<=w<2.6: continue
        cx,cy,d=proy(q['p'],i); R=(.5+2.0*(1-math.exp(-3.2*w)))*F/d; a=.24*math.exp(-1.7*w)*min(1,w*14)
        for e,(ox,oy,r) in enumerate(((-.6,-.05,.75),(.6,-.05,.75),(0,-.10,1.))): nube(D,cx+ox*R,cy+oy*R-R*.10*w,R*r,R*r*.55,a,(.20,.19,.17),j*3+e)
    L=D; L=L*(1-al)+L0*al; dif=np.abs(L-L0).max(-1); toca=cv2.dilate((dif>4e-4).astype(np.uint8),np.ones((3,3)))[...,None]; E=np.where(toca>0,hlg(L),E0)
    dx,dy=temblor(t); E=mueve(E,dx,dy); cj=None
    if con_texto:
        B=E; E,cj=pon_texto(B,textos(k),440,.62)
        if al[:780].any(): ja=mueve(np.repeat(al,3,2),dx,dy); E=E*(1-ja)+B*ja
    return E,cj,(dx,dy)
def cuadro(k): return rgb2yuv(compon(k)[0])
if __name__=='__main__':
    if sys.argv[1]=='ver':
        o=[]
        for k in map(int,sys.argv[2:]):
            if not (os.path.exists(f'r/o7/{k:04d}.exr') and os.path.exists(f'r/s/{k:04d}.exr')): print('falta',k); continue
            E,cj,_=compon(k); o.append((np.clip(E,0,1)*255).astype(np.uint8)[...,::-1]); print(k,[[int(a) for a in c] for c in cj])
        cv2.imwrite('v.jpg',np.hstack(o),[1,92])
    else: codifica('B317-un-maraton-en-platanos',NF,cuadro,'/tmp/claude-0/s/068651428803/scratchpad/raw/1DDNGCC3hOqJCsq2pQezo9ZK9oTllIIdc__IMG_2854.MOV',[float(x)/60 for x in SRC],'son24.wav')
