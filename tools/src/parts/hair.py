# ---------- hair -------------------------------------------------
hz=C2[2]-.95;scalp=np.array([i for i in bv if V[i,1]>C2[1]-1.0 and i<13380])
def hairline(X):
    top=np.load('build/hair_line.npz')['top']+hoff
    an=np.arctan2(np.abs(X[:,0]),X[:,2]-hz);return top[1]+.30-1.05*np.clip(an/1.2,0,1.6)**2.8
st=[t for t in BT if V[t][:,1].min()>C2[1]-.42 and hairline(V[t]).max()<V[t][:,1].max()+.03 and not(abs(V[t][:,0]).min()>.78 and V[t][:,2].mean()>hz-.75 and V[t][:,1].max()<C2[1]+.45)]
st=np.array(st);ar=np.linalg.norm(np.cross(V[st[:,1]]-V[st[:,0]],V[st[:,2]]-V[st[:,0]]),axis=1)
NS=5200;ar=ar*(1+4*np.clip((V[st][:,:,1].mean(1)-C2[1]-.75)/.35,0,1));ti=rng.choice(len(st),NS,p=ar/ar.sum());bb=rng.dirichlet([1,1,1],NS);root=(V[st[ti]]*bb[...,None]).sum(1);ok=root[:,1]>hairline(root);root=root[ok]
# dense front hairline & parting rows
nf=760;an=np.linspace(-1.75,1.75,nf);
fr=[]
hd=cKDTree(V[scalp]);SN=BN
for a in an:
    for k in range(60):
        yy_=C2[1]+1.4-k*.03
        # cast from axis outward: nearest scalp vertex in the direction
        d=np.array([np.sin(a),0,np.cos(a)]);c=scalp[np.argmin(np.linalg.norm((V[scalp]-[0,yy_,hz])-d*((V[scalp]-[0,yy_,hz])@d)[:,None],axis=1)+10*(((V[scalp]-[0,yy_,hz])@d)<0))]
        r=(V[c]-[0,yy_,hz])@d;p=np.array([0,yy_,hz])+d*r
        if yy_<hairline(p[None])[0]+.03: fr.append(p);break
root=np.vstack([root,np.array(fr)+rng.normal(0,.016,(len(fr),3))]);root=root[rng.permutation(len(root))];print('strands',len(root))
bt=cKDTree(V[bv])
def push(X,off):
    d,i=bt.query(X,k=3);i=bv[i];w=1/(d+.03);w/=w.sum(1,keepdims=True);p=(V[i]*w[...,None]).sum(1);n=(BN[i]*w[...,None]).sum(1);n/=np.linalg.norm(n,axis=1,keepdims=True)
    h=((X-p)*n).sum(1);return X+n*np.clip(off-h,0,None)[:,None],n,h
N=len(root);side=np.where(np.abs(root[:,0])<.01,rng.choice([-1,1],N),np.sign(root[:,0]));an0=np.arctan2(np.abs(root[:,0]),root[:,2]-hz)
frontness=np.clip(1.3-an0/1.75,0,1)
layer=rng.uniform(0,1,N);Lh=rng.uniform(4.1,5.3,N)*(1-.10*layer);K=26;ds=Lh/K
X=root.copy();pth=[X.copy()];nr=[push(X,0)[1]]
cl=rng.integers(0,70,N);tgx=side*np.where(frontness>.32,1.45-1.0*rng.uniform(0,1,N)**1.25,-.10+1.05*rng.uniform(0,1,N));dr=np.zeros((N,3))
for k in range(K):
    onhead=np.clip((X[:,1]-(C2[1]-.55))/.45,0,1)[:,None]
    head=np.c_[side*np.where(frontness>.32,1.0,.12),np.where(frontness>.32,-np.clip(.12+1.15*np.abs(X[:,0]),0,1.05),-.62),-.42*(1-.75*frontness)]
    ear=np.clip((np.abs(X[:,0])-.45)/.3,0,1)[:,None];zt=np.where(frontness>.32,hz+.62*frontness-.30*layer,-.6);head=head*(1-ear)+np.c_[np.clip(side*.92-X[:,0],-.4,.4)*.6,-np.ones(N),np.clip(zt-X[:,2],-.7,.7)*.7]*ear
    tz=np.where(frontness>.32,.25+.95*layer,-1.15-.2*layer)
    fallv=np.c_[np.clip(tgx-X[:,0],-.5,.5)*.32,-np.ones(N),np.clip(tz-X[:,2],-.8,.8)*.42]
    d=head*onhead+fallv*(1-onhead);dr=.55*dr+.45*d if k else d
    d=dr/np.linalg.norm(dr,axis=1,keepdims=True);X=X+d*ds[:,None]
    low_=np.clip((C2[1]+.75-X[:,1])/.6,0,1);off=np.where(onhead[:,0]>.02,.04+.13*layer*np.clip(k/5,0,1)+low_*(.07+.10*layer),.12+.17*layer+.30*((side>0)&(frontness>.32))*np.clip((clav[1]+1.1-X[:,1])/1.3,0,1));X,n,h=push(X,off)
    pth.append(X.copy());nr.append(n)
