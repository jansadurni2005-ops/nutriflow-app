import numpy as np, math, mujoco, json
from camara import *
rng=np.random.default_rng(11); FPS=30; L0=3.6
# tiempo: fotograma de salida -> fotograma de origen (60 fps). Empieza a velocidad real y acaba a media velocidad
s=[0.];
while s[-1]<400:
    x=s[-1]; t=min(1,max(0,(x-95)/95)); u=min(1,max(0,(x-362)/14)); s.append(x+2-t*t*(3-2*t)-.5*u)
SRC=np.array(s[:-1]); NF=len(SRC); ts=SRC/60; jan=lambda src: max(0.3,3.19+(300-src)*.0817)
at=lambda o: float(np.interp(o*FPS,np.arange(NF),SRC))
# (segundo de salida del golpe, lateral, distancia)
G=[(.42,-.75,8.6),(.95,2.6,27),(1.45,5.0,14.5),(2.1,.6,26),(2.6,-.7,16.5),(3.1,3.2,20),(3.7,1.0,24),(4.1,5.2,16),(4.5,2.3,19),(4.9,.5,18),(5.25,4.0,11.5),(5.6,2.9,15),(5.95,-.5,17)]
k=6.3
for i in range(12):
    z=jan(at(k)); G.append((k,[1.6,3.2,.4,2.4,-.4,1.4,3.6,.6,2.2,1.2,-.5,1.9][i],max(8.6,z+[3.6,4.4,3.8,5.,4.2,4.,5.,4.6,5.6,6.,5.6,6.4][i]))); k+=.2
G.append((8.98,.15,6.4))
xs=[0,.02,.06,.11,.17,.28,.45,.62,.78,.88,.94,.965,.985,1]; ys=[.20,.20,.19,.24,.52,.86,1.0,.99,.86,.62,.34,.22,.19,.13]
ARC=[1.15,.95,1.3]
def caps(L,arco):
    f=np.linspace(.07,.93,7); th=(f-.5)*arco; R=L/arco; v=np.linspace(0,1,120); zc=(-R*np.cos((v-.5)*arco)).mean(); P=np.c_[R*np.sin(th),0*th,-R*np.cos(th)-zc]; r=np.interp(f,xs,ys)*L*.084
    return [(P[i],P[i+1],(r[i]+r[i+1])/2) for i in range(6)]
X=['<mujoco><option timestep="0.0008" gravity="0 0 -9.8" integrator="implicitfast" cone="elliptic"/><worldbody><geom type="plane" size="200 200 1" friction="0.9 .01 .004" solref="0.02 0.38"/>']
w=pista(-1.76-.25,40); X.append(f'<geom type="box" size=".25 60 .9" pos="{w[0]} {w[1]} .9" euler="0 0 {math.degrees(YAW)}" friction=".6 .01 .004"/>')
B=[]
for i,(o,l,d) in enumerate(G):
    L=L0*rng.uniform(.94,1.06); k3=i%3; cs=caps(L,ARC[k3]); B.append(dict(L=L,k=k3,o=o))
    X.append(f'<body name="b{i}" pos="{i*6} 0 -60"><freejoint/>'+''.join(f'<geom type="capsule" fromto="{" ".join(f"{q:.4f}" for q in (*a,*b))}" size="{r:.4f}" density="260" friction="0.9 .01 .004" solref="0.02 0.38"/>' for a,b,r in cs)+'</body>')
m=mujoco.MjModel.from_xml_string(''.join(X)+'</worldbody></mujoco>'); d=mujoco.MjData(m)
m.geom_contype[:]=1; grav=m.body_gravcomp; act=[False]*len(G); SP=[]
for i,(o,l,dd) in enumerate(G):
    px_,py=pista(l,dd); zt=HC+py*math.tan(math.radians(34.8))+2.6; v0=15.; h=zt-.9; tf=(-v0+math.sqrt(v0*v0+2*9.8*h))/9.8; SP.append((at(o)/60-tf,px_,py,zt,v0,tf))
    m.body_gravcomp[i+1]=1
# los que esperan no chocan: se aparcan muy lejos
Q=np.zeros((NF,len(G),7)); imp=[None]*len(G); q0=[]
for i in range(len(G)):
    yaw=rng.uniform(0,2*math.pi) if i not in (0,25) else [YAW+math.pi/2+.12,0,.35][0 if i==0 else 2]; pit=rng.uniform(-.9,.9) if i not in (0,25) else [1.15,.16][i>0]; rol=rng.uniform(0,6.28) if i not in (0,25) else [1.2,1.4][i>0]
    cy,sy,cp,sp,cr,sr=*(f(a/2) for a in (yaw,) for f in (math.cos,math.sin)),*(f(a/2) for a in (pit,) for f in (math.cos,math.sin)),*(f(a/2) for a in (rol,) for f in (math.cos,math.sin))
    q0.append([cr*cp*cy+sr*sp*sy,sr*cp*cy-cr*sp*sy,cr*sp*cy+sr*cp*sy,cr*cp*sy-sr*sp*cy])
