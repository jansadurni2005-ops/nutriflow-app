import cv2
import numpy as np, cv2, os
W,H=1080,1920; FS=W*H*3
KR,KB=.2627,.0593; KG=1-KR-KB
class Placa:
    def __init__(s,d): s.m=np.memmap(f'{d}/p.yuv',np.uint16,'r'); s.n=s.m.size*2//FS; s.d=d
    def yuv(s,i):
        a=s.m[i*FS//2:(i+1)*FS//2]; n=W*H
        return a[:n].reshape(H,W),a[n:n+n//4].reshape(H//2,W//2),a[n+n//4:].reshape(H//2,W//2)
    def rgb(s,i):   # señal HLG 0..1 (float32, BT.2020)
        return yuv2rgb(*s.yuv(i))
    def ver(s,i): return (np.clip(s.rgb(i),0,1)*255+.5).astype(np.uint8)[...,::-1].copy()
def yuv2rgb(y,u,v):
    y=(y.astype(np.float32)-64)/876; up=lambda c: cv2.resize((c.astype(np.float32)-512)/896,(W,H),interpolation=cv2.INTER_LINEAR)
    u,v=up(u),up(v); r=y+2*(1-KR)*v; b=y+2*(1-KB)*u; g=(y-KR*r-KB*b)/KG
    return np.stack([r,g,b],-1)
def rgb2yuv(c):
    y=KR*c[...,0]+KG*c[...,1]+KB*c[...,2]; u=(c[...,2]-y)/(2*(1-KB)); v=(c[...,0]-y)/(2*(1-KR))
    dn=lambda a: cv2.resize(a,(W//2,H//2),interpolation=cv2.INTER_AREA)
    q=lambda a,e,o,lo,hi: np.clip(a*e+o+.5,lo,hi).astype(np.uint16)
    return q(y,876,64,64,940),q(dn(u),896,512,64,960),q(dn(v),896,512,64,960)
a_,b_,c_=.17883277,.28466892,.55991073
def lin(e):  # HLG -> lineal de escena 0..1
    e=np.clip(e,0,1.05).astype(np.float32); s=e.shape; f=e.reshape(s[0],-1); return np.where(f<=.5,f*f/3,(cv2.exp((f-c_)/a_)+b_)/12).astype(np.float32).reshape(s)
def hlg(l):
    l=np.maximum(l,0).astype(np.float32); s=l.shape; f=l.reshape(s[0],-1); return np.where(f<=1/12,cv2.sqrt(3*f),a_*cv2.log(np.maximum(12*f-b_,1e-6).astype(np.float32))+c_).astype(np.float32).reshape(s)
M709=np.array([[.6274,.3293,.0433],[.0691,.9195,.0114],[.0164,.0880,.8956]],np.float32)
