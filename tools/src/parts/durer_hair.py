import dur,vin
HB=[.60,.37,.145]   # brightest hair; vertex colours scale it down
hz=C2[2]-.95;mHair=G.mat(name='hair',pbrMetallicRoughness=dict(baseColorFactor=[*HB,1],metallicFactor=0,roughnessFactor=.42),doubleSided=True)
mCap=G.mat(name='haircap',pbrMetallicRoughness=dict(baseColorFactor=[.046,.020,.007,1],metallicFactor=0,roughnessFactor=.8),doubleSided=True)
# ---------- hair -------------------------------------------------
hz=C2[2]-.95;scalp=np.array([i for i in bv if V[i,1]>C2[1]-1.0 and i<13380])
def hairline(X):
    return dur.hairline(X,C2)
st=[t for t in BT if V[t][:,1].min()>C2[1]-.42 and hairline(V[t]).max()<V[t][:,1].max()+.03 and not(abs(V[t][:,0]).min()>.78 and V[t][:,2].mean()>hz-.75 and V[t][:,1].max()<C2[1]+.45)]
st=np.array(st);ar=np.linalg.norm(np.cross(V[st[:,1]]-V[st[:,0]],V[st[:,2]]-V[st[:,0]]),axis=1)
NS=1300;ar=ar*(1+5*ss_(.75,1.25,V[st].mean(1)[:,1]-C2[1]));ti=rng.choice(len(st),NS,p=ar/ar.sum());bb=rng.dirichlet([1,1,1],NS);root=(V[st[ti]]*bb[...,None]).sum(1);ok=root[:,1]>hairline(root);root=root[ok]
# dense front hairline & parting rows
nf=340;an=np.linspace(-1.75,1.75,nf);fr=[]
for a in an:
    d=np.array([np.sin(a),0,np.cos(a)])
    for k in range(60):
        yy_=C2[1]+1.4-k*.03;rel_=V[scalp]-[0,yy_,hz];c=scalp[np.argmin(np.linalg.norm(rel_-d*(rel_@d)[:,None],axis=1)+10*((rel_@d)<0))]
        p=np.array([0,yy_,hz])+d*((V[c]-[0,yy_,hz])@d)
        if yy_<hairline(p[None])[0]+.03: fr.append(p);break
nP=520;zP=rng.uniform(hz-.75,C2[2]-.22,nP);xP=rng.choice([-1,1],nP)*rng.uniform(.012,.06,nP);tp_=V[scalp][V[scalp][:,1]>C2[1]+.75];_,i_=cKDTree(tp_[:,[0,2]]).query(np.c_[xP,zP],k=6);part=np.c_[xP,tp_[i_][...,1].max(1)+.06,zP]   # the parting, back over the crown
part=part[part[:,1]>hairline(part)];root=np.vstack([root,np.array(fr)+rng.normal(0,.016,(len(fr),3)),part]);root=root[rng.permutation(len(root))]
bt=cKDTree(V[bv])
def push(X,off):
    d,i=bt.query(X,k=3);i=bv[i];w=1/(d+.03);w/=w.sum(1,keepdims=True);p=(V[i]*w[...,None]).sum(1);n=(BN[i]*w[...,None]).sum(1);n/=np.linalg.norm(n,axis=1,keepdims=True)
    h=((X-p)*n).sum(1);return X+n*np.clip(off-h,0,None)[:,None],n,h
N=len(root);side=np.where(np.abs(root[:,0])<.01,rng.choice([-1,1],N),np.sign(root[:,0]));an0=np.arctan2(np.abs(root[:,0]),root[:,2]-hz)
# ---- locks: neighbouring roots fall together, wave together and end in one ringlet
NL=120;cl=np.zeros(N,int)
for q_ in(0,1):
    m=side==(1 if q_==0 else -1);f_=np.c_[an0[m]*.9,root[m,1],rng.uniform(0,.5,m.sum())];_,l_=kmeans2(f_,NL,seed=3+q_,minit='++');cl[m]=l_+q_*NL
