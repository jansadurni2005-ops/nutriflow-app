from sonido import *; from cam22t import *; from cam22 import px,pose
z=np.load('sim22.npz'); q=z['q'][:,:,:3]; D=NF/30; m=Mezcla(D,9); ti=KI/30
ps=pasos('a22',SRC[:44],60,3); print('pasos',np.round(ps,2),'despegue',round(float(np.interp(146,SRC[:60],np.arange(60)))/30,2),'caída',round(ti,2))
m.ambiente(250,1100,.012); m.ambiente(2600,7000,.002)
ps=[.23,.52,.77,1.02,1.27]
for j,t in enumerate(ps): m.pon(t-.03,m.paso(),.42+.05*j,-.2+.05*j,.12); m.pon(t-.03,m.golpe(110,60,.18,24,.4,.1),.10,0,.05)
# clavada de la pértiga + crujido al doblarse
t0=float(np.interp(147,SRC[:60],np.arange(60)))/30; m.pon(t0,m.ladrillo(),.35,-.5,.3); m.pon(t0,m.golpe(140,60,.5,9,.6,.3),.45,-.4,.25)
d=1.3; t=m.t(d); f=170+90*t/d+14*np.sin(2*np.pi*5*t); y=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*np.exp(-((t-.55)/.35)**2); m.pon(t0+.05,bp(y,300,1400)*(.6+.4*np.sin(2*np.pi*31*t)),.05,-.3,.3)
# vuelo: el aire crece, se aguanta la respiración arriba y silba al caer
sb=m.silbido(1.1,500,1500); m.pon(t0+.1,sb,.20,-.1,.3); m.pon(ti-.75,m.subida(.72,60,120),.22,0,.15); sb=m.silbido(.55,2200,300); m.pon(ti-.52,sb,.42,-.35,.25)
# caída: golpe blando y enorme, aire que sale y nubes que saltan
m.pon(ti+.02,m.golpe(95,24,2.6,1.9,.9,.12),1.25,-.1,.5); t=m.t(1.4); m.pon(ti+.02,lp(m.ruido(1.4),900)*np.exp(-t*4.2)*(1-np.exp(-t*60)),1.5,-.1,.45); m.pon(ti+.05,bp(m.ruido(1.1),900,4200)*np.exp(-m.t(1.1)*5)*(1-np.exp(-m.t(1.1)*25)),.38,.1,.3)
def blando(s): t=m.t(.22); f=150+m.g.uniform(-25,45)+120*np.exp(-t*40); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*26)*s+lp(m.ruido(.22),700)*np.exp(-t*40)*1.2*s
dt=np.maximum(np.diff(TM),1e-4); v=np.diff(q,axis=0)/dt[:,None,None]; a=np.linalg.norm(np.diff(v,axis=0),axis=2); E=[(k+1,b,a[k,b]) for k,b in zip(*np.where(a>1.6)) if k>KI+6]; E.sort(key=lambda e:-e[2]); E=E[:170]; print('botes',len(E))
for k,b,f in E: x,yy,_=q[k,b]; m.pon(k/30+m.g.uniform(0,.03),blando(min(1.6,f/3)),.20*min(1.5,4.5/max(1.2,yy)),float(np.clip(x/2.5,-.9,.9)),.15)
m.fin('son22.wav',cola=1.2,sala=.55,brillo=4200)
