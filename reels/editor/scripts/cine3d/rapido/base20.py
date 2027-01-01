"""Base común de los 20 reels: cámara, seguimiento, texto y definición."""
import numpy as np, math, os, cv2
from nucleo import indices,pts,lee,y2r,ruta,W,H
CX,CY=540.,960.; HP=1.85
def rampa(t,a,b): u=min(1,max(0,(t-a)/(b-a))); return u*u*(3-2*u)
def quat(ax,an): ax=np.asarray(ax,float); ax/=np.linalg.norm(ax); return np.r_[math.cos(an/2),ax*math.sin(an/2)]
def qm(a,b): w,x,y,z=a; W_,X,Y,Z=b; return np.array([w*W_-x*X-y*Y-z*Z,w*X+x*W_+y*Z-z*Y,w*Y-x*Z+y*W_+z*X,w*Z+x*Y-y*X+z*W_])
Q0=np.array([1.,0,0,0])
def cae(t,t0,z0,z1=0.,e=.32,g=9.81):
    """altura de algo que se suelta en t0 desde z0 y rebota (e) en z1; devuelve z y tiempos de golpe"""
    T=math.sqrt(2*(z0-z1)/g); G=[t0+T]; v=g*T*e
    while v>.35 and len(G)<5: G.append(G[-1]+2*v/g); v*=e
    if t<t0: return z0,G
    if t<G[0]: return z0-.5*g*(t-t0)**2,G
    v=g*T*e
    for a,b in zip(G,G[1:]):
        if t<b: u=t-a; return z1+v*u-.5*g*u*u,G
        v*=e
    return z1,G
def silueta(c,I):
    """por fotograma: y cabeza, y pies, x centro (suavizados) a partir de la silueta; coordenadas 1080x1920"""
    from scipy.signal import savgol_filter; from scipy.ndimage import maximum_filter1d
    A=[]
    for i in I:
        m=cv2.imread(f'm/{c}/{i:05d}.png',0); s=1080/m.shape[1]; b=(m>128).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(b); 
        if n<2: A.append([np.nan]*3); continue
        j=1+st[1:,4].argmax(); x,y,w,h,a=st[j]; yy=np.where(l==j); A.append([y*s,(y+h)*s,np.median(yy[1])*s])
    A=np.array(A); k=np.arange(len(A))
    for c_ in range(3): ok=~np.isnan(A[:,c_]); A[:,c_]=np.interp(k,k[ok],A[ok,c_])
    w=min(31,len(A)-(1-len(A)%2)); pies=maximum_filter1d(A[:,1],15); f=lambda a,p=2: savgol_filter(a,w,p); return f(A[:,0]),f(pies),f(A[:,2]),A
def fija(c,I,pan=False,ref=0,esc=.5):
    """matriz 3x3 fotograma de referencia -> fotograma k, con puntos del fondo (sin Jan)"""
    f=f'pts/T_{c}_{I[0]}_{I[-1]}_{len(I)}_{ref}.npy'
    if os.path.exists(f): return np.load(f)
    w,h=int(W*esc),int(H*esc); G={i:y for i,y,_,_ in ((i,(np.clip(y.astype(np.float32)-64,0,876)/876*255).astype(np.uint8).copy(),0,0) for i,y,_,_ in lee(c,sorted(set(map(int,I))),(w,h)))}
    def mas(i):
        m=cv2.imread(f'm/{c}/{i:05d}.png',0); 
        if m is None: return np.full((h,w),255,np.uint8)
        return cv2.erode((cv2.resize(m,(w,h))<20).astype(np.uint8)*255,np.ones((15,15)))
    U=sorted(G); P={U[0]:np.eye(3)}; 
    for a,b in zip(U,U[1:]):
        p=cv2.goodFeaturesToTrack(G[a],700,.01,9,mask=mas(a)); q,s,_=cv2.calcOpticalFlowPyrLK(G[a],G[b],p,None,winSize=(25,25),maxLevel=4); r,s2,_=cv2.calcOpticalFlowPyrLK(G[b],G[a],q,None,winSize=(25,25),maxLevel=4); ok=(s[:,0]==1)&(s2[:,0]==1)&(np.abs(r-p).max((1,2))<.6); p,q=p[ok],q[ok]
        M=cv2.findHomography(p,q,cv2.RANSAC,1.5)[0] if pan else np.vstack([cv2.estimateAffinePartial2D(p,q,ransacReprojThreshold=1.)[0],[0,0,1]]); P[b]=M@P[a]
    R=np.linalg.inv(P[int(I[ref])]); a0=G[int(I[ref])]; p0=cv2.goodFeaturesToTrack(a0,900,.01,9,mask=mas(int(I[ref]))); Z=[]
    for b in U:   # ajuste directo contra la referencia para quitar deriva
        M=P[b]@R; M/=M[2,2]; g=cv2.perspectiveTransform(p0,M).astype(np.float32); ok=(g[:,0,0]>10)&(g[:,0,0]<w-10)&(g[:,0,1]>10)&(g[:,0,1]<h-10)
        if ok.sum()>40:
            q,s,_=cv2.calcOpticalFlowPyrLK(a0,G[b],p0[ok],g[ok].copy(),winSize=(25,25),maxLevel=2,flags=cv2.OPTFLOW_USE_INITIAL_FLOW); s=(s[:,0]==1)&(np.abs(q-g[ok]).max((1,2))<8)
            if s.sum()>40:
                N=cv2.findHomography(p0[ok][s],q[s],cv2.RANSAC,1.5)[0] if pan else cv2.estimateAffinePartial2D(p0[ok][s],q[s],ransacReprojThreshold=1.)[0]
                if N is not None: M=N if pan else np.vstack([N,[0,0,1]])
        Z.append(M)
    S=np.diag([1/esc,1/esc,1.]); D=dict(zip(U,Z)); T=np.stack([S@D[int(i)]@np.linalg.inv(S) for i in I]); T/=T[:,2:,2:]
    if len(U)>12:
        from scipy.signal import savgol_filter; T=savgol_filter(T,5,2,axis=0)
    np.save(f,T); return T
