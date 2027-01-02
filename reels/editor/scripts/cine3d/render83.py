# uso: MODO=obj|som render83.py ancho spp hilos lista_k dir
import sys; sys.path.insert(0,'.'); from banana import *; import numpy as np, math, time, os, mathutils as mu, bmesh; from cam83 import *
Wd,spp,hil=map(int,sys.argv[1:4]); ks=[k for p in sys.argv[4].split(',') for k in (range(*map(int,p.split(':'))) if ':' in p else [int(p)])]; out=sys.argv[5]; os.makedirs(out,exist_ok=True); MODO=os.environ.get('MODO','obj')
limpia(); s=cycles(Wd,Wd*1920//1080,spp,hil); z=np.load('sim83.npz'); q,B=z['q'],z['B']; n=len(B); s.render.film_transparent=True; s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5; s.render.fps=30
s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_mode='RGBA'; s.render.image_settings.color_depth='16'; s.view_settings.view_transform='Raw'
def mat_lad(frente):
    m=bpy.data.materials.new('lad'+str(frente)); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links.new; p=N['Principled BSDF']; p.inputs['Roughness'].default_value=.88; p.inputs['Specular IOR Level'].default_value=.25
    def f(t,**k): return nodo(nt,t,**k)
    def math_(op,a,b=None,c=False):
        x=f('ShaderNodeMath',operation=op,use_clamp=c); 
        for i,v in enumerate((a,b)):
            if v is None: continue
            (L(v,x.inputs[i]) if hasattr(v,'links') else setattr(x.inputs[i],'default_value',v))
        return x.outputs[0]
    oi=f('ShaderNodeObjectInfo'); uv=f('ShaderNodeUVMap',uv_map='cara'); sep=f('ShaderNodeSeparateXYZ'); L(uv.outputs[0],sep.inputs[0]); mp=f('ShaderNodeVectorMath',operation='ADD'); sc=f('ShaderNodeVectorMath',operation='MULTIPLY'); L(uv.outputs[0],sc.inputs[0]); sc.inputs[1].default_value=(1.6,1.6,1); L(sc.outputs[0],mp.inputs[0]); cm=f('ShaderNodeCombineXYZ'); L(oi.outputs['Random'],cm.inputs[0]); L(math_('MULTIPLY',oi.outputs['Random'],7.3),cm.inputs[1]); L(cm.outputs[0],mp.inputs[1])
    im=f('ShaderNodeTexImage',image=carga('tex/lad.png',True)); L(mp.outputs[0],im.inputs[0]); ch=f('ShaderNodeSeparateColor'); L(im.outputs[0],ch.inputs[0])
    r=f('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=0; e[0].color=(.30,.060,.030,1); e[1].position=1; e[1].color=(.60,.175,.085,1); x=e.new(.5); x.color=(.47,.105,.048,1); L(oi.outputs['Random'],r.inputs[0])
    v=f('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); v.inputs[0].default_value=1; L(r.outputs[0],v.inputs[6]); g=f('ShaderNodeCombineColor'); k=math_('ADD',math_('MULTIPLY',ch.outputs[0],.9),math_('MULTIPLY',ch.outputs[1],.45)); k=math_('ADD',math_('MULTIPLY',math_('SUBTRACT',ch.outputs[0],.5),1.55),math_('MULTIPLY',math_('SUBTRACT',ch.outputs[1],.5),1.1)); k=math_('ADD',k,.95); k=math_('MAXIMUM',k,.30); [L(k,g.inputs[i]) for i in range(3)]; L(g.outputs[0],v.inputs[7])
    # mortero en los bordes de la cara (uv en metros, medio tamaño guardado en 'tam')
    tm=f('ShaderNodeUVMap',uv_map='tam'); st=f('ShaderNodeSeparateXYZ'); L(tm.outputs[0],st.inputs[0]); ax=math_('SUBTRACT',st.outputs[0],math_('ABSOLUTE',sep.outputs[0])); ay=math_('SUBTRACT',st.outputs[1],math_('ABSOLUTE',sep.outputs[1])); d=math_('MINIMUM',ax,ay); d=math_('ADD',d,math_('ADD',math_('MULTIPLY',math_('SUBTRACT',ch.outputs[1],.5),.012),math_('MULTIPLY',math_('SUBTRACT',ch.outputs[0],.5),.014))); mo=math_('SUBTRACT',1,math_('DIVIDE',math_('SUBTRACT',d,.0045),.0025,True),True)
    mx=f('ShaderNodeMix',data_type='RGBA'); L(mo,mx.inputs[0]); L(v.outputs[2],mx.inputs[6]); mm=f('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mm.inputs[0].default_value=1; mm.inputs[6].default_value=(.50,.47,.42,1); L(g.outputs[0],mm.inputs[7]); L(mm.outputs[2],mx.inputs[7]); col=mx.outputs[2]
    if frente:
        ud=f('ShaderNodeUVMap',uv_map='muro'); pi=f('ShaderNodeTexImage',image=carga('tex/pintada.png',True),extension='CLIP'); L(ud.outputs[0],pi.inputs[0]); q_=f('ShaderNodeMix',data_type='RGBA'); L(math_('MULTIPLY',pi.outputs[0],math_('ADD',math_('MULTIPLY',ch.outputs[1],.35),.78),True),q_.inputs[0]); L(col,q_.inputs[6]); q_.inputs[7].default_value=(.86,.86,.84,1); col=q_.outputs[2]
    ge=f('ShaderNodeNewGeometry'); sx=f('ShaderNodeSeparateXYZ'); L(ge.outputs['Position'],sx.inputs[0]); u_=math_('ADD',sx.outputs[0],math_('MULTIPLY',sx.outputs[1],.73)); v_=math_('ADD',sx.outputs[2],math_('MULTIPLY',sx.outputs[1],2.0)); cu=f('ShaderNodeCombineXYZ'); L(math_('MULTIPLY',u_,1/6.4),cu.inputs[0]); L(math_('MULTIPLY',v_,1/6.4),cu.inputs[1]); gb=f('ShaderNodeTexImage',image=carga('tex/hojas.png',True)); L(cu.outputs[0],gb.inputs[0]); gl=math_('ADD',math_('MULTIPLY',gb.outputs[0],1.25),.52)
    dm=f('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); dm.inputs[0].default_value=1; L(col,dm.inputs[6]); dc=f('ShaderNodeCombineColor'); L(gl,dc.inputs[0]); L(math_('MULTIPLY',gl,.98),dc.inputs[1]); L(math_('MULTIPLY',gl,.93),dc.inputs[2]); L(dc.outputs[0],dm.inputs[7]); col=dm.outputs[2]
    L(col,p.inputs['Base Color']); b=f('ShaderNodeBump'); b.inputs['Strength'].default_value=.55; b.inputs['Distance'].default_value=.006; h=math_('ADD',math_('MULTIPLY',ch.outputs[1],.8),math_('MULTIPLY',ch.outputs[2],.25)); h=math_('SUBTRACT',h,math_('MULTIPLY',mo,.9)); L(h,b.inputs['Height']); L(b.outputs[0],p.inputs['Normal']); return m
M0,M1=mat_lad(False),mat_lad(True); hx,hy,hz=.1496,.0945,.0722; O=[]
V=[(x,y,w) for x in(-hx,hx) for y in(-hy,hy) for w in(-hz,hz)]; CARAS=[((0,1,3,2),0),((4,6,7,5),0),((0,4,5,1),1),((2,3,7,6),1),((0,2,6,4),2),((1,5,7,3),2)]; HH=(hx,hy,hz)
if MODO in('obj','som'):
    for i in range(n):
        me=bpy.data.meshes.new(f'l{i}'); me.from_pydata(V,[],[c for c,_ in CARAS]); me.materials.append(M0); me.materials.append(M1); u=me.uv_layers.new(name='cara'); t=me.uv_layers.new(name='tam'); w=me.uv_layers.new(name='muro')
        for p_,(c,ax) in zip(me.polygons,CARAS):
            a,b=[j for j in range(3) if j!=ax]; p_.material_index=1 if (ax==1 and c==(0,4,5,1)) else 0
            for li in p_.loop_indices:
                v=V[me.loops[li].vertex_index]; u.data[li].uv=(v[a],v[b]); t.data[li].uv=(HH[a],HH[b]); w.data[li].uv=((B[i,0]+v[0]+2.7)/5.7,(B[i,2]+v[2])/3.045)
        o=bpy.data.objects.new(f'l{i}',me); s.collection.objects.link(o); o.rotation_mode='QUATERNION'; O.append(o); bv=o.modifiers.new('b','BEVEL'); bv.width=.006; bv.segments=2; bv.limit_method='NONE'
COL=[(.115,.060,.040),(.17,.09,.05),(.07,.045,.035),(.30,.085,.045),(.48,.45,.40)]; Z=np.load('part83.npz'); MG={}
for c in range(5):
    m=bpy.data.materials.new(f'mg{c}'); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*COL[c],1); p.inputs['Roughness'].default_value=.9; me=bpy.data.meshes.new(f'mg{c}'); me.materials.append(m); o=bpy.data.objects.new(f'mg{c}',me); s.collection.objects.link(o); MG[c]=o
g=np.random.default_rng(2); N_=len(Z['t']); EJ=g.normal(size=(N_,3)); EJ/=np.linalg.norm(EJ,axis=1,keepdims=True); WG=g.uniform(-14,14,N_)
TET=np.array([[.9,.35,-.1],[-.55,.75,.3],[-.75,-.55,-.15],[.35,-.5,.75]]); HOJ=np.array([[1.2,0,.1],[0,.33,.2],[-1.2,0,0],[0,-.33,.2]])
def migas(t):
    d=t-Z['t']; ok=d>=0; kd=np.where(Z['hoja']>0,2.6,.8); tv=np.maximum(0,2*Z['v'][:,2]/9.8+np.sqrt(np.maximum(0,2*Z['p0'][:,2]/9.8))); d=np.minimum(np.maximum(d,0),60); grav=np.where(Z['hoja']>0,7.,9.8); e=(1-np.exp(-kd*d))/kd; p=Z['p0']+Z['v']*e[:,None]; p[:,2]+=-grav*(d-e)/kd; su=p[:,2]<.012
    # congela al tocar el suelo (bisección gruesa en el tiempo)
    if su.any():
        lo=np.zeros(N_); hi=d.copy()
        for _ in range(14):
            mi=(lo+hi)/2; em=(1-np.exp(-kd*mi))/kd; zz=Z['p0'][:,2]+Z['v'][:,2]*em-grav*(mi-em)/kd; ab=zz<.012; hi=np.where(ab,mi,hi); lo=np.where(ab,lo,mi)
        em=(1-np.exp(-kd*hi))/kd; p2=Z['p0']+Z['v']*em[:,None]; p2[:,2]=.012; p=np.where(su[:,None],p2,p); d=np.where(su,hi,d)
    B_=np.where(Z['hoja'][:,None,None]>0,HOJ[None],TET[None])*Z['tam'][:,None,None]; an=(WG*d)[:,None,None]; E=np.repeat(EJ[:,None],4,1); R=B_*np.cos(an)+np.cross(E,B_)*np.sin(an)+E*(E*B_).sum(-1,keepdims=True)*(1-np.cos(an)); P=p[:,None]+R
    for c,o in MG.items():
        m=ok&(Z['c']==c)&(p[:,1]>.5); me=o.data; me.clear_geometry(); Q=P[m].reshape(-1,3); k=m.sum(); hoja=c<3; F=[tuple(a+4*j for a in f_) for j in range(k) for f_ in ([(0,1,2,3)] if hoja else [(0,1,2),(0,2,3),(0,3,1),(1,3,2)])]; me.from_pydata(Q.tolist(),[],F); me.update()
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); s.collection.objects.link(co); s.camera=co; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.lens=36*F/1920; co.location=(0,0,HC); co.rotation_euler=(math.pi/2+PIT,0,0); c.clip_start=.25; c.clip_end=100
bpy.context.view_layer.update(); MC=co.matrix_world.copy()
# recorte de Jan: tarjeta a su distancia que "agujerea" el 3D que queda detrás
J=np.load('jan83.npy'); cm=bpy.data.materials.new('jan'); cm.use_nodes=True; nt=cm.node_tree; nt.nodes.clear(); ou=nodo(nt,'ShaderNodeOutputMaterial'); mx=nodo(nt,'ShaderNodeMixShader'); ho=nodo(nt,'ShaderNodeHoldout'); tr=nodo(nt,'ShaderNodeBsdfTransparent'); ti=nodo(nt,'ShaderNodeTexImage'); nt.links.new(ti.outputs[0],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(ho.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],ou.inputs[0])
me=bpy.data.meshes.new('jan'); me.from_pydata([(-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0)],[],[(0,1,2,3)]); uv=me.uv_layers.new(name='u'); [setattr(uv.data[i],'uv',a) for i,a in enumerate([(0,0),(1,0),(1,1),(0,1)])]; me.materials.append(cm); jo=bpy.data.objects.new('jan',me); s.collection.objects.link(jo); [setattr(jo,a,False) for a in('visible_diffuse','visible_glossy','visible_shadow','visible_transmission')]
def jan(k):
    f=f'a83/out/a{k:04d}.png'; i=SRC[k]; ok=MODO=='obj' and os.path.exists(f) and i<396; jo.hide_render=not ok
    if not ok: return
    if ti.image: bpy.data.images.remove(ti.image)
    im=bpy.data.images.load(os.path.abspath(f)); im.colorspace_settings.name='Non-Color'; ti.image=im; d=np.interp(i,range(len(J)),J[:,0]); d=max(d,1.2); jo.matrix_world=MC@mu.Matrix.Translation((0,0,-d))@mu.Matrix.Diagonal((1080/F*d,1920/F*d,1,1))
gp=bpy.data.meshes.new('su'); gp.from_pydata([(-30,-2,0),(30,-2,0),(30,60,0),(-30,60,0)],[],[(0,1,2,3)]); go=bpy.data.objects.new('su',gp); s.collection.objects.link(go); gm=bpy.data.materials.new('su'); gm.use_nodes=True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.20,.15,.13,1); gp.materials.append(gm)
if MODO=='som': go.is_shadow_catcher=True; [setattr(o,'visible_camera',False) for o in O+list(MG.values())]
else: go.visible_camera=False
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']; tc=nodo(nt,'ShaderNodeTexCoord'); se=nodo(nt,'ShaderNodeSeparateXYZ'); r=nodo(nt,'ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'],se.inputs[0]); nt.links.new(se.outputs[2],r.inputs[0]); e=r.color_ramp.elements; e[0].position=.0; e[0].color=(.16,.14,.10,1); e[1].position=.9; e[1].color=(1.15,1.2,1.12,1); x=e.new(.30); x.color=(.42,.46,.33,1); nt.links.new(r.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1.
l=bpy.data.lights.new('s','SUN'); l.energy=2.6; l.angle=.35; l.color=(1,.96,.86); lo=bpy.data.objects.new('s',l); lo.rotation_mode='QUATERNION'; lo.rotation_quaternion=mu.Vector((.55,-.75,1.5)).to_track_quat('Z','Y'); s.collection.objects.link(lo)
TS=Z['ts']; ks=[k for a in (0,8,4,12,2,6,10,14,*range(1,16,2)) for k in ks if k%16==a] if len(ks)>20 else ks
for k in ks:
    f=f'{out}/{k:04d}.exr'
    if os.path.exists(f): continue
    t0=time.time()
    for j in (k-1,k,k+1):
        jj=min(max(j,0),NF-1)
        for i,o in enumerate(O): o.location=q[jj,i,:3]; o.rotation_quaternion=q[jj,i,3:]; o.keyframe_insert('location',frame=j); o.keyframe_insert('rotation_quaternion',frame=j)
    s.frame_set(k); migas(TS[k] if not os.environ.get('SINMIGAS') else -1e9); jan(k); s.cycles.seed=k; s.render.filepath=os.path.abspath(f)[:-4]+'_t.exr'; bpy.ops.render.render(write_still=True); os.replace(s.render.filepath,f); print('FR',k,round(time.time()-t0,1),flush=True)
    for o in O: o.animation_data_clear()
