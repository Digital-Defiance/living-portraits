# ---------- laced leather boots: cross-sections round the foot, so no toes show through
for si,nm in enumerate('LR'):
    sg=1-2*si;k=np.array([i for i in bv if i<13380 and V[i,0]*sg>0 and V[i,1]<floor+1.25]);F=V[k];c0=F[F[:,1]<floor+.5];cx=np.median(c0[:,0]);z0,z1=c0[:,2].min(),c0[:,2].max()
    dx=np.polyfit(c0[:,2],c0[:,0],1);NZ,NR=70,48;th=np.linspace(0,2*np.pi,NR+1);R=np.zeros((NZ+1,NR));cen=[];zz=z0-.07+(z1-z0+.20)*(np.linspace(0,1,NZ+1))
    for j,z in enumerate(zz):
        c=np.array([np.polyval(dx,z),floor+.26]);cen.append(c);m=np.abs(F[:,2]-np.clip(z,z0+.10,z1-.10))<.16;r=F[m][:,:2]-c
        for i in range(NR): d=np.array([np.sin(th[i]),np.cos(th[i])]);R[j,i]=max((r@d).max(),.12)
    R=gf(np.pad(R,((0,0),(8,8)),mode='wrap'),(2.6,1.6),mode='nearest')[:,8:-8]+.075;u=np.linspace(0,1,NZ+1);cap=np.minimum(np.clip(u/.10,0,1),np.clip((1-u)/.16,0,1));cap=np.sqrt(1-(1-cap)**2);lo_=np.cos(th[:-1])<0
    P=[];cu=[]
    for j in range(NZ+1):
        toe=np.exp(-((u[j]-.86)/.10)**2)
        for i in range(NR+1):
            q=i%NR;r=R[j,q]*(.12+.88*cap[j]);X=np.array([cen[j][0]+np.sin(th[q])*r,cen[j][1]+np.cos(th[q])*r+.05*toe*(np.cos(th[q])>0),zz[j]]);X[1]=max(X[1],floor+(.0 if u[j]<.36 or u[j]>.46 else .07));lace=(.42<u[j]<.74) and np.cos(th[q])>.55 and int(u[j]*NZ)%4<2;X[1]+=.018*lace;P.append(X);sole=X[1]<floor+.13;cu.append([.45,.42,.40] if sole else ([.55,.5,.45] if lace else [1,1,1]))
    P=np.array(P);idx=np.arange(len(P)).reshape(NZ+1,NR+1);T=np.vstack([np.c_[idx[:-1,:-1].ravel(),idx[1:,:-1].ravel(),idx[1:,1:].ravel()],np.c_[idx[:-1,:-1].ravel(),idx[1:,1:].ravel(),idx[:-1,1:].ravel()]]);n=vnormals(P,T)
    ce=np.repeat(np.c_[np.array(cen),zz],NR+1,0)
    if ((P-ce)*n).sum(1).mean()<0: T=T[:,::-1];n=-n
    JJ,WW=wn(P,6);G.mesh('fig_boot_'+nm,W2(P),T,n,None,JJ,WW,col=np.array(cu),mat=mShoe,skin=0)
