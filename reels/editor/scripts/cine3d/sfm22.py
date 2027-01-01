"""Cámara en mano del salto: seguimiento de puntos fijos + ajuste de haces (F fija)."""
import sys; from base import *; from scipy.optimize import least_squares; from scipy.sparse import lil_matrix; cv2.setNumThreads(2)
P=Placa('a22'); A,B=128,271; F=float(sys.argv[1]) if len(sys.argv)>1 else 1480.; K=np.array([[F,0,540],[0,F,960],[0,0,1.]])
def g(i): y=P.yuv(i)[0]; return cv2.createCLAHE(3,(16,9)).apply(np.clip((y.astype(np.float32)-64)/876*255,0,255).astype(np.uint8))
def mk(i): f=f'a22/m{i:04d}.png'; m=cv2.imread(f,0) if os.path.exists(f) else np.zeros((H,W),np.uint8); return cv2.dilate(m,np.ones((31,31),np.uint8))>20
if not os.path.exists('a22/pistas.npz'):
    T=[]; viv=[]; ant=None
    for i in range(A,B):
        G=g(i); M=mk(i)
        if ant is not None and viv:
            p=np.float32([T[t][-1][1:] for t in viv]).reshape(-1,1,2); q,s,_=cv2.calcOpticalFlowPyrLK(ant,G,p,None,winSize=(21,21),maxLevel=4); b,s2,_=cv2.calcOpticalFlowPyrLK(G,ant,q,None,winSize=(21,21),maxLevel=4); n=[]
            for t,a,ok,d in zip(viv,q.reshape(-1,2),(s*s2).ravel(),np.abs(b-p).max(-1).ravel()):
                if ok and d<.5 and 4<a[0]<W-4 and 4<a[1]<H-4 and not M[int(a[1]),int(a[0])]: T[t].append((i,float(a[0]),float(a[1]))); n.append(t)
            viv=n
        if (i-A)%6==0:
            m=np.where(M,0,255).astype(np.uint8); m[:560]=0   # sin cielo: las nubes se mueven
            for t in viv: cv2.circle(m,(int(T[t][-1][1]),int(T[t][-1][2])),16,0,-1)
            # reparte por celdas
            for cy in range(560,1920,170):
                for cx in range(0,1080,180):
                    c=cv2.goodFeaturesToTrack(G[cy:cy+170,cx:cx+180],6,.02,16,mask=m[cy:cy+170,cx:cx+180])
                    if c is not None:
                        for x,y in c.reshape(-1,2): T.append([(i,float(x+cx),float(y+cy))]); viv.append(len(T)-1)
        ant=G
    T=[t for t in T if len(t)>=14]; print('pistas',len(T),'largo medio',np.mean([len(t) for t in T])); O=np.array([(j,i,x,y) for j,t in enumerate(T) for i,x,y in t]); np.savez('a22/pistas.npz',O=O)
