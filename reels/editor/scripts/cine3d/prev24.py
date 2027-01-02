import sys; from base import *; from camara import *; z=np.load('sim24.npz'); Q,SRC,L,K=z['Q'],z['SRC'],z['L'],z['k']; P=Placa('a24'); ARC=[1.15,.95,1.3]
xs=[0,.02,.06,.11,.17,.28,.45,.62,.78,.88,.94,.965,.985,1]; ys=[.20,.20,.19,.24,.52,.86,1.0,.99,.86,.62,.34,.22,.19,.13]
H=np.load('a24/H.npy')
def rot(q): w,x,y,z=q; return np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]])
def cua(k):
    i=int(round(SRC[k])); im=P.ver(i); M=H[i]; f=np.linspace(0,1,26); C=[]
    for b in range(len(L)):
        q=Q[k,b]
        if q[0]>200: continue
        th=(f-.5)*ARC[K[b]]; R=L[b]/ARC[K[b]]; zc=(-R*np.cos(th)).mean(); p=np.c_[R*np.sin(th),0*th,-R*np.cos(th)-zc]@rot(q[3:]).T+q[:3]; r=np.interp(f,xs,ys)*L[b]*.084; x,y,d=px(*p.T)
        for a in range(26):
            if d[a]>1: C.append((d[a],x[a],y[a],r[a]*F/d[a],b))
    for d,x,y,r,b in sorted(C,reverse=True):
        q=M@[x,y,1]; c=.45+.55*((b*37)%100)/100
        if abs(q[0])<9e4: cv2.circle(im,(int(q[0]/q[2]),int(q[1]/q[2])),max(1,int(r)),(int(20*c),int(190*c),int(235*c)),-1)
    fm=f'a24/m{i:04d}.png'; m=cv2.imread(fm,0) if os.path.exists(fm) else None
    if m is not None: a=m[...,None]/255.; im=(im*(1-a)+P.ver(i)*a).astype(np.uint8)
    im=cv2.resize(im,(270,480),interpolation=cv2.INTER_AREA); cv2.putText(im,f'{k/30:.1f}',(5,20),0,.6,(255,255,255),2); return im
if __name__=='__main__':
    ks=np.linspace(int(sys.argv[1]),min(int(sys.argv[2]),len(SRC)-1),20).astype(int); I=[cua(k) for k in ks]; cv2.imwrite('v.jpg',np.vstack([np.hstack(I[:10]),np.hstack(I[10:])]))