LN=2*NL;la_=np.array([an0[cl==c].mean() if (cl==c).any() else 0 for c in range(LN)]);lr=lambda a,b:rng.uniform(a,b,LN)
fl=la_<1.45                                            # locks that come forward over the shoulder; the rest hang down the back
q=lr(0,1);k_=np.where(fl)[0];q[k_]=np.argsort(np.argsort(la_[k_]+rng.normal(0,.22,len(k_))))/max(1,len(k_)-1)   # spread evenly from the cheek to the edge of the bell
yend=C2[1]-np.where(fl,2.55-.45*q,1.95)+lr(-.16,.16);wl=lr(.25,.38);ph=np.repeat([0,2.1],NL)+5.5*q+rng.normal(0,1.0,LN);amL=lr(.75,1.25);zr=lr(-.5,.5);layer=np.clip(lr(0,1)[cl]+rng.normal(0,.06,N),0,1)   # neighbours wave nearly in step
qs=np.clip(q[cl]+rng.normal(0,.008,N),0,1.05);F_=fl[cl];near_=np.where(F_,.45+.55*ss_(.05,.40,qs),1.)   # the front locks lie close, over the edge of the face
def goal(y):   # where a lock should hang at this height: close to the cheek, then opening like a bell to the shoulders
    g=ss_(-.15,1.75,C2[1]-y);dn_=C2[1]-y;inn=np.interp(dn_,[-.7,0,.6,1.6],[.45,.44,.46,.54]);out=np.interp(dn_,[-.7,0,.36,.87,1.3,1.8],[.84,.98,1.20,1.48,1.68,1.78]);x=np.where(F_,inn+(out-inn)*qs,.12+.72*qs+g*.85*qs);z=np.where(F_,(1-g)*(hz+.92-1.0*qs)+g*(1.02-.50*qs+.25*zr[cl]),-.62-.35*g-.15*layer);return side*x,z
X=root.copy();X,n,h=push(X,0);pth=[X.copy()];nr=[n];dr=None;ST=84;ds=.068;front_=np.clip(1.3-an0/1.75,0,1)
for k in range(ST):
    onhead=np.clip((X[:,1]-(C2[1]+np.where(F_,.50-.25*qs,.10)))/.5,0,1)[:,None];gx,gz=goal(X[:,1]-.12)
    head=np.c_[side*np.where(F_,1.05,.15),-.60*np.ones(N),-.40*(1-.8*front_)];fall=np.c_[np.clip(gx-X[:,0],-.6,.6)*2.6,-np.ones(N),np.clip(gz-X[:,2],-.5,.5)*2.2]
    want=np.clip((k+1)/2,0,1)*(.105+.13*layer)*near_;head=head-n*(head*n).sum(1,keepdims=True);head/=np.linalg.norm(head,axis=1,keepdims=True)+1e-9;head-=n*np.clip((h-want)*3,0,.6)[:,None]   # follow the skull
    d=head*onhead+fall*(1-onhead);d/=np.linalg.norm(d,axis=1,keepdims=True);dr=d if dr is None else .45*dr+.55*d;X=X+dr/np.linalg.norm(dr,axis=1,keepdims=True)*ds
    low_=np.clip((C2[1]+.75-X[:,1])/.6,0,1);off=np.clip((k+1)/2,0,1)*(.105+.13*layer)*near_+low_*(.05+.10*layer)*near_+.26*np.clip((clav[1]+.55-X[:,1])/.6,0,1);X,n,h=push(X,off);pth.append(X.copy());nr.append(n)
