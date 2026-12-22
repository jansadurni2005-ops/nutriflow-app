"""Uso: python3 sr_pesos.py 1   (con x4v3.pth y x4v3wdn.pth de github.com/xinntao/Real-ESRGAN v0.2.5.0 en ./pesos) -> sr_1.onnx
Pasa los pesos de Real-ESRGAN (SRVGGNetCompact) a ONNX sin torch y sin ejecutar código del .pth (unpickler restringido)."""
import zipfile, pickle, collections, sys, numpy as np, onnx
from onnx import helper as h, numpy_helper as nh, TensorProto as T
def carga(p):
    z=zipfile.ZipFile(p); pk=[n for n in z.namelist() if n.endswith('data.pkl')][0]; raiz=pk[:-8]
    DT={'FloatStorage':np.float32,'HalfStorage':np.float16,'LongStorage':np.int64}
    class S: 
        def __init__(s,n): s.n=n
    def rebuild(st,off,size,stride,*a):
        d=np.frombuffer(z.read(raiz+'data/'+st[1]),DT[st[0]]); n=int(np.prod(size)) if size else 1
        a=d[off:off+n].reshape(size); 
        esp=[int(np.prod(size[i+1:])) for i in range(len(size))]; assert list(stride)==esp or n==1,(size,stride); return a
    class U(pickle.Unpickler):
        def find_class(s,m,n):
            if (m,n)==('collections','OrderedDict'): return collections.OrderedDict
            if (m,n)==('torch._utils','_rebuild_tensor_v2'): return rebuild
            if m=='torch' and n in DT: return n
            raise pickle.UnpicklingError(f'bloqueado {m}.{n}')
        def persistent_load(s,pid): return (pid[1],pid[2])
    return U(z.open(pk)).load()
def pesos(p): d=carga(p); return d.get('params_ema',d.get('params',d))
a=pesos('pesos/x4v3.pth'); b=pesos('pesos/x4v3wdn.pth')
for dn in [float(x) for x in sys.argv[1:]]:
    w={k:(dn*a[k]+(1-dn)*b[k]).astype(np.float32) for k in a}
    ks=sorted({int(k.split('.')[1]) for k in w}); nodes=[];ini=[];x='in'
    for k in ks:
        W=w[f'body.{k}.weight']; ini.append(nh.from_array(W.reshape(-1,1,1) if W.ndim==1 else W,f'w{k}'))
        if W.ndim==1: nodes.append(h.make_node('PRelu',[x,f'w{k}'],[f'o{k}']))
        else:
            ini.append(nh.from_array(w[f'body.{k}.bias'],f'b{k}')); nodes.append(h.make_node('Conv',[x,f'w{k}',f'b{k}'],[f'o{k}'],kernel_shape=[3,3],pads=[1]*4))
        x=f'o{k}'
    nodes.append(h.make_node('DepthToSpace',[x],['ps'],blocksize=4,mode='CRD'))
    ini.append(nh.from_array(np.array([1,1,4,4],np.float32),'esc')); nodes.append(h.make_node('Resize',['in','','esc'],['nn'],mode='nearest',nearest_mode='floor',coordinate_transformation_mode='asymmetric'))
    nodes.append(h.make_node('Add',['ps','nn'],['out']))
    g=h.make_graph(nodes,'sr',[h.make_tensor_value_info('in',T.FLOAT,[1,3,'H','W'])],[h.make_tensor_value_info('out',T.FLOAT,[1,3,'H4','W4'])],ini)
    m=h.make_model(g,opset_imports=[h.make_opsetid('',17)]); m.ir_version=9; onnx.checker.check_model(m); onnx.save(m,f'sr_{dn:g}.onnx'); print('ok',dn,len(ks))
