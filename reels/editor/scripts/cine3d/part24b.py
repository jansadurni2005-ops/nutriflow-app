import bpy, numpy as np
Z=np.load('part24.npz'); SRC=np.load('sim24.npz')['SRC']; O={}
COL=[(.10,.17,.035),(.30,.07,.035),(.03,.03,.028)]
def pon(s,k0,k1):
    for c in range(3):
        m=bpy.data.materials.new(f'miga{c}'); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*COL[c],1); p.inputs['Roughness'].default_value=.95; me=bpy.data.meshes.new(f'migas{c}'); me.materials.append(m); o=bpy.data.objects.new(f'migas{c}',me); s.collection.objects.link(o); O[c]=o
BASE=np.array([[1.3,.2,0],[-.9,.7,.25],[-.7,-.8,.1],[.3,-.2,.45]]); CAR=[(0,1,2),(0,2,3),(0,3,1),(1,3,2)]
def cuadro(k):
    t=SRC[k]/60; V={0:[],1:[],2:[]}
    for i in range(len(Z['t'])):
        d=t-Z['t'][i]
        if d<0: continue
        v=Z['v'][i]; kd=1.1; e=(1-np.exp(-kd*d))/kd; p=Z['p0'][i]+v*e+np.array([0,0,-9.8])*(d-e)/kd; tv=np.clip((v[:,2]*2/9.8),0,None); suelo=p[:,2]<.015
        # al tocar el suelo se quedan quietas
        ds=np.minimum(d,tv*.92); e2=((1-np.exp(-kd*ds))/kd)[:,None]; pq=Z['p0'][i]+v*e2; p=np.where(suelo[:,None],np.c_[pq[:,:2],0*ds+.015],p)
        ej=Z['ej'][i]; ej=ej/np.linalg.norm(ej,axis=1,keepdims=True); an=(Z['w'][i]*np.minimum(d,tv))[:,None,None]; B=BASE[None]*Z['tam'][i][:,None,None]; E=np.repeat(ej[:,None],4,1); B=B*np.cos(an)+np.cross(E,B)*np.sin(an)+E*(E*B).sum(-1,keepdims=True)*(1-np.cos(an))
        for c in range(3): q=Z['c'][i]==c; V[c].append((p[q][:,None]+B[q]).reshape(-1,3))
    for c,o in O.items():
        me=o.data; mat=me.materials[0]; me.clear_geometry(); P=np.concatenate(V[c]) if V[c] else np.zeros((0,3)); n=len(P)//4; me.from_pydata(P.tolist(),[],[tuple(a+4*j for a in f) for j in range(n) for f in CAR]); me.update()