Pa=np.stack(pth,1);Na=np.stack(nr,1)
# cut each strand where its lock ends, and space the points evenly
K=103;ye=yend[cl]+rng.normal(0,.09,N);below=Pa[...,1]<ye[:,None];last=np.where(below.any(1),below.argmax(1),ST).astype(float);
lie=np.cumsum((Na[...,1]>.58)&(Pa[...,1]<C2[1]-.9),1)*ds>lr(.9,1.3)[cl][:,None];last=np.minimum(last,np.where(lie.any(1),lie.argmax(1),ST));last=np.maximum(last,8)   # ends rest on the shoulder, not along it
ix=last[:,None]*np.linspace(0,1,K+1)[None];i0=np.minimum(ix.astype(int),ST-1);w_=(ix-i0)[...,None];ar_=np.arange(N)[:,None];Pth=Pa[ar_,i0]*(1-w_)+Pa[ar_,i0+1]*w_;Nr=Na[ar_,i0]*(1-w_)+Na[ar_,i0+1]*w_
for _ in range(10): Pth[:,1:-1]=.5*Pth[:,1:-1]+.25*(Pth[:,2:]+Pth[:,:-2]);Nr[:,1:-1]=.5*Nr[:,1:-1]+.25*(Nr[:,2:]+Nr[:,:-2])
Nr/=np.linalg.norm(Nr,axis=2,keepdims=True)+1e-9;t=np.arange(K+1)/K;ry=C2[1]-Pth[...,1]
fly=rng.random(N)<.06;gath=(ss_(.14,.46,t)[None]*np.where(fly,.70,.965)[:,None])[...,None]
for c in range(LN):
    m=cl==c
    if m.sum()>2: Pth[m]=Pth[m]*(1-gath[m])+Pth[m].mean(0)*gath[m];Nr[m]=Nr[m].mean(0)
