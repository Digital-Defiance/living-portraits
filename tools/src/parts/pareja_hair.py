import par,vin
import par,vin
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
# scalp: a full round cloud of tight curls, each a small coil somewhere between the skin and the outline
den=lambda P,N_:(1/(1+np.exp(-(P[:,1]-par.hairline(P,C2))/.04)))*(P[:,1]>C2[1]-.75)*(1-vin.ear(P,C2,.9))
P,N0=scatter(15000,den);n_=len(P);up=np.clip((P[:,1]-C2[1]-.1)/1.0,0,1);sd=np.clip(np.abs(P[:,0])/.8,0,1);a=vin.az(P,C2)
rim_=np.clip((P[:,1]-par.hairline(P,C2))/.35+.12,.12,1);vol=(.08+.24*up+.56*sd*(1-.40*up))*rim_
off=vol*rng.random(n_)**.45;out=N0+np.array([0,.15,0]);out/=np.linalg.norm(out,axis=1,keepdims=True)
c0=P+out*off[:,None]
e1=np.cross(out,rng.normal(0,1,(n_,3)));e1/=np.linalg.norm(e1,axis=1,keepdims=True);e2=np.cross(out,e1);R_=rng.uniform(.028,.055,n_)*(.45+.55*rim_);ph=rng.uniform(0,6.3,n_)
u=np.linspace(0,1,KP);th=ph[:,None]+u[None]*rng.uniform(5.0,7.5,n_)[:,None]
pt=c0[:,None]+R_[:,None,None]*(e1[:,None]*np.cos(th)[...,None]+e2[:,None]*np.sin(th)[...,None])+out[:,None]*(u[None,:,None]-.5)*.07
nn=np.repeat(out[:,None],KP,1);k_=~(vin.ear(pt,C2,.95)>.4).any(1);SETS.append((pt[k_],nn[k_],np.array([.018,.011,.007]),np.array([.055,.032,.018]),.0078))
# beard and moustache
bd_=lambda P,N_:par.beard(P,C2,L3)
P,N0=scatter(7000,bd_);nb=L3[2][1];m_=(L3[13][1]+L3[14][1])/2;a=vin.az(P,C2);mus=(P[:,1]>m_-.02)&(np.abs(P[:,0])<.34);sg=np.sign(P[:,0]+1e-6);chin=np.clip((m_-.05-P[:,1])/.35,0,1)*np.clip(1-a/75,0,1);J_=wob(len(P),.17)
def dB(X,n,u):
    dn=np.c_[np.where(mus,np.tanh(P[:,0]*9),sg)*np.where(mus,.62,.16-.2*chin),-np.where(mus,.80,1.),np.where(mus,.05,-.18+.25*chin)];return tangent(dn,n)*np.where(mus,.9,1)[:,None]+n*np.where(mus,.26-.16*u,.20+.14*chin-.16*u)[:,None]+J_
Ln=np.where(mus,rng.uniform(.08,.14,len(P)),rng.uniform(.08,.15,len(P))+.06*chin)*np.clip(.55+(C2[1]+.05-P[:,1])/.5,.45,1);pt,nn=grow(P,N0,dB,Ln,.004,.02+.03*rng.random(len(P)));SETS.append((pt,nn,np.array([.016,.010,.007]),np.array([.045,.026,.015]),.0052))
# eyebrows
for ids,s in(((70,63,105,66,107),-1),((300,293,334,296,336),1)):
    c_=CubicSpline(np.linspace(0,1,5),L3[list(ids)]);u=rng.beta(1.1,1.0,250);q=c_(u);q[:,1]+=rng.normal(0,.013,250)*(.5+.6*u)-.012;P,N0=lift(q,0);P=P-N0*((P-lift(q-N0*.0,0)[0])*0);d,i=bt.query(q);
    J_=wob(250,.07);s_=np.sign(L3[ids[0]][0]);dE=lambda X,n,uu:tangent(np.c_[s_*(.35+.75*(1-u)),.55*u-.20*(1-u)+.1,0*u],n)+n*.05*(1-uu)+J_
    pt,nn=grow(P,N0,dE,rng.uniform(.045,.075,250),.002,.008);SETS.append((pt,nn,np.array([.034,.021,.014]),np.array([.055,.033,.021]),.0021))
base=np.array([.09,.05,.03]);mHair=G.mat(name='hair',pbrMetallicRoughness=dict(baseColorFactor=[*base,1],metallicFactor=0,roughnessFactor=.45),doubleSided=True)
def clear(s):   # drop any strand that would lie across an ear
    k=~(vin.ear(s[0],C2,1.08)>.4).any(1);return (s[0][k],s[1][k],*s[2:])
W3=np.vstack([s[0] for s in SETS]);Nr=np.vstack([s[1] for s in SETS]);N=len(W3);t=np.linspace(0,1,KP);var=rng.uniform(.62,1.35,N);sun=rng.random(N)
col=np.concatenate([(s[2]*(1-t[None,:,None])+s[3]*t[None,:,None])*np.ones((len(s[0]),1,1)) for s in SETS])*var[:,None,None];wd=np.concatenate([np.full(len(s[0]),s[4]) for s in SETS])*rng.uniform(.7,1.3,N)
tan=np.gradient(W3,axis=1);tan/=np.linalg.norm(tan,axis=2,keepdims=True)+1e-9;bn=np.cross(tan,Nr);bn/=np.linalg.norm(bn,axis=2,keepdims=True)+1e-9
w_=wd[:,None,None]*(1-.72*t**2.2)[None,:,None];P=np.stack([W3-bn*w_,W3+bn*w_],2).reshape(-1,3);n=np.repeat(Nr[:,:,None],2,2).reshape(-1,3);tg=np.repeat(tan[:,:,None],2,2).reshape(-1,3)
b0=(np.arange(N)[:,None]*KP*2+np.arange(KP-1)[None]*2).ravel();T=np.vstack([np.c_[b0,b0+2,b0+1],np.c_[b0+1,b0+2,b0+3]]);co=np.repeat(np.concatenate([np.clip(col/base,0,1),np.ones((N,KP,1))],2)[:,:,None],2,2).reshape(-1,4)
# the whole strand follows its root, so the beard moves with the jaw and the brows with the forehead
JJ,WW=wn(W3[:,0]);JJ=np.repeat(JJ,KP*2,0);WW=np.repeat(WW,KP*2,0)
G.mesh('fig_hair',W2(P),T,n,None,JJ,WW,col=co,tan=tg,mat=mHair,skin=0,extras=dict(pts=KP));print('strands',N,'verts',len(P))
