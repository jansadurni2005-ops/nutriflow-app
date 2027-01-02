from base import *
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); dis.setFinestScale(1); dis.setVariationalRefinementIterations(8)
def gris(c): return (np.clip(c@np.array([KR,KG,KB],np.float32),0,1)*255).astype(np.uint8)
YY,XX=np.mgrid[0:H,0:W].astype(np.float32)
def warp(im,f): f=f.astype(np.float32); return cv2.remap(im,XX+f[...,0],YY+f[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def medio(a,b,ma,mb,bg,t):
    """a,b: señal RGB; ma,mb mate 0..1; bg fondo limpio. Interpola solo a Jan y lo pone sobre el fondo."""
    A=a*ma[...,None]+.5*(1-ma[...,None]); B=b*mb[...,None]+.5*(1-mb[...,None]); ga,gb=gris(A),gris(B); fab=dis.calc(ga,gb,None); fba=dis.calc(gb,ga,None)
    s=.5; fab=cv2.GaussianBlur(fab,(0,0),3); fba=cv2.GaussianBlur(fba,(0,0),3)
    wa=warp(np.dstack([a*ma[...,None],ma]),-t*fab); wb=warp(np.dstack([b*mb[...,None],mb]),-(1-t)*fba); q=(1-t)*wa+t*wb; al=np.clip(q[...,3],0,1)
    return q[...,:3]+bg*(1-al[...,None]),al
