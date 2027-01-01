# ---------- her hair: parted, drawn flat over the ears, tied under the chin, and bound in one long tail
hz=C2[2]-.95;o0=np.array([0,C2[1]+.25,hz-.05]);lp=np.load('build/lm3.npy')+hoff
rng2=np.random.default_rng(11)
hid=np.array([i for i in bv if V[i,1]>C2[1]-1.5 and i<13380]);tm=np.zeros(len(V),bool);tm[hid]=True;ht_=BT[tm[BT].all(1)]
ar=np.linalg.norm(np.cross(V[ht_[:,1]]-V[ht_[:,0]],V[ht_[:,2]]-V[ht_[:,0]]),axis=1);ti=rng2.choice(len(ht_),120000,p=ar/ar.sum())
HPs=(V[ht_[ti]]*rng2.dirichlet([1,1,1],120000)[...,None]).sum(1)-o0;rl=np.linalg.norm(HPs,axis=1);hdT=cKDTree(HPs/rl[:,None])
def dirs(a,e): return np.stack([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)],-1)
# head radius over all directions, smoothed so hair lies across the ear and not into it
ga=np.linspace(-np.pi,np.pi,145);ge=np.linspace(np.radians(-75),np.pi/2,84);GA,GE=np.meshgrid(ga,ge);D_=dirs(GA,GE).reshape(-1,3)
Rm=np.array([np.percentile(rl[i],93) if i else np.nan for i in hdT.query_ball_point(D_,.09)]).reshape(GA.shape)
for r_ in Rm:
    k=~np.isnan(r_)
    if k.any(): r_[:]=np.interp(ga,ga[k],r_[k])
Rm=np.nan_to_num(Rm,nan=1.0);q_=gf(np.pad(Rm[:,:-1],((0,0),(20,20)),mode='wrap'),(2,2.5),mode='nearest')[:,20:-20];Rm=np.maximum(Rm,np.c_[q_,q_[:,:1]])
Rm=gf(Rm,(1.2,1.2),mode='nearest')
from scipy.interpolate import RegularGridInterpolator as RI
fR=RI((ge,ga),Rm,bounds_error=False,fill_value=None)
def headR(d): return fR(np.stack([np.arcsin(np.clip(d[...,1],-1,1)),np.arctan2(d[...,0],d[...,2])],-1))
bt=cKDTree(V[bv])
def push(X,off):
    d,i=bt.query(X,k=3);i=bv[i];w=1/(d+.03);w/=w.sum(1,keepdims=True);p=(V[i]*w[...,None]).sum(1);n=(BN[i]*w[...,None]).sum(1);n/=np.linalg.norm(n,axis=1,keepdims=True)
    h=((X-p)*n).sum(1);return X+n*np.clip(off-h,0,None)[:,None],n
def unit(v): return v/np.linalg.norm(v,axis=-1,keepdims=True)
r10=lp[10]-o0;el_hl=np.arctan2(r10[1]+.10,np.hypot(r10[0],r10[2]))    # where the hair starts on her forehead
def part_dir(ph): # the parting: from forehead (ph=0) over the crown to the back of the head
    e=el_hl+(np.pi-el_hl-np.radians(32))*ph;return np.array([0,np.sin(e),np.cos(e)])
ED=lambda a,e: dirs(np.radians(a),np.radians(e))
K=26;N=3400;pth=[];lane=rng2.uniform(0,1,N)**1.25;side=rng2.choice([-1,1],N)
t=np.linspace(0,1,K+1)
for n_ in range(N):
    k=lane[n_];s=side[n_];S0=part_dir(k*.92)
    mid=ED(s*np.interp(k,[0,.12,.4,1],[49,62,85,150]),np.interp(k,[0,.12,.4,1],[10,0,-8,2]))
    low=ED(s*np.interp(k,[0,.12,.4,1],[66,85,125,168]),np.interp(k,[0,.12,.4,1],[-22,-26,-30,-22]))
    end=ED(s*175,-36+rng2.uniform(-4,4))
    P4=np.array([S0,unit(mid*1.25-(S0+low)*.125),unit(low),end])
    u=t[:,None];d=unit((1-u)**3*P4[0]+3*(1-u)**2*u*P4[1]+3*(1-u)*u**2*P4[2]+u**3*P4[3])
    pth.append(d)
