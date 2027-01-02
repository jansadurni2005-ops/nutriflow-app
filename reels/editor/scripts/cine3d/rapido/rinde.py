# uso: rinde.py REEL hilos k0 k1 [paso] [ancho] : dibuja el 3D de cada fotograma -> r/REEL/capa/kkkk.exr (orden disperso si paso=0)
import sys,os,time,math; sys.path.insert(0,'.'); import numpy as np, bpy, mathutils as mu; from banana import limpia,cycles; import comida as K, importlib
rid,hil,k0,k1=sys.argv[1],*map(int,sys.argv[2:5]); paso=int(sys.argv[5]) if len(sys.argv)>5 else 0; import guiones20 as Gg; R=Gg.carga(rid); an=int(sys.argv[6]) if len(sys.argv)>6 else R.ancho; k1=min(k1,R.NF); limpia(); mg=1+2*R.margen; wp=int(round(an*mg/2))*2; hp=int(round(an*1920/1080*mg/2))*2
s=cycles(wp,hp,R.spp,hil); s.render.film_transparent=True; s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5; s.render.fps=30; s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_mode='RGBA'; s.render.image_settings.color_depth='16'; s.render.image_settings.exr_codec='ZIP'; s.view_settings.view_transform='Raw'; s.cycles.adaptive_threshold=.06; s.cycles.max_bounces=4; s.cycles.transparent_max_bounces=6; s.cycles.caustics_reflective=False; s.cycles.caustics_refractive=False
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']
def sol(d,e,an_,col):
    l=bpy.data.lights.new('s','SUN'); l.energy=e; l.angle=an_; l.color=col; o=bpy.data.objects.new('s',l); o.rotation_mode='QUATERNION'; o.rotation_quaternion=mu.Vector(d).to_track_quat('Z','Y'); s.collection.objects.link(o)
LUZ=Gg.LUZ
c0,f0,S=LUZ[R.luz] if isinstance(R.luz,str) else R.luz; bg.inputs[0].default_value=(*c0,1); bg.inputs[1].default_value=f0; [sol(*q) for q in S]
if R.suelo:
    me=bpy.data.meshes.new('su'); a=60; me.from_pydata([(-a,-2,0),(a,-2,0),(a,140,0),(-a,140,0)],[],[(0,1,2,3)]); o=bpy.data.objects.new('su',me); s.collection.objects.link(o); m=bpy.data.materials.new('su'); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*getattr(R,'col_suelo',(.3,.12,.07)),1); p.inputs['Roughness'].default_value=.95; p.inputs['Specular IOR Level'].default_value=.1; me.materials.append(m); o.is_shadow_catcher=True
O=R.objetos(K); R.extra(K,s) if hasattr(R,'extra') else None
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); s.collection.objects.link(co); s.camera=co; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.lens=36*R.F/(1920*mg); co.location=(0,0,R.HC); co.rotation_mode='XYZ'; c.clip_end=400; c.clip_start=.05
ks=range(max(0,k0-1),min(R.NF,k1+2)); ant={}; vis={}
for k in ks:
    co.rotation_euler=(math.pi/2+R.pit(k),0,0); co.keyframe_insert('rotation_euler',frame=k)
    if hasattr(R,'cam_loc'): co.location=R.cam_loc(k); co.keyframe_insert('location',frame=k)
    P=R.poses(k)
    for n,o in O.items():
        if n in P:
            l,q,e=P[n]; qq=mu.Quaternion([float(v) for v in q]); a=ant.get(n)
            if a is not None and a.dot(qq)<0: qq.negate()
            ant[n]=qq; o.location=[float(v) for v in l]; o.rotation_quaternion=qq; o.scale=[float(v) for v in e] if np.ndim(e) else (float(e),)*3; vis.setdefault(n,set()).add(k)
        else: o.location=(0,-300,-50)
        o.keyframe_insert('location',frame=k); o.keyframe_insert('rotation_quaternion',frame=k); o.keyframe_insert('scale',frame=k)
for ac in bpy.data.actions:
    for ly in ac.layers:
        for st in ly.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for kp in fc.keyframe_points: kp.interpolation='LINEAR'
from bpy_extras.object_utils import world_to_camera_view as wcv
def marco(k):
    """recorta el dibujo a la zona con objetos (y su sombra)"""
    xs=[];ys=[]; bpy.context.view_layer.update()
    for n,o in O.items():
        if k not in vis.get(n,()) and k-1 not in vis.get(n,()) : continue
        for h in [o,*o.children_recursive]:
            if h.type!='MESH': continue
            for b in h.bound_box:
                v=h.matrix_world@mu.Vector(b); 
                for z in ((v.z,0.) if R.suelo else (v.z,)):
                    for dx in ((-.8,.8) if (z==0. and R.suelo) else (0,)):
                        p=wcv(s,co,mu.Vector((v.x+dx*max(0,min(1.5,v.z)),v.y,z)))
                        if p.z>.05: xs.append(p.x); ys.append(p.y)
    if not xs: return None
    a,b,c_,d=min(xs)-.02,max(xs)+.02,min(ys)-.02,max(ys)+.02; a,b,c_,d=[min(1,max(0,v)) for v in (a,b,c_,d)]; return (a,b,c_,d) if b-a>.003 and d-c_>.003 else None
orden=[j for a in (0,32,16,48,8,40,24,56,4,36,20,52,12,44,28,60,2,34,18,50,10,42,26,58,6,38,22,54,14,46,30,62,*range(1,64,2)) for j in range(k0+a,k1,64)] if paso==0 else list(range(k0,k1,paso)); tt=0;nn=0
if s.cycles.use_denoising is False: pass
for k in orden:
    for cp in R.capas:
        d=f'r/{rid}/{cp}'; os.makedirs(d,exist_ok=True); f=f'{d}/{k:04d}.exr'
        if os.path.exists(f) or os.path.exists(f[:-4]+'_t.exr'): continue
        open(f[:-4]+'_t.exr','w').close(); s.frame_set(k)
        if len(R.capas)>1:
            for n,o in O.items():
                for h in [o,*o.children_recursive]: h.hide_render=R.capa(n,k)!=cp
        if hasattr(R,'antes'): R.antes(k,O)
        m=marco(k); t0=time.time()
        if m is None: os.remove(f[:-4]+'_t.exr'); np.save(f[:-4]+'.npy',0); continue
        s.render.use_border=True; s.render.use_crop_to_border=False; s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y=m; s.cycles.seed=k; s.render.filepath=os.path.abspath(f)[:-4]+'_t.exr'; bpy.ops.render.render(write_still=True); os.replace(s.render.filepath,f); tt+=time.time()-t0; nn+=1
print('FIN',rid,nn,'fotogramas',round(tt/max(nn,1),2),'s/fot',flush=True)
