# texturas de plátano: u = alrededor (0..1), v = a lo largo (0 pedúnculo .. 1 punta)
import numpy as np, cv2
def ruido(h,w,oct,seed,ax=1,ay=1):
    r=np.random.default_rng(seed); o=np.zeros((h,w),np.float32); a=1;s=0
    for k in range(oct):
        n=2**(k+1); g=r.random((max(2,n*ay)+1,max(2,n*ax)+1)).astype(np.float32); g[:,-1]=g[:,0]; o+=a*cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC); s+=a; a*=.55
    return o/s
H,W=3072,1024
v=np.linspace(0,1,H,dtype=np.float32)[:,None]; u=np.linspace(0,1,W,endpoint=False,dtype=np.float32)[None]
sm=lambda a,b,x: np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
mix=lambda A,B,t: A*(1-t[...,None])+np.array(B,np.float32)*t[...,None]
for k in range(3):
    r=np.random.default_rng(k+5); c=np.ones((H,W,3),np.float32)*np.array([.95,.70,.040],np.float32)   # sRGB-lineal aprox.
    n=ruido(H,W,6,k*10+1,2,3); c=mix(c,[.80,.47,.018],np.broadcast_to(sm(.45,.72,n)*.55,(H,W)))
    fib=ruido(H,W,5,k*10+2,40,1); c*=(.90+.2*fib)[...,None]
    arista=np.exp(-((((u*5+.03*np.sin(v*9+k))%1)-.5)/.055)**2); arista=np.broadcast_to(arista,(H,W))*(.5+.5*ruido(H,W,4,k*10+3,3,8)); c=mix(c,[.62,.36,.02],arista*.38)
    verde=np.maximum(1-sm(.05,.24,v+.06*(n-.5)),.55*sm(.86,.97,v+.05*(n-.5))); c=mix(c,[.42,.50,.045],np.broadcast_to(verde*.75,(H,W)))
    # motas marrones
    m=np.zeros((H,W),np.float32)
    for _ in range([150,240,90][k]):
        x,y=int(r.random()*W),int((.12+.8*r.random())*H); R=int(abs(r.normal(0,1))*4+1.5); cv2.ellipse(m,(x,y),(R,int(R*(1.2+1.8*r.random()))),0,0,360,float(.45+.5*r.random()),-1,cv2.LINE_AA)
    for _ in range([5,9,4][k]):
        x,y=int(r.random()*W),int((.15+.7*r.random())*H); p=np.array([[x,y]]+[[x+int(r.normal(0,14)),y+int(r.normal(0,80))] for _ in range(4)]); cv2.polylines(m,[p[p[:,1].argsort()]],False,.75,int(3+r.random()*6),cv2.LINE_AA)
    m=cv2.GaussianBlur(m,(0,0),1.6)*(.6+.8*ruido(H,W,7,k*10+4,8,20)); c=mix(c,[.11,.040,.010],np.clip(m,0,.93))
    g=ruido(H,W,7,k*10+6,20,30); tallo=np.broadcast_to(1-sm(.035,.085,v+.03*(g-.5)),(H,W)); c=mix(c,[.30,.24,.06],tallo*.8)
    corte=np.broadcast_to(1-sm(.004,.016,v+.01*(g-.5)),(H,W)); c=mix(c,[.06,.035,.015],corte)
    punta=np.broadcast_to(sm(.955,.978,v+.02*(g-.5)),(H,W)); c=mix(c,[.035,.022,.014],punta*.96)
    s=np.where(c<=.0031308,c*12.92,1.055*np.power(np.maximum(c,1e-6),1/2.4)-.055); cv2.imwrite(f'tex/b{k}.png',(np.clip(s,0,1)*255+.5).astype(np.uint8)[...,::-1])
    rug=.36+.16*n+.25*np.clip(m,0,1)+.35*np.maximum(punta,tallo*.6)-.05*fib; cv2.imwrite(f'tex/r{k}.png',(np.clip(rug,0,1)*255).astype(np.uint8))
    hh=.5+.10*(fib-.5)-.25*np.clip(m,0,1)*.5+.10*(ruido(H,W,8,k*10+7,30,60)-.5)+.5*(g-.5)*np.maximum(punta,tallo); cv2.imwrite(f'tex/h{k}.png',(np.clip(hh,0,1)*255).astype(np.uint8))
