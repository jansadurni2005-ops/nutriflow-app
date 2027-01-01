# silueta de Jan en cada fotograma de salida (interpolada en la cámara lenta) para el recorte 3D
from interp import *; from cam83 import *; from concurrent.futures import ThreadPoolExecutor as T; cv2.setNumThreads(1)
P=Placa('a83'); bg=np.load('a83/bg.npy').astype(np.float32); os.makedirs('a83/out',exist_ok=True)
def M(i): f=f'a83/m{i:04d}.png'; return cv2.imread(f,0).astype(np.float32)/255 if os.path.exists(f) else np.zeros((H,W),np.float32)
def f(k):
    x=SRC[k]; i=int(x); t=x-i; t=0 if t<.02 else t
    if t>.98: i+=1; t=0
    if i>=397: return
    d=cv2.DISOpticalFlow_create(1); d.setFinestScale(1); d.setVariationalRefinementIterations(8); import interp; 
    if t==0: cv2.imwrite(f'a83/out/a{k:04d}.png',(M(i)*255).astype(np.uint8)); return
    A,B=P.rgb(i),P.rgb(i+1); ma,mb=M(i),M(i+1); ga,gb=[gris(a*m[...,None]+.5*(1-m[...,None])) for a,m in((A,ma),(B,mb))]; fab=cv2.GaussianBlur(d.calc(ga,gb,None),(0,0),3); fba=cv2.GaussianBlur(d.calc(gb,ga,None),(0,0),3)
    wa=warp(np.dstack([A*ma[...,None],ma]),-t*fab); wb=warp(np.dstack([B*mb[...,None],mb]),-(1-t)*fba); q=(1-t)*wa+t*wb; al=np.clip(q[...,3],0,1)
    cv2.imwrite(f'a83/out/a{k:04d}.png',(al*255+.5).astype(np.uint8)); cv2.imwrite(f'a83/out/c{k:04d}.png',(np.clip(q[...,:3],0,1)*65535+.5).astype(np.uint16),[16,1])
if __name__=='__main__': list(T(2).map(f,range(0,NF))); print('ok',len(os.listdir('a83/out')))
