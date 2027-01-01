# uso: pieza.py REEL hilos [nombre,nombre] : dibuja cada pieza una vez (objeto y sombra por separado) -> r/REEL/p/nombre_o.npz , nombre_s.npz
import sys,os,time,math; sys.path.insert(0,'.'); import numpy as np, bpy, mathutils as mu; from banana import limpia,cycles; import comida as K, guiones20 as Gg, OpenEXR
rid,hil=sys.argv[1],int(sys.argv[2]); R=Gg.carga(rid); P=R.piezas(); solo=sys.argv[3].split(',') if len(sys.argv)>3 else None; D=f'r/{rid}/p'; os.makedirs(D,exist_ok=True); limpia(); MG=1.5
AN=getattr(R,'res',1080); wp=int(AN*MG/2)*2; hp=int(AN*16/9*MG/2)*2; s=cycles(wp,hp,24,hil); s.render.film_transparent=True; s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_mode='RGBA'; s.render.image_settings.color_depth='16'; s.view_settings.view_transform='Raw'; s.cycles.adaptive_threshold=.03; s.cycles.max_bounces=5; s.cycles.caustics_reflective=False; s.cycles.caustics_refractive=False; s.render.use_persistent_data=False
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']
def sol(d,e,an_,col):
    l=bpy.data.lights.new('s','SUN'); l.energy=e; l.angle=an_; l.color=col; o=bpy.data.objects.new('s',l); o.rotation_mode='QUATERNION'; o.rotation_quaternion=mu.Vector(d).to_track_quat('Z','Y'); s.collection.objects.link(o)
c0,f0,S=Gg.LUZ[R.luz] if isinstance(R.luz,str) else R.luz; bg.inputs[0].default_value=(*c0,1); bg.inputs[1].default_value=f0; [sol(*q) for q in S]
me=bpy.data.meshes.new('su'); a=60; me.from_pydata([(-a,-2,0),(a,-2,0),(a,140,0),(-a,140,0)],[],[(0,1,2,3)]); su=bpy.data.objects.new('su',me); s.collection.objects.link(su); m=bpy.data.materials.new('su'); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*getattr(R,'col_suelo',(.3,.12,.07)),1); p.inputs['Roughness'].default_value=.95; p.inputs['Specular IOR Level'].default_value=.1; me.materials.append(m)
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); s.collection.objects.link(co); s.camera=co; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.lens=36*R.F/(1920*MG); co.location=(0,0,R.HC); co.rotation_mode='XYZ'; c.clip_start=.05; c.clip_end=400
from bpy_extras.object_utils import world_to_camera_view as wcv
def marco(o,som):
    bpy.context.view_layer.update(); xs=[];ys=[]
    for h in [o,*o.children_recursive]:
        if h.type!='MESH': continue
        for b in h.bound_box:
            v=h.matrix_world@mu.Vector(b); al=max(.15,min(1.6,v.z*1.1)) if som else 0
            for dx in ((-al,al) if som else (0,)):
                for dy in ((-al*.8,al*1.2) if som else (0,)):
                    q=wcv(s,co,mu.Vector((v.x+dx,max(.5,v.y+dy),0. if som else v.z)))
                    if q.z>.05: xs.append(q.x); ys.append(q.y)
    f=lambda v: min(1,max(0,v)); return f(min(xs)-.012),f(max(xs)+.012),f(min(ys)-.012),f(max(ys)+.012)
def guarda(f,som):
    ch=OpenEXR.File(f).channels(); A=ch['RGBA'].pixels if 'RGBA' in ch else np.stack([ch[q].pixels for q in 'RGBA'],-1); A=np.asarray(A,np.float16); ys,xs=np.where(A[...,3]>.003); os.remove(f)
    if not len(ys): A=A[:2,:2]; y0=x0=0
    else: y0,x0=max(0,ys.min()-2),max(0,xs.min()-2); A=A[y0:ys.max()+3,x0:xs.max()+3]
    return dict(a=A[...,3] if som else A,x0=x0,y0=y0)
t00=time.time(); memo={}
for n,q in P.items():
    if solo and n not in solo: continue
    N=q.get('n',1); falta=[i for i in range(N) if not os.path.exists(f'{D}/{n}_{i:02d}_o.npz')]
    if not falta: continue
    o=q['ob'](K); o=o[0] if isinstance(o,tuple) else o; o.rotation_mode='QUATERNION'; co.rotation_euler=(math.pi/2+R.pit(q.get('k')),0,0); X,Y,Z=q['loc']; e=q.get('e',1.); o.location=(X,Y,Z); o.scale=tuple(float(v) for v in e) if np.ndim(e) else (float(e),)*3; s.cycles.samples=q.get('spp',24)
    for i in falta:
        if 'antes' in q: q['antes'](i,o,bpy)
        o.rotation_quaternion=mu.Quaternion([float(v) for v in (Gg.qm(q.get('q',Gg.Q0),Gg.quat(q.get('eje',(0,0,1)),q.get('sen',1)*2*math.pi*i/N)) if N>1 and 'eje' in q else q.get('q',Gg.Q0))]); T=[o,*o.children_recursive]; res={}
        for som in ((0,1) if q.get('som',True) and (i==0 or not q.get('som1',True)) else (0,)):
            ho=bool(q.get('hold')) and not som; su.is_shadow_catcher=bool(som); su.is_holdout=ho; su.hide_render=not som and not q.get('rebote',True) and not ho; su.visible_camera=bool(som) or ho
            for h in T: h.visible_camera=not som
            a,b,c_,d=marco(o,som); s.render.use_border=True; s.render.use_crop_to_border=False; s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y=a,b,c_,d; f=os.path.abspath(f'{D}/{n}_t.exr'); s.render.filepath=f; s.cycles.seed=i; bpy.ops.render.render(write_still=True); r=guarda(f,som); ax,ay,_=R.px(X,Y,q.get('az',0.),q.get('k')); s_=wp/(1080*MG); off=lambda v,L: (v+L*(MG-1)/2)*s_
            np.savez(f'{D}/{n}_{i:02d}_{"s" if som else "o"}.npz',ax=off(ax,1080)-r['x0'],ay=off(ay,1920)-r['y0'],esc=s_,**dict(a=r['a']))
    for h in [*o.children_recursive,o]: bpy.data.objects.remove(h)
    print(rid,n,N,round(time.time()-t00,1),'s',flush=True)