D=np.array(pth);hr_=headR(D);hr_=np.where(D[...,1]<-.08,np.minimum(hr_,1.0+.2*np.clip(D[...,1]+.4,0,1)),hr_);R=hr_+.028+.05*rng2.uniform(0,1,(N,1))+.03*np.sin(np.pi*t)[None]*rng2.uniform(0,1,(N,1))
W3=o0+D*R[...,None];X,nr=push(W3.reshape(-1,3),.035);W3=X.reshape(N,K+1,3);Nr=nr.reshape(N,K+1,3)
for _ in range(2): W3[:,1:-1]=.5*W3[:,1:-1]+.25*(W3[:,2:]+W3[:,:-2])
W3+=rng2.normal(0,.006,(N,1,3))
def ribbons(W3,Nr,wid):
    N,K1=W3.shape[:2];tan=np.gradient(W3,axis=1);tan/=np.linalg.norm(tan,axis=2,keepdims=True)+1e-9;bn=np.cross(tan,Nr);bn/=np.linalg.norm(bn,axis=2,keepdims=True)+1e-9
    tt=np.linspace(0,1,K1);wd=(wid*(1-.5*tt**3)*np.clip(.4+tt*8,0,1))[None,:,None]*rng2.uniform(.8,1.4,N)[:,None,None]
    P=np.stack([W3-bn*wd,W3+bn*wd],2).reshape(-1,3);n=np.repeat(Nr[:,:,None],2,2).reshape(-1,3);tg=np.repeat(tan[:,:,None],2,2).reshape(-1,3)
    b0=(np.arange(N)[:,None]*K1*2+np.arange(K1-1)[None]*2).ravel();T=np.vstack([np.c_[b0,b0+2,b0+1],np.c_[b0+1,b0+2,b0+3]]);return P,T,n,tg
# the ends of the side hair, brought forward along the jaw and under the chin
jaw=[];chin=lp[152]
NJ=2400
for n_ in range(NJ):   # one broad smooth sheet: over the temple and the cheek, along the jaw and under the chin
    s=(-1)**n_;u0=rng2.uniform(0,1)**1.2;a_=58+46*u0
    S0=part_dir(.02+.42*u0);at=lambda a,e:o0+ED(s*a,e)*(headR(ED(s*a,e))+.045)
    pts=np.array([o0+S0*(headR(S0)+.035),at(46+21*u0,16+14*u0),at(a_-5,2),at(a_-1,-18),
                  lp[172 if s<0 else 397]+[s*.05*u0,-.02-.16*u0,-.05-.42*u0],
                  lp[150 if s<0 else 379]+[0,-.045-.05*u0,-.04-.42*u0],
                  chin+[-s*.05,-.055-.035*u0,-.06-.42*u0]])
    jaw.append(CubicSpline(np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]/np.linalg.norm(np.diff(pts,axis=0),axis=1).sum(),pts)(t))
J3=np.array(jaw)
# from the cheek down it lies ON the skin: pull it in as well as out
def skin(X,h):
    d,i=bt.query(X,k=8);i=bv[i];w=1/(d+.03)**2;w/=w.sum(1,keepdims=True);p=(V[i]*w[...,None]).sum(1);n=(BN[i]*w[...,None]).sum(1);n/=np.linalg.norm(n,axis=1,keepdims=True);return X+n*(h-((X-p)*n).sum(1))[:,None],n
