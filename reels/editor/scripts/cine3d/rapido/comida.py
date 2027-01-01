"""Biblioteca de comida 3D por código: malla + color por vértice. Cada función devuelve un objeto de Blender con origen en su centro."""
import bpy, numpy as np, math, os
from scipy.ndimage import map_coordinates
_L={}
def ruido(p,f=1.,o=4,s=0,g=.55):
    """ruido fractal suave 0..1 en puntos p (...,3)"""
    R=0;A=0;a=1.
    for k in range(o):
        L=_L.setdefault((s,k),np.random.default_rng(s*31+k).random((32,32,32)).astype(np.float32)); q=(np.moveaxis(p,-1,0)*f*2**k+7.3*k)%32; R=R+a*map_coordinates(L,q.reshape(3,-1),order=1,mode='grid-wrap').reshape(p.shape[:-1]); A+=a; a*=g
    return R/A
sm=lambda a,b,x: np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def mez(A,B,t): t=np.asarray(t)[...,None]; return np.asarray(A,np.float32)*(1-t)+np.asarray(B,np.float32)*t
def mat(n,rug=.5,sss=0.,coat=0.,bump=0.,fb=40.,met=0.,trans=0.,spec=.5,emi=0.,coatr=.15,ior=1.45,rad=(.1,.05,.02),alfa=1.):
    if n in bpy.data.materials: return bpy.data.materials[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; p=t.nodes['Principled BSDF']; a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='c'; t.links.new(a.outputs['Color'],p.inputs['Base Color']); I=p.inputs
    I['Roughness'].default_value=rug; I['Subsurface Weight'].default_value=sss; I['Subsurface Radius'].default_value=rad; I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=coatr; I['Metallic'].default_value=met; I['Transmission Weight'].default_value=trans; I['Specular IOR Level'].default_value=spec; I['IOR'].default_value=ior; I['Alpha'].default_value=alfa
    if emi: t.links.new(a.outputs['Color'],I['Emission Color']); I['Emission Strength'].default_value=emi
    if bump:
        c=t.nodes.new('ShaderNodeTexCoord'); z=t.nodes.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=fb; z.inputs['Detail'].default_value=5; b=t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=.02; t.links.new(c.outputs['Object'],z.inputs['Vector']); t.links.new(z.outputs['Fac'],b.inputs['Height']); t.links.new(b.outputs['Normal'],I['Normal'])
    return m
def caras(nu,nv,cu=True,cv=False):
    i,j=np.meshgrid(np.arange(nu if cu else nu-1),np.arange(nv if cv else nv-1),indexing='ij'); a=i*nv+j; b=((i+1)%nu)*nv+j; c=((i+1)%nu)*nv+(j+1)%nv; d=i*nv+(j+1)%nv; return np.stack([a,b,c,d],-1).reshape(-1,4)
def malla(n,V,F,C,m,suave=True):
    V=np.asarray(V,np.float32).reshape(-1,3); C=np.broadcast_to(np.asarray(C,np.float32),(len(V),3)) if np.ndim(C)==1 else np.asarray(C,np.float32).reshape(-1,3); F=np.asarray(F,np.int32); me=bpy.data.meshes.new(n); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); k=F.shape[1]
    me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,k,dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.full(len(F),suave)); at=me.color_attributes.new('c','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.c_[C,np.ones(len(C))].astype(np.float32).ravel()); me.materials.append(m); me.validate(); return me
def objeto(n,*mes):
    """une mallas en un objeto"""
    s=bpy.context.scene; O=[]
    for i,me in enumerate(mes): o=bpy.data.objects.new(f'{n}_{i}' if i else n,me); s.collection.objects.link(o); O.append(o)
    for o in O[1:]: o.parent=O[0]
    O[0].rotation_mode='QUATERNION'; return O[0]
def copia(o):
    """otra instancia con la misma malla"""
    s=bpy.context.scene; c=o.copy(); s.collection.objects.link(c)
    for h in o.children: d=h.copy(); s.collection.objects.link(d); d.parent=c
    return c
def toro(R,r,nu=360,nv=140,f=None):
    u=np.arange(nu)/nu*2*np.pi; v=np.arange(nv)/nv*2*np.pi; U,Vv=np.meshgrid(u,v,indexing='ij'); rr=r if f is None else f(U,Vv); return U,Vv,np.stack([(R+rr*np.cos(Vv))*np.cos(U),(R+rr*np.cos(Vv))*np.sin(U),rr*np.sin(Vv)],-1)
def revol(perfil,nu=240,n=None):
    """perfil (r,z) cerrado arriba y abajo -> sólido de revolución"""
    P=np.asarray(perfil,float); 
    if n: s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; q=np.linspace(0,s[-1],n); P=np.c_[np.interp(q,s,P[:,0]),np.interp(q,s,P[:,1])]
    u=np.arange(nu)/nu*2*np.pi; V=np.stack([P[None,:,0]*np.cos(u)[:,None],P[None,:,0]*np.sin(u)[:,None],np.broadcast_to(P[None,:,1],(nu,len(P)))],-1); return V,caras(nu,len(P)),P
def esfera(rx,ry,rz,nu=160,nv=90,e=2.):
    """superelipsoide"""
    th=np.linspace(0,np.pi,nv); u=np.arange(nu)/nu*2*np.pi; p=lambda c: np.sign(c)*np.abs(c)**(2/e); U,T=np.meshgrid(u,th,indexing='ij'); return np.stack([rx*p(np.sin(T))*p(np.cos(U)),ry*p(np.sin(T))*p(np.sin(U)),rz*p(np.cos(T))],-1),caras(nu,nv),U,T
def caja(x,y,z,r=.04,n=10):
    """caja con cantos redondos (superelipsoide de exponente alto sobre cubo)"""
    V=[];F=[];b=0; g=np.linspace(-1,1,n*2)
    for ax in range(3):
        for sg in (-1,1):
            A,B=np.meshgrid(g,g,indexing='ij'); P=np.zeros((*A.shape,3)); P[...,ax]=sg; P[...,(ax+1)%3]=A*sg; P[...,(ax+2)%3]=B; H=np.array([x,y,z])/2; Q=P*H; I=np.clip(Q,-(H-r),H-r); d=Q-I; l=np.linalg.norm(d,axis=-1,keepdims=True); V.append((I+d/np.maximum(l,1e-9)*np.minimum(r,np.maximum(l,0))*np.where(l>1e-9,1,0)*1.0).reshape(-1,3)); f=caras(2*n,2*n,False,False)+b; F.append(f); b+=4*n*n
    return np.concatenate(V),np.concatenate(F)
# ------- cosas
def donut(n='donut',glas=(.86,.13,.30),seed=1):
    R,r=.62,.36; f=lambda U,V: r*(1+.05*(ruido(np.stack([np.cos(U)*2,np.sin(U)*2,np.cos(V)],-1),1.3,3,seed)-.5))*(1-.07*(np.sin(V)<-.2))
    U,V,P=toro(R,r,420,160,f); P[...,2]*=.86; c=mez((.52,.25,.075),(.34,.13,.03),ruido(P,5,5,seed+1)); banda=np.exp(-((np.sin(V)+.02)/.10)**2); c=mez(c,(.78,.55,.27),banda*.8); base=malla(n,P,caras(420,160,True,True),c,mat('masa',.55,.25,.1,.25,30))
    borde=.16*(ruido(np.stack([np.cos(U)*1.5,np.sin(U)*1.5,U*0+(np.cos(V)>0)*3],-1),2.4,3,seed+2)-.5)*2+.02; gr=sm(0,.16,np.sin(V)-borde); G=(R+(f(U,V)*1.0+.035*gr-.02*(1-gr))*np.cos(V)); rr=f(U,V)+.045*gr-.03*(1-gr); Q=np.stack([(R+rr*np.cos(V))*np.cos(U),(R+rr*np.cos(V))*np.sin(U),rr*np.sin(V)*.86],-1); g=malla(n+'g',Q,caras(420,160,True,True),np.array(glas),mat('glaseado',.16,.15,.9,.03,8,coatr=.05))
    rg=np.random.default_rng(seed); cols=[(.95,.75,.05),(.05,.45,.85),(.95,.95,.92),(.1,.65,.2),(.95,.35,.05)]; VV=[];FF=[];CC=[];b=0; E,Fe,_,_=esfera(.045,.0115,.0115,10,8)
    for i in range(260):
        u,v=rg.random()*2*np.pi,math.asin(rg.uniform(.34,1)); v=v if rg.random()<.5 else np.pi-v; rr0=r+.042; nrm=np.array([np.cos(v)*np.cos(u),np.cos(v)*np.sin(u),np.sin(v)]); c0=np.array([(R+rr0*np.cos(v))*np.cos(u),(R+rr0*np.cos(v))*np.sin(u),rr0*np.sin(v)*.86]); a=rg.normal(size=3); a-=a@nrm*nrm; a/=np.linalg.norm(a); bb=np.cross(nrm,a); VV.append(c0+E.reshape(-1,3)@np.stack([a,bb,nrm])); FF.append(Fe+b); b+=E.reshape(-1,3).shape[0]; CC.append(np.tile(cols[rg.integers(5)],(E.reshape(-1,3).shape[0],1)))
    return objeto(n,base,g,malla(n+'v',np.concatenate(VV),np.concatenate(FF),np.concatenate(CC),mat('viruta',.3,0,.4)))
def roscon(n='roscon',seed=3):
    R,r=.70,.30; f=lambda U,V: r*(1+.16*(ruido(np.stack([np.cos(U)*2,np.sin(U)*2,np.cos(V)*.4+np.sin(V)*.4],-1),1.6,4,seed)-.5)); U,V,P=toro(R,r,420,150,f); P[...,2]*=.80; z=np.sin(V); c=mez((.36,.13,.028),(.62,.30,.075),ruido(P,4,5,seed+1)); c=mez(c,(.80,.55,.25),sm(-.1,-.75,z)); raj=np.exp(-((np.sin(V-1.2+.3*np.sin(3*U)))/.06)**2)*(z>0)*sm(.45,.6,ruido(P,2,2,9)); c=mez(c,(.85,.62,.30),raj*.7); base=malla(n,P,caras(420,150,True,True),c,mat('brioche',.34,.2,.45,.15,22,coatr=.2))
    rg=np.random.default_rng(seed); M=[base]
    def sobre(u,v,h=0): rr=float(f(np.array([[u]]),np.array([[v]]))[0,0])+h; nr=np.array([np.cos(v)*np.cos(u),np.cos(v)*np.sin(u),np.sin(v)]); return np.array([(R+rr*np.cos(v))*np.cos(u),(R+rr*np.cos(v))*np.sin(u),rr*np.sin(v)*.80]),nr,np.array([-np.sin(u),np.cos(u),0])
    VV=[];FF=[];CC=[];b=0
    for i in range(16):
        u=(i+.5*rg.random())/16*2*np.pi; v=rg.uniform(.9,2.1); c0,nr,tg=sobre(u,v,-.01); bt=np.cross(nr,tg); E,Fe,_,_=esfera(rg.uniform(.10,.17),rg.uniform(.045,.075),.03,40,24,3); E=E.reshape(-1,3); E=E+np.c_[E[:,0]*0,(E[:,0]**2)*rg.uniform(-3,3),E[:,0]*0]; a=rg.uniform(0,np.pi); A=np.cos(a)*tg+np.sin(a)*bt; B=np.cross(nr,A); VV.append(c0+E@np.stack([A,B,nr])); FF.append(Fe+b); b+=len(E); CC.append(np.tile([(.75,.02,.015),(.06,.34,.05),(.90,.33,.02),(.85,.55,.03)][i%4],(len(E),1)))
    M.append(malla(n+'f',np.concatenate(VV),np.concatenate(FF),np.concatenate(CC),mat('fruta',.12,.35,.8,.05,10,coatr=.06))); VV=[];FF=[];CC=[];b=0; cub,fc=caja(.016,.016,.016,.002,2)
    for i in range(1500):
        u=rg.random()*2*np.pi; v=np.clip(rg.normal(1.5,.42),.2,2.9)
        if math.sin(5*u+1)+.6*math.sin(11*u)<-.3: continue
        c0,nr,tg=sobre(u,v,.006); q=rg.normal(size=(3,3)); q,_=np.linalg.qr(q); VV.append(c0+cub*rg.uniform(.6,1.7)@q); FF.append(fc+b); b+=len(cub); CC.append(np.tile((.93,.92,.90),(len(cub),1)))
    M.append(malla(n+'s',np.concatenate(VV),np.concatenate(FF),np.concatenate(CC),mat('azucar',.35,.3,.3),False)); return objeto(n,*M)
def bagel(n='bagel',seed=5):
    R,r=.60,.33; f=lambda U,V: r*(1+.06*(ruido(np.stack([np.cos(U)*2,np.sin(U)*2,np.cos(V)],-1),1.5,3,seed)-.5)); U,V,P=toro(R,r,420,150,f); P[...,2]*=.9; z=np.sin(V); c=mez((.55,.27,.075),(.36,.13,.03),ruido(P,3,5,seed)); c=mez(c,(.72,.48,.20),sm(.25,-.6,z)); base=malla(n,P,caras(420,150,True,True),c,mat('corteza',.3,.15,.5,.12,26,coatr=.18)); rg=np.random.default_rng(seed); E,Fe,_,_=esfera(.030,.017,.008,10,8); E=E.reshape(-1,3); VV=[];FF=[];CC=[];b=0
    for i in range(520):
        u=rg.random()*2*np.pi; v=np.clip(rg.normal(1.57,.55),.1,3.0); rr=float(f(np.array([[u]]),np.array([[v]]))[0,0])+.004; nr=np.array([np.cos(v)*np.cos(u),np.cos(v)*np.sin(u),np.sin(v)]); c0=np.array([(R+rr*np.cos(v))*np.cos(u),(R+rr*np.cos(v))*np.sin(u),rr*np.sin(v)*.9]); a=rg.normal(size=3); a-=a@nr*nr; a/=np.linalg.norm(a); VV.append(c0+E@np.stack([a,np.cross(nr,a),nr])); FF.append(Fe+b); b+=len(E); CC.append(np.tile((.80,.62,.36),(len(E),1))*rg.uniform(.8,1.1))
    return objeto(n,base,malla(n+'s',np.concatenate(VV),np.concatenate(FF),np.concatenate(CC),mat('sesamo',.4,.2)))
def disco(R,h,canto=.5,nr=260,nu=420,zf=None):
    """disco: cara superior con relieve zf(x,y) y canto redondo. Devuelve V (nu,nr+k+nr,3), r, arriba(bool)"""
    r=np.linspace(0,1,nr); t=np.linspace(0,np.pi,26)[1:-1]; c=h/2*canto*2; Rr=np.r_[r*(R-h/2*canto),(R-h/2*canto)+np.sin(t)*h/2*canto,r[::-1][:60*0+nr:4]*(R-h/2*canto)]; Zz=np.r_[np.full(nr,h/2),np.cos(t)*h/2,np.full(len(r[::-1][::4]),-h/2)]; u=np.arange(nu)/nu*2*np.pi; V=np.stack([Rr[None]*np.cos(u)[:,None],Rr[None]*np.sin(u)[:,None],np.broadcast_to(Zz[None],(nu,len(Rr)))],-1); ar=np.broadcast_to((np.arange(len(Rr))<nr+12)[None],V.shape[:2]); return V,caras(nu,len(Rr)),ar
def pizza(n='pizza',seed=7,ang=2*np.pi):
    """pizza con borde; ang = ángulo que queda (porciones comidas)"""
    R,h=1.,.07; V,F,ar=disco(R,h,1.,300,720); rr=np.hypot(V[...,0],V[...,1]); th=np.arctan2(V[...,1],V[...,0]); N=ruido(V,4,5,seed); N2=ruido(V,11,4,seed+1); cr=sm(.80,.90,rr+.03*(ruido(V,3,2,2)-.5)); burb=ruido(V,6,3,seed+3); V=V.copy(); V[...,2]+=np.where(ar,cr*(.055+.06*burb)*np.sqrt(np.clip(1-((rr-.915)/.10)**2,0,1))+(1-cr)*.022*(N-.5)*2,0)
    masa=mez((.72,.42,.15),(.35,.14,.035),sm(.45,.75,N)); masa=mez(masa,(.07,.03,.012),sm(.66,.8,burb)*.9); tom=mez((.55,.045,.012),(.35,.02,.008),N2); queso=mez((.86,.66,.32),(.78,.42,.09),sm(.35,.7,N2)); q=sm(.40,.50,ruido(V,3.2,4,seed+5)); top=mez(tom,queso,q); top=mez(top,(.42,.16,.03),sm(.70,.82,N2)*q*.8); V[...,2]+=np.where(ar,(1-cr)*q*.018,0); c=mez(top,masa,cr); c=np.where(ar[...,None],c,masa)
    M=[]; 
    def corta(V,F,c,nm,m):
        if ang>=2*np.pi-1e-3: return malla(nm,V,F,c,m)
        vv=V.reshape(-1,3); t=np.arctan2(vv[:,1],vv[:,0])%(2*np.pi); ok=(t[F]<ang).all(1); return malla(nm,vv,F[ok],c.reshape(-1,3),m)
    M.append(corta(V,F,c,n,mat('pizza',.38,.1,.35,.12,30,coatr=.25))); rg=np.random.default_rng(seed); pts=[]
    while len(pts)<17:
        a,b=rg.uniform(0,2*np.pi),math.sqrt(rg.random())*.72
        p=np.array([b*np.cos(a),b*np.sin(a)])
        if all(np.hypot(*(p-q))>.27 for q in pts): pts.append(p)
        elif rg.random()<.004: break
    for i,p in enumerate(pts):
        a=np.arctan2(p[1],p[0])%(2*np.pi)
        if a+.12>ang and ang<6.28: continue
        D,Fd,ad=disco(.115,.022,1.,40,80); rd=np.hypot(D[...,0],D[...,1])/.115; D=D.copy(); D[...,2]+=.022*rd**3; nn=ruido(D+i*3.1,26,4,seed); cc=mez((.50,.045,.02),(.72,.20,.10),sm(.55,.75,nn)); cc=mez(cc,(.20,.015,.008),sm(.8,1,rd)*.7); D=D+np.array([p[0],p[1],.075]); M.append(malla(f'{n}p{i}',D,Fd,cc,mat('pepperoni',.25,.1,.7,.1,30,coatr=.12)))
    hj=(.05,.22,.025)
    for i in range(7):
        a,b=rg.uniform(0,min(ang,6.28)-.2),rg.uniform(.2,.68); E,Fe,_,_=esfera(.10,.05,.006,40,20); E=E.reshape(-1,3); E=E+np.c_[E[:,0]*0,E[:,0]*0,-(E[:,1]**2)*6+(E[:,0]**2)*2]; w=rg.uniform(0,6.28); Rz=np.array([[math.cos(w),-math.sin(w),0],[math.sin(w),math.cos(w),0],[0,0,1]]); M.append(malla(f'{n}h{i}',E@Rz.T+np.array([b*np.cos(a),b*np.sin(a),.10]),Fe,mez(hj,(.09,.32,.05),ruido(E,30,3,4)),mat('hoja',.35,.1,.4)))
    return objeto(n,*M)
def tortilla(n='tortilla',seed=11,cortada=False):
    """tortilla de patatas"""
    R,h=1.,.34; V,F,ar=disco(R,h,1.,300,720); V=V.copy(); rr=np.hypot(V[...,0],V[...,1]); N=ruido(V,2.2,5,seed); N2=ruido(V,9,5,seed+1); V*= (1+.035*(ruido(V,1.6,2,5)-.5))[...,None]; V[...,2]+=np.where(ar,.045*(1-rr**2)+.035*(N-.5)+.014*(N2-.5),0); c=mez((.80,.42,.045),(.58,.21,.018),sm(.30,.60,N)); c=mez(c,(.27,.075,.010),sm(.46,.66,.6*N+.4*N2)*.95); c=mez(c,(.06,.020,.007),sm(.58,.72,.5*N+.5*N2)*.95); N3=ruido(V,26,4,seed+7); c=c*(1-.35*sm(.52,.70,N3)*(rr<.95))[...,None]; z=V[...,2]/h; can=np.exp(-(z/.22)**2)*(rr>.85); pat=sm(.5,.62,ruido(V*np.array([1,1,2.2]),5,2,seed+4)); c=mez(c,mez((.90,.62,.13),(.90,.78,.42),pat),can*.9); V[...,0]*=1+.02*can*(pat-.5); V[...,1]*=1+.02*can*(pat-.5); return objeto(n,malla(n,V,F,c,mat('tortilla',.36,.22,.45,.16,22,coatr=.22)))
def tortita(n='tortita',seed=13):
    """tortita de arroz inflado"""
    R,h=1.,.20; V,F,ar=disco(R,h,1.,320,760); V=V.copy(); rg=np.random.default_rng(seed); nrm=V.copy(); nrm[...,2]*=1; from scipy.spatial import cKDTree
    m=[]; 
    for z in (-.085,0.,.085):
        k=1100 if z else 420
        r=np.sqrt(rg.random(k))*1.0 if z else rg.uniform(.94,1.0,k); a=rg.random(k)*2*np.pi; m.append(np.c_[r*np.cos(a),r*np.sin(a),np.full(k,z)+rg.normal(0,.012,k)])
    S=np.concatenate(m); d,i=cKDTree(S).query(V.reshape(-1,3),k=2); d=d.reshape(*V.shape[:2],2); i=i[:,0].reshape(V.shape[:2]); bo=np.clip(1-(d[...,0]/.045)**2,0,1); gr=sm(0,.016,d[...,1]-d[...,0]); rr=np.hypot(V[...,0],V[...,1]); up=np.where(rr<.9,np.sign(V[...,2]),0); V[...,2]+=up*.030*bo; V[...,:2]*=(1+.022*bo*(rr>.9))[...,None]; t=rg.random(len(S))[i]; c=mez((.86,.76,.58),(.95,.91,.82),t); c=mez((.50,.34,.16),c,.35+.65*gr); c=mez(c,(.10,.05,.02),(t>.965)*.8); return objeto(n,malla(n,V,F,c,mat('arroz',.62,.3,0,.15,60)))
def pan_hamb(n='hamb',seed=17):
    M=[]; rg=np.random.default_rng(seed); R=1.
    P=[(0,0),(.96,0),(1.0,.04),(1.0,.14),(.95,.20),(0,.20)]; V,F,_=revol(P,300,160); nn=ruido(V,3,4,1); V=V*(1+.02*(nn-.5))[...,None]; M.append(malla(n+'b',V,F,mez((.62,.30,.08),(.85,.62,.32),np.exp(-((V[...,2]-.17)/.05)**2)),mat('pan',.38,.2,.3,.1,26,coatr=.3)))
    def capa(z,h,Ra,col,mt,nm,ond=0,fr=9,e=1.):
        D,Fd,ar=disco(Ra,h,e,120,420); D=D.copy(); rr=np.hypot(D[...,0],D[...,1]); th=np.arctan2(D[...,1],D[...,0]); D[...,2]+=z+ond*sm(.7,1,rr/Ra)*(np.sin(fr*th)+.5*np.sin(fr*2.3*th+1)); q=ruido(D,7,5,seed+3); D[...,:2]*=(1+.05*(ruido(D,3,3,seed)-.5))[...,None]; M.append(malla(n+nm,D,Fd,mez(col[0],col[1],q),mt)); return D
    capa(.26,.05,1.10,((.10,.36,.03),(.30,.60,.08)),mat('lechuga',.35,.3,.4,.2,18),'l',.075,13); 
    for a in range(3): D,Fd,ar=disco(.50,.07,1.,60,160); q=ruido(D,8,4,3); D=D+np.array([.50*math.cos(a*2.1+.4),.50*math.sin(a*2.1+.4),.33]); M.append(malla(f'{n}t{a}',D,Fd,mez((.62,.05,.02),(.80,.16,.06),q),mat('tomate',.15,.3,.8,.05,10)))
    D=capa(.49,.22,1.03,((.15,.055,.022),(.055,.018,.008)),mat('carne',.5,.05,.25,.9,16),'c'); q,fq=caja(1.62,1.62,.045,.02,24); q=q.copy(); rr=np.hypot(q[:,0],q[:,1]); q[:,2]+=.63-np.clip(rr-.90,0,1)*.62; M.append(malla(n+'q',q,fq,(.90,.45,.03),mat('queso',.28,.3,.5,0,coatr=.2)))
    P=[(0,0),(.97,0),(1.03,.05)]+[(1.03*math.cos(t),.06+.50*math.sin(t)) for t in np.linspace(.05,np.pi/2,40)]; V,F,_=revol(P,320,200); V=V.copy(); nn=ruido(V,2.5,5,4); c=mez((.56,.20,.028),(.34,.085,.010),sm(.3,.7,nn)*sm(.1,.5,V[...,2])); c=mez(c,(.85,.60,.30),sm(.10,.0,V[...,2])); V[...,2]+=.68; M.append(malla(n+'a',V,F,c,mat('pan2',.27,.15,.6,.06,24,coatr=.16))); E,Fe,_,_=esfera(.040,.024,.012,12,8); E=E.reshape(-1,3); VV=[];FF=[];b=0
    for i in range(190):
        a=rg.random()*6.283; t=math.asin(rg.uniform(.42,1)); nr=np.array([math.cos(t)*math.cos(a)*.5,math.cos(t)*math.sin(a)*.5,math.sin(t)]); nr/=np.linalg.norm(nr); c0=np.array([1.03*math.cos(t)*math.cos(a),1.03*math.cos(t)*math.sin(a),.745+.50*math.sin(t)]); k=rg.normal(size=3); k-=k@nr*nr; k/=np.linalg.norm(k); VV.append(c0+E@np.stack([k,np.cross(nr,k),nr])); FF.append(Fe+b); b+=len(E)
    M.append(malla(n+'s',np.concatenate(VV),np.concatenate(FF),(.85,.68,.42),mat('sesamo',.4,.2))); return objeto(n,*M)
def datil(n='datil',seed=19,L=1.):
    """dátil medjool: eje X, arrugas a lo largo, piel oscura y brillante"""
    P,F,U,T=esfera(.225*L,.24*L,.5*L,420,300,2.25); P=P[...,[2,1,0]].copy(); F=np.asarray(F)[:,::-1]; x=P[...,0]/(.5*L); P[...,1:]*=(1+.07*x-.05*x*x)[...,None]; R_=lambda a,f,o,sd: ruido(np.stack([P[...,0]/L*a+.55*np.sin(x*4+2*np.cos(U)),np.cos(U)*f,np.sin(U)*f],-1),1.,o,sd)
    l1=np.abs(R_(2.1,2.5,2,seed)-.5)*2; l2=np.abs(R_(4.2,6.0,2,seed+1)-.5)*2; l3=np.abs(R_(9.,13.,2,seed+2)-.5)*2; v1=np.exp(-(l1/.13)**2); v2=np.exp(-(l2/.16)**2); v3=np.exp(-(l3/.2)**2); fin=1-np.abs(x)**6
    P*=(1-(.115*v1+.05*v2+.018*v3)*fin)[...,None]; ar=R_(1.6,1.4,4,seed+5); c=mez((.17,.045,.012),(.33,.105,.028),ar); c=mez(c,(.46,.20,.07),np.clip(1-v1-v2,0,1)*.28); c=mez(c,(.045,.012,.005),np.clip(v1*.75+v2*.45+v3*.15,0,.9)); az=sm(.56,.78,R_(3.,4.,4,seed+7))*.20; c=mez(c,(.62,.44,.28),az)
    tl,ft,_,_=esfera(.05*L,.062*L,.062*L,40,20); tl=tl*(1+.25*(ruido(tl/L,60,2,seed)-.5))[...,None]; return objeto(n,malla(n,P,F,c,mat('datil',.24,.2,.6,.06,60,coatr=.16,rad=(.1,.03,.01))),malla(n+'t',tl+np.array([-.488*L,0,0]),ft,(.50,.33,.15),mat('tallo',.75)))
def grano(n='grano',seed=23):
    """grano de café: eje X, surco en +Z"""
    P,F,U,T=esfera(.5,.36,.25,120,80,2.2); P=P.copy(); P[...,2]=np.where(P[...,2]>0,P[...,2]*.45,P[...,2]); s=np.exp(-((P[...,1]-.035*np.sin(P[...,0]*7))/.035)**2)*(P[...,2]>0); P[...,2]-=s*.09; q=ruido(P,7,4,seed); c=mez((.085,.032,.012),(.045,.015,.006),q); c=mez(c,(.20,.10,.04),s*.6); return objeto(n,malla(n,P,F,c,mat('cafe',.33,0,.4,.12,24,coatr=.25)))
def terron(n='terron',seed=29):
    V,F=caja(1,1,1,.07,26); q=ruido(V,13,4,seed); V=V*(1+.035*(q-.5))[...,None]; return objeto(n,malla(n,V,F,mez((.90,.90,.89),(.97,.97,.96),q),mat('terron',.45,.45,.15,.8,70,rad=(.2,.2,.2))))
def baguette(n='baguette',seed=31,L=3.2):
    P,F,U,T=esfera(L/2,.27,.23,200,300,2.3); P=P.copy(); x=P[...,0]/(L/2); z=P[...,2]; q=ruido(P,3,5,seed); corte=np.zeros(P.shape[:2])
    for i in range(5): xc=-.66+.33*i; d=(x-xc)-.55*P[...,1]/.27*.16; w=np.exp(-(d/.055)**2)*np.exp(-(P[...,1]/.16)**2)*(z>0); corte=np.maximum(corte,w)
    lab=np.zeros(P.shape[:2])
    for i in range(5): xc=-.66+.33*i; d=(x-xc)-.55*P[...,1]/.27*.16-.075; lab=np.maximum(lab,np.exp(-(d/.022)**2)*np.exp(-(P[...,1]/.17)**2)*(z>0))
    P[...,2]+=lab*.05-corte*.012; c=mez((.50,.22,.055),(.30,.10,.022),sm(.35,.7,q)); c=mez(c,(.86,.66,.38),corte*.9); c=mez(c,(.16,.05,.012),lab*.7); har=sm(.55,.8,ruido(P,8,4,seed+2))*.45; c=mez(c,(.88,.80,.66),har*(z>-.05)); return objeto(n,malla(n,P,F,c,mat('barra',.46,.1,.15,.22,20,coatr=.3)))
def gel(n='gel',seed=37,col=(.90,.10,.02)):
    """sobre de gel 0,62 x 1,3 (eje Z vertical) con grafismo propio"""
    nu,nv=150,300; x=np.linspace(-1,1,nu); z=np.linspace(-1,1,nv); X,Z=np.meshgrid(x,z,indexing='ij'); g=np.clip(1-np.abs(X)**2.6,0,1)**.55*np.clip(1-(np.abs(Z)/.86)**6,0,1)**.6; q=ruido(np.stack([X*1.2,Z*1.6,X*0],-1),2.2,4,seed); th=.125*g*(1+.28*(q-.5)); cri=(np.abs(Z)>.87)*np.sin(Z*260)*.006; w=.31*(1-.05*np.exp(-((np.abs(Z)-.8)/.12)**2)); img=__import__('cv2').imread('tex/gel.png')[...,::-1].astype(np.float32)/255; img=np.where(img<=.04045,img/12.92,((img+.055)/1.055)**2.4); iu=((X+1)/2*(img.shape[1]-1)).astype(int); iv=((1-Z)/2*(img.shape[0]-1)).astype(int); M=[]
    import cv2; h,wd=img.shape[:2]
    for s in (-1,1):
        P=np.stack([X*w,s*(th+.004)+cri,Z*.65],-1); c=img[iv,iu if s<0 else wd-1-iu]; f=caras(nu,nv,False,False); M.append(malla(n+str(s),P,f if s<0 else f[:,::-1],c,mat('lamina',.28,0,.5,.03,6,met=.25,coatr=.12)))
    return objeto(n,*M)
def bote(n='bote',tex='tex/creatina.png'):
    """bote blanco con tapa; etiqueta con UV por color de vértice. Altura 1, radio .42"""
    import cv2; img=cv2.imread(tex)[...,::-1].astype(np.float32)/255; img=np.where(img<=.04045,img/12.92,((img+.055)/1.055)**2.4); nu,nv=1100,520; u=np.arange(nu)/nu*2*np.pi; z=np.linspace(0,1,nv); U,Z=np.meshgrid(u,z,indexing='ij'); r=.42*np.interp(Z,[0,.015,.03,.97,.985,1],[.93,.985,1,1,.985,.93]); P=np.stack([r*np.cos(U),r*np.sin(U),Z*.86],-1); ih,iw=img.shape[:2]; c=img[((1-Z)*(ih-1)).astype(int),((U/(2*np.pi))*(iw-1)).astype(int)]; M=[malla(n,P,caras(nu,nv),c,mat('plastico',.32,.05,.3,0,coatr=.2))]
    nv=60; V,F,pp=revol([(0,.86),(.44,.86),(.45,.875),(.45,.985),(.437,1.0),(.40,1.0),(.395,.992),(0,.992)],720,220); rr=np.hypot(V[...,0],V[...,1]); th=np.arctan2(V[...,1],V[...,0]); k=1+.008*np.sin(th*90)*((V[...,2]>.88)&(V[...,2]<.98)&(rr>.44)); V=V*np.stack([k,k,np.ones_like(k)],-1); M.append(malla(n+'t',V,F,(.045,.047,.05),mat('tapa',.38,0,.1))); return objeto(n,*M)
def gelatina(n='gelatina',x=1,y=1,z=1,col=(.75,.02,.02),nb=90):
    """gelatina translúcida: se ve lo de detrás, el borde más intenso y burbujas dentro"""
    V,F=caja(x,y,z,.05*min(x,y,z)+.02,40); m=mat('gelatina',.05,0,1.,.02,2.5,coatr=.02,ior=1.36)
    if 'lw' not in m.node_tree.nodes:
        t=m.node_tree; p=t.nodes['Principled BSDF']; l=t.nodes.new('ShaderNodeLayerWeight'); l.name='lw'; l.inputs['Blend'].default_value=.45; r=t.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value=.44; r.inputs['To Max'].default_value=.96; t.links.new(l.outputs['Facing'],r.inputs['Value']); t.links.new(r.outputs['Result'],p.inputs['Alpha']); a=next(q for q in t.nodes if q.type=='ATTRIBUTE'); t.links.new(a.outputs['Color'],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=.30
    o=objeto(n,malla(n,V,F,col,m)); rg=np.random.default_rng(5); VV=[];FF=[];b=0; E,Fe,_,_=esfera(1,1,1,24,16); E=E.reshape(-1,3)
    for _ in range(nb): r_=rg.uniform(.005,.020)*(1+(rg.random()<.12)); c=(rg.random(3)-.5)*np.array([x-.1,y-.1,z-.1]); VV.append(E*r_+c); FF.append(Fe+b); b+=len(E)
    q=mat('burbuja',.03,0,1.,0,coatr=.02,alfa=.55,emi=.25); u=bpy.data.objects.new(n+'_b',malla(n+'_b',np.concatenate(VV),np.concatenate(FF),(1.,.42,.36),q)); bpy.context.scene.collection.objects.link(u); u.parent=o; return o
def bascula(n='bascula'):
    V,F=caja(1,1,.10,.045,24); M=[malla(n,V,F,(.90,.90,.90),mat('blanco',.25,0,.6,0,coatr=.08))]; V,F=caja(.90,.90,.012,.005,6); M.append(malla(n+'v',V+np.array([0,0,.052]),F,(.055,.06,.07),mat('cristal',.06,0,1.,0,coatr=.02)))
    V,F=caja(.34,.15,.012,.005,6); M.append(malla(n+'p',V+np.array([0,.30,.056]),F,(.10,.16,.10),mat('lcd',.15,0,1.)))
    seg={'-':'g','E':'afged','r':'eg','o':'cdeg','7':'abc','0':'abcdef','8':'abcdefg','2':'abged','4':'fgbc'}; L,A=.040,.0085; pos={'a':(0,L,0),'d':(0,-L,0),'g':(0,0,0),'f':(-L/2-.003,L/2,1),'b':(L/2+.003,L/2,1),'e':(-L/2-.003,-L/2,1),'c':(L/2+.003,-L/2,1)}; VV=[];FF=[];b=0
    for i,ch in enumerate('888'):
        for s in seg[ch]: x,y,v=pos[s]; q,f=caja(A if v else L*.8,L*.85 if v else A,.003,.001,2); VV.append(q+np.array([(i-1)*.085+x,.30+y*1.0,.0645])); FF.append(f+b); b+=len(q)
    M.append(malla(n+'n',np.concatenate(VV),np.concatenate(FF),(.20,1.,.28),mat('led',.4,0,0,0,emi=3.))); 
    for a in (-1,1): V,F=caja(.05,.52,.006,.002,4); M.append(malla(f'{n}m{a}',V+np.array([a*.27,-.10,.060]),F,(.30,.31,.33),mat('acero',.3,0,0,0,met=.9)))
    return objeto(n,*M)
def bateria(n='bateria',niv=None):
    """pila de cristal: cuerpo radio .5, alto 1.9; devuelve (marco, líquido) para animar el nivel con escala Z"""
    M=[]; V,F,_=revol([(0,0),(.5,0),(.53,.03),(.53,.13),(.50,.16),(0,.16)],200,90); M.append(malla(n,V,F,(.13,.135,.14),mat('metalosc',.3,0,.4,0,met=.8))); V2,F2,_=revol([(0,1.84),(.50,1.84),(.53,1.87),(.53,1.97),(.50,2.0),(.24,2.0),(.24,2.14),(.21,2.17),(0,2.17)],200,120); M.append(malla(n+'t',V2,F2,(.13,.135,.14),mat('metalosc'))); 
    V,F,_=revol([(.492,.16),(.492,1.84)],200,40); M.append(malla(n+'v',V,F,(1,1,1),mat('vidrio',.03,0,1.,0,trans=1.,ior=1.05,alfa=.22))); o=objeto(n,*M); V,F,_=revol([(0,0),(.462,0),(.47,.01),(.47,.99),(.462,1.),(0,1.)],160,80); l=bpy.data.objects.new(n+'L',malla(n+'L',V,F,(.15,.85,.20),mat('carga',.25,.0,.6,0,emi=.55))); bpy.context.scene.collection.objects.link(l); l.parent=o; l.location=(0,0,.165); return o,l
def translucido(m,a0,a1,emi=.0,blend=.45):
    """alfa según el ángulo: se ve lo de detrás por el centro y el borde queda marcado"""
    t=m.node_tree
    if 'lw' in t.nodes: return m
    p=t.nodes['Principled BSDF']; l=t.nodes.new('ShaderNodeLayerWeight'); l.name='lw'; l.inputs['Blend'].default_value=blend; r=t.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value=a0; r.inputs['To Max'].default_value=a1; t.links.new(l.outputs['Facing'],r.inputs['Value']); t.links.new(r.outputs['Result'],p.inputs['Alpha']); a=next(q for q in t.nodes if q.type=='ATTRIBUTE'); t.links.new(a.outputs['Color'],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=emi; return m
def botella(n='botella',niv=.93,tex='tex/sudor.png'):
    """botella de medio litro, translúcida, con agua dentro y etiqueta escrita; radio .16, alto 1.1"""
    import cv2; per=[(0,.0),(.13,.0),(.155,.02),(.16,.06),(.16,.62),(.155,.68),(.12,.80),(.07,.90),(.055,.93),(.055,.985)]; V,F,_=revol(per,160,260); z=V[...,2]; k=1-.03*np.exp(-((((z-.10)%.085)-.042)/.012)**2)*((z>.10)&(z<.60)); V=V*np.stack([k,k,np.ones_like(k)],-1); M=[malla(n,V,F,(.62,.84,.95),translucido(mat('pet',.05,0,1.,.0,spec=.8,coatr=.02),.10,.92,.03,.35))]
    W_=V*np.array([.93,.93,1.]); W_[...,2]=np.clip(W_[...,2],.02,.80); M.append(malla(n+'w',W_,F,(.16,.50,.78),translucido(mat('aguadentro',.05,0,1.,0,coatr=.02),.34,.80,.10,.5)))
    V,F,_=revol([(0,.97),(.064,.97),(.066,.98),(.066,1.05),(.060,1.06),(0,1.06)],120,60); M.append(malla(n+'t',V,F,(.02,.22,.75),mat('tapon',.35,0,.3)))
    img=cv2.imread(tex)[...,::-1].astype(np.float32)/255; img=np.where(img<=.04045,img/12.92,((img+.055)/1.055)**2.4); ih,iw=img.shape[:2]; nu,nv=1000,260; u=np.arange(nu)/nu*2*np.pi; z=np.linspace(0,1,nv); U,Z=np.meshgrid(u,z,indexing='ij'); r=np.interp(Z,[0,.01,.99,1],[.1605,.1645,.1645,.1605]); P=np.stack([r*np.cos(U),r*np.sin(U),.24+.27*Z],-1); M.append(malla(n+'e',P,caras(nu,nv),img[((1-Z)*(ih-1)).astype(int),((U/(2*np.pi))*(iw-1)).astype(int)],mat('papel',.45,0,.3))); return objeto(n,*M)
def cuenco(n='cuenco',seed=41):
    """cuenco de arroz blanco; radio .5"""
    V,F,_=revol([(0,0),(.20,0),(.22,.02),(.20,.05),(.34,.12),(.46,.24),(.50,.36),(.49,.37),(.47,.36),(.43,.25),(0,.2)],260,200); M=[malla(n,V,F,(.03,.10,.28),mat('ceramica',.15,0,.9,0,coatr=.05))]; rg=np.random.default_rng(seed); E,Fe,_,_=esfera(.030,.0095,.0095,8,7); E=E.reshape(-1,3); VV=[];FF=[];CC=[];b=0
    V,F,_=revol([(0,.33)]+[(.46*math.sin(t),.33+.19*math.cos(t)) for t in np.linspace(0,np.pi/2,30)],120,60); M.append(malla(n+'m',V,F,(.80,.79,.74),mat('granos',.5,.4)))
    for i in range(3600):
        a=rg.random()*6.283; t=math.acos(1-rg.random()); nr=np.array([math.sin(t)*math.cos(a),math.sin(t)*math.sin(a),math.cos(t)]); c0=np.array([.46*nr[0],.46*nr[1],.33+.19*nr[2]])+rg.normal(0,.006,3); k=rg.normal(size=3); k/=np.linalg.norm(k); w=np.cross(k,nr); w/=np.linalg.norm(w)+1e-9; VV.append(c0+E@np.stack([k,w,np.cross(k,w)])); FF.append(Fe+b); b+=len(E); CC.append(np.tile((.90,.89,.85),(len(E),1))*rg.uniform(.88,1.04))
    M.append(malla(n+'g',np.concatenate(VV),np.concatenate(FF),np.concatenate(CC),mat('granos',.5,.4,.2))); return objeto(n,*M)
def huevo(n='huevo',medio=True,seed=43):
    """huevo duro cortado (mitad): eje X, corte en +Z; o entero moreno"""
    P,F,U,T=esfera(.5,.38,.38,240,160); P=P.copy(); P[...,1]*=(1-.16*P[...,0]/.5); P[...,2]*=(1-.16*P[...,0]/.5)
    if not medio: q=ruido(P,20,4,seed); return objeto(n,malla(n,P,F,mez((.62,.33,.17),(.72,.43,.24),q),mat('cascara',.42,.15,.1,.06,80)))
    P[...,2]=np.minimum(P[...,2],0); d=np.sqrt(((P[...,0]-.05)/.23)**2+(P[...,1]/.215)**2); y=(d<1)&(P[...,2]>-.002); P[...,2]+=np.where(y,.045*np.sqrt(np.clip(1-d**2,0,1)),0); c=np.where(y[...,None],mez((.92,.38,.02),(.95,.50,.05),ruido(P,16,4,seed)),np.array((.93,.92,.89))); return objeto(n,malla(n,P,F,c,mat('clara',.22,.35,.5,.02,20,coatr=.1,rad=(.2,.15,.1))))
def aguacate(n='aguacate',seed=47):
    """medio aguacate con hueso: eje X, corte en +Z"""
    P,F,U,T=esfera(.55,.36,.34,260,180); P=P.copy(); k=1-.34*np.clip(P[...,0]/.55,-.2,1); P[...,1]*=k; P[...,2]*=k; cor=P[...,2]>=0; r=np.sqrt((P[...,0]/.55)**2+(P[...,1]/(.36*k))**2); P[...,2]=np.minimum(P[...,2],0); q=ruido(P,14,4,seed); P=np.where(cor[...,None],P,P*(1+.03*(q-.5))[...,None]); carne=mez((.80,.76,.28),(.33,.50,.07),sm(.62,.96,r)); pi=mez((.03,.055,.012),(.06,.09,.02),q); c=np.where((cor&(r<.985))[...,None],carne,pi); E,Fe,_,_=esfera(.19,.19,.17,120,80); qq=ruido(E,8,4,3); return objeto(n,malla(n,P,F,c,mat('aguac',.35,.25,.35,.05,20)),malla(n+'h',E+np.array([-.13,0,.03]),Fe,mez((.20,.085,.03),(.34,.17,.07),qq),mat('hueso',.35,0,.4,.05,20)))
def tostada(n='tostada',seed=53):
    """pan de molde tostado con miel cayendo; 1 x 1 x .14, cara en +Z"""
    a=np.linspace(0,2*np.pi,420,endpoint=False); 
    def borde(a): c,s=np.cos(a),np.sin(a); e=7.; r=1/(np.abs(c)**e+np.abs(s)**e)**(1/e)*.5; return r*(1+.10*np.exp(-((a-np.pi*.25)/.30)**2)+.10*np.exp(-((a-np.pi*.75)/.30)**2)-.05*np.exp(-((a-np.pi*.5)/.25)**2))
    rr=np.r_[np.linspace(0,.93,220),np.linspace(.94,1,24),np.ones(16),np.linspace(1,0,40)]; zz=np.r_[np.full(220,.07),.07-.02*(1-np.cos(np.linspace(0,np.pi/2,24))),np.linspace(.045,-.05,16),np.full(40,-.07)]; R=borde(a)[:,None]*rr[None]; P=np.stack([R*np.cos(a)[:,None],R*np.sin(a)[:,None],np.broadcast_to(zz[None],R.shape)],-1).copy(); q=ruido(P,9,5,seed); q2=ruido(P,26,3,seed+1); up=np.broadcast_to(np.arange(len(rr))[None]<238,R.shape); P[...,2]+=np.where(up,-.022*sm(.52,.7,q2),0); c=mez((.80,.53,.22),(.52,.25,.07),sm(.3,.7,q)); c=mez(c,(.34,.13,.03),np.broadcast_to(sm(.93,1,rr)[None],R.shape)*.9); M=[malla(n,P,caras(420,len(rr)),c,mat('miga',.6,.2,0,.25,40))]
    nu,nr=360,80; a=np.linspace(0,2*np.pi,nu,endpoint=False); w=.34*(1+.16*np.sin(3*a+1)+.10*np.sin(5*a)+.05*np.sin(9*a)); t=np.linspace(0,1,nr); Q=np.stack([w[:,None]*t*np.cos(a)[:,None],w[:,None]*t*np.sin(a)[:,None],np.broadcast_to((.066+.034*np.sqrt(np.clip(1-t**4,0,1)))[None],(nu,nr))],-1); M.append(malla(n+'m',Q,caras(nu,nr),(.85,.38,.015),mat('miel',.05,.55,1.,0,coatr=.02,rad=(.5,.2,.03)))); return objeto(n,*M)

def plato(n='plato',seed=61):
    """plato llano con arroz, huevo cocido, brócoli y tomate; radio 1, cara hacia +Z"""
    b=bpy.data.objects.new(n,None); bpy.context.scene.collection.objects.link(b); rg=np.random.default_rng(seed); O=[]
    V,F,_=revol([(0,-.02),(.62,-.02),(.66,.0),(.97,.13),(1.0,.155),(.985,.175),(.95,.165),(.68,.055),(.60,.035),(0,.035)],260,160); O.append(objeto(n+'P',malla(n+'P',V,F,(.86,.86,.84),mat('ceramicab',.12,0,.9,0,coatr=.04))))
    # arroz: montón a la izquierda
    E,Fe,_,_=esfera(.034,.0115,.0115,8,7); E=E.reshape(-1,3); VV=[];FF=[];CC=[];k=0
    for i in range(3000):
        r=.43*math.sqrt(rg.random()); a=rg.random()*6.283; h=.26*max(0,1-(r/.45)**2)**.6*rg.uniform(.75,1.); c0=np.array([-.36+r*math.cos(a)*.95,.12+r*math.sin(a)*1.25,.05+h]); q=rg.normal(size=3); q/=np.linalg.norm(q); w=np.cross(q,(0.1,.2,1.)); w/=np.linalg.norm(w)+1e-9; VV.append(c0+E@np.stack([q,w,np.cross(q,w)])); FF.append(Fe+k); k+=len(E); CC.append(np.tile((.90,.88,.82),(len(E),1))*rg.uniform(.85,1.05))
    O.append(objeto(n+'A',malla(n+'A',np.concatenate(VV),np.concatenate(FF),np.concatenate(CC),mat('granos',.5,.4,.2)))); V,F,_=revol([(0,.0)]+[(.42*math.sin(t),.20*math.cos(t)) for t in np.linspace(0,np.pi/2,24)],90,40); V=V*np.array([.95,1.25,1])+np.array([-.36,.12,.05]); O.append(objeto(n+'A2',malla(n+'A2',V,F,(.80,.78,.72),mat('granos'))))
    # medios huevos
    h0=huevo(n+'H')
    for i,(x,y,g) in enumerate(((.20,.52,.5),(.52,.20,-.7),(.18,.10,1.9),(.50,-.16,.2))):
        o=h0 if i==0 else copia(h0); o.location=(x,y,.20); o.scale=(.46,.46,.46); o.rotation_mode='QUATERNION'; a=g; o.rotation_quaternion=(math.cos(a/2),0,0,math.sin(a/2)); O.append(o)
    # brócoli
    E,Fe,_,_=esfera(1,1,1,10,7); E=E.reshape(-1,3); VV=[];FF=[];CC=[];k=0
    for bx,by,br in ((-.18,-.55,.19),(.10,-.66,.17),(-.02,-.38,.17),(-.44,-.48,.16)):
        for i in range(420):
            d=rg.normal(size=3); d[2]=abs(d[2])*.9+.05; d/=np.linalg.norm(d); r=br*(1+.12*math.sin(7*d[0]+3*by)*math.cos(6*d[1])); s_=rg.uniform(.012,.024); VV.append(E*s_+np.array([bx,by,.10])+d*r*np.array([1,1,.85])); FF.append(Fe+k); k+=len(E); CC.append(np.tile(np.array((.045,.22,.02))*rg.uniform(.6,1.5),(len(E),1)))
        VV.append(E*br*.93*np.array([1,1,.85])+np.array([bx,by,.10])); FF.append(Fe+k); k+=len(E); CC.append(np.tile((.03,.13,.015),(len(E),1)))
    O.append(objeto(n+'B',malla(n+'B',np.concatenate(VV),np.concatenate(FF),np.concatenate(CC),mat('brocoli',.6,.1))))
    # tomates cherry
    for i,(x,y,r) in enumerate(((.36,-.46,.115),(.58,-.44,.105),(.44,-.66,.11))):
        E2,F2,_,_=esfera(r,r,r*.95,80,50); O.append(objeto(f'{n}T{i}',malla(f'{n}T{i}',E2+np.array([x,y,.05+r]),F2,(.72,.025,.012),mat('tomate',.12,.25,1.,0,coatr=.04))))
    for o in O: o.parent=b
    return b
