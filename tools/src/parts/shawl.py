# ---------- shawl over the left shoulder
def surf(X,off):
    X,_,_=push(X,off);return X
cp=np.array([[1.0,waist+.9,-1.5],[1.45,sh[1]-.7,-1.3],[1.45,sh[1]+.35,-.6],[1.42,sh[1]+.62,.05],[1.2,sh[1]+.1,.75],[.75,sh[1]-.85,1.25],[.05,sh[1]-1.9,1.55],[-.75,waist+.75,1.45],[-1.35,waist+.1,1.0]])
cs=CubicSpline(np.linspace(0,1,len(cp)),cp);nu,nv=220,60;P=[]
btree=cKDTree(bodP)
for i in range(nu+1):
    t_=i/nu;c=cs(t_);tn=cs(t_,1);tn/=np.linalg.norm(tn);_,ii=bt.query(c,k=6);nn=BN[bv[ii]].mean(0);nn/=np.linalg.norm(nn);b=np.cross(tn,nn);b/=np.linalg.norm(b);wd_=.50+.22*np.sin(np.pi*t_)
    for j in range(nv+1):
        s_=j/nv*2-1;P.append(c+b*s_*wd_)
P=np.array(P);
_,ii=btree.query(P,k=5);bp=bodP[ii].mean(1);bnn=bodN[ii].mean(1);bnn/=np.linalg.norm(bnn,axis=1,keepdims=True);P2,n,h=push(P,.0);hh=((P-bp)*bnn).sum(1);P=P-bnn*hh[:,None]
s_=np.tile(np.arange(nv+1)/nv*2-1,nu+1);t_=np.repeat(np.arange(nu+1)/nu,nv+1)
P,_,_=push(P,.12);fo=(.5+.5*np.sin(s_*15+3.0*np.sin(t_*6)+1.2*np.sin(t_*11+s_*2)))**1.3*.13+(.5+.5*np.sin(s_*31+4*np.sin(t_*5+1)+s_*3))*.022+.10*np.sqrt(np.clip(1-s_**2,0,1))+.035;tap_=np.clip((1-np.abs(s_))/.16,0,1)*np.clip(np.minimum(t_,1-t_)/.05,0,1);tap_=tap_*tap_*(3-2*tap_);fo=fo*.62*tap_-.03*(1-tap_)
idx=np.arange((nu+1)*(nv+1)).reshape(nu+1,nv+1);T=np.vstack([np.c_[idx[:-1,:-1].ravel(),idx[1:,:-1].ravel(),idx[1:,1:].ravel()],np.c_[idx[:-1,:-1].ravel(),idx[1:,1:].ravel(),idx[:-1,1:].ravel()]])
Ag=adj(T,len(P))
for _ in range(70): P+=(Ag@P-P)*.5
_,ii=btree.query(P,k=4);bp=bodP[ii].mean(1);bnn=bodN[ii].mean(1);bnn/=np.linalg.norm(bnn,axis=1,keepdims=True);P+=bnn*np.clip(.05-((P-bp)*bnn).sum(1),0,1)[:,None]
P+=bnn*fo[:,None]
for _ in range(14): P+=(Ag@P-P)*.5
n=vnormals(P,T);n*=np.sign((n*bnn).sum(1).mean());JJ,WW=wn(P,6)
if ((vnormals(P,T)*n).sum(1).mean()<0): T=T[:,::-1]
G.mesh('fig_shawl',W2(P),T,n,np.c_[s_*.2,t_*2],JJ,WW,mat=mShawl,skin=0)
