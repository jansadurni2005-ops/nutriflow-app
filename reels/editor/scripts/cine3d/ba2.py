"""Ajuste de haces propio (Gauss-Newton con Schur): rotación y posición por fotograma, F y retardo de obturador rodante globales."""
import numpy as np, sys, time
A,B=128,271; CX,CY=540.,960.
def sk(v): z=np.zeros(v.shape[:-1]); return np.stack([np.stack([z,-v[...,2],v[...,1]],-1),np.stack([v[...,2],z,-v[...,0]],-1),np.stack([-v[...,1],v[...,0],z],-1)],-2)
def ex(w): th=np.linalg.norm(w,axis=-1)[...,None,None]+1e-12; S=sk(w); return np.eye(3)+np.sin(th)/th*S+(1-np.cos(th))/th**2*(S@S)
def lg(R): c=np.clip((np.trace(R,axis1=-2,axis2=-1)-1)/2,-1,1); th=np.arccos(c); v=np.stack([R[...,2,1]-R[...,1,2],R[...,0,2]-R[...,2,0],R[...,1,0]-R[...,0,1]],-1); return v*(np.where(th<1e-6,.5,th/(2*np.sin(th)+1e-15)))[...,None]
if __name__=='__main__':
    O=np.load('a22/pistas.npz')['O']; n=np.bincount(O[:,0].astype(int)); O=O[n[O[:,0].astype(int)]>=20]; _,j=np.unique(O[:,0],return_inverse=True); c=O[:,1].astype(int)-A; uv=O[:,2:]; NP,NC=j.max()+1,B-A; F=1480.; tau=.3
    b=np.c_[(uv-[CX,CY])/F,np.ones(len(uv))]; u=b/np.linalg.norm(b,axis=1,keepdims=True); R=[np.eye(3)]; o=np.lexsort((c,j)); ss=(j[o][1:]==j[o][:-1])&(c[o][1:]==c[o][:-1]+1); pa,pb=o[:-1][ss],o[1:][ss]
    for k in range(1,NC):
        s=c[pb]==k; X,Y=u[pa[s]],u[pb[s]]; w=np.ones(len(X))
        for _ in range(12): U,_,Vt=np.linalg.svd((Y*w[:,None]).T@X); Q=U@np.diag([1,1,np.linalg.det(U@Vt)])@Vt; r=np.linalg.norm(Y-X@Q.T,axis=1); w=1/(1+(r/.0006)**2)
        R.append(Q@R[-1])
    R=np.array(R); C=np.zeros((NC,3)); D=np.zeros((NP,3)); np.add.at(D,j,np.einsum('nji,nj->ni',R[c],u)); D/=np.linalg.norm(D,axis=1,keepdims=True); cab=float(sys.argv[2]) if len(sys.argv)>2 else 1000.; el=D[:,1]/D[:,2]-(cab-960)/1480; rho0=np.clip(el/.85,.03,.6); rho=rho0.copy(); lam=1e-3; prev=None; t0=time.time(); rs=uv[:,1]/1920-.5; pw=float(sys.argv[1]) if len(sys.argv)>1 else 20.
    def vel(R,C):
        w=np.zeros((NC,3)); w[1:-1]=lg(R[2:]@R[:-2].transpose(0,2,1))/2; w[0]=lg(R[1]@R[0].T); w[-1]=lg(R[-1]@R[-2].T); return w,np.gradient(C,axis=0)
    def modelo(R,C,D,rho,F,tau):
        w,v=vel(R,C); s=rs*tau; y=D[j]-rho[j][:,None]*(C[c]+s[:,None]*v[c]); x=np.einsum('nij,nj->ni',R[c],y); x=x+s[:,None]*np.cross(w[c],x); return x,y,w,v
    def er(x,F): return np.c_[F*x[:,0]/x[:,2]+CX,F*x[:,1]/x[:,2]+CY]-uv
    def coste(e,C,rho): q=(e**2).sum(1)/.36; return (.72*(np.sqrt(1+q)-1)).sum()+ .5*pw**2*((C[2:]-2*C[1:-1]+C[:-2])**2).sum()*400
    for it in range(int(sys.argv[3]) if len(sys.argv)>3 else 30):
        x,y,w,v=modelo(R,C,D,rho,F,tau); e=er(x,F); cst=coste(e,C,rho); q=(e**2).sum(1)/.36; W=1/np.sqrt(1+q); z=x[:,2]
        P=np.zeros((len(x),2,3)); P[:,0,0]=P[:,1,1]=F/z; P[:,0,2]=-F*x[:,0]/z**2; P[:,1,2]=-F*x[:,1]/z**2
        Jc=np.concatenate([-P@sk(x),-(rho[j][:,None,None])*(P@R[c])],2); h=np.where(np.abs(D[:,:1])<.7,[[1.,0,0]],[[0,1.,0]]); T1=np.cross(D,h); T1/=np.linalg.norm(T1,axis=1,keepdims=True); T2=np.cross(D,T1); T=np.stack([T1,T2],2)
        Jp=np.concatenate([P@R[c]@T[j],-np.einsum('nij,njk,nk->ni',P,R[c],C[c]+(rs*tau)[:,None]*v[c])[...,None]],2); Jg=np.stack([np.c_[x[:,0]/z,x[:,1]/z],np.einsum('nij,nj->ni',P,rs[:,None]*np.cross(w[c],x))],2)
        ng=2; nc=6*NC+ng; Hcc=np.zeros((nc,nc)); gc=np.zeros(nc); Wj=W[:,None,None]
        bl=np.zeros((NC,6,6)); np.add.at(bl,c,Jc.transpose(0,2,1)@(Jc*Wj)); 
        for k in range(NC): Hcc[6*k:6*k+6,6*k:6*k+6]=bl[k]
        gg=np.zeros((NC,6)); np.add.at(gg,c,np.einsum('nji,nj,n->ni',Jc,e,W)); gc[:6*NC]=gg.ravel(); cg=np.zeros((NC,6,ng)); np.add.at(cg,c,Jc.transpose(0,2,1)@(Jg*Wj)); Hcc[:6*NC,6*NC:]=cg.reshape(-1,ng); Hcc[6*NC:,:6*NC]=Hcc[:6*NC,6*NC:].T; Hcc[6*NC:,6*NC:]=np.einsum('nji,njk,n->ik',Jg,Jg,W); gc[6*NC:]=np.einsum('nji,nj,n->i',Jg,e,W)
        V=np.zeros((NP,3,3)); np.add.at(V,j,Jp.transpose(0,2,1)@(Jp*Wj)); gp=np.zeros((NP,3)); np.add.at(gp,j,np.einsum('nji,nj,n->ni',Jp,e,W)); E=np.zeros((NP,nc,3)); cp=Jc.transpose(0,2,1)@(Jp*Wj)
        for k in range(6): E[j,6*c+k]=cp[:,k]
        gp_=np.zeros((NP,ng,3)); np.add.at(gp_,j,Jg.transpose(0,2,1)@(Jp*Wj)); E[:,6*NC:]=gp_
        # previos: cámara suave, primera fija, escala media de rho
        d2=np.diff(np.eye(NC),2,axis=0)*pw*20
        M=d2.T@d2
        for s in range(3): ix=6*np.arange(NC)+3+s; Hcc[np.ix_(ix,ix)]+=M; gc[ix]+=M@C[:,s]
        for s in range(6): Hcc[s,s]+=1e9
        Hcc[6*NC,6*NC]+=1e-3*1; Hcc[6*NC+1,6*NC+1]+=10; V[:,2,2]+=4.; gp[:,2]+=4.*(rho-rho0)   # profundidad: previo muy débil
        while True:
            Vi=np.linalg.inv(V*(1+lam*np.eye(3))+1e-9*np.eye(3)); EV=E@Vi; S=Hcc*(1+lam*np.eye(nc))-np.einsum('pik,pjk->ij',EV,E,optimize=True) if False else Hcc*(1+lam*np.eye(nc))-(EV.transpose(1,0,2).reshape(nc,-1)@E.transpose(1,0,2).reshape(nc,-1).T); g=gc-np.einsum('pik,pk->i',EV,gp); dc=-np.linalg.solve(S,g); dp=-np.einsum('pij,pj->pi',Vi,gp+np.einsum('pik,i->pk',E,dc)); a=dc[:6*NC].reshape(NC,6)
            R2=ex(a[:,:3])@R; C2=C+a[:,3:]; D2=D+np.einsum('pij,pj->pi',T,dp[:,:2]); D2/=np.linalg.norm(D2,axis=1,keepdims=True); rho2=np.clip(rho+dp[:,2],1e-4,3); F2=F+dc[6*NC]; tau2=tau+dc[6*NC+1]; x2,*_=modelo(R2,C2,D2,rho2,F2,tau2); c2=coste(er(x2,F2),C2,rho2) if (x2[:,2]>0).all() else np.inf
            if c2<cst or lam>1e6: break
            lam*=8
        R,C,D,rho,F,tau=R2,C2,D2,rho2,F2,tau2; lam=max(lam/6,1e-7)
        if it%6==0 or cst-c2<cst*1e-5: eq=np.linalg.norm(er(x2,F),axis=1); print(it,round(c2,1),'px',np.percentile(eq,[50,90]).round(2),'F',round(F,1),'tau',round(tau,3),'recorrido',np.ptp(C,0).round(3),round(time.time()-t0,1),flush=True)
        if cst-c2<cst*1e-5: break
    np.savez(sys.argv[4] if len(sys.argv)>4 else 'a22/cam.npz',rho0=rho0,R=R,C=C,D=D,rho=rho,F=F,tau=tau,w=vel(R,C)[0],v=vel(R,C)[1],ep=np.bincount(j,np.linalg.norm(er(x2,F),axis=1))/np.bincount(j),j=j,c=c,uv=uv)