Nr/=np.linalg.norm(Nr,axis=2,keepdims=True)+1e-9
tan=np.gradient(Pth,axis=1);tan/=np.linalg.norm(tan,axis=2,keepdims=True)+1e-9;bn=np.cross(tan,Nr);bn/=np.linalg.norm(bn,axis=2,keepdims=True)+1e-9;up_=np.cross(bn,tan)
sl_=(last*ds/K)[:,None]*np.arange(K+1)[None];lenw=ss_(-.45,1.1,ry);tight=ss_(.72,1.0,t)[None]*ss_(.5,1.2,ry)     # 0 at the crown, 1 in the ringlets
arg=2*np.pi*(.45*sl_+.55*ry)/wl[cl][:,None]+ph[cl][:,None]+rng.normal(0,np.where(fly,.35,.08),N)[:,None];am=(.003+.032*ss_(-.9,.30,ry)+.016*tight*lr(.3,1.7)[cl][:,None])*amL[cl][:,None]*rng.uniform(.90,1.10,(N,1))
W3=Pth+bn*(np.sin(arg)*am)[...,None]+up_*((np.cos(arg)*(.12+.60*tight)+.45)*am)[...,None]+bn*(rng.normal(0,1,(N,1))*.008*lenw)[...,None]+up_*(rng.normal(0,1,(N,1))*.006*lenw)[...,None]
# light and shade as he painted them: each wave has a bright crest and a dark hollow, and the normals roll with it
lit=(.5+.5*np.cos(arg-.5))**1.3;dep=np.clip(am/.038,0,1);shade_=1-dep*.66*(1-lit)+dep*.34*lit
slope=np.gradient((np.cos(arg)*(.12+.60*tight))*am,axis=1)/(last*ds/K)[:,None];Nr=Nr-tan*np.clip(slope,-1.2,1.2)[...,None]*.9+bn*(np.sin(arg)*dep*.25)[...,None];Nr/=np.linalg.norm(Nr,axis=2,keepdims=True)+1e-9
# the little forelock that falls from the parting
nF=64;fx=rng.normal(0,.030,nF);yF=C2[1]+np.interp(0,[0],[1.13]);fr0=np.c_[fx,np.full(nF,yF+.03)+rng.normal(0,.02,nF),np.full(nF,C2[2]+.0)];vf_=V[bv][V[bv][:,2]>C2[2]-.75];tf_=cKDTree(vf_[:,:2])
fs=np.where(rng.random(nF)<.80,1,-1);tF=t[None,:,None];lf=rng.uniform(.12,.27,nF)[:,None];cx_=(fs*rng.uniform(.25,.75,nF))[:,None]
Fp=fr0[:,None]+np.stack([lf*cx_*t**1.5,lf*(.16*np.sin(np.pi*t)-.95*t**1.25),0*lf*t],2)
ff=Fp.reshape(-1,3);d_,i_=tf_.query(ff[:,:2],k=10);w_=1/(d_+.03)**2;w_/=w_.sum(1,keepdims=True);ff[:,2]=(vf_[i_][...,2]*w_).sum(1);Fp=ff.reshape(nF,K+1,3);Fn=np.tile([0,.35,.94],(nF,K+1,1));Fp+=Fn*(.02+.05*np.sin(np.pi*np.clip(t*1.1,0,1)))[None,:,None]
bad=((np.abs(W3[...,0])<.36)&(W3[...,1]<hairline(root)[:,None]-.30)&(W3[...,2]>hz+.55)).any(1);print('dropped',bad.sum())
W3=np.vstack([W3[~bad],Fp]);Nr=np.vstack([Nr[~bad],Fn]);lenw=np.vstack([lenw[~bad],np.full((nF,K+1),.55)]);layer=np.r_[layer[~bad],np.ones(nF)];shade_=np.vstack([shade_[~bad],np.ones((nF,K+1))]);lk=np.r_[lr(.62,1.38)[cl][~bad],np.ones(nF)];N=len(W3);print('strands',N);thin=np.r_[np.ones(N-nF),np.full(nF,.30)]
tan=np.gradient(W3,axis=1);tan/=np.linalg.norm(tan,axis=2,keepdims=True)+1e-9
bn=np.cross(tan,Nr);bn/=np.linalg.norm(bn,axis=2,keepdims=True)+1e-9
rot=rng.uniform(-.5,.5,N)[:,None,None];bn2=bn*np.cos(rot)+Nr*np.sin(rot)
wd=.0112*((1-.85*t**4)[None]/np.clip(.25+8*t,0,1)[None]**(.85*ss_(.95,1.15,W3[:,:1,1]-C2[1])))[:,:,None]*(rng.uniform(.7,1.4,N)*thin)[:,None,None]
A1=W3-bn2*wd;A2=W3+bn2*wd;P=np.stack([A1,A2],2).reshape(-1,3);n=np.repeat(Nr[:,:,None],2,2).reshape(-1,3);tg=np.repeat(tan[:,:,None],2,2).reshape(-1,3)
b0=(np.arange(N)[:,None]*(K+1)*2+np.arange(K)[None]*2).ravel();T=np.vstack([np.c_[b0,b0+2,b0+1],np.c_[b0+1,b0+2,b0+3]])
# red-brown at the crown, honey gold where the light catches the waves
var=rng.uniform(.72,1.28,N)*lk;cA=np.array([.170,.072,.022]);cT=np.array([.50,.222,.062])
col=(cA*(1-lenw[...,None])+cT*lenw[...,None])*(var[:,None]*shade_)[...,None];col=np.clip(col/HB,0,1);col=np.concatenate([col,(.45+.55*layer)[:,None,None]*np.ones((N,K+1,1))],2);col=np.repeat(col[:,:,None],2,2).reshape(-1,4)
# weights: head on scalp -> neck -> chest
yh=np.repeat(W3[:,:,None,1],2,2).ravel();wh=np.clip((yh-(C2[1]-1.9))/1.25,0,1);wh=wh*wh*(3-2*wh);JJ=np.tile([JI['head'],JI['spine01'],JI['neck02'],0],(len(P),1));wm=np.minimum(wh,1-wh)*.8;WW=np.c_[wh-wm/2,1-wh-wm/2,wm,0*wh]
uv=np.stack(np.broadcast_arrays(np.arange(2)[None,None]*1.,t[None,:,None]*np.ones((N,1,1))),-1).reshape(-1,2)
col8=col.copy();G.mesh('fig_hair',W2(P),T,n,None,JJ,WW,col=col8[:,:4],tan=tg,mat=mHair,skin=0,extras=dict(pts=K+1,snug=.26));print('hair',len(P),len(T))
# under-cap
st=st[np.array([ (V[t][:,1]-hairline(V[t])).min()>.015 for t in st])];cu=np.unique(st);mp=np.zeros(len(V),int);mp[cu]=np.arange(len(cu));cp=V[cu]+BN[cu]*.012;JJ,WW=wn(cp);G.mesh('fig_haircap',W2(cp),mp[st],BN[cu],None,JJ,WW,mat=mCap,skin=0)

