# ---------- the blue mantle, the black beads, and the ermine in her arms
cloud=np.vstack([bodP,V[bv][V[bv][:,1]>clav[1]-1.4]]);cN=np.vstack([bodN,BN[bv][V[bv][:,1]>clav[1]-1.4]]);cT=cKDTree(cloud)
def onto(X,h):
    d,i=cT.query(X,k=10);w=1/(d+.04)**2;w/=w.sum(1,keepdims=True);p=(cloud[i]*w[...,None]).sum(1);n=(cN[i]*w[...,None]).sum(1);n/=np.linalg.norm(n,axis=1,keepdims=True);return X+n*(h-((X-p)*n).sum(1))[:,None],n
def adj_(T,n):
    e=np.unique(np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1),axis=0);A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr();return sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def grid(P,NT,NW):
    idx=np.arange(len(P)).reshape(NT+1,NW+1);return np.vstack([np.c_[idx[:-1,:-1].ravel(),idx[1:,:-1].ravel(),idx[1:,1:].ravel()],np.c_[idx[:-1,:-1].ravel(),idx[1:,1:].ravel(),idx[:-1,1:].ravel()]])
def torso_w(P):
    JJ,WW=wn(P,8);D_=np.zeros((len(P),len(order)));np.add.at(D_,(np.arange(len(P))[:,None],JJ),WW)
    arm_=[JI[b] for b in order if b.startswith(('upperarm','lowerarm','wrist','finger','shoulder'))];D_[:,JI['spine01']]+=D_[:,arm_].sum(1);D_[:,arm_]=0
    tl=np.clip((waist+.4-P[:,1])/1.4,0,1);H=np.zeros_like(D_);H[:,JI['root']]=1;return top4(D_*(1-tl)[:,None]+H*tl[:,None])
# the mantle is cut on the standing body, so that it lies on the lowered shoulder
exec(open('src/parts/posed.py').read(),globals());_bJ,_bW=wn(bodP,6);_bS,_bN=stand(bodP,_bJ,_bW,bodN);_m=(bodyS[:,1]>clav[1]-1.4)&(armSL<.75);_rest=(cloud,cN,cT);cloud=np.vstack([_bS,bodyS[_m]+bodyNS[_m]*.05]);cN=np.vstack([_bN,bodyNS[_m]]);cT=cKDTree(cloud)
NA,NY=130,90;yt=clav[1]+.20;yb2=waist-1.3;P=[];h=[]
for j in range(NY+1):
    t_=j/NY;y=yt+(yb2-yt)*t_
    for i in range(NA+1):
        s=i/NA;a=np.radians(52+(222-52)*s);fold=(.09*np.sin(s*19+y*1.1)+.05*np.sin(s*39-y*2))*(.35+t_)
        r=1.5+.55*t_+fold;P.append([np.sin(a)*r,y-.35*s**2*(1-t_)-.15*(1-s)**3*(1-t_),np.cos(a)*r*.8]);h.append(.10+.05*(1-t_)**3+.55*t_*t_+fold*(.9+.5*(1-t_)))
P=np.array(P);h=np.array(h);T=grid(P,NY,NA);Q_=P.copy()
for _ in range(4): Q_,_n=onto(Q_,h)
w_=np.clip((P[:,1]-(waist-.2))/1.3,0,1)[:,None];P=Q_*w_+P*(1-w_);A=adj_(T,len(P))
for _ in range(6): P+=(A@P-P)*.4
if (vnormals(P,T)*P*[1,0,1]).sum()<0: T=T[:,::-1]
def put_mantle(name,P,T,mat):
    JJ,WW=torso_w(P);D=np.zeros((len(P),len(order)));np.add.at(D,(np.arange(len(P))[:,None],JJ),WW);put_standing(name,P,T,P[:,[0,1]]*.33,D,mat)
