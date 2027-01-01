import numpy as np, cv2; from PIL import Image,ImageDraw,ImageFont
def ruido(h,w,oct,seed,ax=1,ay=1):
    r=np.random.default_rng(seed); o=np.zeros((h,w),np.float32); a=1;s=0
    for k in range(oct):
        n=2**(k+1); g=r.random((max(2,n*ay)+1,max(2,n*ax)+1)).astype(np.float32); o+=a*cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC); s+=a; a*=.55
    return o/s
W,H=3072,1642; im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); F=ImageFont.truetype('tex/spray.ttf',440); px=W/5.7; d.text(((.02+2.7)*px,H-2.02*px),'KM 30',255,font=F,anchor='mm',stroke_width=7,stroke_fill=255)
a=np.array(im).astype(np.float32)/255; r=np.random.default_rng(3); n=ruido(H,W,9,1,12,6); xs=np.where(a.max(0)>.5)[0]; print('ancho m',(xs.max()-xs.min())/px)
dy=(ruido(H,W,6,2,6,4)-.5)*12; dx=(ruido(H,W,6,3,6,4)-.5)*12; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); a=cv2.remap(a,xx+dx,yy+dy,cv2.INTER_LINEAR); ys,xs=np.where(a>.5); go=np.zeros_like(a)
for _ in range(22):
    j=r.integers(len(xs)); x=xs[j]; y0=np.where(a[:,x]>.5)[0].max()-8; L=int(r.gamma(2,55)); w=int(r.integers(5,10)); cv2.line(go,(int(x),int(y0)),(int(x+r.normal(0,2)),int(y0+L)),1.,w,cv2.LINE_AA); cv2.circle(go,(int(x),int(y0+L)),w//2+2,1.,-1,cv2.LINE_AA)
halo=cv2.GaussianBlur(a,(0,0),13)*(r.random((H,W))<.5)*.55; halo=cv2.GaussianBlur(halo.astype(np.float32),(0,0),1); s=np.clip(cv2.GaussianBlur(a,(0,0),3)*1.05,0,1)
cv2.imwrite('tex/pintada.png',(np.clip(np.maximum(np.maximum(s*(.80+.35*n),go*.95),halo),0,1)*255).astype(np.uint8))