Pth=np.stack(pth,1);Nr=np.stack(nr,1)       # N,K+1,3
for _ in range(3): Pth[:,1:-1]=.5*Pth[:,1:-1]+.25*(Pth[:,2:]+Pth[:,:-2])
# waves -> ringlets below the cheek
km=np.where(side>0,0,1)
mid=np.c_[Pth[:,-7],Pth[:,13]*.6];cl=np.zeros(N,int)
for q_ in(0,1):
    m=km==q_;_,l_=kmeans2(mid[m],34,seed=3+q_,minit='++');cl[m]=l_+q_*35
t=np.arange(K+1)/K;lenw=np.clip((C2[1]+.1-Pth[...,1])/2.2,0,1)
tan=np.gradient(Pth,axis=1);tan/=np.linalg.norm(tan,axis=2,keepdims=True)
bn=np.cross(tan,Nr);bn/=np.linalg.norm(bn,axis=2,keepdims=True)+1e-9
ph=rng.uniform(0,6.28,70)[cl]+rng.normal(0,.30,N);fq=(rng.uniform(1.5,2.1,70)[cl])
arg=(Pth[...,1]*fq[:,None]*2.6+ph[:,None]);am=.006+.135*lenw**1.0*rng.uniform(.75,1.15,(N,1))
fr_=rng.normal(0,1,(N,1))*.055*lenw
W3=Pth+bn*(np.sin(arg)*am)[...,None]+Nr*((np.cos(arg)*.65+.65)*am)[...,None]+bn*fr_[...,None]
# gather into clumps toward the tips
for c in range(70):
    for s in(-1,1):
        m=(cl==c)&(side==s)
        if m.sum()>2:
            ce=W3[m].mean(0);w=(np.clip(lenw[m]*1.5,0,1)*.26)[...,None];W3[m]=W3[m]*(1-w)+ce*w
W3=W3.astype(float)
bad=((np.abs(W3[...,0])<.62)&(W3[...,1]<C2[1]-.35)&(W3[...,2]>.35)&(W3[...,1]>clav[1]-.2)).any(1)|((np.abs(W3[...,0])<.60)&(W3[...,1]<hairline(root)[:,None]-.35)&(W3[...,2]>hz+.6)).any(1)
print('dropped',bad.sum());W3,Nr,root,lenw,layer,cl=[x[~bad] for x in(W3,Nr,root,lenw,layer,cl)];N=len(W3)
tan=np.gradient(W3,axis=1);tan/=np.linalg.norm(tan,axis=2,keepdims=True)
bn=np.cross(tan,Nr);bn/=np.linalg.norm(bn,axis=2,keepdims=True)+1e-9
rot=rng.uniform(-.5,.5,N)[:,None,None];bn2=bn*np.cos(rot)+Nr*np.sin(rot)
wd=(.0085*(1-.75*t**3)*np.clip(.7+t*6,0,1))[None,:,None]*rng.uniform(.8,1.5,N)[:,None,None]*1.25
A1=W3-bn2*wd;A2=W3+bn2*wd;P=np.stack([A1,A2],2).reshape(-1,3);n=np.repeat(Nr[:,:,None],2,2).reshape(-1,3);tg=np.repeat(tan[:,:,None],2,2).reshape(-1,3)
b0=(np.arange(N)[:,None]*(K+1)*2+np.arange(K)[None]*2).ravel();T=np.vstack([np.c_[b0,b0+2,b0+1],np.c_[b0+1,b0+2,b0+3]])
var=rng.uniform(.6,1.35,N)*(1+.0*N);cA=np.array([.064,.029,.0135]);cT=np.array([.125,.046,.018])
col=(cA*(1-lenw[...,None])+cT*lenw[...,None])*var[:,None,None];col=np.clip(col/[.15,.055,.024],0,1);col=np.concatenate([col,(.45+.55*layer)[:,None,None]*np.ones((N,K+1,1))],2);col=np.repeat(col[:,:,None],2,2).reshape(-1,4)
# weights: head on scalp -> neck -> chest
yh=np.repeat(W3[:,:,None,1],2,2).ravel();wh=np.clip((yh-(C2[1]-1.9))/1.25,0,1);wh=wh*wh*(3-2*wh);JJ=np.tile([JI['head'],JI['spine01'],JI['neck02'],0],(len(P),1));wm=np.minimum(wh,1-wh)*.8;WW=np.c_[wh-wm/2,1-wh-wm/2,wm,0*wh]
uv=np.stack(np.broadcast_arrays(np.arange(2)[None,None]*1.,t[None,:,None]*np.ones((N,1,1))),-1).reshape(-1,2)
col8=col.copy();G.mesh('fig_hair',W2(P),T,n,None,JJ,WW,col=col8[:,:4],tan=tg,mat=mHair,skin=0);print('hair',len(P),len(T))
# under-cap
st=st[np.array([ (V[t][:,1]-hairline(V[t])).min()>.09 for t in st])];cu=np.unique(st);mp=np.zeros(len(V),int);mp[cu]=np.arange(len(cu));cp=V[cu]+BN[cu]*.006;JJ,WW=wn(cp);G.mesh('fig_haircap',W2(cp),mp[st],BN[cu],None,JJ,WW,mat=mCap,skin=0)
