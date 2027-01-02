import numpy as np, math
F=1480.; HC=1.383; HY=1000.; VX=297.; CX,CY=540.,960.
PIT=math.atan((HY-CY)/F); YAW=math.atan((CX-VX)/F); D=np.array([-math.sin(YAW),math.cos(YAW)]); N=np.array([math.cos(YAW),math.sin(YAW)])
def px(X,Y,Z):   # mundo (x dcha, y adelante, z arriba) -> pantalla
    c,s=math.cos(PIT),math.sin(PIT); z=Z-HC; d=Y*c+z*s; v=-Y*s+z*c; return CX+F*X/d, CY-F*v/d, d
def suelo(x,y):
    a=(x-CX)/F; b=-(y-CY)/F; c,s=math.cos(PIT),math.sin(PIT); dy=c-b*s; dz=s+b*c; t=-HC/dz; return a*t,dy*t
def pista(l,s): return l*N+s*D      # lateral, distancia a lo largo de la calle
