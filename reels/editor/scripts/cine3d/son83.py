from sonido import *; from cam83 import *
z=np.load('sim83.npz'); q=z['q'][:,:,:3]; D=NF/30; m=Mezcla(D,5); T0,TC,TBk,g1,g2=[int(a) for a in z['T']]; ts=np.arange(NF)/30
ps=pasos('a83',SRC,30,3); print('pasos',np.round(ps,2))
m.ambiente(400,1800,.007); m.ambiente(3000,8000,.0035,.4)   # hojas
# caída del muro
sb=m.silbido(TC/30,1500,200); m.pon(0,sb,.5,0,.2); m.pon(TC/30,m.golpe(120,27,1.6,3.2,.9,.5),1.15,0,.45); m.pon(TC/30,m.crujido(1.1,90,1400,6500),.22,0,.2)
for _ in range(14): m.pon(TC/30+abs(m.g.normal(0,.05)),m.ladrillo(),.18,m.g.uniform(-.7,.7),.2)
# pasos acercándose por detrás del muro (apagados) y después delante
for t in ps:
    k=t*30; 
    if k<TC+4: m.pon(t-.03,m.paso(True),.10,-.5,.1)
    elif k<TBk: m.pon(t-.03,lp(m.paso(),420),.10+.34*(k/TBk)**2,-.2,.35)
    else: m.pon(t-.03,m.paso(True),.34,float(np.interp(k,[TBk,225],[-.2,.7])),.12)
# dos golpes por detrás
for k,g in ((g1,.55),(g2,.85)): m.pon(k/30,m.golpe(150,46,.7,7,.9,.35),g,-.15,.5); m.pon(k/30+.01,m.crujido(.6,int(40*g),1200,5200),.16,-.15,.2); [m.pon(k/30+abs(m.g.normal(0,.03)),m.ladrillo(),.22*g,-.2,.3) for _ in range(5)]
m.pon((TBk-36)/30,m.subida(1.2,45,90),.30,0,.1)
# rotura
t=TBk/30; m.pon(t,m.golpe(170,25,2.6,1.7,1.1,.9),1.3,0,.55); m.pon(t,bp(m.ruido(.9),300,6500)*np.exp(-m.t(.9)*7),.75,0,.35); m.pon(t,m.crujido(2.4,420,900,7500,2.2),.30,0,.25)
# cada golpe de ladrillo de la simulación: cambio brusco de velocidad
v=np.diff(q,axis=0)*30/np.maximum(np.gradient(SRC)[1:],.2)[:,None,None]; a=np.linalg.norm(np.diff(v,axis=0),axis=2); E=[(k+1,b,a[k,b]) for k,b in zip(*np.where(a>2.2)) if k>TBk+2]; E.sort(key=lambda e:-e[2]); E=E[:420]; print('golpes de ladrillo',len(E))
for k,b,f in E:
    x,y,_=q[k,b]; m.pon(k/30+m.g.uniform(0,.033),m.ladrillo(),.085*min(2.2,f/3)*min(1.6,3.5/max(1,y)),float(np.clip(x/2.2,-.9,.9)),.12)
m.fin('son83.wav',cola=1.1,sala=.75,brillo=4800)
