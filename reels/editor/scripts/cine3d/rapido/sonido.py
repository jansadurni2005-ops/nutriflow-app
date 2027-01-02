"""Diseño de sonido sintetizado (sin muestras de nadie): golpes, silbidos, pasos, ladrillos y ambiente. 48 kHz estéreo."""
import numpy as np, subprocess, sys, json, re
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000
def bp(x,a,b,o=2): return sosfilt(butter(o,[a/(SR/2),min(b/(SR/2),.99)],'band',output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),'low',output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),'high',output='sos'),x)
class Mezcla:
    def __init__(s,dur,seed=1): s.n=int(dur*SR); s.x=np.zeros((s.n+SR*4,2)); s.rev=np.zeros_like(s.x); s.g=np.random.default_rng(seed)
    def pon(s,t,y,g=1.,pan=0.,rev=0.):
        i=int(t*SR); 
        if i<0: y=y[-i:]; i=0
        y=y[:len(s.x)-i]; 
        if not len(y): return
        a=(pan+1)*np.pi/4; e=np.c_[y*np.cos(a),y*np.sin(a)]*g*1.3; s.x[i:i+len(y)]+=e; s.rev[i:i+len(y)]+=e*rev
    def ruido(s,d): return s.g.standard_normal(int(d*SR))
    def t(s,d): return np.arange(int(d*SR))/SR
    def golpe(s,f0=95,f1=34,d=1.1,k=5.,barro=.5,clic=.25):
        """golpe grave: seno que cae + barro medio + clic"""
        t=s.t(d); f=f1+(f0-f1)*np.exp(-t*16); y=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*k); y=np.tanh(y*2.2)
        y+=barro*lp(s.ruido(d),420)*3.2*np.exp(-t*11)+clic*bp(s.ruido(d),700,2600)*1.6*np.exp(-t*38); a=int(.002*SR); y[:a]*=np.linspace(0,1,a); return y
    def chof(s,d=.35):
        """parte blanda del golpe (fruta)"""
        t=s.t(d); m=1+.6*np.sin(2*np.pi*(38+30*np.exp(-t*9))*t); return bp(s.ruido(d),260,1500)*np.exp(-t*14)*m*1.3
    def silbido(s,d=.5,fa=2600,fb=420):
        """algo grande cortando el aire, de agudo a grave"""
        t=s.t(d); n=s.ruido(d); o=np.zeros_like(n); N=8
        for i in range(N):
            f=fa*(fb/fa)**((i+.5)/N); w=np.clip(1-abs(t/d*N-i-.5)/1.2,0,1); o+=bp(n,f*.75,f*1.3)*w
        return o*(t/d)**2.2*1.4
    def paso(s,tierra=False):
        t=s.t(.16); y=lp(s.ruido(.16),190)*2.6*np.exp(-t*38)+bp(s.ruido(.16),900,4200)*.35*np.exp(-t*(30 if tierra else 60)); return y
    def crujido(s,d,n,fa=1500,fb=7000,cae=3.):
        """lluvia de trocitos"""
        y=np.zeros(int((d+.1)*SR))
        for _ in range(n):
            u=s.g.beta(1,cae)*d; i=int(u*SR); L=int(SR*s.g.uniform(.004,.02)); f=s.g.uniform(fa,fb); q=np.arange(L)/SR; y[i:i+L]+=np.sin(2*np.pi*f*q+s.g.uniform(0,6))*np.exp(-q*s.g.uniform(250,700))*s.g.gamma(1.5,.2)
        return y
    def ladrillo(s,fuerza=1.):
        """clac de ladrillo: pocos parciales inarmónicos muy amortiguados + polvo"""
        d=.22; t=s.t(d); f=s.g.uniform(420,900); y=sum(a*np.sin(2*np.pi*f*r*t+s.g.uniform(0,6))*np.exp(-t*(42+22*r)) for r,a in ((1,.9),(1.74,.7),(2.63,.5),(3.9,.35),(5.3,.2)))
        return y*.6+bp(s.ruido(d),500,5200)*np.exp(-t*55)*.9
    def ambiente(s,fa,fb,g,lento=.25):
        n=len(s.x); 
        for c in (0,1):
            m=np.interp(np.arange(n),np.linspace(0,n,int(n/SR/lento)+2),.6+.4*s.g.random(int(n/SR/lento)+2)); s.x[:,c]+=bp(s.g.standard_normal(n),fa,fb)*m*g
    def subida(s,d,f0=38,f1=75):
        """tensión grave que crece"""
        t=s.t(d); f=f0+(f1-f0)*(t/d)**2; y=np.sin(2*np.pi*np.cumsum(f)/SR)+.5*np.sin(2*np.pi*np.cumsum(f*1.503)/SR); return (np.tanh(y*1.3)*.5+bp(s.ruido(d),300,2400)*.5)*(t/d)**2.4
    def fin(s,ruta,lufs=-14.,cola=1.5,sala=.9,brillo=3800):
        L=int(cola*SR); q=np.arange(L)/SR; ir=np.stack([lp(s.g.standard_normal(L),brillo)*np.exp(-q*6.9/cola*.9) for _ in (0,1)],1); ir/=np.sqrt((ir**2).sum(0)); w=np.stack([fftconvolve(s.rev[:,c],ir[:,c])[:len(s.x)] for c in (0,1)],1)
        x=(s.x+w*sala)[:s.n]; x=hp(x.T,24).T; f=int(.12*SR); x[-f:]*=np.linspace(1,0,f)[:,None]; x/=np.abs(x).max()
        raw=lambda y: y.astype('<f4').tobytes(); pcm=['-f','f32le','-ar',str(SR),'-ac','2','-i','-']
        for g in (0.,None,None,None):
            if g is None: G+=lufs-I
            else: G=0.
            r=subprocess.run(['ffmpeg','-hide_banner','-nostats',*pcm,'-af',f'volume={G:.2f}dB,alimiter=limit=.84:attack=2:release=60:level=disabled,ebur128=peak=true','-f','null','-'],input=raw(x),capture_output=True).stderr.decode(); I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1])
            if abs(I-lufs)<.4: break
        subprocess.run(['ffmpeg','-v','error','-y',*pcm,'-af',f'volume={G:.2f}dB,alimiter=limit=.84:attack=2:release=60:level=disabled','-c:a','pcm_s24le',ruta],input=raw(x),check=True); print(ruta,'LUFS',I,'ganancia',round(G,1),'pico',re.findall(r'Peak:\s+(-?[\d.]+)',r)[-1:])
def pasos(d,src,fps,prominencia=4):
    """instantes de apoyo de Jan: mínimos de altura de la cabeza en su silueta -> tiempo de salida"""
    import cv2,glob,os; from scipy.signal import find_peaks,savgol_filter; I=sorted(int(os.path.basename(f)[1:5]) for f in glob.glob(f'{d}/m*.png')); y=[]
    for i in I:
        m=cv2.imread(f'{d}/m{i:04d}.png',0)[::2,::2]>128; r=np.where(m.sum(1)>6)[0]; y.append(r[0]*2 if len(r) else np.nan)
    I=np.array(I,float); y=np.array(y); ok=~np.isnan(y); I,y=I[ok],y[ok]; w=int(fps*.8)|1; b=y-savgol_filter(y,min(w,len(y)-(1-len(y)%2)),2); b=savgol_filter(b,7,2); p,_=find_peaks(b,distance=int(fps*.26),prominence=prominencia); k=np.arange(len(src)); return [float(np.interp(I[j],src,k)/30) for j in p if src[0]<=I[j]<=src[-1]]
