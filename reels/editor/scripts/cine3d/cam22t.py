"""Línea de tiempo del salto: SRC = fotograma del original (60 fps) y TM = tiempo de la física (s) por fotograma de salida."""
import numpy as np
IC=249.   # contacto con las nubes
s=[66.]
while s[-1]<IC-.01:
    x=s[-1]; v=2. if x<146 else max(1.,2-(x-146)/8) if x<160 else 1. if x<224 else min(2.,1+(x-224)/8); s.append(min(IC,x+v))
KI=len(s)-1; tm=[(x-IC)/60 for x in s]; NFIN=112
for n in range(1,NFIN+1):
    v=.36 if n<34 else min(1.,.36+(n-34)/14*.64) if n<74 else 1.; tm.append(tm[-1]+v/30); s.append(min(269.99,IC+21*(1-np.exp(-n/17))))
SRC=np.array(s); SRC[:KI+1]=np.round(SRC[:KI+1]); TM=np.array(tm); NF=len(SRC)
if __name__=='__main__': print('fotogramas',NF,round(NF/30,2),'s · impacto',KI,round(KI/30,2),'s · física final',TM[-1].round(2),'s',SRC[-60:][::12].round(1))
