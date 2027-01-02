import sys,importlib; mod=sys.argv[1]; ks=list(map(int,sys.argv[2:])); sys.argv=['x']; M=importlib.import_module(mod); import numpy as np,cv2; from concurrent.futures import ThreadPoolExecutor
def f(k): E=M.compon(k)[0]; im=cv2.resize((np.clip(E,0,1)*255).astype(np.uint8)[...,::-1].copy(),(432,768),interpolation=cv2.INTER_AREA); cv2.putText(im,str(k),(6,760),0,.8,(0,0,255),2); return im
with ThreadPoolExecutor(3) as ex: o=list(ex.map(f,ks))
n=6; o+=[np.zeros_like(o[0])]*(-len(o)%n); cv2.imwrite('v.jpg',np.vstack([np.hstack(o[i:i+n]) for i in range(0,len(o),n)]),[1,90])