on=ss_(.38,.62,t)[None,:,None];hh=.022+.022*rng2.uniform(0,1,(NJ,1,1))
for _ in range(3):
    Q_=np.stack([skin(J3[i],float(hh[i,0,0]))[0] for i in range(NJ)]);J3=J3*(1-on)+Q_*on
    J3[:,1:-1]=.5*J3[:,1:-1]+.25*(J3[:,2:]+J3[:,:-2])
X,nr=push(J3.reshape(-1,3),.022);J3=X.reshape(J3.shape);Jn=nr.reshape(J3.shape)
P1,T1,n1,t1=ribbons(W3,Nr,.0098);P2,T2,n2,t2=ribbons(J3,Jn,.0105);P=np.vstack([P1,P2]);T=np.vstack([T1,T2+len(P1)]);n=np.vstack([n1,n2]);tg=np.vstack([t1,t2])
var=np.r_[np.repeat(rng2.uniform(.7,1.3,N),(K+1)*2),np.repeat(rng2.uniform(.7,1.25,NJ),(K+1)*2)]
col=np.c_[np.clip(np.array([.47,.285,.120])*var[:,None]/[.62,.40,.18],0,1),np.ones(len(P))]
def head_w(P):
    wh=np.clip((P[:,1]-(C2[1]-1.9))/1.0,0,1);return np.tile([JI['head'],JI['spine01'],0,0],(len(P),1)),np.c_[wh,1-wh,0*wh,0*wh]
JJ,WW=head_w(P);G.mesh('fig_hair',W2(P),T,n,None,JJ,WW,col=col,tan=tg,mat=mHair,skin=0,extras=dict(pts=K+1));print('hair',len(P))
# a close cap under the strands so no scalp shows through
# its edge is cut smoothly through the triangles, not stepped along them
cnt=cKDTree(W3.reshape(-1,3));cu=np.unique(ht_);mp=np.zeros(len(V),int);mp[cu]=np.arange(len(cu));Tc=mp[ht_]
sc=np.minimum(cnt.query(V[cu])[0],.3)
e_=np.unique(np.sort(np.vstack([Tc[:,[0,1]],Tc[:,[1,2]],Tc[:,[2,0]]]),1),axis=0);nb_=[[] for _ in cu]
for i,j in e_: nb_[i].append(j);nb_[j].append(i)
for _ in range(3): sc=np.array([.5*sc[i]+.5*sc[n_].mean() if n_ else sc[i] for i,n_ in enumerate(nb_)])
cp,Tc,(cn,)=clip(V[cu]+BN[cu]*.018,Tc,[BN[cu]],sc-.068);cp=np.asarray(cp);Tc=np.asarray(Tc);cn=np.asarray(cn);use=np.unique(Tc);m2=np.zeros(len(cp),int);m2[use]=np.arange(len(use));cp,cn,Tc=cp[use],cn[use],m2[Tc]
JJ,WW=wn(cp);G.mesh('fig_haircap',W2(cp),Tc,cn,None,JJ,WW,mat=mCap,skin=0)
def tube(path,rad,m=10,ref=(0,1,0)):
    tn=np.gradient(path,axis=0);tn/=np.linalg.norm(tn,axis=1,keepdims=True)+1e-9;ref=np.array(ref,float)
    a=np.cross(tn,ref);a/=np.linalg.norm(a,axis=1,keepdims=True)+1e-9;b=np.cross(tn,a);th=np.linspace(0,2*np.pi,m+1);rad=np.broadcast_to(rad,len(path))
    X=path[:,None]+rad[:,None,None]*(a[:,None]*np.cos(th)[None,:,None]+b[:,None]*np.sin(th)[None,:,None]);idx=np.arange(len(path)*(m+1)).reshape(len(path),m+1)
    T=np.vstack([np.c_[idx[:-1,:-1].ravel(),idx[1:,:-1].ravel(),idx[1:,1:].ravel()],np.c_[idx[:-1,:-1].ravel(),idx[1:,1:].ravel(),idx[:-1,1:].ravel()]]);return X.reshape(-1,3),T
