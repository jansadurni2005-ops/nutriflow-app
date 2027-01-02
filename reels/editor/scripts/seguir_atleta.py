"""Sigue la camiseta roja de Jan (mean-shift sobre máscara de rojo) partiendo de los puntos marcados a mano."""
import json, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
SRC=sys.argv[1] if len(sys.argv)>1 else ''  # vídeo
OUT=sys.argv[2] if len(sys.argv)>2 else './'  # carpeta de salida (termina en /)
hand=json.load(open(sys.argv[3])) if len(sys.argv)>3 else []  # puntos a mano [[t,x,y],...]
extra=[[29.0,120,690],[30.0,180,680],[62.5,140,600],[63.0,160,600]]
W,H=720,1280
def kf(pts,t):
    ts=[p[0] for p in pts]
    return np.interp(t,ts,[p[1] for p in pts]), np.interp(t,ts,[p[2] for p in pts])
def run(a,b,pts,maxd=80,seed=None):
    n=int((b-a)*60)
    d=subprocess.Popen(['ffmpeg','-v','error','-ss',str(a),'-i',SRC,'-t',str(b-a),'-an','-vf','fps=60,format=rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
    res=[];dbg=[];px=py=None;vx=vy=0
    for i in range(n):
        buf=d.stdout.read(W*H*3)
        if len(buf)<W*H*3: break
        f=np.frombuffer(buf,np.uint8).reshape(H,W,3); t=a+i/60
        R,G,B=(f[...,k].astype(int) for k in range(3))
        m=(R>110)&(R-G>75)&(R-B>45)&(G<95)
        hx,hy=kf(pts,t)
        starts=[(hx,hy)]
        if px is not None: starts.insert(0,(px+vx,py+vy))
        best=None
        for sx,sy in starts:
            x,y=sx,sy;c=0
            for _ in range(8):
                x0,x1=int(max(0,x-34)),int(min(W,x+34)); y0,y1=int(max(0,y-46)),int(min(H,y+46))
                w=m[y0:y1,x0:x1]; c=w.sum()
                if c<60: break
                yy,xx=np.nonzero(w); nx,ny=x0+xx.mean(),y0+yy.mean()
                if abs(nx-x)+abs(ny-y)<0.5: x,y=nx,ny; break
                x,y=nx,ny
            if c>=60 and np.hypot(x-hx,y-hy)<maxd: best=(x,y,int(c)); break
        if best:
            if px is not None: vx=0.6*vx+0.4*(best[0]-px); vy=0.6*vy+0.4*(best[1]-py)
            px,py=best[0],best[1]; res.append([round(t,4),round(px,1),round(py,1),best[2]])
        else: px=py=None; vx=vy=0
        if i%30==0:
            im=Image.fromarray(f).copy(); dr=ImageDraw.Draw(im)
            dr.line([(hx-15,hy),(hx+15,hy)],fill=(255,255,0),width=4)
            if best: dr.rectangle([best[0]-40,best[1]-60,best[0]+40,best[1]+90],outline=(0,255,0),width=5)
            dr.text((8,8),f'{t:.1f}',fill=(255,255,0),font_size=54); dbg.append(im.resize((240,427)))
    d.kill()
    return res,dbg,n
if __name__=='__main__':
    allr={}
    segs=[('v3',88,103.5),('v4',120.5,134),('v5',150,166)]
    for nm,a,b in segs:
        r,dbg,n=run(a,b,hand,110)
        allr[nm]=r; print(nm,len(r),'/',n)
        c=11; rows=-(-len(dbg)//c); o=Image.new('RGB',(240*c,427*rows))
        for k,im in enumerate(dbg): o.paste(im,(240*(k%c),427*(k//c)))
        o.save(OUT+f'trk_{nm}.jpg',quality=85)
    json.dump(allr,open(OUT+'auto.json','w'))