put_mantle('mantle',P,T,mBlue)
# its upturned crimson lining along the front edge
edge=P.reshape(NY+1,NA+1,3)[:,0];E2=[]
for j,p in enumerate(edge):
    t_=j/NY;wid=.08+.55*ss_(.35,.95,t_)
    for i in range(9): u=i/8;E2.append(p+[-wid*u*.75,-.10*u,.05+.16*np.sin(np.pi*u)+.25*u*t_])
E2=np.array(E2);T=grid(E2,NY,8);put_mantle('lining',E2,T,mSat);cloud,cN,cT=_rest
for m_ in G.j['meshes']:
    if m_['name']=='fig_sleeve_upper_L': m_['primitives'][0]['material']=mBlue
# ---- the ermine: one swept body, legs, ears, eyes, and thousands of short hairs
def front_z(y,x=0.):
    m=(np.abs(cloud[:,1]-y)<.25)&(np.abs(cloud[:,0]-x)<.35);return cloud[m][:,2].max()
zf=max(front_z(clav[1]-2.0,.5),front_z(clav[1]-2.6,0),front_z(waist-.1,0))
def spl(pts,n=90): pts=np.array(pts,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))];return CubicSpline(d/d[-1],pts,bc_type='natural')(np.linspace(0,1,n)),d/d[-1]
c0=clav[1]
body=[[-1.55,c0-3.25,zf-.05],[-1.05,c0-3.00,zf+.38],[-.40,c0-2.92,zf+.58],[.15,c0-2.62,zf+.58],[.42,c0-2.15,zf+.50],[.46,c0-1.72,zf+.47],[.66,c0-1.42,zf+.55],[1.00,c0-1.52,zf+.72],[1.26,c0-1.66,zf+.83]]
rads=[.19,.40,.46,.43,.35,.27,.30,.215,.10]
path,par_=spl(body,150);rad=CubicSpline(par_,rads,bc_type='natural')(np.linspace(0,1,150));rad=np.maximum(rad,.03)
meshes=[]
def add_(P,T,col,flow):
    n=vnormals(P,T);c=P.mean(0)
    meshes.append((P,T,n,np.broadcast_to(col,(len(P),3)).copy(),np.broadcast_to(flow,(len(P),3)).copy()))
white=np.array([.60,.50,.35])
def sweep(path,rad,m=28,col=white,ref=(0,0,1)):
    P,T=tube(path,rad,m,ref);tn=np.gradient(path,axis=0);tn/=np.linalg.norm(tn,axis=1,keepdims=True)
    if (vnormals(P,T)*(P-np.repeat(path,m+1,0))).sum()<0: T=T[:,::-1]
    add_(P,T,col,np.repeat(-tn,m+1,0))
sweep(path,rad)
def ball(c,r,col,axes=None,flow=(-1,0,0),m=16):
    u=np.linspace(0,np.pi,m);v=np.linspace(0,2*np.pi,2*m);U,Vv=np.meshgrid(u,v,indexing='ij');X=np.stack([np.sin(U)*np.cos(Vv),np.cos(U),np.sin(U)*np.sin(Vv)],-1).reshape(-1,3)*r
    if axes is not None: X=X@np.array(axes)
    P=X+c;T=grid(P,m-1,2*m-1)
    if (vnormals(P,T)*X).sum()<0: T=T[:,::-1]
    add_(P,T,col,np.array(flow,float))
def limb(pts,r): p,_=spl(pts,40);sweep(p,np.interp(np.linspace(0,1,40),np.linspace(0,1,len(r)),r),16,ref=(0,0,1))
paw=[]
limb([[.30,c0-2.45,zf+.75],[.62,c0-2.38,zf+.92],[.90,c0-2.18,zf+.90],[1.02,c0-2.14,zf+.86]],[.24,.16,.095,.085]);paw.append(([1.02,c0-2.14,zf+.86],[.9,.3,-.2]))
limb([[.05,c0-2.75,zf+.75],[.40,c0-3.08,zf+.88],[.55,c0-3.40,zf+.82],[.66,c0-3.50,zf+.86]],[.25,.16,.10,.09]);paw.append(([.66,c0-3.50,zf+.86],[.8,-.5,.1]))
for c,d in paw:
    d=unit(np.array(d,float));a=unit(np.cross(d,[0,0,1]));c=np.array(c)
    for i in(-1.5,-.5,.5,1.5):
        tip=c+d*.16+a*i*.045;sweep(spl([c,c+d*.09+a*i*.035,tip],12)[0],np.linspace(.06,.032,12),8);ball(tip+d*.03,.017,np.array([.20,.14,.10]))