# the fine black fillet round her brow
yf=(lp[10][1]*.52+lp[151][1]*.48) if True else 0
az=np.linspace(-np.pi,np.pi,241);el=np.full(241,.5);yy_=yf-.10*(1-np.cos(az))
from scipy.ndimage import maximum_filter1d as mf
# it lies ON whatever is outermost there, bare forehead or hair, measured along each ray from the middle of the head
Q_=np.vstack([HPs,W3.reshape(-1,3)-o0]);qr=np.linalg.norm(Q_,axis=1);qT=cKDTree(Q_/qr[:,None])
def outer(d): return np.array([np.percentile(qr[i],97) if i else float(headR(d_)) for d_,i in zip(d,qT.query_ball_point(d,.035))])
for _ in range(8):
    r=outer(dirs(az,el));el=np.arcsin(np.clip((yy_-o0[1])/r,-1,1))
el=gf(el[:-1],9,mode='wrap');el=np.r_[el,el[:1]]
r=outer(dirs(az,el))[:-1];r=gf(mf(r,5,mode='wrap'),5,mode='wrap');r=np.r_[r,r[:1]]
P,T=tube(o0+dirs(az,el)*(r+.010)[:,None],.009,8)
JJ,WW=head_w(P);G.mesh('fig_fillet',W2(P),T,vnormals(P,T),None,JJ,WW,mat=mBand,skin=0)
# the edge of her gauze veil, a fine golden scalloped line just above the brows; it passes under the hair
az=np.linspace(-1.12,1.12,420);yv=lp[9][1]*.72+lp[151][1]*.28-.02*(1-np.cos(az))+.007*np.abs(np.sin(az*46));el=np.full(420,.3)
for _ in range(8): el=np.arcsin(np.clip((yv-o0[1])/headR(dirs(az,el)),-1,1))
Pv,_n=skin(o0+dirs(az,el)*headR(dirs(az,el))[:,None],.008);P,T=tube(Pv,.0062,6);JJ,WW=head_w(P);G.mesh('fig_veiledge',W2(P),T,vnormals(P,T),None,JJ,WW,mat=mVeil,skin=0)
# the long tail down her back, wound with ribbon
start=o0+ED(180,-33)*(headR(ED(180,-33))+.10)
def back_z(y,x):
    m=(np.abs(V[bv][:,1]-y)<.25)&(np.abs(V[bv][:,0]-x)<.4);return V[bv][m][:,2].min()
ys=[start[1],C2[1]-1.5,clav[1]-.2,clav[1]-1.2,clav[1]-2.4,clav[1]-3.4]
pts=np.array([start]+[[.02*i,y,min(back_z(y,0)-.36,start[2]+.1)] for i,y in enumerate(ys[1:],1)])
path=CubicSpline(np.linspace(0,1,len(pts)),pts)(np.linspace(0,1,120));s=np.linspace(0,1,120)
rad=np.interp(s,[0,.08,.3,.8,.95,1],[.14,.19,.15,.11,.07,.01])*(1+.10*np.abs(np.sin(s*55)))
P,T=tube(path,rad,18,(1,0,0));JJ,WW=head_w(P);G.mesh('fig_plait',W2(P),T,vnormals(P,T),None,JJ,WW,mat=mCap,skin=0)
for k_ in(0,1):
    th=s*70+k_*np.pi;tn=np.gradient(path,axis=0);tn/=np.linalg.norm(tn,axis=1,keepdims=True);a=unit(np.cross(tn,[1,0,0]));b=np.cross(tn,a)
    Q=path+(a*np.cos(th)[:,None]+b*np.sin(th)[:,None])*(rad*1.08)[:,None];P,T=tube(Q,.014,6,(1,0,0));JJ,WW=head_w(P);G.mesh('fig_plaitband%d'%k_,W2(P),T,vnormals(P,T),None,JJ,WW,mat=mBand,skin=0)
