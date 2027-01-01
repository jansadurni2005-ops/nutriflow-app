import bpy, numpy as np, math
def platano(nombre,k,L=1.0,arco=1.15,seed=0,nu=40,nv=120):
    """plátano de longitud ~L a lo largo de X, curvado en Z; origen en su centro"""
    r=np.random.default_rng(seed); v=np.linspace(0,1,nv); th=(v-.5)*arco*(1+.25*(v-.5)); R=L/arco
    # perfil de radio: tallo fino, cuello, cuerpo, punta
    xs=[0,.02,.06,.11,.17,.28,.45,.62,.78,.88,.94,.965,.985,1]; ys=[.20,.20,.19,.24,.52,.86,1.0,.99,.86,.62,.34,.22,.19,.13]
    rad=np.interp(v,xs,ys); ker=np.hanning(9); ker/=ker.sum(); rad=np.convolve(np.pad(rad,4,'edge'),ker,'valid')*L*.090*(1+.03*r.normal())
    cx,cz=R*np.sin(th),-R*np.cos(th); cz-=cz.mean(); cx-=cx.mean(); tx,tz=np.cos(th),np.sin(th)
    cx[:12]-=np.linspace(.02,0,12)*L; u=np.arange(nu)/nu*2*math.pi; V=[];F=[]
    for i in range(nv):
        pent=1+.062*np.cos(5*u+.2)*min(1,max(0,(v[i]-.05)/.15)); rr=rad[i]*pent
        a,b=rr*np.cos(u),rr*np.sin(u)      # a: lateral (Y), b: normal
        V+=[(cx[i]-tz[i]*bb,aa,cz[i]+tx[i]*bb) for aa,bb in zip(a,b)]
    for i in range(nv-1):
        for j in range(nu): F.append((i*nu+j,i*nu+(j+1)%nu,(i+1)*nu+(j+1)%nu,(i+1)*nu+j))
    F+= [tuple(range(nu-1,-1,-1)),tuple((nv-1)*nu+j for j in range(nu))]
    me=bpy.data.meshes.new(nombre); me.from_pydata(V,[],F); uv=me.uv_layers.new(name='UV')
    for p in me.polygons:
        for li in p.loop_indices:
            vi=me.loops[li].vertex_index; i,j=divmod(vi,nu); uu=j/nu
            if p.index<(nv-1)*nu and j==0 and p.index%nu==nu-1: uu=1.0
            uv.data[li].uv=(uu,1-i/(nv-1))
    for p in me.polygons: p.use_smooth=True
    me.materials.append(material(k)); return me
def nodo(nt,t,x=0,**k):
    n=nt.nodes.new(t)
    for a,b in k.items(): setattr(n,a,b)
    return n
def material(k):
    n=f'piel{k}'
    if n in bpy.data.materials: return bpy.data.materials[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; p=nt.nodes['Principled BSDF']
    im=lambda f,nc: nodo(nt,'ShaderNodeTexImage',image=carga(f,nc))
    c=im(f'tex/b{k}.png',False); r=im(f'tex/r{k}.png',True); h=im(f'tex/h{k}.png',True); b=nodo(nt,'ShaderNodeBump'); b.inputs['Strength'].default_value=.35; b.inputs['Distance'].default_value=.01
    L=nt.links.new; L(c.outputs[0],p.inputs['Base Color']); L(r.outputs[0],p.inputs['Roughness']); L(h.outputs[0],b.inputs['Height']); L(b.outputs[0],p.inputs['Normal'])
    p.inputs['Subsurface Weight'].default_value=__import__('builtins').float(__import__('os').environ.get('SSS','0')); p.inputs['Subsurface Radius'].default_value=(.06,.03,.01); p.inputs['Coat Weight'].default_value=.18; p.inputs['Coat Roughness'].default_value=.28; return m
def carga(f,nc):
    i=bpy.data.images.load(bpy.path.abspath(__import__('os').path.abspath(f)),check_existing=True)
    if nc: i.colorspace_settings.name='Non-Color'
    return i
def limpia(): bpy.ops.wm.read_factory_settings(use_empty=True)
def cycles(w,h,spp,hilos=4):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=spp; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.03; s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'
    s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=w,h,100; s.render.threads_mode='FIXED'; s.render.threads=hilos; s.cycles.max_bounces=5; s.cycles.diffuse_bounces=2; s.cycles.glossy_bounces=2; s.render.use_persistent_data=True; s.view_settings.view_transform='Standard'; return s
