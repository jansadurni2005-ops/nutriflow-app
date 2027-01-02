from base import *
import OpenEXR
def exr(f,w=W,h=H):
    ch=OpenEXR.File(f).channels(); a=ch['RGBA'].pixels if 'RGBA' in ch else np.stack([ch[c].pixels for c in 'RGBA'],-1); a=np.asarray(a,np.float32)
    return cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC) if a.shape[1]!=w else a
def sobre(L,cg,g,tinte=(1,.97,.94)):  # lineal 2020 del plano, CG premultiplicado 709
    a=np.clip(cg[...,3:],0,1); c=np.maximum(cg[...,:3],0)@M709.T*np.array(tinte,np.float32)*g; return L*(1-a)+c
