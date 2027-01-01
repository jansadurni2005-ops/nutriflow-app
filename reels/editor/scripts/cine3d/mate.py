import sys; from base import *; import onnxruntime as ort
d,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); P=Placa(d); o=ort.SessionOptions(); o.intra_op_num_threads=2
s=ort.InferenceSession('modelos/rvm.onnx',o); r=[np.zeros((1,1,1,1),np.float32)]*4; ra=np.array([float(sys.argv[4]) if len(sys.argv)>4 else .4],np.float32)
for i in list(range(min(a+6,P.n-1),a,-1))+list(range(a,b)) if a==0 or 1 else 0:
    x=np.clip(P.rgb(i),0,1).transpose(2,0,1)[None].astype(np.float32); fg,ph,*r=s.run(None,{'src':x,'r1i':r[0],'r2i':r[1],'r3i':r[2],'r4i':r[3],'downsample_ratio':ra})
    cv2.imwrite(f'{d}/m{i:04d}.png',(ph[0,0]*255+.5).astype(np.uint8))
