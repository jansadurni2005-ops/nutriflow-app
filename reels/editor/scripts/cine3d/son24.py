from sonido import *
z=np.load('sim24.npz'); SRC=z['SRC']; NF=len(SRC); D=NF/30; m=Mezcla(D,3); G=json.load(open('imp24.json')); ps=pasos('a24',SRC,60); print('pasos',np.round(ps,2))
m.ambiente(180,900,.010); m.ambiente(2500,6000,.0016)
v=lambda t: float(np.interp(t*30,np.arange(NF),np.gradient(SRC)))/2   # 1 = velocidad real
for t in ps:
    if t<8.7: m.pon(t-.05,m.paso(),.20+.10*(t/8.7),.1,.12)
for j,q in enumerate(G):
    x,y,_=q['p']; d=np.hypot(x,y); a=np.clip((11/d)**.9,.28,1.25); pan=float(np.clip(x/d*2.2,-.8,.8)); lento=max(.5,v(q['t'])); k=1/lento
    sb=m.silbido(.42*min(1.5,k)); m.pon(q['t']-len(sb)/SR+.01,sb,.16*a,pan,.25)
    m.pon(q['t'],m.golpe(70+60*a*m.g.uniform(.8,1.15),30+8*m.g.random(),1.0+.5*(k-1),4.6/min(1.6,k)),.62*a,pan*.4,.22); m.pon(q['t'],m.chof(.35*min(1.6,k)),.42*a,pan,.2); m.pon(q['t']+.05,m.crujido(.7,int(26*a),900,4200),.10*a,pan,.15)
m.pon(5.2,m.subida(3.96),.24,0,.1); m.pon(9.159,m.golpe(140,26,2.4,2.0,.8,.5),1.15,0,.5); m.pon(9.16,m.chof(.6),.55,0,.4)
m.fin('son24.wav')
