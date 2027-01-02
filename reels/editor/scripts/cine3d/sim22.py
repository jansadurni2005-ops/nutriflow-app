import numpy as np, mujoco, cv2; from cam22 import *; from cam22t import *
rng=np.random.default_rng(11); N=85
# trayectoria de Jan: centro de su silueta llevado a su profundidad
I=np.arange(150,270); T_=[]
for i in I:
    m=cv2.imread(f'a22/m{i:04d}.png',0)>128; n,l,st,c=cv2.connectedComponentsWithStats(m.astype(np.uint8)); b=1+st[1:,4].argmax(); u,v=c[b]; y=np.interp(i,[145,258],[4.3,6.35]); R,C=pose(i); d=R.T@np.array([(u-540)/F,(v-960)/F,1.]); T_.append(C+d*((y-C[1])/d[1]))
T_=np.array(T_); from scipy.signal import savgol_filter as sg; T_=sg(T_,11,2,axis=0); print('Jan i=200,240,249,258,268',[T_[i-150].round(2).tolist() for i in (200,240,249,258,268)]); np.save('jan22.npy',np.c_[I,T_])
def J(t):   # posición según tiempo de física; tras el final se queda hundido
    i=np.clip(IC+t*60,150,266); return np.array([np.interp(i,I,T_[:,q]) for q in range(3)])
# contorno: colchoneta (z=0) y pista (z=-0.8)
X=['<mujoco><option timestep="0.002" gravity="0 0 -9.8" integrator="implicitfast" iterations="40" density="1.2"/><size memory="600M"/><worldbody>','<geom type="plane" pos="0 0 -.8" size="40 40 1" friction="1 .02 .003" solref=".02 .6"/>']
caja=lambda x0,x1,y0,y1,z1=0.: X.append(f'<geom type="box" pos="{(x0+x1)/2} {(y0+y1)/2} {(z1-.8)/2-.0}" size="{(x1-x0)/2} {(y1-y0)/2} {(z1+.8)/2}" friction="1 .02 .004" solref=".03 .55"/>')
caja(-7,-.1,2.95,8.0); caja(-.62,1.2,1.75,4.3); caja(-.1,1.5,7.0,8.2)
X.append('<body name="jan" mocap="true" pos="0 0 9"><geom type="ellipsoid" size=".62 .34 .30" friction=".4 .01 .001"/><geom type="sphere" pos=".7 0 .05" size=".2"/></body>')
L=[]
for k in range(N):
    D=rng.uniform(.34,.40); h=D*rng.uniform(.92,1.18); L.append((D,h)); x,y=rng.uniform(-2.5,-.5),rng.uniform(4.9,7.2); q=rng.normal(size=4); q/=np.linalg.norm(q)
    X.append(f'<body pos="{x:.3f} {y:.3f} {.4+.12*k:.3f}" quat="{" ".join(f"{a:.3f}" for a in q)}"><freejoint/><geom type="cylinder" size="{D/2*.93:.4f} {h/2*.93:.4f}" density="42" friction=".9 .02 .006" solref=".028 .5" solimp=".6 .95 .05"/></body>')
m=mujoco.MjModel.from_xml_string(''.join(X)+'</worldbody></mujoco>'); d=mujoco.MjData(m); d.mocap_pos[0]=[0,0,30]
# paredes provisionales invisibles: empuja hacia dentro mientras se amontonan
while d.time<9:
    p=d.qpos.reshape(N,7); v=d.qvel.reshape(N,6); v[:,0]+=.002*25*((p[:,0]<-2.75)*1.-(p[:,0]>-.38)); v[:,1]+=.002*25*((p[:,1]<4.45)*1.-(p[:,1]>7.45)); mujoco.mj_step(m,d)
    if d.time>6: v*=.99
p0=d.qpos.copy(); z=p0.reshape(N,7); print('montón: x',z[:,0].min().round(2),z[:,0].max().round(2),'y',z[:,1].min().round(2),z[:,1].max().round(2),'z máx',z[:,2].max().round(2),'sobre la colchoneta',(z[:,2]>0).sum())
qq=np.zeros((NF,N,7),np.float32); k=0; d.qvel[:]=0; t0=max(TM[0],-.6); d.time=0; off=-t0; imp=False; ev=[]
for k in range(NF):
    while d.time-off<TM[k]:
        t=d.time-off; a=J(t); d.mocap_pos[0]=a+[.05,0,0]; 
        if not imp and t>=.045:   # empujón extra para que el montón estalle
            imp=True; r=z[:,:3]-a; dd=np.linalg.norm(r,axis=1); w=np.exp(-(dd/1.45)**2); u=r/dd[:,None]; v=d.qvel.reshape(N,6); hz=np.clip((z[:,2]-.15)/.45,0,1); v[:,2]+=w*(2.8+10.2*hz+rng.uniform(0,3.4,N)*hz); v[:,0]+=w*(u[:,0]*(2+2.5*hz)+.9+rng.normal(0,.5,N)); v[:,1]+=w*(u[:,1]*(1.6+1.6*hz)-1.2*hz*rng.uniform(0,2.4,N)); v[:,3:]+=rng.normal(0,6,(N,3))*w[:,None]
        mujoco.mj_step(m,d)
        if t>.1:
            for c in range(d.ncon):
                pass
    qq[k]=d.qpos.reshape(N,7)
np.savez('sim22.npz',q=qq,L=np.array(L)); print('final: caídas al suelo',(qq[-1,:,2]<-.1).sum(),'altura máx en vuelo',qq[KI:,:,2].max().round(2),'más cerca de la cámara y',qq[KI:,:,1].min().round(2))