# ---------- the beard


# ---------- hair, beard, moustache and eyebrows, as strands of KP points
KP=7;L3=np.load('build/lm3.npy')+hoff;hz=C2[2]-.95;bt=cKDTree(V[bv]);HT=np.array([t for t in BT if t.max()<13380 and V[t][:,1].min()>C2[1]-1.7 and V[t][:,1].max()<99])
AR=np.linalg.norm(np.cross(V[HT[:,1]]-V[HT[:,0]],V[HT[:,2]]-V[HT[:,0]]),axis=1)
def scatter(n,dens):
    o=[];on=[]
    while sum(map(len,o))<n:
        ti=rng.choice(len(HT),60000,p=AR/AR.sum());bb=rng.dirichlet([1,1,1],60000)[...,None];P=(V[HT[ti]]*bb).sum(1);N_=(BN[HT[ti]]*bb).sum(1);N_/=np.linalg.norm(N_,axis=1,keepdims=True);k=rng.random(60000)<dens(P,N_);o.append(P[k]);on.append(N_[k])
    return np.vstack(o)[:n],np.vstack(on)[:n]
def lift(X,off):
    d,i=bt.query(X,k=4);i=bv[i];w=1/(d+.03);w/=w.sum(1,keepdims=True);p=(V[i]*w[...,None]).sum(1);n=(BN[i]*w[...,None]).sum(1);n/=np.linalg.norm(n,axis=1,keepdims=True);h=((X-p)*n).sum(1);return X+n*np.clip(off-h,0,None)[:,None],n
def grow(P,N0,dirf,Ln,off0,off1,bend=.55):
    X=P.copy();pt=[X.copy()];nn=[N0];n=N0;dr=None
    for k in range(KP-1):
        u=(k+1)/(KP-1);d=dirf(X,n,u);d/=np.linalg.norm(d,axis=1,keepdims=True);dr=d if dr is None else (1-bend)*dr+bend*d;dr/=np.linalg.norm(dr,axis=1,keepdims=True)
        X=X+dr*(Ln/(KP-1))[:,None];X,n=lift(X,off0+(off1-off0)*u);pt.append(X.copy());nn.append(n)
    return np.stack(pt,1),np.stack(nn,1)
ear_=lambda P:(np.abs(P[:,0])>.80)&(np.abs(P[:,2]-(hz-.02))<.34)&(P[:,1]>C2[1]-.75)&(P[:,1]<C2[1]+.42)
wob=lambda n,s:rng.normal(0,s,(n,3))
tangent=lambda d,n:d-n*(d*n).sum(1,keepdims=True)
SETS=[]
# beard and moustache
bd_=lambda P,N_:dur.beard(P,C2,L3)
P,N0=scatter(7600,bd_);nb=L3[2][1];m_=(L3[13][1]+L3[14][1])/2;a=vin.az(P,C2);mus=(P[:,1]>m_-.02)&(np.abs(P[:,0])<.34);sg=np.sign(P[:,0]+1e-6);chin=np.clip((m_-.05-P[:,1])/.35,0,1)*np.clip(1-a/75,0,1);J_=wob(len(P),.20)*np.where(mus,.45,1)[:,None]
def dB(X,n,u):
    out_=ss_(.10,.34,np.abs(X[:,0]));dn=np.c_[sg*np.where(mus,(.95-.55*out_)*(.35+.65*ss_(.0,.10,np.abs(X[:,0]))),.20-.25*chin),-np.where(mus,.28+.95*out_,1.),np.where(mus,.02,-.14+.20*chin)];return tangent(dn,n)+n*np.where(mus,.07-.06*u,.15+.20*chin-.12*u)[:,None]+J_
