import sys; from base import *; from cam22 import *; from cam22t import *; z=np.load('sim22.npz'); q,L=z['q'],z['L']; P=Placa('a22'); JJ=np.load('jan22.npy'); sol=np.array([-.3,-.35,.9]); sol/=np.linalg.norm(sol)
def Rq(a): w,x,y,zz=a; return np.array([[1-2*(y*y+zz*zz),2*(x*y-w*zz),2*(x*zz+w*y)],[2*(x*y+w*zz),1-2*(x*x+zz*zz),2*(y*zz-w*x)],[2*(x*zz-w*y),2*(y*zz+w*x),1-2*(x*x+y*y)]])
an=np.linspace(0,2*np.pi,20,endpoint=False)
def cua(k):
    i=min(270,int(round(SRC[k]))); im=P.ver(i); jan=im.copy(); m=cv2.imread(f'a22/m{i:04d}.png',0)[...,None]/255.; dj=np.interp(i,JJ[:,0],JJ[:,2]); h=False
    if i>=128:
        for b in np.argsort(-q[k,:,1]):
            if not h and q[k,b,1]<dj: im=(im*(1-m)+jan*m).astype(np.uint8); h=True
            R=Rq(q[k,b,3:]); D,al=L[b]; V=np.r_[np.c_[D/2*np.cos(an),D/2*np.sin(an),0*an-al/2],np.c_[D/2*np.cos(an),D/2*np.sin(an),0*an+al/2]]@R.T+q[k,b,:3]; u=px(V,i)
            if u[:,2].min()<.25: continue
            col=np.array([235,232,245]) if b%5<3 else np.array([190,165,240]); hull=cv2.convexHull(u[:,:2].astype(np.int32)); cv2.fillConvexPoly(im,hull,(col*.72).tolist(),cv2.LINE_AA)
            s=1 if (pose(i)[1]-q[k,b,:3])@R[:,2]>0 else 0; cv2.fillConvexPoly(im,cv2.convexHull(u[20*s:20*s+20,:2].astype(np.int32)),(col*(.75+.25*max(0,(R[:,2]*(1 if s else -1))@sol))).tolist(),cv2.LINE_AA); cv2.polylines(im,[hull],True,(120,110,130),2,cv2.LINE_AA)
    if not h: im=(im*(1-m)+jan*m).astype(np.uint8)
    im=cv2.resize(im,(288,512),interpolation=cv2.INTER_AREA); cv2.putText(im,f'{k} {k/30:.1f}',(5,22),0,.6,(0,0,255),2); return im
I=[cua(int(a)) for a in sys.argv[1].split(',')]; h=(len(I)+1)//2; cv2.imwrite('v.jpg',np.vstack([np.hstack(I[:h]),np.hstack(I[h:])]))
