# nube de golosina: cilindro blando de caras casi planas, canto redondeado, barriga y pequeñas arrugas
import numpy as np
def malla(seed,nr=56,rc=.17):
    g=np.random.default_rng(seed); a=np.arange(nr)/nr*2*np.pi; f=g.uniform(-1,1,(8,3)); per=[]
    for r in (.10,.20,.29): per.append((r,-.5-.018*(1-(r/.33)**2)*(-1)))          # cara de abajo, un poco hundida
    for t in np.linspace(0,np.pi/2,8): per.append((.5-rc+rc*np.sin(t),-.5+rc-rc*np.cos(t)))   # canto
    for u in np.linspace(-.5+rc,.5-rc,9)[1:-1]: per.append((.5+.022*(1-(u/.33)**2),u))         # barriga
    for t in np.linspace(np.pi/2,0,8): per.append((.5-rc+rc*np.sin(t),.5-rc+rc*np.cos(t)))
    for r in (.29,.20,.10): per.append((r,.5-.018*(1-(r/.33)**2)))
    def fila(r,z):
        d=1+.022*f[0,0]*np.cos(2*a+f[0,1]*3)+.016*f[1,0]*np.cos(3*a+f[1,1]*3+3*z)+.010*f[2,0]*np.sin(5*a+6*z+f[2,1]*3)+.006*np.sin(9*a+f[3,1]*3)*np.sin(14*z+f[3,2]*3); zz=z*(1+.03*f[4,0]*np.cos(a+f[4,1]*3))+.02*f[5,0]*r*np.cos(2*a+f[5,1]*3); return np.c_[r*d*np.cos(a)+.05*f[6,0]*z,r*d*np.sin(a)+.05*f[6,1]*z,zz]
    V=[(0,0,-.482)]+[tuple(v) for r,z in per for v in fila(r,z)]+[(0,0,.482)]; n=len(per); F=[(0,1+(i+1)%nr,1+i) for i in range(nr)]
    for k in range(n-1):
        for i in range(nr): A=1+k*nr; F.append((A+i,A+(i+1)%nr,A+nr+(i+1)%nr,A+nr+i))
    A=1+(n-1)*nr; return V,F+[(A+i,A+(i+1)%nr,len(V)-1) for i in range(nr)]