limb([[-1.40,c0-3.20,zf],[-1.62,c0-3.65,zf-.25],[-1.55,c0-4.10,zf-.35]],[.17,.13,.05])
hd=np.array([.66,c0-1.44,zf+.55]);fw=unit(np.array([.46,-.16,.21]));up=unit(np.array([0,1.,0])-fw*fw[1]);rt=unit(np.cross(fw,up))
ball(hd+fw*.05,.30,white,[rt*.98,up*.86,fw*1.28],flow=-fw)
for s in(-1,1):
    ec=hd+up*.195+rt*s*.225-fw*.12;ball(ec,.098,white,[rt*.95,up*1.05,fw*.42],flow=up,m=12);ball(ec+fw*.034+up*.004,.060,np.array([.46,.27,.20]),[rt*.9,up,fw*.3],m=10)
    dr=unit(fw*.70+up*.36+rt*s*.62);qa=np.vstack([m_[0] for m_ in meshes])-hd;ra=np.linalg.norm(qa,axis=1);ey=hd+dr*(ra[(qa@dr)/(ra+1e-9)>.985].max()-.006)   # set into the surface of the head, wherever that is
    ball(ey-dr*.012,.062,np.array([.30,.20,.13]),m=12);ball(ey,.054,np.array([.035,.018,.008]),m=12);ball(ey+dr*.046+up*.022,.011,np.array([.9,.9,.9]),m=6)
    for j in range(6):
        o=hd+fw*.60+rt*s*.10-up*.05;e=o+rt*s*(.28+.02*j)+up*(.10-.045*j)+fw*.02*j;sweep(spl([o,(o+e)/2+up*.015,e],10)[0],np.linspace(.0026,.0006,10),5,np.array([.85,.82,.74]))
ball(path[-1]+fw*.008,.052,np.array([.10,.055,.045]),m=10)
for s in(-1,1): ball(path[-1]+fw*.045+rt*s*.022-up*.008,.012,np.array([.02,.008,.006]),m=8)
sweep(spl([path[-1]-up*.075,path[-8]-up*.10+rt*.13,path[-20]-up*.07+rt*.22],14)[0],np.full(14,.008),6,np.array([.14,.07,.055]))
sweep(spl([path[-1]-up*.075,path[-8]-up*.10-rt*.13,path[-20]-up*.07-rt*.22],14)[0],np.full(14,.008),6,np.array([.14,.07,.055]))
Ps=[];Ts=[];Ns=[];Cs=[];off=0
for P,T,n,c,fl in meshes: Ps.append(P);Ts.append(T+off);Ns.append(n);Cs.append(c);off+=len(P)
# hairs, lying along the body
rf=np.random.default_rng(5)
for m_ in meshes:   # the coat is never one flat white
    P_,c_=m_[0],m_[3]
    if c_[0,0]>.55 and c_[0,1]>.45: c_*=(1+.07*np.sin(P_[:,0]*23+3*np.sin(P_[:,1]*17))*np.sin(P_[:,2]*29+P_[:,1]*13)+rf.normal(0,.045,len(P_))-.06*np.clip((clav[1]-2.6-P_[:,1])/.8,0,1))[:,None]
