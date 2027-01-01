# disco.py clip t0 t1 vel cx cy a b ang nombre : sigue un disco de la barra (elipse en el 1er fotograma) -> m/clip_nombre.npy (n,2,3) afín ref->fotograma
import sys,cv2,numpy as np; from nucleo import *
c,t0,t1,v=sys.argv[1],*map(float,sys.argv[2:5]); cx,cy,a,b,an=map(float,sys.argv[5:10]); nom=sys.argv[10]; I=indices(c,t0,t1,v); W2,H2=720,1280; e=W2/1080; G=[]
for i,y,u,vv in lee(c,sorted(set(map(int,I))),(W2,H2)): g=y.astype(np.float32); G.append(np.clip((g/g.max() if g.max()>2 else g)*255,0,255).astype(np.uint8)) 
n=len(G); M=np.zeros_like(G[0]); cv2.ellipse(M,((cx*e,cy*e),(2*a*e*.94,2*b*e*.94),an),255,-1); th=np.linspace(0,2*np.pi,90,endpoint=False); 
def afin(P,Q,full):
    f=cv2.estimateAffine2D if full else cv2.estimateAffinePartial2D; A,s=f(P,Q,method=cv2.RANSAC,ransacReprojThreshold=2.,maxIters=4000,confidence=.999); return A,(0 if s is None else int(s.sum()))
A=np.array([[1,0,0],[0,1,0.]]); out=[A.copy()]; orb=cv2.SIFT_create(1200,contrastThreshold=.02); k0,d0=orb.detectAndCompute(G[0],M); p0=np.float32([k.pt for k in k0]); bf=cv2.BFMatcher(); R=[]; vel=np.zeros(2)
for k in range(1,n):
    # predicción por flujo desde el anterior y afinado contra la referencia
    Mk=cv2.warpAffine(M,A,(W2,H2)); q=cv2.goodFeaturesToTrack(G[k-1],250,.01,5,mask=Mk); P1=None
    q1,st,_=cv2.calcOpticalFlowPyrLK(G[k-1],G[k],q,None,winSize=(31,31),maxLevel=5); q0,st2,_=cv2.calcOpticalFlowPyrLK(G[k],G[k-1],q1,None,winSize=(31,31),maxLevel=5); ok=(st.ravel()>0)&(np.linalg.norm(q0-q,axis=2).ravel()<1.2); D,ni=afin(q[ok],q1[ok],False) if ok.sum()>6 else (None,0)
    B=(np.vstack([D,[0,0,1]])@np.vstack([A,[0,0,1]]))[:2] if D is not None else A
    # contra referencia: llevar G0 a la predicción y flujo corto
    best,nb=B,0
    for _ in range(2):
        w=cv2.warpAffine(G[0],B,(W2,H2)); Mw=cv2.warpAffine(M,B,(W2,H2)); q=cv2.goodFeaturesToTrack(w,300,.01,5,mask=Mw)
        if q is None: break
        q1,st,_=cv2.calcOpticalFlowPyrLK(w,G[k],q,None,winSize=(25,25),maxLevel=3); q0,st2,_=cv2.calcOpticalFlowPyrLK(G[k],w,q1,None,winSize=(25,25),maxLevel=3); ok=(st.ravel()>0)&(np.linalg.norm(q0-q,axis=2).ravel()<1.); 
        if ok.sum()<10: break
        D,ni=afin(q[ok],q1[ok],False)
        if D is None or ni<12: break
        B=(np.vstack([D,[0,0,1]])@np.vstack([B,[0,0,1]]))[:2]; nb=ni
    if nb>=45:
        w=cv2.warpAffine(G[0],B,(W2,H2)); Mw=cv2.warpAffine(M,B,(W2,H2)); q=cv2.goodFeaturesToTrack(w,300,.01,5,mask=Mw); q1,st,_=cv2.calcOpticalFlowPyrLK(w,G[k],q,None,winSize=(25,25),maxLevel=2); q0,st2,_=cv2.calcOpticalFlowPyrLK(G[k],w,q1,None,winSize=(25,25),maxLevel=2); ok=(st.ravel()>0)&(np.linalg.norm(q0-q,axis=2).ravel()<.8)
        if ok.sum()>45:
            D,ni=afin(q[ok],q1[ok],True)
            if D is not None and ni>40 and np.abs(D[:,:2]-np.eye(2)).max()<.12: B=(np.vstack([D,[0,0,1]])@np.vstack([B,[0,0,1]]))[:2]
    A=B; out.append(A.copy()); R.append(nb)
O=np.array(out); E=np.diag([e,e,1.]); Ei=np.diag([1/e,1/e,1.]); F=np.array([(Ei@np.vstack([x,[0,0,1]])@E)[:2] for x in O]); np.save(f'm/{c}_{nom}.npy',F); R=np.array(R); print(c,nom,n,'puntos min/med',R.min(),np.median(R),'fallos',int((R==0).sum()))
s=[]
for k in np.linspace(0,n-1,10).astype(int): im=cv2.cvtColor(G[k],cv2.COLOR_GRAY2BGR); q=cv2.ellipse2Poly((0,0),(1000,1000),0,0,360,6)/1000.; t=np.deg2rad(an); q=q*[a,b]@np.array([[np.cos(t),np.sin(t)],[-np.sin(t),np.cos(t)]])+[cx,cy]; q=(np.c_[q,np.ones(len(q))]@F[k].T)*e; cv2.polylines(im,[q.astype(np.int32)],True,(0,255,0),3); s.append(cv2.resize(im,(270,480)))
cv2.imwrite(f'hojas/d_{c}_{nom}.jpg',np.hstack(s))
