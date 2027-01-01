"""Los 20 reels (B320-B339): plano, objetos, movimiento, texto y sonido."""
from base20 import *; import camara as C24
CARA=quat((1,0,0),math.pi/2)                       # tumbado -> de cara a cámara
Zr=lambda a: quat((0,0,1),a); Xr=lambda a: quat((1,0,0),a); Yr=lambda a: quat((0,1,0),a)
LUZ=dict(noche=((.80,.86,1),.20,[((-.9,.5,1.5),2.6,.03,(1,.97,.9)),((.95,-.3,1.1),1.5,.05,(.9,.95,1)),((-.2,-1,.9),.9,.3,(1,.98,.95))]),gris=((.90,.95,1),1.0,[((-.3,-.4,1),.9,.9,(1,1,1))]),atardecer=((.95,.72,.66),.50,[((.5,1,.35),1.6,.25,(1,.55,.28)),((-.3,-1,.8),.7,.8,(.75,.82,1))]),gym=((1,.93,.84),.75,[((-.3,-.25,1),1.3,.5,(1,.95,.86)),((.5,.3,1),.5,.6,(1,.97,.9))]),sol=((.62,.78,1),.55,[((-.5,.35,.9),2.9,.02,(1,.95,.86))]),contraluz=((.66,.80,1),.62,[((.35,1,.75),2.2,.03,(1,.95,.86)),((-.2,-1,.6),.5,.6,(.9,.95,1))]),bosque=((.82,.92,.82),.60,[((.2,.9,1),1.3,.12,(1,.98,.88)),((-.3,-.8,.9),.5,.6,(.9,1,.95))]))
def pasos(R,fps=30,prom=3):
    from scipy.signal import find_peaks,savgol_filter; _,_,_,A=silueta(R.clip,R.I); y=A[:,0]; n=len(y)
    if n<20: return []
    w=min(25,n-(1-n%2)); b=savgol_filter(y-savgol_filter(y,w,2),5,2); p,_=find_peaks(b,distance=7,prominence=prom); return [k/30 for k in p]
def fondo(M,R,noche=True,pas=True,tierra=False,g=.30):
    M.ambiente(*((180,900) if noche else (300,2600)),.010 if noche else .012)
    if pas: [M.pon(t,M.paso(tierra),g) for t in pasos(R)]
def caidas(M,R,chof=.35,grave=1.):
    for j,q in enumerate(R.golpes()):
        f=q.get('f',1.); X,Y=q['p'][0],q['p'][1]; pan=max(-.7,min(.7,X/max(Y,1)*1.4)); M.pon(q['t']-.45,M.silbido(.45),.16*f,pan,.2); M.pon(q['t'],M.golpe(95*grave,36*grave),.8*min(1.3,f),pan*.5,.25)
        if chof: M.pon(q['t'],M.chof(),chof*f,pan,.2)
def tic(M,t,g=.3): y=np.sin(2*np.pi*1500*M.t(.05))*np.exp(-M.t(.05)*90); M.pon(t,y,g,0,.3)
def remate(M,t,g=.7): M.pon(t,M.golpe(70,30,1.6,3.2,.3,.1),g,0,.5); [M.pon(t,np.sin(2*np.pi*f*M.t(1.2))*np.exp(-M.t(1.2)*3.5),.05*g,0,.6) for f in (523,659,784)]
def mordisco(M,t,g=.5): M.pon(t,M.crujido(.13,40,900,5200),g,0,.1); M.pon(t,M.chof(.14),g*.5)


def rebota(u,w,d,a): return 1-a*math.exp(-u*d)*math.cos(u*w) if u>=0 else 1.
class Piezas(Reel):
    """reel de piezas: cada objeto se dibuja una vez y se anima en el plano"""
    OB={}      # nombre -> (constructor, X, Y, quat, escala, extra)
    def piezas(s): return {n:dict(ob=o,loc=(x,y,z),q=q,e=e,**x_) for n,(o,x,y,z,q,e,x_) in s.obj().items()}
    def tierra(s,X,Y,k=None): a=s.px(X,Y,0,k); return a[0],a[1]
    def suelta(s,n,X,Y,t,t0,alto=4.,v=None,sq=.12,w=34,d=9,osc=0.,wo=16,do=4,giro=0.,g=1.,**k):
        """pieza de suelo que cae en t0 y se aplasta; osc = balanceo al llegar"""
        u=t-t0; D=s.px(X,Y,0)[2]
        if v is None: z=alto-.5*9.81*(u+math.sqrt(2*alto/9.81))**2 if u<0 else 0.; ok=u>-math.sqrt(2*alto/9.81)
        else: z=-u*v if u<0 else 0.; ok=z<alto
        if not ok: return []
        e=rebota(u,w,d,sq); r=osc*math.exp(-u*do)*math.sin(u*wo) if u>0 else -giro*min(1,z/2)
        return [dict(n=n,a=s.tierra(X,Y),z=z,alt=z*s.F/D,sy=e,sx=1/max(e,.5)**.5,rot=r,s=g,**k)]
def rueda(d,ang,N,cy,hc):
    """disco que rueda: dos poses vecinas, cada una girada en el plano hasta el ángulo exacto y fundidas"""
    p=(ang/(2*math.pi)*N)%N; a=int(p); u=p-a; st=2*math.pi/N; w=u*u*(3-2*u); o=[dict(d,i=a%N,gira=(-u*st,cy,hc))]
    if w>.02: o.append(dict(d,i=(a+1)%N,gira=((1-u)*st,cy,hc),peso=w,som=0))
    return o
class VPiezas(Piezas,Viaje):
    def sit(s,k,px_,Yd,Y0):
        """contacto con el suelo en el pixel px_ a la profundidad Yd"""
        h=s.hy(k); p=math.atan((h-CY)/s.F); c,q=math.cos(p),math.sin(p); d=Yd*c-s.HC*q; v=-Yd*q-s.HC*c; return (px_,CY-s.F*v/d),Y0/Yd
    def jk(s,k): n=np.arange(s.NF); return float(np.interp(k,n,s.jx)),float(np.interp(k,n,s.J[:,1]))

class B320(Piezas):
    nombre='llevas-anos-huyendo-del-azucar'; clip='c024'; tramo=(2.25,5.35,.5); F,HC,HY=C24.F,C24.HC,C24.HY; luz='noche'; col_suelo=(.16,.22,.06); G=.62; res=720; R0=1.28; Y0=5.0
    TX=[(0,2.45,'Llevas años|*huyendo del azúcar*',300,76),(2.45,4.5,'Y es lo que te falta|*en el km 15*',300,76),(4.5,99,'Más de 1 hora corriendo:|*30-60 g cada hora*',300,70)]
    def prepara(s):
        from scipy.signal import savgol_filter; super().prepara(); cab,pie,x,_=silueta(s.clip,s.I); T=np.linalg.inv(s.T); p=np.stack([x,pie,np.ones_like(x)],-1); p=np.einsum('kij,kj->ki',T,p); q=[s.sue(a/c,b/c) for a,b,c in p]; L=np.array([float(np.dot(C24.D,v)) for v in q]); k=np.arange(len(L)); v=np.isfinite(L)&(np.abs(L)<80)&(k<len(L)-22); s.L=np.polyval(np.polyfit(k[v],L[v],2),k); s.lat=float(np.median([np.dot(C24.N,w) for w in q]))
    def obj(s): return dict(d=(lambda K: K.donut(),0.,s.Y0,s.R0*.97,qm(Zr(math.radians(-34)),CARA),s.R0/.98,dict(n=12,sen=1,spp=24)))
    bot=[(1.0,.55),(2.35,.75),(3.75,.9),(4.95,.9)]
    def lejos(s,t): return float(np.interp(t*30,np.arange(s.NF),s.L))+float(np.interp(t,[0,2.2,4.2,5.4,6.3],[7.5,5.0,3.4,2.7,2.0]))
    def golpes(s):
        o=[]
        for t0,h in s.bot: t=t0+2*math.sqrt(2*h/9.81)*1.25; x,y=C24.pista(s.lat,s.lejos(t)); o.append(dict(t=t,p=(x,y,0),f=.9+.25*(t>3),polvo=1.1,r=1.6))
        return o
    def dibuja(s,t):
        z=0.; L=s.lejos(t)
        for t0,h in s.bot:
            T=2*math.sqrt(2*h/9.81)*1.25; u=(t-t0)/T
            if 0<u<1: z=4*h*u*(1-u)
        sq=1.
        for q in s.golpes(): u=t-q['t']; sq-=.10*math.exp(-u*10)*math.cos(u*30) if 0<=u<.5 else 0
        x,y=C24.pista(s.lat+.10*math.sin(t*1.7),L); a=s.px(x,y,0); g=s.Y0/a[2]; ro=(s.lejos(0)-L)/s.R0; return rueda(dict(n='d',a=a[:2],s=g,sy=sq,sx=1/sq**.5,rot=.07*math.sin(t*2.3),z=z,alt=z*s.F/a[2]),ro,12,math.cos(math.radians(34)),s.F*s.R0*.97/s.Y0)
    def sonido(s,M):
        from sonido import lp; fondo(M,s); caidas(M,s,.5); n=M.ruido(s.NF/30); env=np.linspace(.15,1,len(n))**2; M.pon(0,lp(n,120)*env*3.0,.55,0,.1); M.pon(s.NF/30-1.3,M.subida(1.25),.35)