d.qpos[:]=np.concatenate([[i*6+300,0,40,1,0,0,0] for i in range(len(G))]); t0=min(0,min(x[0] for x in SP))-.01; d.time=t0; fr=0
# también antes de t=0 para que el primero ya venga cayendo
while fr<NF:
    for i,(tt,x,y,z,v0,tf) in enumerate(SP):
        if not act[i] and d.time>=tt:
            act[i]=True; m.body_gravcomp[i+1]=0; d.qpos[i*7:i*7+7]=[x,y,z,*q0[i]]; d.qvel[i*6:i*6+6]=[0,rng.uniform(-.6,.2),-v0,*(rng.uniform(-2.2,2.2,3)*(1 if i<25 else .12))]
    mujoco.mj_step(m,d)
    for i in range(len(G)):
        if act[i] and imp[i] is None:
            for c in range(d.ncon):
                b1,b2=m.geom_bodyid[d.contact.geom1[c]],m.geom_bodyid[d.contact.geom2[c]]
                if i+1 in (b1,b2) and 0 in (b1,b2): imp[i]=(d.time,d.contact.pos[c].tolist()); break
    while fr<NF and d.time>=ts[fr]: Q[fr]=d.qpos.reshape(-1,7); fr+=1
of=lambda t: float(np.interp(t*60,SRC,np.arange(NF)))/FPS
np.savez('sim24.npz',Q=Q,SRC=SRC,L=[b['L'] for b in B],k=[b['k'] for b in B]); I=[dict(t=round(of(a[0]),3),p=[round(z,3) for z in a[1]]) for a in imp]; [a.update(src=round(imp[j][0]*60,2),v=15+0*j) for j,a in enumerate(I)]; json.dump(I,open('imp24.json','w'))
# migas de césped y caucho que saltan en cada golpe (posiciones por fotograma)
g=np.random.default_rng(5); PT=[]; 
for a in I:
    n=150; x,y,_=a['p']; r=g.uniform(.1,1.1,n); an=g.uniform(0,2*np.pi,n); lat=x*N[0]+y*N[1]
    PT.append(dict(t=a['src']/60,p0=np.c_[x+r*np.cos(an),y+r*np.sin(an),0*r+.03],v=np.c_[np.cos(an)*g.gamma(2,.8,n),np.sin(an)*g.gamma(2,.8,n),g.gamma(2.4,1.0,n)],tam=g.uniform(.005,.017,n)*g.choice([1,1,1.6],n),ej=g.normal(size=(n,3)),w=g.uniform(-9,9,n),c=np.where(g.random(n)<.25,2,0 if lat<1.43 else 1)))
np.savez('part24.npz',**{k:np.stack([q[k] for q in PT]) for k in PT[0]})
print('fotogramas',NF,round(NF/30,2),'s · golpes',[a['t'] for a in I]); print('penetración mínima z', round(float(Q[-1,:,2].min()),2),'velocidad final',round(float(np.abs(d.qvel).max()),2))

import cv2
mal={}
for fr in range(NF):
    i=int(round(SRC[fr])); z=3.19+(300-i)*.0817
    if z<1.2: break
    m=cv2.imread(f'a24/m{i:04d}.png',0)>80
    for b in range(len(G)):
        q=Q[fr,b]
        if q[0]>200: continue
        w_,x_,y_,z_=q[3:]; Rm=np.array([[1-2*(y_*y_+z_*z_),2*(x_*y_-w_*z_),2*(x_*z_+w_*y_)],[2*(x_*y_+w_*z_),1-2*(x_*x_+z_*z_),2*(y_*z_-w_*x_)],[2*(x_*z_-w_*y_),2*(y_*z_+w_*x_),1-2*(x_*x_+y_*y_)]])
        for a,bb,r in caps(B[b]['L'],ARC[B[b]['k']]):
            X_,Y_,D_=px(*(Rm@((a+bb)/2)+q[:3]))
            if D_<z-.2 and D_>.5 and 0<=X_<1080 and 0<=Y_<1920:
                r2=int(r*F/D_); 
                if m[max(0,int(Y_)-r2):int(Y_)+r2,max(0,int(X_)-r2):int(X_)+r2].any(): mal.setdefault(b,[]).append(fr); break
print('delante de Jan:',{b:(v[0],v[-1],len(v)) for b,v in mal.items()})