class Reel:
    F=1480.; HC=1.3; HY=960.; G=.62; margen=.05; luz='noche'; spp=8; ancho=648; suelo=True; capas=('tras',); nits=440; halo=.5; fin_y=None; mat_jan=True; polvo_col=(.20,.17,.14)
    def __init__(s): s.I=indices(s.clip,*s.tramo); s.NF=len(s.I); s.T=None; s.J=None; s.prepara()
    def prepara(s): s.T=fija(s.clip,s.I)
    def px(s,X,Y,Z,k=None):
        p=s.pit(k); c,q=math.cos(p),math.sin(p); z=Z-s.HC; d=Y*c+z*q; v=-Y*q+z*c; return CX+s.F*X/d,CY-s.F*v/d,d
    def hy(s,k): return s.HY
    def pit(s,k=None): return math.atan(((s.HY if k is None else s.hy(k))-CY)/s.F)
    def sue(s,x,y,k=None):
        """pixel -> punto del suelo (X,Y)"""
        a=(x-CX)/s.F; b=-(y-CY)/s.F; p=s.pit(k); c,q=math.cos(p),math.sin(p); dy=c-b*q; dz=q+b*c; t=-s.HC/dz; return a*t,dy*t
    def objetos(s,K): return {}
    def poses(s,k): return {}      # nombre -> (loc, quat, escala) ; ausente = oculto
    def golpes(s): return []       # dict(t,p=(X,Y,Z),f=fuerza,polvo=)
    def sonido(s,M): pass
    TX=[]
def _mueve(s,t):
    a={d['n']:d for d in s.dibuja(t-.25/30)}; b={d['n']:d for d in s.dibuja(t+.25/30)}; m=0.
    for n in a:
        if n in b: p,q=a[n],b[n]; m=max(m,math.hypot(p['a'][0]+p.get('dx',0)-q['a'][0]-q.get('dx',0),p['a'][1]-p.get('alt',0)-q['a'][1]+q.get('alt',0)),350*abs(p.get('s',1)-q.get('s',1)),300*abs(p.get('rot',0)-q.get('rot',0)))
    return m
Reel.mueve=_mueve
class Viaje(Reel):
    """travelling: la cámara va con Jan; J[k]=(X,Y) de Jan en el suelo"""
    ro=.8
    def prepara(s):
        cab,pie,x,_=silueta(s.clip,s.I); s.cab,s.pie,s.jx=cab,pie,x; h=pie-cab; s.HC=s.ro*HP; s._hy=pie-h*s.ro; s.Z=s.F*HP/h; s.J=np.c_[(x-CX)*s.Z/s.F,s.Z]; s.T=None
    def hy(s,k): return float(np.interp(k,np.arange(len(s._hy)),s._hy))