Ln=np.where(mus,rng.uniform(.11,.21,len(P)),rng.uniform(.09,.16,len(P))+.07*chin)*np.clip(.55+(C2[1]+.05-P[:,1])/.5,.5,1);pt,nn=grow(P,N0,dB,Ln,.004,.014+.045*rng.random(len(P))*np.where(mus,.5,1))
t_=np.linspace(0,1,KP);sd_=np.cross(np.gradient(pt,axis=1),nn);sd_/=np.linalg.norm(sd_,axis=2,keepdims=True)+1e-9;pt=pt+sd_*(np.sin(t_*rng.uniform(3,6,(len(P),1))+rng.uniform(0,6.28,(len(P),1)))*t_*.016)[...,None]   # each hair has a slight curl
SETS.append((pt,nn,np.array([.215,.090,.029]),np.array([.400,.182,.056]),.0036))
# eyebrows: fine, close-lying hairs
NB=210
for ids,s in(((70,63,105,66,107),-1),((300,293,334,296,336),1)):
    c_=CubicSpline(np.linspace(0,1,5),L3[list(ids)]);u=rng.beta(1.15,1.05,NB);q=c_(u);q[:,1]+=rng.normal(0,.013,NB)*(.55+.9*u*(1-u)*2)-.014;P,N0=lift(q,0);P=P-N0*((P-lift(q-N0*.0,0)[0])*0);d,i=bt.query(q);
    J_=wob(NB,.045);s_=np.sign(L3[ids[0]][0]);dE=lambda X,n,uu:tangent(np.c_[s_*(.35+.75*(1-u)),.26*u-.24*(1-u)+.1,0*u],n)+n*.035*(1-uu)+J_
    pt,nn=grow(P,N0,dE,rng.uniform(.06,.10,NB),.002,.006);SETS.append((pt,nn,np.array([.215,.120,.052]),np.array([.300,.178,.080]),.0013))
base=np.array(HB)
def clear(s):   # drop any strand that would lie across an ear
    k=~(vin.ear(s[0],C2,1.08)>.4).any(1);return (s[0][k],s[1][k],*s[2:])
W3=np.vstack([s[0] for s in SETS]);Nr=np.vstack([s[1] for s in SETS]);N=len(W3);t=np.linspace(0,1,KP);var=rng.uniform(.62,1.35,N);sun=rng.random(N)
col=np.concatenate([(s[2]*(1-t[None,:,None])+s[3]*t[None,:,None])*np.ones((len(s[0]),1,1)) for s in SETS])*var[:,None,None];wd=np.concatenate([np.full(len(s[0]),s[4]) for s in SETS])*rng.uniform(.7,1.3,N)
tan=np.gradient(W3,axis=1);tan/=np.linalg.norm(tan,axis=2,keepdims=True)+1e-9;bn=np.cross(tan,Nr);bn/=np.linalg.norm(bn,axis=2,keepdims=True)+1e-9
w_=wd[:,None,None]*((1-.80*t**2.2)*np.clip(.35+t*3,0,1))[None,:,None];P=np.stack([W3-bn*w_,W3+bn*w_],2).reshape(-1,3);n=np.repeat(Nr[:,:,None],2,2).reshape(-1,3);tg=np.repeat(tan[:,:,None],2,2).reshape(-1,3)
b0=(np.arange(N)[:,None]*KP*2+np.arange(KP-1)[None]*2).ravel();T=np.vstack([np.c_[b0,b0+2,b0+1],np.c_[b0+1,b0+2,b0+3]]);co=np.repeat(np.concatenate([np.clip(col/base,0,1),np.ones((N,KP,1))],2)[:,:,None],2,2).reshape(-1,4)
# the whole strand follows its root, so the beard moves with the jaw and the brows with the forehead
JJ,WW=wn(W3[:,0]);JJ=np.repeat(JJ,KP*2,0);WW=np.repeat(WW,KP*2,0)
G.mesh('fig_beard',W2(P),T,n,None,JJ,WW,col=co,tan=tg,mat=mHair,skin=0,extras=dict(pts=KP));print('strands',N,'verts',len(P))
