# compara.py REEL x0 x1 y0 y1 k… : original arriba, montado abajo (sin texto)
import sys,monta as m,cv2,numpy as np
r,x0,x1,y0,y1,*ks=[sys.argv[1],*map(int,sys.argv[2:])]; s=m.Montaje(r); s.estricto=False; D={i:(y.copy(),u.copy(),v.copy()) for i,y,u,v in m.lee(s.R.clip,sorted({int(s.R.I[k]) for k in ks}))}; o=[]
for k in ks:
    q=D[int(s.R.I[k])]; E,_=s.compon(k,q,False); E0=m.yuv2rgb(*q); f=lambda e:(np.clip(e[y0:y1,x0:x1],0,1)*255).astype(np.uint8)[...,::-1]; o.append(np.vstack([f(E0),f(E)]))
while len(o)%3: o.append(o[-1]*0)
cv2.imwrite('hojas/x.jpg',np.vstack([np.hstack(o[i:i+3]) for i in range(0,len(o),3)]),[1,92])
