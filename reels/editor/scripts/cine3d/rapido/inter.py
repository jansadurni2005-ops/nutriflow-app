# inter.py REEL : fotogramas intermedios por flujo óptico (imagen y silueta) donde R.frac>0 -> m/i_CLIP/kkkk.npz|png
import sys,os,cv2,numpy as np,glob; from concurrent.futures import ThreadPoolExecutor; import guiones20 as G; from monta import lee
R=G.carga(sys.argv[1]); d=f'm/i_{R.clip}'; os.makedirs(d,exist_ok=True); [os.remove(f) for f in glob.glob(d+'/*')]; K=[k for k in range(R.NF) if .04<R.frac[k]<.96]; nec=sorted({int(R.I[k])+j for k in K for j in (0,1)}); D={i:(y.copy(),u.copy(),v.copy()) for i,y,u,v in lee(R.clip,nec)}; cv2.setNumThreads(1)
def hazlo(k):
    a,b,t=D[int(R.I[k])],D[int(R.I[k])+1],float(R.frac[k]); dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); dis.setFinestScale(1); g=lambda y: np.clip(y.astype(np.float32)/4,0,255).astype(np.uint8); A,B=g(a[0]),g(b[0]); H_,W_=A.shape; fa=cv2.GaussianBlur(dis.calc(A,B,None),(0,0),2); fb=cv2.GaussianBlur(dis.calc(B,A,None),(0,0),2); yy,xx=np.mgrid[0:H_,0:W_].astype(np.float32)
    def w(im,f,s): 
        h,w_=im.shape; e=w_/W_; ff=f if e==1 else cv2.resize(f,(w_,h))*e; return cv2.remap(im.astype(np.float32),xx[:h,:w_]-s*ff[...,0],yy[:h,:w_]-s*ff[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    z=[(1-t)*w(p,fa,t)+t*w(q,fb,1-t) for p,q in zip(a,b)]; ma,mb=[cv2.resize(cv2.imread(f'm/{R.clip}/{int(R.I[k])+j:05d}.png',0),(W_,H_),interpolation=cv2.INTER_CUBIC) for j in (0,1)]; m=(1-t)*w(ma,fa,t)+t*w(mb,fb,1-t); dt=a[0].dtype
    np.savez(f'{d}/{k:04d}.npz',**{n:(np.clip(np.round(q),0,1023).astype(dt) if dt.kind=='u' else q.astype(dt)) for n,q in zip('yuv',z)}); cv2.imwrite(f'{d}/{k:04d}.png',np.clip(m,0,255).astype(np.uint8))
with ThreadPoolExecutor(3) as ex: list(ex.map(hazlo,K))
print(len(K),'intermedios',D[nec[0]][0].dtype,[q.shape for q in D[nec[0]]])