Cs=[m_[3] for m_ in meshes]
furred=[m_ for m_ in meshes if m_[3][0,0]>.5 and m_[3][0,1]>.4]
tri=[(m_,m_[1]) for m_ in furred];areas=[np.linalg.norm(np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]),axis=1) for (P,T,n,c,fl),_ in tri];tot=sum(a.sum() for a in areas)
for ((P,T,n,c,fl),_),a in zip(tri,areas):
    k=int(48000*a.sum()/tot)
    if k<1: continue
    i=rf.choice(len(T),k,p=a/a.sum());bb=rf.dirichlet([1,1,1],k);root=(P[T[i]]*bb[...,None]).sum(1);nn=unit((n[T[i]]*bb[...,None]).sum(1));flow=(fl[T[i]]*bb[...,None]).sum(1)
    flow=unit(flow-nn*(flow*nn).sum(1,keepdims=True)+rf.normal(0,.18,(k,3)));side_=unit(np.cross(nn,flow));ln=rf.uniform(.035,.080,(k,1))
    tip=root+flow*ln+nn*ln*.28;Q=np.stack([root+side_*.006,root-side_*.006,tip],1).reshape(-1,3);Ps.append(Q);Ts.append(np.arange(3*k).reshape(k,3)+off);Ns.append(np.repeat(nn,3,0));Cs.append(np.repeat(white*rf.uniform(.74,1.22,(k,1)),3,0));off+=3*k
P=np.vstack(Ps);T=np.vstack(Ts);n=np.vstack(Ns);col=np.vstack(Cs)
JJ=np.tile([JI['spine01'],0,0,0],(len(P),1));WW=np.tile([1.,0,0,0],(len(P),1));G.mesh('fig_ermine',W2(P),T,n,None,JJ,WW,col=col,mat=mFur,skin=0);print('ermine',len(P))
# ---- black beads: one string close round the throat, one falling to her waist
def bead(c,r=.052):
    u=np.linspace(0,np.pi,9);v=np.linspace(0,2*np.pi,13);U,Vv=np.meshgrid(u,v,indexing='ij');X=np.stack([np.sin(U)*np.cos(Vv),np.cos(U),np.sin(U)*np.sin(Vv)],-1).reshape(-1,3);return c+X*r,grid(X,8,12),X
def string(pts,h,name,r=.052):
    p,_=spl(pts,300)
    for _ in range(3): p,_n=onto(p,np.full(len(p),h))
    for _ in range(4): p[1:-1]=.5*p[1:-1]+.25*(p[2:]+p[:-2])
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];Ps=[];Ts=[];Ns=[];o=0
    for s_ in np.arange(0,d[-1],r*2.05):
        c=np.array([np.interp(s_,d,p[:,k]) for k in range(3)]);X,T,N=bead(c,r);Ps.append(X);Ts.append(T+o);Ns.append(N);o+=len(X)
    P=np.vstack(Ps);JJ,WW=wn(P,8);D_=np.zeros((len(P),len(order)));np.add.at(D_,(np.arange(len(P))[:,None],JJ),WW);arm_=[JI[b] for b in order if b.startswith(('upperarm','shoulder','clavicle'))];D_[:,JI['spine01']]+=D_[:,arm_].sum(1);D_[:,arm_]=0;JJ,WW=top4(D_)
    G.mesh(name,W2(P),np.vstack(Ts),np.vstack(Ns),None,JJ,WW,mat=mBead,skin=0)
string([[-.62,c0+.42,-.1],[-.55,c0+.12,.5],[-.28,c0-.16,.9],[0,c0-.26,1.0],[.28,c0-.16,.9],[.55,c0+.12,.5],[.62,c0+.42,-.1]],.06,'fig_beads_a')
string([[-.62,c0+.45,-.1],[-.66,c0-.1,.6],[-.62,c0-.8,1.0],[-.42,c0-1.7,1.3],[-.15,c0-2.4,1.4],[.05,c0-2.55,1.4],[.20,c0-1.8,1.3],[.52,c0-.7,1.0],[.66,c0-.05,.6],[.62,c0+.45,-.1]],.075,'fig_beads_b')
# where her hands go: metres, measured from the upper spine
s1=W2(jp(B['spine01']['head'])[None])[0]
for nm_,p_ in(('R',[-.62,c0-2.20,zf+.62]),('L',[.55,c0-3.30,zf+.30])): print('hold',nm_,np.round(W2(np.array(p_)[None])[0]-s1,3))
