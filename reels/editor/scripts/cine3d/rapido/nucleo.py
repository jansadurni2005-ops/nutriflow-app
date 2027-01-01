import os,json,subprocess,numpy as np,cv2; from base import *
CAT={x['id']:x for x in json.load(open('/home/user/nutriflow-app/reels/biblioteca/catalogo.json'))['clips']}; RAW=os.path.abspath('../raw')
def ruta(c): d=CAT[c]['drive_id']; return RAW+'/'+next(r for r in os.listdir(RAW) if r.startswith(d))
def pts(c):
    f=f'pts/{c}.npy'
    if not os.path.exists(f):
        os.makedirs('pts',exist_ok=True); o=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time','-of','csv=p=0',ruta(c)],capture_output=True,text=True).stdout.replace(',','').split(); np.save(f,np.sort(np.array([float(x) for x in o if x!='N/A'])))
    return np.load(f)
def indices(c,t0,t1,vel=1.,fps=30):
    """fotogramas del original para cada fotograma de salida; vel<1 = cámara lenta"""
    T=pts(c); n=int(round((t1-t0)/vel*fps)); paso=float(np.median(np.diff(T))); f=lambda d: np.array([int(np.abs(T-(t0+d+k*vel/fps)).argmin()) for k in range(n)]); rep=lambda I: int((np.diff(I)==0).sum()); I=f(0.)
    if rep(I)==0: return I
    return min((f(d*paso) for d in (0.,.25,-.25,.5,-.5,.125,-.125,.375,-.375)),key=rep)   # si t0 cae justo entre dos fotogramas, el redondeo repite uno y se salta otro: se corre la fase
def lee(c,I,esc=None):
    """cuadros (i,y,u,v) 10 bits en orden, sólo los índices pedidos (I creciente, puede repetir)"""
    T=pts(c); a,b=int(min(I)),int(max(I)); w,h=(W,H) if esc is None else esc; vf=f'scale={w}:{h}:flags=lanczos,format=yuv420p10le'
    p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-threads','2','-ss',f'{max(0,T[a]-.003):.4f}','-i',ruta(c),'-map','0:v:0','-fps_mode','passthrough','-frames:v',str(b-a+1),'-vf',vf,'-f','rawvideo','-'],stdout=subprocess.PIPE,bufsize=10**7); n=w*h; S=set(map(int,I))
    for i in range(a,b+1):
        d=p.stdout.read(n*3)
        if len(d)<n*3: break
        if i in S: q=np.frombuffer(d,np.uint16); yield i,q[:n].reshape(h,w),q[n:n+n//4].reshape(h//2,w//2),q[n+n//4:].reshape(h//2,w//2)
    p.stdout.close(); p.wait()
def y2r(y,u,v):
    h,w=y.shape; y=(y.astype(np.float32)-64)/876; up=lambda c: cv2.resize((c.astype(np.float32)-512)/896,(w,h),interpolation=cv2.INTER_LINEAR); u,v=up(u),up(v); r=y+2*(1-KR)*v; b=y+2*(1-KB)*u; return np.stack([r,(y-KR*r-KB*b)/KG,b],-1)