class B321(Reel):
    nombre='el-azucar-de-tu-sangre'; clip='c083'; tramo=(6.95,13.95,1); HC,HY=1.04,1141.; luz='bosque'; col_suelo=(.10,.07,.045); G=1.15; tinte=(1.02,.93,1.06); halo=.55; polvo_col=(.16,.13,.10)
    TX=[(0,1.25,'Todo el azúcar|que hay en tu sangre:',300,70),(1.25,3.65,'Todo el azúcar|que hay en tu sangre:|*1 terrón*',300,70),(3.65,5.6,'Lo que guardan|tus músculos:',300,70,'ExtraBold'),(5.6,99,'Lo que guardan|tus músculos:|*100 terrones*',300,70)]
    N=101; E=.40
    def prepara(s):
        super().prepara(); f='sim321.npz'
        if not os.path.exists(f): s.simula(f)
        z=np.load(f); s.Q=z['Q']; s.gol=z['g']
    def simula(s,f):
        import mujoco; rg=np.random.default_rng(4); h=s.E/2; cab,pie,x,_=silueta(s.clip,s.I); jan=np.array([s.sue(a,b) for a,b in zip(x,pie)]); jan[:,1]=np.clip(jan[:,1],1,30)
        X='<mujoco><option timestep="0.002" gravity="0 0 -9.81"/><worldbody><geom type="plane" size="60 60 .1" friction="1 .02 .01"/><body name="jan" mocap="true" pos="0 20 .9"><geom type="capsule" size=".34" fromto="0 0 -.6 0 0 .9"/></body>'+''.join(f'<body name="c{i}" pos="0 {-20-i} 5"><freejoint/><geom type="box" size="{h} {h} {h}" density="250" friction="1 .02 .01" solref=".008 1"/></body>' for i in range(s.N))+'</worldbody></mujoco>'
        m=mujoco.MjModel.from_xml_string(X); d=mujoco.MjData(m); S=[1.0-math.sqrt(2*5.2/9.81)+.28]; P=[(-.35,3.6,5.2)]; rg=np.random.default_rng(8)
        for i in range(1,s.N):
            t=3.55+1.75*(i/s.N)**.8; 
            while True:
                x_,y_=rg.uniform(-3.4,3.4),rg.uniform(4.2,13)
                if abs(x_)<.27*y_+.4: break
            S.append(t); P.append((x_,y_,rg.uniform(4.5,7.5)))
        vivo=[False]*s.N; Q=np.zeros((s.NF,s.N,7)); Q[:]=[0,-50,-50,1,0,0,0]; gol=[]; ultimo={}; vz=np.zeros(s.N)
        for k in range(s.NF):
            for sub in range(17):
                t=(k+sub/17)/30
                for i in range(s.N):
                    if not vivo[i] and t>=S[i]: vivo[i]=True; a=7*i; q=rg.normal(size=4); q/=np.linalg.norm(q); d.qpos[a:a+3]=P[i]; d.qpos[a+3:a+7]=q; d.qvel[6*i:6*i+6]=[0,0,-2,*rg.normal(0,3,3)]
                    elif not vivo[i]: d.qpos[7*i:7*i+3]=[(i%10)*1.0,-20-(i//10),h]; d.qvel[6*i:6*i+6]=0
                j=jan[min(k,len(jan)-1)]; d.mocap_pos[0]=[j[0],j[1],.95]; v0=d.qvel.reshape(-1,6)[:,2].copy(); mujoco.mj_step(m,d); v1=d.qvel.reshape(-1,6)[:,2]
                for i in np.where((v0<-4)&(v1-v0>3))[0]:
                    if vivo[i] and i not in ultimo: ultimo[i]=1; p=d.qpos[7*i:7*i+3]; gol.append((t,p[0],p[1]))
            for i in range(s.N):
                if vivo[i]: Q[k,i]=d.qpos[7*i:7*i+7]
        np.savez(f,Q=Q,g=np.array(gol))
    def golpes(s): return [dict(t=float(t),p=(float(x),float(y),0),f=.45 if j==0 else .55,polvo=.5 if j%3==0 else 0,r=.7) for j,(t,x,y) in enumerate(s.gol)]
    def objetos(s,K): a=K.terron(); return {f'c{i}':(a if i==0 else K.copia(a)) for i in range(s.N)}
    def poses(s,k): return {f'c{i}':(q[:3],q[3:],s.E) for i,q in enumerate(s.Q[k]) if q[1]>-10}
    def sonido(s,M):
        fondo(M,s,False,tierra=True); g=s.golpes(); M.pon(g[0]['t']-.5,M.silbido(.5),.18); M.pon(g[0]['t'],M.golpe(210,120,.5,9,.3,.5),.55,0,.5); M.pon(g[0]['t'],M.ladrillo(),.35,0,.5); M.pon(3.35,M.subida(.9),.3)
        for q in g[1:]: pan=max(-.7,min(.7,q['p'][0]/q['p'][1]*1.5)); M.pon(q['t'],M.golpe(130,55,.5,9,.5,.3),.30,pan,.2); M.pon(q['t'],M.ladrillo(),.16,pan,.2)
        tic(M,1.25); remate(M,5.6,.5)


class B322(Piezas):
    nombre='cuantos-geles-lleva-un-maraton'; clip='c111'; tramo=(15.8,21.4,1); HC,HY=1.23,945.; luz='bosque'; col_suelo=(.10,.07,.045); G=.52; halo=.55; polvo_col=(.16,.13,.10)
    MIN=[30,55,80,105,130,155,180,205]; TC=[.55,1.05,1.55,2.05,2.5,2.95,3.4,3.85]
    def n(s,t): return sum(t>=a for a in s.TC)
    def prepara(s):
        super().prepara(); s.TX=[(0,4.35,'¿Cuántos geles lleva|*un maratón*?',280,70),(.55,4.35,lambda t: f'*{s.n(t)}*',450,170,'Black',lambda t: max([a for a in s.TC if a<=t],default=0)),(.55,4.35,lambda t: 'minuto '+str(s.MIN[max(0,s.n(t)-1)]),640,54,'Bold'),(4.35,99,'3 h 30 min = *8 geles*',252,70),(4.35,99,'uno cada 25 minutos',338,50,'Bold')]
    REF=[(-1.9,13),(2.2,12),(-1.75,10.6),(1.9,9.6),(-1.5,8.4),(1.55,7.3),(-1.25,6.2),(1.15,5.2)]   # donde se dibujó cada pieza
    SIT=[(-.88,13),(.85,12.5),(-1.50,10.8),(1.44,10.4),(-1.93,8.8),(1.87,8.5),(-2.10,7.),(2.06,6.8)]
    def golpes(s): return [dict(t=a,p=(x,y,0),f=.7+.08*i,polvo=1.,r=1.) for i,(a,(x,y)) in enumerate(zip(s.TC,s.SIT))]
    def obj(s): return {f'g{i}':(lambda K: K.gel(),x,y,.64*1.45,qm(Zr(.30*(1 if x<0 else -1)),Yr(-.09 if x<0 else .09)),1.45,{}) for i,(x,y) in enumerate(s.REF)}
    def dibuja(s,t): return [d for i,(a,(x,y)) in enumerate(zip(s.TC,s.SIT)) for d in s.suelta(f'g{i}',x,y,t,a,7.,13.,.16,osc=.10,wo=17,g=s.REF[i][1]/y)]
    def sonido(s,M): fondo(M,s,False,tierra=True); caidas(M,s,.55,1.15); [M.pon(a,M.crujido(.25,30,2500,8000),.12,0,.2) for a in s.TC]; remate(M,4.35,.6)
class B323(Piezas):
    nombre='hamburguesa-o-barrita'; clip='c118'; HC,HY=1.5,100.; luz=((.95,.97,1),.55,[((-.45,-.25,1),1.9,.45,(1,.97,.90))]); col_suelo=(.28,.09,.06); G=.50; halo=.75; capas=('tras','del'); TS=1.9
    def __init__(s): I=indices(s.clip,.05,4.85,1); s.I=np.r_[I,I[::-1][1:96]]; s.NF=len(s.I); s.prepara()
    TX=[(0,1.9,'¿Qué recarga más al acabar:|*hamburguesa* o *barrita*?',258,62),(1.9,4.7,'*Empate.*',258,120,'Black'),(1.9,4.7,'mismo depósito, mismo tiempo en 20 km',395,40,'Bold'),(4.7,99,'Lo que recarga|son *los hidratos*',256,66),(4.7,99,'estudio con 11 hombres, en bici',412,38,'Bold')]
    def golpes(s): return [dict(t=s.TS,p=(-.05,1.43,0),f=1.5,polvo=.5,r=.5)]
    def obj(s): return dict(h=(lambda K: K.pan_hamb(),-.05,1.43,0.,Zr(.4),.32,{}))
    def dibuja(s,t): return s.suelta('h',-.05,1.43,t,s.TS,3.,6.5,.24,26,6,osc=.03,capa='del')
    def sonido(s,M): fondo(M,s,False,False); M.pon(.85,M.subida(1.0),.3); caidas(M,s,.9,.9); remate(M,4.7,.5)
class Cajon(Piezas):
    clip='c080'; HC,HY=.97,965.; luz='gym'; col_suelo=(.05,.05,.05); G=.52; halo=.6
class B324(Cajon):
    nombre='gelatina-para-tu-tendon'; tramo=(16.6,21.7,1); TS=2.72
    TX=[(0,2.72,'Lo que pide tu tendón|*antes de saltar*',290,72),(2.72,99,'*15 g de gelatina*|+ vitamina C|1 hora antes',420,60,'ExtraBold',None,365,470),(2.72,99,'el doble de señal|de colágeno nuevo|(estudio, 8 personas)',655,36,'Bold',None,350,430)]
    def golpes(s): return [dict(t=s.TS,p=(.55,2.9,.95),f=.7)]
    def obj(s): return dict(g=(lambda K: K.gelatina(x=1.30,y=.86,z=.95,col=(.80,.03,.02)),1.03,3.02,.475,Zr(.13),1.,{}))
    def dibuja(s,t): u=t-s.TS; return [dict(n='g',a=s.tierra(1.03,3.02),sy=rebota(u,30,3.0,.085),sx=1/rebota(u,30,3.0,.085)**.5,sh=.045*math.exp(-u*2.6)*math.sin(u*27) if u>0 else 0.)]
    def sonido(s,M):
        fondo(M,s,True,False); M.pon(s.TS,M.golpe(120,45),.8,0,.2); M.pon(s.TS,M.chof(.5),.7,0,.2); t=M.t(1.2); y=np.sin(2*np.pi*np.cumsum(70+34*np.sin(2*np.pi*4.8*t)*np.exp(-t*2.5))/48000)*np.exp(-t*3); M.pon(s.TS+.03,y,.45,0,.2); M.pon(1.65,M.silbido(.45,1500,500),.12); remate(M,s.TS,.45)
class B325(Cajon):
    nombre='un-plato-de-pasta-en-tortitas'; tramo=(22.3,27.3,1); TS=2.42
    TX=[(0,2.42,'¿Cuántas tortitas de arroz|son *un plato de pasta*?',290,66),(2.42,99,'*10*',400,170,'Black',None,345,420),(2.42,99,'tortitas son|1 plato de pasta',600,54,'ExtraBold',None,345,420),(2.42,99,'unos 75 g de hidratos',745,36,'Bold',None,345,420)]
    def golpes(s): return [dict(t=s.TS,p=(.5,2.7,.95),f=.8,polvo=.7,r=.6,col=(.5,.46,.38))]
    def obj(s):
        def pila(K):
            import bpy; a=K.tortita(); b=bpy.data.objects.new('pila',None); bpy.context.scene.collection.objects.link(b); R=.64; h=.0945
            for i in range(10): o=a if i==0 else K.copia(a); o.parent=b; o.rotation_mode='QUATERNION'; o.location=(math.sin(i*2.7)*.020,.018*math.cos(i*3.9),(i+.5)*h); o.rotation_quaternion=[float(v) for v in qm(Zr(i*1.3),Xr(.010*math.sin(i*5)))]; o.scale=(R,R,h/.215)
            return b
        return dict(t=(pila,.86,2.95,0.,Q0,1.,{}))
    def dibuja(s,t): u=t-s.TS; e=rebota(u,36,6,.05); return [dict(n='t',a=s.tierra(.86,2.95),sy=e,sx=1/e**.5,sh=.012*math.exp(-u*5)*math.sin(u*34) if u>0 else 0.)]
    def sonido(s,M): fondo(M,s,True,False); M.pon(s.TS,M.golpe(130,50),.75,0,.2); M.pon(s.TS,M.crujido(.5,160,1400,7000),.55,0,.25); M.pon(1.35,M.silbido(.45,1500,500),.12); tic(M,s.TS+.1); remate(M,s.TS,.4)
class B326(Cajon):
    nombre='creatina-para-correr'; tramo=(27.6,32.9,1); TS=2.80
    TX=[(0,2.8,'¿Corres y crees que|la creatina es *de gimnasio*?',290,64),(2.8,99,'*3 g al día*|sin carga',420,72,'ExtraBold',None,345,420),(2.8,99,'también en descanso:|en 4 semanas, los|músculos llenos',605,40,'Bold',None,345,420)]
    def golpes(s): return [dict(t=s.TS,p=(.5,2.55,.95),f=.8,polvo=2.6,r=.75,col=(.62,.62,.62)),dict(t=s.TS+.05,p=(.95,2.5,.95),f=0,polvo=2.4,r=.8,col=(.62,.62,.62)),dict(t=s.TS+.10,p=(.15,2.75,.90),f=0,polvo=1.6,r=.6,col=(.6,.6,.6))]
    def obj(s): return dict(b=(lambda K: K.bote(),.74,2.95,0.,Zr(math.radians(-154)),(.64/.45,.64/.45,.955),{}))
    def dibuja(s,t): e=rebota(t-s.TS,40,7,.035); return [dict(n='b',a=s.tierra(.74,2.95),sy=e,sx=1/e**.5)]
    def sonido(s,M): fondo(M,s,True,False); M.pon(s.TS,M.golpe(150,60),.8,0,.25); M.pon(s.TS,M.ruido(.9)*np.exp(-M.t(.9)*4)*.3,.35,0,.3); M.pon(1.75,M.silbido(.45,1500,500),.12); remate(M,s.TS,.45)

class B331(VPiezas):
    nombre='cuantos-km-corres-con-una-pizza'; clip='c047'; tramo=(.35,6.4,1); ro=.72; luz='noche'; G=.60; TS=[.9+.5*i for i in range(8)]; res=900; r=.74; Y0=3.6; YAW=math.radians(-20)
    def n(s,t): return sum(t>=a for a in s.TS)
    def prepara(s):
        super().prepara(); s.TX=[(0,99,'¿Cuántos km corres|con *una pizza*?',280,72),(.9,99,lambda t: f'*{round(15*s.n(t)/8)}* km',450,150,'Black',lambda t: max([a for a in s.TS if a<=t],default=0)),(4.4,99,'1 pizza de 400 g ≈ 1.000 kcal · corredor de 65 kg',630,36,'SemiBold')]
    def obj(s): return dict(p=(lambda K: K.pizza(),.35,s.Y0,s.r,qm(Zr(s.YAW),CARA),s.r,dict(n=12,sen=1,spp=24)))
    def dibuja(s,t):
        k=t*30; q=8-s.n(t)
        if q<=0: return []
        jx,Y=s.jk(k); Yd=Y+.55; E=.66; rp=s.F*s.r*E/Yd; ult=max([a for a in s.TS if a<=t],default=-9); pu=1+.07*math.exp(-(t-ult)*12); z=.05*abs(math.sin(t*4.2)); a,g=s.sit(k,max(jx-215-rp*.85,rp*.86+24)+10*math.sin(t*1.3),Yd,s.Y0); g*=E; an=4.1*t/s.r*.75; ph=an%(2*math.pi); ang=2*math.pi*q/8; cy=math.cos(s.YAW)
        def mas(A,px_,py_,es,gg):
            f=s.F*es/s.Y0; h,w=A.shape[:2]; y,x=np.mgrid[0:h,0:w].astype(np.float32); u=(x-px_)/f/cy; v=(py_-y)/f-s.r; th=(np.arctan2(v,u)-(ph+gg))%(2*math.pi); rr=np.hypot(u,v)*f; d=np.minimum(th,ang-th)*rr; m=np.clip(d+.5,0,1) if ang<6.2 else 1.; m=np.where(rr<3,0,m) if ang<6.2 else 1.; so=np.where(d<7,.62,1.) if ang<6.2 else 1.; return np.dstack([A[...,:3]*(m*so)[...,None],A[...,3]*m]) if ang<6.2 else A
        return [dict(q_,mas=(lambda A,px_,py_,es,g_=q_['gira'][0]: mas(A,px_,py_,es,g_))) for q_ in rueda(dict(n='p',a=a,s=g*pu,z=z,alt=z*s.F/Yd,som=.9),an,12,cy,s.F*s.r/s.Y0)]
    def sonido(s,M): fondo(M,s); [(mordisco(M,a,.55),tic(M,a+.03,.12)) for a in s.TS]; remate(M,s.TS[-1],.6)
class B332(VPiezas):
    nombre='que-comer-1-hora-antes-de-correr'; clip='c065'; tramo=(.6,5.0,.5); ro=.72; luz='noche'; G=.60; V=4.0; Y0=3.9
    L=[('pl','Plátano',1,1.0),('to','Pan con miel',1,2.55),('ag','Aguacate',0,4.1),('da','Dátiles',1,5.65),('ha','Hamburguesa',0,7.2)]
    def prepara(s): super().prepara(); s.TX=[(0,1.0,'Sales a correr *en 1 hora*.|¿Qué comes?',270,72),(1.0,99,'Sales a correr en 1 hora',252,46,'Bold')]+[(a,b,f'{n}: *{"sí" if ok else "no"}*',310,96,'Black') for (_,n,ok,a),b in zip(s.L,[q[3] for q in s.L[1:]]+[99])]
    def corrige(s,k,al,E):
        """afina el recorte de los brazos con GrabCut: el fondo (césped, porterías, jugadores) no se cuela y los puños no se pierden"""
        import cv2; a=al[...,0]; y=int(np.where((a>.5).any(1))[0][0]); xs=np.where((a[y:y+500]>.5).any(0))[0]; y0,y1=y+120,min(y+560,1900); x0,x1=max(0,xs[0]-50),min(1080,xs[-1]+60); A=a[y0:y1:2,x0:x1:2]; I=(np.clip(E[y0:y1,x0:x1],0,1)*255).astype(np.uint8)[::2,::2][...,::-1].copy(); ker=lambda n: cv2.getStructuringElement(2,(n,n)); b=(A>.5).astype(np.uint8)
        h=cv2.cvtColor(I.astype(np.float32)/255,cv2.COLOR_BGR2HSV); H_,S_,V_=h[...,0],h[...,1],h[...,2]; verde=((H_>75)&(H_<170)&(S_>.2)&(V_>.5))|((H_>=170)&(H_<345)&(S_>.16)&(V_>.22))|((S_<.16)&(V_>.55)); nucleo=cv2.erode(cv2.morphologyEx(b,cv2.MORPH_OPEN,ker(33)),ker(9))|cv2.erode(b,ker(15)); cerca=cv2.dilate(b,ker(25)); M=np.where(nucleo>0,1,np.where(cerca>0,np.where(b>0,3,2),0)).astype(np.uint8); M[verde&(nucleo==0)]=0
        cv2.grabCut(I,M,None,np.zeros((1,65)),np.zeros((1,65)),3,cv2.GC_INIT_WITH_MASK); q=((M==1)|(M==3)).astype(np.uint8); q=cv2.morphologyEx(q,cv2.MORPH_OPEN,ker(5)); n,L,st,_=cv2.connectedComponentsWithStats(q); q=np.isin(L,[c for c in range(1,n) if st[c,4]>350]).astype(np.float32); q=cv2.GaussianBlur(cv2.resize(q,(x1-x0,y1-y0),interpolation=cv2.INTER_LINEAR),(0,0),1.6); q=np.clip((q-.25)*2,0,1)
        o=a.copy(); w=np.ones(y1-y0,np.float32); w[:40]=np.linspace(0,1,40); w[-40:]=np.linspace(1,0,40); o[y0:y1,x0:x1]=a[y0:y1,x0:x1]*(1-w[:,None])+q*w[:,None]; return o[...,None]
    def obj(s):
        def pl(K): import banana; return bpy_obj(banana.platano('pl',0,1.0,1.15,0))
        def da(K):
            import bpy; b=bpy.data.objects.new('m',None); bpy.context.scene.collection.objects.link(b); a=K.datil()
            for i,(x,y,z,g) in enumerate(((-.42,0,.24,.4),(.42,.06,.24,-.5),(0,.02,.66,.15))): o=a if i==0 else K.copia(a); o.parent=b; o.location=(x,y,z); o.rotation_quaternion=[float(v) for v in Zr(g)]
            return b
        Y=s.Y0; return dict(pl=(pl,0,Y,.80,qm(qm(Zr(.25),Yr(math.radians(-62))),Xr(math.pi)),1.70,{}),to=(lambda K: K.tostada(),0,Y,.78,qm(qm(Zr(.35),Xr(math.radians(-12))),CARA),1.55,{}),ag=(lambda K: K.aguacate(),0,Y,.80,qm(qm(qm(Zr(.35),Xr(math.radians(-10))),CARA),Zr(math.radians(90))),1.5,{}),da=(da,0,Y,0,Q0,1.4,{}),ha=(lambda K: K.pan_hamb(),0,Y,0,Zr(.3),.74,{}))
    def dibuja(s,t):
        o=[]; k=t*30; jx,Y=s.jk(k); Yd=Y+1.25
        for n,_,ok,a in s.L:
            x=-(t-a-.75)*s.V*.5
            if abs(x)<2.6: p,g=s.sit(k,540+x*s.F/Yd,Yd,s.Y0); o.append(dict(n=n,a=p,s=g))
        return o
    def sonido(s,M):
        fondo(M,s)
        for _,_,ok,a in s.L: M.pon(a-.1,M.silbido(.5,1800,300),.20,0,.2); [M.pon(a+.02+d,np.sin(2*np.pi*f*M.t(.25))*np.exp(-M.t(.25)*16),.22,0,.3) for d,f in (((0,880),(.08,1320)) if ok else ((0,220),(.09,165)))]
class B333(VPiezas):
    nombre='un-trozo-de-roscon-son-2-geles'; clip='c019'; tramo=(.9,8.2,1); ro=.78; luz='atardecer'; G=.50; col_suelo=(.16,.05,.03); halo=.55; res=900; r=.72; Y0=4.0
    TX=[(0,2.9,'Estos días, el mejor gel|*está en la pastelería*',270,66),(2.9,5.0,'1 trozo de roscón =|*2 geles*',270,80),(5.0,99,'Unos 50 g de hidratos:|*gasolina para 1 hora*',270,66)]; TG=(3.0,3.35)
    def obj(s): return dict(r=(lambda K: K.roscon(),.3,s.Y0,s.r,qm(Zr(math.radians(-22)),CARA),s.r,dict(n=12,sen=1,spp=24)),g=(lambda K: K.gel(),.3,2.9,.65*.82,Zr(-.35),.82,{}))
    def golpes(s): return [dict(t=t,p=(.5,3.5,0),f=.45) for t in s.TG]
    def dibuja(s,t):
        k=t*30; jx,Y=s.jk(k); sal=rampa(t,2.75,3.3); Yd=Y+1.25+.8*sal; z=.07*abs(math.sin(t*3.6)); a,g=s.sit(k,jx+320+max(0,.5-t)*1100-10*sal,Yd,s.Y0); o=rueda(dict(n='r',a=a,s=g,z=z,alt=z*s.F/Yd),4.0*t/s.r*.8,12,math.cos(math.radians(22)),s.F*s.r/s.Y0)
        for i,b in enumerate(s.TG):
            u=t-b
            if u<-.35: continue
            Yg=Y+(.45,.10)[i]; zz=-u*9 if u<0 else .20*abs(math.sin(u*5.5+i*1.2))*min(1,u*6); a,g=s.sit(k,jx+(250,400)[i],Yg,2.9); o.append(dict(n='g',a=a,s=g,z=zz,alt=zz*s.F/Yg,rot=.10*math.sin(t*5.5+i)))
        return o
    def sonido(s,M): fondo(M,s,False); caidas(M,s,.4,1.3); M.pon(0,M.silbido(.6,900,300),.15); tic(M,2.9,.2); remate(M,5.0,.5)
class B335(Piezas):
    nombre='cafe-antes-de-correr'; clip='c116'; tramo=(.2,4.75,.5254); luz='noche'; G=1.25; tinte=(1.12,.86,.66); suelo=False; capas=('tras','del'); res=720; HC,HY=1.3,900.; N=170
    TX=[(0,2.9,'Te tomas el café|*y sales a correr*',270,78),(2.9,5.6,'Llegas tarde:|*60 minutos antes*',270,78),(5.6,99,'3 mg por kilo.|Con 65 kg: *2 o 3 expresos*',270,66)]
    def prepara(s):
        rg=np.random.default_rng(3); s.y=np.r_[rg.uniform(3.2,7.5,120),rg.uniform(.95,1.55,50)]; s.x0=rg.random(s.N); s.z=np.r_[rg.uniform(.05,3.6,120),np.where(rg.random(50)<.62,rg.uniform(.45,.95,50),rg.uniform(1.85,2.2,50))]; s.v=rg.uniform(.85,1.2,s.N); s.w=rg.uniform(2,6,s.N)*rg.choice((-1,1),s.N); s.e=rg.uniform(.16,.30,s.N)*np.r_[np.ones(120),np.full(50,.42)]; s.f=rg.uniform(0,6,s.N); s.g0=rg.uniform(0,6.28,s.N); s.cl=rg.integers(0,3,s.N); s.ordn=np.argsort(-s.y)
    def obj(s): return {f'c{i}':(lambda K: K.grano(),0,3.,1.3,qm(Zr(1.1*i),Xr(.7+1.3*i)),.42,dict(n=14,eje=((1,0,0),(0,1,1),(1,1,0))[i],som=False,rebote=False,az=1.3,spp=20)) for i in range(3)}
    def dibuja(s,t):
        o=[]
        for i in s.ordn:
            L=s.y[i]*.95+1.; x=((s.x0[i]*2*L+2.3*s.v[i]*t)%(2*L))-L
            if abs(x)>s.y[i]*.42+.15: continue
            a=s.px(x,s.y[i],s.z[i]+.05*math.sin(t*2+s.f[i])); o.append(dict(n=f'c{s.cl[i]}',i=int((s.f[i]+s.w[i]*t*.5)/6.283*14)%14,a=a[:2],s=3./a[2]*s.e[i]/.42,rot=s.g0[i],som=0,capa='tras' if i<120 else 'del',des=0 if i<120 else 5.,luz=.55 if s.y[i]>6 else .8 if s.y[i]>4.5 else 1.))
        return o
    def mueve(s,t): return 50.
    def sonido(s,M):
        fondo(M,s); rg=np.random.default_rng(1)
        for _ in range(60): M.pon(rg.uniform(0,s.NF/30),M.ladrillo()*.5,.05*rg.random(),rg.uniform(-.8,.8),.2)
        for t in np.arange(0,s.NF/30,.55): M.pon(t,M.silbido(.5,1400,500),.07,rg.uniform(-.7,.7),.1)
        tic(M,2.9); tic(M,5.6); remate(M,2.9,.5)
class B336(Piezas):
    nombre='te-despiertas-al-60'; clip='c108'; tramo=(11.0,17.1,.9333); HC,HY=.985,1085.; luz='noche'; col_suelo=(.30,.10,.04); G=.60; X0,YB=-1.35,7.6
    def prepara(s):
        """el clip va a 24 fps: se calculan los fotogramas intermedios (inter.py) para que no repita uno de cada cuatro"""
        P=pts(s.clip); t=11.0+np.arange(s.NF)*.9333/30; s.I=np.searchsorted(P,t+1e-6,'right')-1; s.frac=np.clip((t-P[s.I])/(P[s.I+1]-P[s.I]),0,1); r=int(np.abs(t-14.0).argmin()); T=fija(s.clip,np.r_[s.I,s.I+1],True,r); n=s.NF; s.T=T[:n]*(1-s.frac)[:,None,None]+T[n:]*s.frac[:,None,None]
    def niv(s,t): return 100-40*rampa(t,1.2,2.9)
    def obj(s):
        def antes(i,o,bpy):
            l=next(h for h in o.children if h.name.endswith('L')); l.scale=(1,1,1.665 if i<2 else .012); nt=l.data.materials[0].node_tree; f=nt.nodes['Principled BSDF']; c=((.15,.85,.12,1),(.90,.52,.06,1),(.90,.52,.06,1))[i]
            for q in ('Base Color','Emission Color'):
                for e in list(f.inputs[q].links): nt.links.remove(e)
                f.inputs[q].default_value=c
        return dict(b=(lambda K: K.bateria(),s.X0,s.YB,0.,Q0,1.35,dict(n=3,antes=antes,spp=32)))
    TC=cae(0,-.3,3.4,0,.25)[1]
    def golpes(s): return [dict(t=s.TC[0],p=(s.X0,s.YB,0),f=1.1,polvo=1.2,r=1.4)]
    def dibuja(s,t):
        z,_=cae(t,-.3,3.4,0,.25); n=s.niv(t)/100; w=min(1,(1-n)/.4); f=s.F/s.YB*1.35; y1=s.px(s.X0,s.YB,1.35*(.165+1.665*n))[1]-s.px(s.X0,s.YB,0)[1]
        def corte(A,px_,py_,es):
            x=((np.arange(A.shape[1])-px_)/(.47*f*es)).clip(-1,1); y=np.arange(A.shape[0])[:,None]; c=py_+y1*es+.035*f*es*np.sqrt(1-x**2)[None]; return A*np.clip(y-c+.5,0,1)[...,None].astype(np.float32)
        b=dict(n='b',a=s.tierra(s.X0,s.YB),z=z,alt=z*s.F/s.YB); return [dict(b,i=2),dict(b,i=0,mas=corte,som=0),dict(b,i=1,mas=corte,som=0,peso=w)]
    def sonido(s,M): fondo(M,s,True,False); caidas(M,s,.1,.8); y=np.sin(2*np.pi*np.cumsum(np.linspace(900,380,int(1.7*48000)))/48000)*np.minimum(1,np.linspace(0,8,int(1.7*48000)))*.5; M.pon(1.2,y,.10,0,.3); remate(M,3.0,.5)
B336.TX=[(0,1.2,'Te acuestas|con el hígado *al 100 %*',270,70),(1.2,3.0,lambda t: f'Mientras duermes:|*{B336.niv(None,t):.0f} %*',270,84),(3.0,5.0,'Y sales a correr|*sin desayunar*',270,76),(5.0,99,'1 plátano, 30 min antes.|*Cambia la tirada*',270,68)]
class B337(Piezas):
    nombre='acabas-vacio-3-cosas'; clip='c017'; tramo=(20.9,27.4,1); HC,HY=1.35,1010.; luz='noche'; col_suelo=(.30,.10,.04); G=.60; TC=[1.35,2.95,4.65]
    TX=[(0,1.35,'Acabas de entrenar.|Tu cuerpo pide *3 cosas*:',270,70),(1.35,2.95,'1. *Hidratos*|65 g en la primera hora',270,76),(2.95,4.6,'2. *Proteína*|20-25 g',270,76),(4.6,99,'3. *Agua*|y algo salado',270,76)]
    REF=[(-1.55,5.6),(1.55,5.3),(-1.05,3.9)]; EN=[(165,1385,40),(95,1590,88),(40,1440,139)]; ES=(1.,.74,1.)   # (pixel y fotograma en que cada pieza toca el suelo; la cámara panea)
    def prepara(s):
        s.T=fija(s.clip,s.I,True,len(s.I)//2); s.SIT=[]
        for x,y,k in s.EN: q=np.linalg.inv(s.T[k])@np.array([x,y,1.]); s.SIT.append(s.sue(q[0]/q[2],q[1]/q[2]))
    def golpes(s): return [dict(t=a,p=(x,y,0),f=.9,polvo=1.,r=1.1) for a,(x,y) in zip(s.TC,s.SIT)]
    def obj(s):
        def hv(K):
            import bpy; b=bpy.data.objects.new('m',None); bpy.context.scene.collection.objects.link(b); a=K.huevo(); c=K.copia(a)
            for o,(x,y,g,i) in ((a,(-.30,0,.5,-.30)),(c,(.34,.12,-.4,-.22))): o.parent=b; o.location=(x,y,.36); o.rotation_quaternion=[float(v) for v in qm(Zr(g),Xr(-i))]
            return b
        (a,b),(c,d),(e,f)=s.REF; return dict(c=(lambda K: K.cuenco(),a,b,0.,Q0,1.5,{}),h=(hv,c,d,0.,Q0,.95,{}),b=(lambda K: K.botella(tex='tex/agua.png'),e,f,0.,Zr(.25),1.35,{}))
    def dibuja(s,t): return [d for n,a,(x,y),(_,y0),es in zip('chb',s.TC,s.SIT,s.REF,s.ES) for d in s.suelta(n,x,y,t,a,6.,10.,.11,osc=.08 if n=='b' else .02,g=y0/y*es)]
    def sonido(s,M): fondo(M,s,True,False); caidas(M,s,.5,1.1); [tic(M,a+.02,.2) for a in s.TC]
class B338(Piezas):
    nombre='lo-que-sudas-en-un-maraton'; clip='c010'; tramo=(3.2,9.25,1); HC,HY=1.29,790.; luz='noche'; col_suelo=(.36,.13,.07); G=.60; TC=[.55+.42*i for i in range(8)]
    def n(s,t): return sum(t>=a for a in s.TC)
    def prepara(s):
        s.T=fija(s.clip,s.I,True,int(len(s.I)*.5)); f=lambda t: f"*{s.n(t)/2:g}".replace('.',',')+('* litro' if s.n(t)<=2 else '* litros'); s.TX=[(0,4.1,'Lo que sudas|*en un maratón*',255,68),(.55,4.1,f,400,104,'Black',lambda t: max([a for a in s.TC if a<=t],default=0)),(4.1,99,'*4 litros* en 4 horas',255,76),(4.1,99,'¿Y tú? Pésate|antes y después de correr',355,46,'Bold')]
    SIT=[(-1.35,3.9),(1.25,4.1),(-.92,3.25),(.98,3.35),(-1.75,4.8),(1.75,4.9),(-.62,2.62),(.66,2.75)]
    def golpes(s): return [dict(t=a,p=(x,y,0),f=.6,polvo=.5,r=.45) for a,(x,y) in zip(s.TC,s.SIT)]
    def obj(s): return {f'b{i}':(lambda K: K.botella(),x,y,0.,Zr(.30*math.sin(i*2.4)-.25*x/2),1.,{}) for i,(x,y) in enumerate(s.SIT)}
    def dibuja(s,t): return [d for i in np.argsort([-y for _,y in s.SIT]) for d in s.suelta(f'b{i}',*s.SIT[i],t,s.TC[i],4.5,9.,.08,osc=.13,wo=13,do=3.2)]
    def sonido(s,M): fondo(M,s,True,False); caidas(M,s,.25,1.3); [M.pon(a+.02,M.chof(.5)*.8,.25,0,.3) for a in s.TC]; remate(M,4.1,.55)
class B339(Piezas):
    nombre='un-10k-son-10-datiles'; clip='c042'; tramo=(1.5,9.0,1); HC,HY=1.5,1005.; luz='gris'; col_suelo=(.30,.08,.05); G=.47; tinte=(1.07,.90,.76); halo=.6; TC=[.6+.5*i for i in range(10)]
    def n(s,t): return sum(t>=a for a in s.TC)
    def prepara(s): s.T=fija(s.clip,s.I,True,60); s.TX=[(0,99,'Lo que gasta tu cuerpo|en *un 10K*, en dátiles',270,68),(.6,5.6,lambda t: f'*{s.n(t)}*',430,160,'Black',lambda t: max([a for a in s.TC if a<=t],default=0)),(.6,5.6,lambda t: f'km {s.n(t)}',605,56,'Bold'),(5.6,99,'*1 dátil = 1 km*',450,92),(5.6,99,'corredor de 65 kg · dátil medjool sin hueso',570,40,'SemiBold')]
    SIT=[(-1.55,7.6),(-.2,8.6),(1.3,8.2),(-1.9,5.9),(-.55,6.4),(.95,6.5),(2.3,7.2),(-1.1,4.6),(.25,4.9),(1.45,5.1)]
    def golpes(s): return [dict(t=a,p=(x,y,0),f=.7,polvo=.9,r=.9) for a,(x,y) in zip(s.TC,s.SIT)]
    def obj(s): return {f'd{i}':(lambda K: K.datil(),x,y,.27*1.25*.86,Zr(.5*math.sin(i*2.1)+.25),1.25,{}) for i,(x,y) in enumerate(s.SIT)}
    def dibuja(s,t): return [d for i in np.argsort([-y for _,y in s.SIT]) for d in s.suelta(f'd{i}',*s.SIT[i],t,s.TC[i],6.,None,.14,30,10,osc=.05,wo=15,giro=.9*(1 if i%2 else -1))]
    def sonido(s,M): fondo(M,s,False,False); caidas(M,s,.5,1.2); remate(M,5.6,.6)
class Discos(Piezas):
    """los discos de la barra se cambian por comida: el de delante (f) y el de detrás (b) siguen el movimiento real"""
    luz='gym'; col_suelo=(.05,.05,.05); G=.55; capas=('tras','del'); mu=.68; hv=(24,31); hs=12.; cubre=1.07; halo=.6; DEL={}; TRAS={}; antes=.0; jan_delante_texto=False; suelo=False; HC,HY=1.0,960.
    def prepara(s):
        from scipy.ndimage import gaussian_filter1d as gf; s.Ff,s.Fb=[gf(np.load(f'm/{s.clip}_{c}.npy'),.6,axis=0)[:s.NF] for c in 'fb']; s.NF=min(s.NF,len(s.Ff)); s.I=s.I[:s.NF]
    def af(s,F,k): k=min(max(k,0),s.NF-1); i=int(k); j=min(i+1,s.NF-1); u=k-i; return np.vstack([F[i]*(1-u)+F[j]*u,[0,0,1]])
    def cen(s,F,e,k): q=s.af(F,k)@np.array([e[0],e[1],1.]); return q[:2]
    def obj(s): return {n:(o,0.,3.2,1.0,q,1.,dict(som=False,rebote=False,az=1.0,**x)) for n,(o,q,x) in s.PZ.items()}
    def pon(s,F,e,t,des=0.,esc=1.):
        k=t*30; A=s.af(F,k); c=s.cen(s.Ff,s.ef,k); d=c-s.cen(s.Fb,s.eb,k)
        def M(a,es):
            f=s.bb.get(id(a)); 
            if f is None: ys,xs=np.where(a[...,3]>.5); f=s.bb[id(a)]=(xs.min(),xs.max(),ys.min(),ys.max())
            x0,x1,y0,y1=f; q=s.cubre*esc; S=np.array([[2*e[2]*q/(x1-x0),0,0],[0,2*e[3]*q/(y1-y0),0],[0,0,1.]]); return np.array([[1,0,d[0]*des],[0,1,d[1]*des],[0,0,1.]])@A@np.array([[1,0,e[0]],[0,1,e[1]],[0,0,1.]])@S@np.array([[1,0,-(x0+x1)/2],[0,1,-(y0+y1)/2],[0,0,1.]])
        return M
    bb={}
    def dibuja(s,t):
        o=[dict(n='b',capa='tras',a=s.cen(s.Fb,s.eb,t*30),M=s.pon(s.Fb,s.eb,t),som=0)]
        for j,(n,des,esc) in enumerate(s.PILA): o.append(dict(n=n,capa='del',a=s.cen(s.Ff,s.ef,t*30),M=s.pon(s.Ff,s.ef,t,des,esc),som=0))
        return o
    piel=False
    def corrige(s,k,al,E0):
        """dentro del disco de detrás la silueta solo conserva mano y reloj (no el disco original)"""
        if not s.piel: return al
        x,y,a,b=s.eb; m=np.zeros((1920,1080),np.uint8); cv2.ellipse(m,((x,y),(2.2*a,2.2*b),0),255,-1); m=cv2.warpAffine(m,s.af(s.Fb,k)[:2],(1080,1920)); ys,xs=np.where(m>0)
        if not len(ys): return al
        q=(slice(ys.min(),ys.max()+1),slice(xs.min(),xs.max()+1)); e=E0[q]; p=((e[...,0]>e[...,2]*1.13)&(e[...,0]>.10)).astype(np.uint8); n_=np.ones((3,3),np.uint8); p=cv2.morphologyEx(cv2.morphologyEx(p,cv2.MORPH_OPEN,n_,iterations=2),cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(31,31))); p=cv2.GaussianBlur(cv2.dilate(p,n_).astype(np.float32),(0,0),1.5); o=al.copy(); f=(m[q]>0); o[q][...,0]=np.where(f,al[q][...,0]*p,al[q][...,0]); return o
    def vara(s,k,capa):
        """máscara del trozo de barra que queda por delante de la comida, y su sombra"""
        c=s.cen(s.Ff,s.ef,k); b=s.cen(s.Fb,s.eb,k); d=c-b; es=np.sqrt(abs(np.linalg.det(s.af(s.Ff if capa=='del' else s.Fb,k)[:2,:2]))); des=s.PILA[-1][1] if capa=='del' else 0
        if capa=='del': p0,p1=c+d*(des+s.antes),c+d*s.mu; h0,h1=s.hv[0]*es,s.hv[1]*es
        else: p0,p1=b,b+d*.34; h0,h1=s.hs*es,s.hs*1.25*es
        u=(p1-p0)/np.linalg.norm(p1-p0); n=np.array([-u[1],u[0]]); P=np.array([p0+n*h0,p1+n*h1,p1-n*h1,p0-n*h0]); m=np.zeros((1920,1080),np.uint8); cv2.fillConvexPoly(m,np.round(P*16).astype(np.int32),255,cv2.LINE_AA,4); cv2.circle(m,tuple(np.round(p0*16).astype(int).tolist()),int(h0*16),255,-1,cv2.LINE_AA,4)
        if capa=='del': cv2.ellipse(m,(tuple(map(float,p1)),(2*h1*.75,2*h1*1.02),math.degrees(math.atan2(u[1],u[0]))),255,-1,cv2.LINE_AA)
        m=cv2.GaussianBlur(m,(0,0),1.1).astype(np.float32)/255; so=cv2.GaussianBlur(np.roll(m,(int(16*es),int(7*es)),(0,1)),(0,0),11*es)*.55; return m[...,None],so[...,None]
class B330(Discos):
    nombre='la-cena-de-tu-abuela'; clip='c076'; tramo=(19.3,27.3,1); ef=(290,548,211,216); eb=(618,850,117,117); res=900
    PZ=dict(f=(lambda K: K.tortilla(),qm(Zr(-.38),qm(Xr(-.24),CARA)),{}),b=(lambda K: K.tortilla(seed=12),qm(Zr(-.30),qm(Xr(-.18),CARA)),{})); G=.36; tinte=(1.06,.78,.50); cubre=1.085; hv=(18,29); piel=True; PILA=[('f',0.,1.)]
    TX=[(0,3.3,'La mejor cena|después de la fuerza|*ya la hacía*|*tu abuela*',290,56,'ExtraBold',None,735,430),(3.3,5.9,'3 huevos + patata:|*24 g de proteína*|y *35 g de hidratos*',290,50,'ExtraBold',None,735,430),(5.9,99,'¿Con cebolla|o *sin cebolla*?',290,64,'ExtraBold',None,735,430)]
    def golpes(s): return []
    def sonido(s,M): fondo(M,s,True,False); [tic(M,t,.2) for t in (3.3,5.9)]; remate(M,5.9,.5); M.pon(0,M.golpe(110,45),.4,0,.2)
class B329(Discos):
    nombre='2-entrenos-en-un-dia'; G=.46; tinte=(1.05,.84,.60); cubre=1.13; clip='c090'; tramo=(8.5,16,1); ef=(333,1326,191,194); eb=(628,1119,94,107); res=900; mu=.50; hv=(27,31); hs=11.
    PZ=dict(f=(lambda K: K.bagel(),qm(Zr(.30),qm(Xr(-.12),CARA)),{}),b=(lambda K: K.bagel(seed=6),qm(Zr(.30),qm(Xr(-.08),CARA)),{})); PILA=[('f',0.,1.)]
    TX=[(0,2.9,'Entrenas *2 veces* en un día:|entre medias, *carga esto*',280,68),(2.9,5.3,'1 g de hidratos por kilo|*cada hora, 4 horas*',280,70),(5.3,99,'1 bagel =|*56 g de hidratos*',280,80)]
    def sonido(s,M): fondo(M,s,True,False); [tic(M,t,.2) for t in (2.9,5.3)]; remate(M,5.3,.5); M.pon(0,M.golpe(110,45),.4,0,.2)
class B328(Discos):
    nombre='cargas-la-barra-y-el-plato'; clip='c057'; tramo=(.3,6.1,1); ef=(358,854,131,198); eb=(968,873,107,126); res=900; mu=.50; hv=(24,26); hs=9.; cubre=1.10
    PZ=dict(f=(lambda K: K.plato(),qm(Zr(-.80),CARA),{}),b=(lambda K: K.plato(n='plato2',seed=62),qm(Zr(-.45),CARA),{})); PILA=[('f',0.,1.)]
    TX=[(0,2.5,'Cargas la barra.|*¿Y el plato?*',290,88),(2.5,4.3,'Después de la fuerza:|*25-30 g de proteína*',290,72),(4.3,99,'Y repítelo|*4 veces al día*',290,84)]
    def sonido(s,M): fondo(M,s,True,False); [tic(M,t,.2) for t in (2.5,4.3)]; remate(M,2.5,.5); M.pon(0,M.golpe(110,45),.4,0,.2)
class B334(Piezas):
    nombre='5-barras-de-pan'; clip='c021'; HC,HY=1.5,1172.; luz='gris'; col_suelo=(.14,.17,.07); G=.50; tinte=(1.06,.88,.68); halo=.6; mat_jan=False; TC=[3.6,4.35,5.1,5.75,6.4]; polvo_col=(.16,.15,.10)
    def __init__(s): a=indices(s.clip,4.1,7.3,1); b=np.unique(indices(s.clip,7.3,9.9,.5)); s.I=np.r_[a,b[1:],b[::-1][1:34]]; s.k0=len(a)-4; s.NF=len(s.I); s.prepara()
    def prepara(s): J=s.I[s.k0:]; r=int(len(J)*.6); T=fija(s.clip,J,True,r); s.T=np.concatenate([np.repeat(T[:1],s.k0,0),T])
    def n(s,t): return sum(t>=a for a in s.TC)
    TX=[(0,3.2,'La carga de hidratos antes|de un maratón, *en pan*:',280,66),(3.6,7.0,lambda t: '*'+str(sum(t>=a for a in B334.TC))+'*',300,170,'Black',lambda t: max([a for a in B334.TC if a<=t],default=0)),(3.6,7.0,lambda t: 'barra' if t<4.35 else 'barras',475,60,'Bold'),(7.0,99,'*5 barras en un día*',300,82),(7.0,99,'650 g de hidratos si pesas 65 kg',405,44,'Bold')]
    SIT=[(-3.6,15.5,1.9),(3.3,17,2.0),(.2,13,1.9),(-2.0,9.2,1.7),(2.3,9.6,1.7)]
    def golpes(s): return [dict(t=a,p=(x,y,0),f=.9,polvo=1.2,r=.9) for a,(x,y,_) in zip(s.TC,s.SIT)]
    def obj(s): q=qm(qm(Yr(-.33),Yr(math.pi/2)),Xr(math.radians(72))); return dict(h=(lambda K: K.baguette(),0.,12.,1.18*1.9,q,1.9,dict(hold=True)),v=(lambda K: K.baguette(),0.,12.,1.6*1.9,q,1.9,dict(som=False,rebote=False)))
    def dibuja(s,t):
        o=[]
        for i in np.argsort([-y for _,y,_ in s.SIT]):
            x,y,e=s.SIT[i]; u=t-s.TC[i]; a=s.px(x,y,0); g=12./a[2]*e/1.9; 
            if u<-.5: continue
            if u<0: r=-u*26.; o.append(dict(n='v',a=a[:2],dx=-math.sin(.33)*r*s.F/a[2],alt=(math.cos(.33)*r-.42*e)*s.F/a[2],s=g,som=0))
            else: o.append(dict(n='h',a=a[:2],s=g*(1+.0*u),rot=.05*math.exp(-u*5)*math.sin(u*46)))
        return o
    def sonido(s,M): fondo(M,s,False,False); caidas(M,s,.45,1.2); M.pon(2.0,M.silbido(.6,1500,500),.2); remate(M,7.0,.6)
class B327(Piezas):
    nombre='que-hacer-con-la-bascula'; clip='c055'; F,HC,HY=1500.,1.46,850.; luz='contraluz'; col_suelo=(.30,.30,.30); G=.60; capas=('tras','del'); suelo=False; res=900
    KF=[(51,677,1005,300,.9,.2),(54,260,1084,300,.9,.3),(57,75,1131,300,.5,.5),(60,108,1143,300,.85,.5),(63,334,1072,270,.5,.3),(66,560,960,250,.4,.1),(69,694,820,250,.6,0),(72,765,741,280,.95,-.05),(75,795,713,290,1,-.08),(78,788,718,290,1,-.06),(81,803,740,290,1,0),(84,802,765,290,1,.05),(87,742,803,270,.85,.1),(90,594,834,240,.4,.1),(93,400,885,250,.5,0),(96,252,957,290,1,-.1),(99,190,1040,310,.9,-.3),(102,325,1122,320,.6,-.2),(105,681,1138,330,.95,0),(108,915,1102,330,1,.2),(111,905,1019,300,1,.2),(114,790,909,250,.55,.2),(117,606,830,200,.4,0),(120,375,800,210,.5,-.2),(123,240,861,240,.9,-.2),(126,392,1051,260,.9,0),(129,751,985,240,.85,.3),(132,665,676,215,1,.5),(135,604,505,185,1,.9),(138,553,415,165,1,1.3),(142,515,350,145,1,1.9),(148,485,325,128,1,2.8),(155,467,345,115,1,3.9),(162,458,430,106,1,5.0),(170,450,585,98,1,6.2),(178,444,800,92,1,7.3),(181,442,880,90,1,7.6),(184,440,845,89,1,8.0),(187,438,880,88,1,8.3),(190,437,882,88,1,8.3),(200,437,882,88,1,8.3)]
    def __init__(s):
        from scipy.interpolate import PchipInterpolator as P; J=indices('c055',1.0,7.27,1); n=np.r_[np.arange(51,72),np.arange(72,86,.4),np.arange(86,150),np.arange(150,len(J)-1.01,.7)]; s.n_=n; s.I=J[np.floor(n+1e-6).astype(int)]; s.frac=n-np.floor(n+1e-6); s.NF=len(s.I); Kf=np.array(s.KF,float); s.kf=P(Kf[:,0],Kf[:,1:]); s.T=None; s.TR=float(np.searchsorted(n,129.5))/30; s.TA=float(np.searchsorted(n,181))/30
        s.TX=[(0,s.TR,'Qué hacer con la báscula|si quieres *correr más rápido*',280,68),(s.TR+.7,99,'Mide esto:|*marcas, sueño y energía*',280,70)]
    def golpes(s): return [dict(t=s.TA,p=(*s.sue(292,884),0),f=.9,polvo=2.2,r=5.,col=(.22,.21,.14))]
    def obj(s): return dict(b=(lambda K: K.bascula(),0.,3.,1.3,CARA,1.,dict(n=24,eje=(1,0,0),som=False,rebote=False,az=1.3,spp=20)))
    def dibuja(s,t):
        n=float(np.interp(t*30,np.arange(s.NF),s.n_)); x,y,w,sx,ro=s.kf(n); lib=n>=130; x-=150*rampa(n,140,176); i=int(round((n-130)*.9))%24 if lib and n<181 else (5 if n>=181 else 0); capa='tras' if 61.5<n<70.5 or 88.5<n<94.5 or 115.5<n<121 else 'del'; return [dict(n='b',i=i,capa=capa,a=(x,y),s=w/(s.F/3.),sx=1. if lib else sx,rot=ro,som=0)]
    def sonido(s,M): fondo(M,s,False,False,tierra=True) if False else fondo(M,s,False,False); M.pon(s.TR-.9,M.silbido(.9,300,1500),.30,0,.15); M.pon(s.TR-.02,M.silbido(.8,1700,400),.3,0,.25); M.pon(s.TA,M.golpe(90,40),.8,0,.3); M.pon(s.TA+.02,M.crujido(.4,60,1800,8000),.35,0,.3); remate(M,s.TR+.1,.5)
def bpy_obj(me):
    import bpy; o=bpy.data.objects.new(me.name,me); bpy.context.scene.collection.objects.link(o); o.rotation_mode='QUATERNION'; return o
def carga(r): return globals()[r]()
