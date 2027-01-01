import numpy as np, math
F=1480.; HC=1.04; HY=1141.; CX,CY=540.,960.; PIT=math.atan((HY-CY)/F); ZW=4.95
def px(X,Y,Z):
    c,s=math.cos(PIT),math.sin(PIT); z=Z-HC; d=Y*c+z*s; v=-Y*s+z*c; return CX+F*X/d, CY-F*v/d, d
# tiempo: salida -> fotograma (fraccionario) del plano
TB=126; IB=352.0; s=[IB-TB+k for k in range(TB)]; x=IB
while x<400: s.append(x); u=min(1,max(0,(x-362)/8)); x+=1/3+u*(1/2-1/3)
while len(s)<TB+155: s.append(min(430.,s[-1]+.5))
SRC=np.array(s); NF=len(SRC)
