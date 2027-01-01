import numpy as np, math, mujoco, json, cv2
from cam83 import *
rng=np.random.default_rng(4)
# trayectoria de Jan a partir de su silueta
I=[];Zs=[];Xs=[]
for i in range(299,386,2):
    m=cv2.imread(f'a83/m{i:04d}.png',0)>128; n,l,st,c=cv2.connectedComponentsWithStats(m.astype(np.uint8)); j=1+st[1:,4].argmax(); x,y,w,h,a=st[j]; I.append(i); Zs.append(F*1.8/h*(1.03)); ys,xs=np.where(l==j); t=ys<y+h*.45; Xs.append((xs[t].mean()-CX)/F*Zs[-1])
p=np.polyfit(I,Zs,1); px_=np.polyfit(I,Xs,2); ZJ=lambda i: np.polyval(p,i); XJ=lambda i: np.polyval(px_,i); print('Jan z(352)',ZJ(352).round(2),'x',XJ(352).round(2),'z(385)',ZJ(385).round(2),'m/s',(-p[0]*30).round(2)); np.save('jan83.npy',np.array([[ZJ(i),XJ(i)] for i in range(0,460)]))
# muro
bw,bh,bd=.30,.145,.19; filas=21; x0=-2.55; col=18; B=[]
for f in range(filas):
    o=(f%2)*bw/2
    for c in range(-(f%2),col): B.append((x0+o+c*bw+bw/2,ZW,f*bh+bh/2))
B=np.array(B); n=len(B); xi,zi=XJ(352),1.0; print('ladrillos',n,'muro',B[:,0].min()-bw/2,B[:,0].max()+bw/2,'alto',filas*bh)
X=['<mujoco><option timestep="0.0015" gravity="0 0 -9.8" integrator="implicitfast" iterations="30"/><size memory="400M"/><worldbody><geom type="plane" size="50 50 1" friction="0.9 .02 .005" solref="0.015 0.6"/>']
X.append(f'<body name="jan" mocap="true" pos="{xi} 8 0.95"><geom type="capsule" size=".24" fromto="0 0 -.66 0 0 .62" friction=".3 .01 .001"/></body>')
for i,(a,b,c) in enumerate(B): X.append(f'<body pos="{a:.4f} {b:.4f} {c:.4f}"><freejoint/><geom type="box" size="{bw/2-.0012} {bd/2} {bh/2-.0006}" density="1500" friction=".7 .02 .004" solref="0.012 0.7"/></body>')
m=mujoco.MjModel.from_xml_string(''.join(X)+'</worldbody></mujoco>'); d=mujoco.MjData(m); mujoco.mj_forward(m,d)
q=np.zeros((NF,n,7)); q0=d.qpos.reshape(n,7).copy()
# antes de romper: cae del cielo, vibra y recibe dos golpes por detrás
r=np.hypot((B[:,0]-xi)/.95,(B[:,2]-zi)/1.15); ab=np.exp(-r**2*1.6); ru=rng.uniform(.25,1,n); G=[(95,.030),(111,.075)]; T0=4; TC=11; gir=rng.normal(0,1,(n,3))
def previo(k):
    z=q0.copy(); 
    if k<TC: z[:,2]+=6.2*(1-((k-T0)/(TC-T0))**2 if k>T0 else 1)
    else: z[:,2]+=0
    of=sum(A*(1-math.exp(-(k-g)/1.2)*math.cos((k-g)*1.7)) if k>=g else 0 for g,A in G); z[:,1]-=ab*ru*of
    a=gir*(ab*of*1.1)[:,None]; z[:,4:7]=a/2; z[:,3]=1; z[:,3:]/=np.linalg.norm(z[:,3:],axis=1,keepdims=True); return z
for k in range(TB): q[k]=previo(k)
d.qpos[:]=previo(TB-1).ravel(); v=np.zeros((n,6)); dx=B[:,0]-xi; dz=B[:,2]-zi; w=np.exp(-r**2*1.15); mk=r<1.45
v[:,1]=-w*rng.uniform(4.,13.,n)*mk; v[:,0]=w*mk*(dx*5.2+rng.normal(0,1.1,n)); v[:,2]=w*mk*(dz*3.4+rng.uniform(0,2.8,n)); v[:,3:]=rng.normal(0,8,(n,3))*(w*mk)[:,None]; d.qvel[:]=v.ravel()
ts=(SRC-SRC[TB])/30; k=TB; d.time=0
while k<NF:
    i=SRC[TB]+d.time*30; d.mocap_pos[0]=[XJ(i),ZJ(i)+.02,.95]; mujoco.mj_step(m,d)
    while k<NF and d.time>=ts[k]: q[k]=d.qpos.reshape(n,7); k+=1
np.savez('sim83.npz',q=q.astype(np.float32),B=B,T=[T0,TC,TB]+[g for g,_ in G]); print('fotogramas',NF,round(NF/30,2),'s; últimos: mín dist cámara',q[-1,:,1].min().round(2))

# migas: hojas que saltan al caer el muro + trozos de ladrillo y mortero en los golpes y en la rotura  (tiempo en segundos de simulación; antes de TB el plano va a velocidad real)
T=lambda k:(SRC[k]-SRC[TB])/30; g=np.random.default_rng(8); R=[]
def mete(n,t,p0,v,tam,c,hoja): R.append([np.full(n,t),p0,v,tam,c,np.full(n,hoja)])
n1=900; x=g.uniform(-2.3,2.5,n1); s_=g.choice([-1,1],n1,p=[.8,.2]); mete(n1,T(TC),np.c_[x,ZW+s_*g.uniform(.12,.5,n1),0*x+.02],np.c_[g.normal(0,.9,n1),s_*g.gamma(2.2,1.0,n1),g.gamma(2.2,.95,n1)],g.uniform(.008,.022,n1),g.choice([0,1,2],n1,p=[.5,.35,.15]),1)
for gk,A in G:
    n2=90; r_=g.normal(0,.45,(n2,2)); mete(n2,T(gk),np.c_[xi+r_[:,0],0*r_[:,0]+ZW-.12,np.clip(zi+r_[:,1]*1.3,.1,2.9)],np.c_[g.normal(0,.7,n2),-g.gamma(2,.55,n2),g.normal(.3,.8,n2)],g.uniform(.003,.009,n2),g.choice([3,4],n2),0)
n3=2600; r_=g.normal(0,.55,(n3,2)); w3=np.exp(-(r_[:,0]**2+r_[:,1]**2)*1.2); mete(n3,T(TB),np.c_[xi+r_[:,0],ZW-g.uniform(-.1,.12,n3),np.clip(zi+r_[:,1]*1.5,.05,3)],np.c_[r_[:,0]*5+g.normal(0,1.6,n3),-g.gamma(2.6,2.1,n3)*(.35+w3),r_[:,1]*4+g.normal(1.1,1.7,n3)],g.uniform(.0025,.010,n3)*g.choice([1,1,1,1,1,2.2],n3),g.choice([3,4],n3,p=[.65,.35]),0)
K=['t','p0','v','tam','c','hoja']; np.savez('part83.npz',ts=(SRC-SRC[TB])/30,**{k:np.concatenate([r[j] for r in R]) for j,k in enumerate(K)})
