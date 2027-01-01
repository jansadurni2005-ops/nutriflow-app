# homografías finas enmascarando a Jan, encadenadas y refinadas contra la referencia
import sys; from base import *; from concurrent.futures import ThreadPoolExecutor as T; from scipy.signal import savgol_filter as sg; cv2.setNumThreads(1)
d,ref=sys.argv[1],int(sys.argv[2]); P=Placa(d)
def g(i): y=P.yuv(i)[0]; return cv2.createCLAHE(3,(8,16)).apply(np.clip((y.astype(np.float32)-64)/876*255,0,255).astype(np.uint8))
def mk(i):
    f=f'{d}/m{i:04d}.png'; m=cv2.imread(f,0) if os.path.exists(f) else np.zeros((H,W),np.uint8); m=cv2.dilate(m,np.ones((41,41),np.uint8)); return np.where(m>20,0,255).astype(np.uint8)
G=list(T(4).map(g,range(P.n))); MK=list(T(4).map(mk,range(P.n)))
def paso(a):
    i,j,M0=a; p=cv2.goodFeaturesToTrack(G[i],700,.006,18,mask=MK[i]); q0=cv2.perspectiveTransform(p,M0).astype(np.float32); q,s,_=cv2.calcOpticalFlowPyrLK(G[i],G[j],p,q0.copy(),winSize=(25,25),maxLevel=3,flags=cv2.OPTFLOW_USE_INITIAL_FLOW); b,s2,_=cv2.calcOpticalFlowPyrLK(G[j],G[i],q,p.copy(),winSize=(25,25),maxLevel=3,flags=cv2.OPTFLOW_USE_INITIAL_FLOW)
    x=q.reshape(-1,2); ok=(s.ravel()==1)&(s2.ravel()==1)&(np.abs(b-p).max(-1).ravel()<.4)&(x[:,0]>0)&(x[:,0]<W-1)&(x[:,1]>0)&(x[:,1]<H-1); xi=x.astype(int); ok[ok]&=MK[j][xi[ok,1],xi[ok,0]]>0
    M,inl=cv2.findHomography(p[ok],q[ok],cv2.RANSAC,1.2); return M/M[2,2],int(inl.sum())
I=np.eye(3); R=list(T(4).map(paso,[(i,i+1,I) for i in range(P.n-1)])); Hc=[None]*P.n; Hc[ref]=I
for i in range(ref,P.n-1): Hc[i+1]=R[i][0]@Hc[i]
for i in range(ref-1,-1,-1): Hc[i]=np.linalg.inv(R[i][0])@Hc[i+1]
F=list(T(4).map(paso,[(ref,i,Hc[i]/Hc[i][2,2]) for i in range(P.n)])); M=np.array([f[0] for f in F]); n=[f[1] for f in F]; c=np.array([[540,960,1],[100,1400,1],[900,1700,1.]]).T
pt=lambda A:(A@c)[:,:2]/(A@c)[:,2:]; a=pt(M); b=pt(np.array([x/x[2,2] for x in Hc])); S=np.stack([sg(M[:,r,q],5,2) for r in range(3) for q in range(3)],1).reshape(-1,3,3); np.save(f'{d}/Hs.npy',M); s=pt(S)
print(d,'inl min',min(n),'en',int(np.argmin(n)),'| directa-encadenada max',np.abs(a-b).max((0,2)).round(2),'| suavizado quita max',np.abs(a-s).max((0,2)).round(2),'rms',np.sqrt(((a-s)**2).mean((0,2))).round(3))
