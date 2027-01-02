# uso: render24.py ancho spp hilos k0 k1 paso [dir]
import sys; sys.path.insert(0,'.'); from banana import *; import numpy as np, math, time, os, mathutils as mu; from camara import *
Wd,spp,hil,k0,k1,pas=map(int,sys.argv[1:7]); out=sys.argv[7] if len(sys.argv)>7 else 'r/p'; os.makedirs(out,exist_ok=True)
limpia(); s=cycles(Wd,Wd*1920//1080,spp,hil); z=np.load('sim24.npz'); Q,SRC,L,K=z['Q'],z['SRC'],z['L'],z['k']; Hm=np.load('a24/Hs.npy' if os.path.exists('a24/Hs.npy') else 'a24/H.npy'); NF=len(SRC)
s.render.film_transparent=True; s.render.use_motion_blur=True; s.render.motion_blur_shutter=.55; s.render.fps=30
s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_mode='RGBA'; s.render.image_settings.color_depth='16'; s.render.image_settings.exr_codec='ZIP'; s.view_settings.view_transform='Raw'
ARC=[1.15,.95,1.3]
for b in range(len(L)):
    o=bpy.data.objects.new(f'b{b}',platano(f'b{b}',int(K[b]),float(L[b]),ARC[K[b]],b)); s.collection.objects.link(o); o.rotation_mode='QUATERNION'; a=None
    for k in range(max(0,k0-2),min(NF,k1+3)):
        q=Q[k,b]; oculto=q[0]>200; o.location=(0,-500,-50) if oculto else q[:3]; qq=mu.Quaternion(q[3:])
        if a is not None and a.dot(qq)<0: qq.negate()
        a=qq; o.rotation_quaternion=qq; o.keyframe_insert('location',frame=k); o.keyframe_insert('rotation_quaternion',frame=k)
for ac in bpy.data.actions:
    for ly in ac.layers:
        for st in ly.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for kp in fc.keyframe_points: kp.interpolation='LINEAR'
def plano(n,v,col):
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],[(0,1,2,3)]); o=bpy.data.objects.new(n,me); s.collection.objects.link(o); m=bpy.data.materials.new(n); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*col,1); p.inputs['Roughness'].default_value=.9; p.inputs['Specular IOR Level'].default_value=.15; me.materials.append(m); o.is_shadow_catcher=True; return o
t=lambda l,d,h=0: (*pista(l,d),h)
plano('cesped',[t(-1.76,-5),t(1.43,-5),t(1.43,90),t(-1.76,90)],(.16,.22,.06)); plano('pista',[t(1.43,-5),t(40,-5),t(40,90),t(1.43,90)],(.36,.10,.05)); plano('pared',[t(-1.76,-5),t(-1.76,90),t(-1.76,90,1.25),t(-1.76,-5,1.25)],(.4,.3,.25))
def sol(d,e,an,col):
    l=bpy.data.lights.new('s','SUN'); l.energy=e; l.angle=an; l.color=col; o=bpy.data.objects.new('s',l); o.rotation_mode='QUATERNION'; o.rotation_quaternion=mu.Vector(d).to_track_quat('Z','Y'); s.collection.objects.link(o)
sol((-.97,-.46,1.75),math.pi,.02,(1,.97,.9)); sol((.9,.9,.8),.9,.05,(.9,.95,1)); sol((-.55,1.2,.75),.8,.03,(.95,.97,1))
MODO=os.environ.get('MODO','todo')
for n in ('cesped','pista','pared'):
    if MODO=='obj': bpy.data.objects[n].is_shadow_catcher=False; bpy.data.objects[n].visible_camera=False
if MODO=='som':
    for b in range(len(L)): bpy.data.objects[f'b{b}'].visible_camera=False
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.85,.88,1,1); bg.inputs[1].default_value=.17
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); s.collection.objects.link(co); s.camera=co; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.lens=36*F/1920; co.location=(0,0,HC); co.rotation_mode='QUATERNION'; c.clip_end=400
Kc=np.array([[F,0,CX],[0,F,CY],[0,0,1]]); R0=np.array(mu.Euler((math.pi/2+PIT,0,0)).to_matrix())   # mundo<-cámara (Blender: -Z mira, Y arriba)
S=np.diag([1,-1,-1.])   # visión (y abajo, z adelante) <-> Blender
HI=np.array([[np.interp(SRC,np.arange(len(Hm)),Hm[:,i,j]/Hm[:,2,2]) for j in range(3)] for i in range(3)]).transpose(2,0,1); ant=None
for k in range(max(0,k0-2),min(NF,k1+3)):
    A=np.linalg.inv(Kc)@HI[k]@Kc; U,_,Vt=np.linalg.svd(A); A=U@Vt; A*=np.sign(np.linalg.det(A)); q=mu.Matrix((R0@S@A.T@S).tolist()).to_quaternion()   # cam_k<-cam_ref = A
    if ant and ant.dot(q)<0: q.negate()
    ant=q; co.rotation_quaternion=q; co.keyframe_insert('rotation_quaternion',frame=k)
if os.environ.get('NODN'): s.cycles.use_denoising=False
if os.environ.get('NOMB'): s.render.use_motion_blur=False
import part24b; part24b.pon(s,k0,k1)
if MODO=='som':
    for o in part24b.O.values(): o.visible_camera=False
for k in ([j for a in (0,8,4,12,2,6,10,14,*range(1,16,2)) for j in range(k0+a,k1,16)] if pas==0 else range(k0,k1,pas)):
    f=f'{out}/{k:04d}.exr'
    if os.path.exists(f): continue
    s.frame_set(k); part24b.cuadro(k); s.cycles.seed=k; s.render.filepath=os.path.abspath(f)[:-4]+'_t.exr'; t0=time.time(); bpy.ops.render.render(write_still=True); os.replace(s.render.filepath,f); print('FR',k,round(time.time()-t0,1),flush=True)
