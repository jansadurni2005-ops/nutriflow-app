"""Cámara del salto en metros: x derecha, y hacia delante (vista del fotograma 200), z arriba; z=0 es la colchoneta."""
import numpy as np
z_=np.load('a22/cam.npz'); F=float(z_['F']); TAU=float(z_['tau']); A0=128; Ru,Cu,WV,VV=z_['R'],z_['C'],z_['w'],z_['v']; HU=.557; S=.8/HU
g2=np.array([.036,.999,-.04]); g2/=np.linalg.norm(g2); UP=-(Ru[72].T@g2); f=Ru[72].T@np.array([0,0,1.]); Y_=f-UP*(f@UP); Y_/=np.linalg.norm(Y_); X_=np.cross(Y_,UP); Q=np.array([X_,Y_,UP]); ORI=np.array([0,0,HU])
def mundo(Xu): return S*(np.asarray(Xu)@Q.T+ORI)
def pose(i):
    """R (mundo m -> cámara visión) y centro, para un fotograma (fraccionario) del original"""
    k=np.clip(i-A0,0,len(Ru)-1); a=int(min(k,len(Ru)-2)); t=k-a; R=Ru[a]
    if t>0: from ba2 import ex,lg; R=ex(lg((Ru[a+1]@Ru[a].T)[None])*t)[0]@Ru[a]
    return R@Q.T,mundo(Cu[a]*(1-t)+Cu[a+1]*t)
def px(P,i): R,C=pose(i); x=(np.atleast_2d(P)-C)@R.T; return np.c_[F*x[:,0]/x[:,2]+540,F*x[:,1]/x[:,2]+960,x[:,2]]
def suelo(x,y,i,z=0.): R,C=pose(i); d=R.T@np.array([(x-540)/F,(y-960)/F,1.]); t=(z-C[2])/d[2]; return C+d*t

def Hom(i,j):
    """homografía de giro: pixel del fotograma i -> pixel con la cámara en el instante j (misma posición)"""
    K=np.array([[F,0,540],[0,F,960],[0,0,1.]]); H_=K@pose(j)[0]@pose(i)[0].T@np.linalg.inv(K); return H_/H_[2,2]
def mate(src):
    """silueta de Jan en el instante src (fotograma más cercano llevado a esa cámara)"""
    import cv2; i=int(min(270,round(src))); m=cv2.imread(f'a22/m{i:04d}.png',0); return m if abs(src-i)<1e-6 or i<128 else cv2.warpPerspective(m,Hom(i,min(src,270.)),(1080,1920),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
