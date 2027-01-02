import sys; from base import *; from cam83 import *; z=np.load('sim83.npz'); q=z['q']; P=Placa('a83'); J=np.load('jan83.npy'); hx,hy,hz=.149,.095,.072
E=np.array([[x,y,w] for x in(-hx,hx) for y in(-hy,hy) for w in(-hz,hz)]); CAR=[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)]; NR=np.array([[-1,0,0],[1,0,0],[0,-1,0],[0,1,0],[0,0,-1],[0,0,1.]])
def cua(k):
    i=int(round(SRC[k])); im=P.ver(i); m=cv2.imread(f'a83/m{i:04d}.png',0) if os.path.exists(f'a83/m{i:04d}.png') else None; zj=J[i,0]; jan=im.copy(); D=[]
    w,x,y,zz=q[k,:,3:].T; R=np.stack([np.stack([1-2*(y*y+zz*zz),2*(x*y-w*zz),2*(x*zz+w*y)],-1),np.stack([2*(x*y+w*zz),1-2*(x*x+zz*zz),2*(y*zz-w*x)],-1),np.stack([2*(x*zz-w*y),2*(y*zz+w*x),1-2*(x*x+y*y)],-1)],1)
    for b in np.argsort(-q[k,:,1]):
        if q[k,b,1]<.45: continue
        if m is not None and q[k,b,1]<zj and not D: D.append(1); a=m[...,None]/255.; im=(im*(1-a)+jan*a).astype(np.uint8)
        V=E@R[b].T+q[k,b,:3]; X,Y,dd=px(*V.T)
        if dd.min()<.2: continue
        pt=np.c_[X,Y]; 
        if np.abs(pt).max()>8000: continue
        for f in sorted(range(6),key=lambda f:-dd[list(CAR[f])].mean())[3:]:
            sh=.45+.55*max(0,(R[b]@NR[f])@np.array([-.3,-.7,.65])); cv2.fillConvexPoly(im,pt[list(CAR[f])].astype(np.int32),(int(60*sh),int(80*sh),int(170*sh)),cv2.LINE_AA); cv2.polylines(im,[pt[list(CAR[f])].astype(np.int32)],True,(90,110,120),1,cv2.LINE_AA)
    if m is not None and not D: a=m[...,None]/255.; im=(im*(1-a)+jan*a).astype(np.uint8)
    im=cv2.resize(im,(270,480),interpolation=cv2.INTER_AREA); cv2.putText(im,f'{k/30:.1f}',(5,20),0,.6,(0,0,255),2); return im
if __name__=='__main__':
    ks=[int(a) for a in sys.argv[1].split(',')]; I=[cua(k) for k in ks]; h=(len(I)+1)//2; cv2.imwrite('v.jpg',np.vstack([np.hstack(I[:h]),np.hstack(I[h:])]))
