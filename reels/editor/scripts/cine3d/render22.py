# uso: MODO=obj|som render22.py ancho spp hilos lista_k dir
import sys; sys.path.insert(0,'.'); from banana import *; import numpy as np, math, time, os, mathutils as mu; from cam22 import *; from cam22t import *; from nube3d import malla
Wd,spp,hil=map(int,sys.argv[1:4]); ks=[k for p in sys.argv[4].split(',') for k in (range(*map(int,p.split(':'))) if ':' in p else [int(p)])]; out=sys.argv[5]; os.makedirs(out,exist_ok=True); MODO=os.environ.get('MODO','obj')
if len(ks)>20: ks=[k for a in (0,8,4,12,2,6,10,14,*range(1,16,2)) for k in ks if k%16==a]
limpia(); s=cycles(Wd,Wd*1920//1080,spp,hil); z=np.load('sim22.npz'); q,L=z['q'].astype(float),z['L']; N=len(L); s.render.film_transparent=True; s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5; s.cycles.max_bounces=7; s.cycles.diffuse_bounces=4
s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_mode='RGBA'; s.render.image_settings.color_depth='16'; s.view_settings.view_transform='Raw'
def mat(n,c1,c2):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; L_=nt.links.new; p=nt.nodes['Principled BSDF']; p.inputs['Roughness'].default_value=.72; p.inputs['Specular IOR Level'].default_value=.22; p.inputs['Sheen Weight'].default_value=.25; p.inputs['Sheen Roughness'].default_value=.6
    tc=nodo(nt,'ShaderNodeTexCoord'); a=nodo(nt,'ShaderNodeTexNoise'); a.inputs['Scale'].default_value=3.2; a.inputs['Detail'].default_value=6; L_(tc.outputs['Object'],a.inputs[0]); mx=nodo(nt,'ShaderNodeMix',data_type='RGBA'); L_(a.outputs[0],mx.inputs[0]); mx.inputs[6].default_value=(*c1,1); mx.inputs[7].default_value=(*c2,1); L_(mx.outputs[2],p.inputs['Base Color'])
    b=nodo(nt,'ShaderNodeTexNoise'); b.inputs['Scale'].default_value=42; b.inputs['Detail'].default_value=5; L_(tc.outputs['Object'],b.inputs[0]); bp=nodo(nt,'ShaderNodeBump'); bp.inputs['Strength'].default_value=.42; bp.inputs['Distance'].default_value=.007; L_(b.outputs[0],bp.inputs['Height']); L_(bp.outputs[0],p.inputs['Normal'])
    # luz que atraviesa la nube: un poco de emisión propia imita la dispersión interior
    p.inputs['Emission Strength'].default_value=.035; L_(mx.outputs[2],p.inputs['Emission Color']); return m
BL=mat('blanca',(.90,.875,.85),(.80,.775,.75)); RO=mat('rosa',(.90,.47,.53),(.82,.37,.45)); O=[]
for i in range(N):
    V,F_=malla(i); me=bpy.data.meshes.new(f'n{i}'); D,h=L[i]; me.from_pydata([(x*D,y*D,zz*h) for x,y,zz in V],[],F_); me.materials.append(RO if i%5>=3 else BL); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=bpy.data.objects.new(f'n{i}',me); s.collection.objects.link(o); o.rotation_mode='QUATERNION'; O.append(o)
def caja(n,x0,x1,y0,y1,z0,z1,col):
    me=bpy.data.meshes.new(n); me.from_pydata([(x,y,zz) for x in(x0,x1) for y in(y0,y1) for zz in(z0,z1)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); o=bpy.data.objects.new(n,me); s.collection.objects.link(o); m=bpy.data.materials.new(n); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*col,1); p.inputs['Roughness'].default_value=.8; me.materials.append(m)
    if MODO=='som': o.is_shadow_catcher=True
    else: o.is_holdout=True
caja('c1',-7,-.1,2.95,8.0,-.79,0,(.42,.075,.08)); caja('c2',-.62,1.2,1.75,2.95,-.79,0,(.42,.075,.08)); caja('c2b',-.1,1.2,2.95,4.3,-.79,0,(.42,.075,.08)); caja('c3',-.099,1.5,7.0,8.2,-.79,0,(.42,.075,.08)); caja('pista',-30,30,-3,60,-.9,-.8,(.25,.06,.06))
if MODO=='som':
    for o in O: o.visible_camera=False
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); s.collection.objects.link(co); s.camera=co; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.lens=36*F/1920; c.clip_start=.15; c.clip_end=200; co.rotation_mode='QUATERNION'
def mcam(i): R,C=pose(min(i,270.)); M=mu.Matrix((R.T@np.diag([1,-1,-1.])).tolist()).to_4x4(); M.translation=mu.Vector(C); return M
J=np.load('jan22.npy'); cm=bpy.data.materials.new('jan'); cm.use_nodes=True; nt=cm.node_tree; nt.nodes.clear(); ou=nodo(nt,'ShaderNodeOutputMaterial'); mx=nodo(nt,'ShaderNodeMixShader'); ho=nodo(nt,'ShaderNodeHoldout'); tr=nodo(nt,'ShaderNodeBsdfTransparent'); ti=nodo(nt,'ShaderNodeTexImage'); nt.links.new(ti.outputs[0],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(ho.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],ou.inputs[0])
me=bpy.data.meshes.new('jan'); me.from_pydata([(-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0)],[],[(0,1,2,3)]); uv=me.uv_layers.new(name='u'); [setattr(uv.data[i],'uv',a) for i,a in enumerate([(0,0),(1,0),(1,1),(0,1)])]; me.materials.append(cm); jo=bpy.data.objects.new('jan',me); s.collection.objects.link(jo); [setattr(jo,a,False) for a in('visible_diffuse','visible_glossy','visible_shadow','visible_transmission')]
def jan(k):
    i=SRC[k]; f=f'a22/_m{os.getpid()}_{k}.png'; jo.hide_render=bool(MODO!='obj' or i<128)
    if jo.hide_render: return
    import cv2; cv2.imwrite(f,mate(i))
    if ti.image: bpy.data.images.remove(ti.image)
    im=bpy.data.images.load(os.path.abspath(f)); im.pack(); os.remove(f); im.colorspace_settings.name='Non-Color'; ti.image=im; R,C=pose(min(SRC[k],270.)); P=np.array([np.interp(i,J[:,0],J[:,a]) for a in(1,2,3)]); d=float(((P-C)@R.T)[2]); jo.matrix_world=mcam(SRC[k])@mu.Matrix.Translation((0,0,-d))@mu.Matrix.Diagonal((1080/F*d,1920/F*d,1,1))
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']; tc=nodo(nt,'ShaderNodeTexCoord'); se=nodo(nt,'ShaderNodeSeparateXYZ'); r=nodo(nt,'ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'],se.inputs[0]); nt.links.new(se.outputs[2],r.inputs[0]); e=r.color_ramp.elements; e[0].position=0; e[0].color=(.10,.12,.10,1); e[1].position=1; e[1].color=(.62,.78,1.10,1); x=e.new(.10); x.color=(.85,.92,1.05,1); x=e.new(.06); x.color=(.10,.13,.09,1); nt.links.new(r.outputs[0],bg.inputs[0])
l=bpy.data.lights.new('s','SUN'); l.energy=1.9; l.angle=.55; l.color=(1,.93,.84); lo=bpy.data.objects.new('s',l); lo.rotation_mode='QUATERNION'; lo.rotation_quaternion=mu.Vector((.75,-.55,.8)).to_track_quat('Z','Y'); s.collection.objects.link(lo)
for k in ks:
    f=f'{out}/{k:04d}.exr'
    if os.path.exists(f): continue
    t0=time.time(); ant=[None]*(N+1)
    for j in (k-1,k,k+1):
        jj=min(max(j,0),NF-1)
        for i,o in enumerate(O): a=mu.Quaternion(q[jj,i,3:]); a=-a if ant[i] is not None and ant[i].dot(a)<0 else a; ant[i]=a; o.location=q[jj,i,:3]; o.rotation_quaternion=a; o.keyframe_insert('location',frame=j); o.keyframe_insert('rotation_quaternion',frame=j)
        M=mcam(SRC[jj]); co.location=M.translation; a=M.to_quaternion(); a=-a if ant[N] is not None and ant[N].dot(a)<0 else a; ant[N]=a; co.rotation_quaternion=a; co.keyframe_insert('location',frame=j); co.keyframe_insert('rotation_quaternion',frame=j)
    if os.environ.get('SOLAPE'):   # solo el trozo de lona donde antes se solapaban dos cajas
        u=px(np.array([[-.62,2.95,0],[-.1,2.95,0],[-.1,4.3,0],[-.62,4.3,0]]),min(SRC[k],270.)); a0,b0=u[:,:2].min(0)-60; a1,b1=u[:,:2].max(0)+60
        if a1<=8: continue
        s.render.use_border=True; s.render.border_min_x=max(0,a0/1080); s.render.border_max_x=min(1,a1/1080); s.render.border_min_y=max(0,1-b1/1920); s.render.border_max_y=min(1,1-b0/1920)
    s.frame_set(k); jan(k); s.cycles.seed=k; s.render.filepath=os.path.abspath(f)[:-4]+'_t.exr'; bpy.ops.render.render(write_still=True); os.replace(s.render.filepath,f); print('FR',k,round(time.time()-t0,1),flush=True)
    for o in O+[co]: o.animation_data_clear()
