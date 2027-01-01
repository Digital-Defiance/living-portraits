import sys;sys.path.insert(0,'src')
from fit import *
from scipy.optimize import least_squares
from scipy.interpolate import RBFInterpolator
c=np.load('build/cor.npz');ci,cb,ok=c['ci'],c['cb'],c['ok'].copy()
LM=np.load('build/mona_lm.npy');
import mediapipe as mp
ok[468:]=False
OV=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
FE=[33,7,163,144,145,153,154,155,133,173,157,158,159,160,161,246,263,249,390,373,374,380,381,382,362,398,384,385,386,387,388,466]
LIP=[61,146,91,181,84,17,314,405,321,375,291,185,40,39,37,0,267,269,270,409,78,95,88,178,87,14,317,402,318,324,308,191,80,81,82,13,312,311,310,415]
W=np.ones(478);W[OV]=.35;W[FE]=2.;W[LIP]=1.6
for i in [127,234,93,132,58,162,21]: W[i]=.12    # far contour slides
idx=np.where(ok)[0];w=W[idx]
P2=LM[idx][:,:2]
def pts(X): return (X[ci[idx]]*cb[idx][...,None]).sum(1)
S0=pts(V0)
# a second likeness from another angle (SECOND=name, landmarks in build/<name>_lm.npy; NaN = ignore) pins down depth
TWO=os.environ.get('SECOND');VW=float(os.environ.get('SECOND_W','.6'))
if TWO:
    Q2=np.load(f'build/{TWO}_lm.npy')[idx][:,:2];seen=np.isfinite(Q2).all(1);Q2=np.nan_to_num(Q2)
    wv=w.copy();wv[np.isin(idx,OV)]=.1        # the outline of a turned face slides over the head, and hair or beard hides it
    near_=np.argsort(np.linalg.norm(S0[:,None,:2]-S0[None,:,:2],axis=2),1)[:,:9];wv[np.abs(S0[:,2]-np.median(S0[near_,2],1))>.5]=0   # landmarks that fell between the lips
# targets
names=[]
def tg(n):
    a,b=n.rsplit('/',1)
    if b.startswith('l-'): return target(n)+target(a+'/r-'+b[2:])
    return target(n)
base={'head':'fat horiz vert depth oval round square triangular invertedtriangular rectangular diamond age'.split(),'eyes':[''],'mouth':[''],'nose':[''],'chin':[''],'forehead':[''],'cheek':[''],'eyebrows':['']}
for d in base:
    for p in sorted(glob.glob(D+f'targets/{d}/*.target')):
        b=os.path.basename(p)[:-7]
        if b.startswith('r-') or 'trans-in' in b and d in('head','mouth','nose') or 'trans-out' in b and d in('head','mouth','nose'): continue
        if 'cleft' in b or 'laugh' in b or 'epicanthus' in b or 'bag' in b or 'back-scale' in b or 'angle-' in b and d=='head' or d=='head' and 'trans' in b or 'nubian' in b: continue
        if not any(k in b for k in base[d]): continue
        if b in(('head-age-incr','chin-prognathism-incr','mouth-trans-backward','mouth-scale-depth-decr') if TWO else ('nose-trans-forward','nose-scale-depth-incr','nose-hump-incr','nose-greek-incr','head-age-incr','chin-prognathism-incr')) or b in os.environ.get('SKIP','').split(','): continue
        names.append(d+'/'+b)
names+=['expression/units/caucasian/mouth-corner-puller','expression/units/caucasian/mouth-retraction','expression/units/caucasian/mouth-compression','expression/units/caucasian/eye-left-slit','expression/units/caucasian/mouth-elevation']
G=[]
for n in names:
    if 'left' in n: G.append(target(n)+target(n.replace('left','right')))
    else: G.append(tg(n))
G=np.array(G);A=np.array([pts(g) for g in G])   # K,M,3
print(len(names),'targets')
def cam(p):
    return cv2.Rodrigues(np.array([p[0],0,0.]))[0]@cv2.Rodrigues(np.array([0,p[1],0.]))[0],cv2.Rodrigues(np.array([0,0,p[2]]))[0]
def proj(p,X):
    a,b=cam(p);R=b@a;Q=(X-C)@R.T;d=1/(1-Q[:,2]*p[6]) # mild perspective
    return np.stack([p[4]+Q[:,0]*p[3]*d,p[5]-Q[:,1]*p[3]*d],1),R,d
C=S0.mean(0)
# prior: soft, full, youthful oval face
x0=np.zeros(len(names))
for k,vv in {'head/head-fat-incr':.45,'head/head-age-decr':.35,'head/head-oval':.3,'cheek/l-cheek-volume-incr':.35,'expression/units/caucasian/mouth-corner-puller':.22}.items(): x0[names.index(k)]=vv
# skull control points stay human: 3D anchors
sk=np.array([v for v in bv if V0[v,1]>S0[:,1].min()-.3 and (V0[v,1]>S0[:,1].max()+(.05 if not os.environ.get('SKULL') else -.12) or V0[v,2]<S0[:,2].min()-.05)])[::9]
SA=G[:,sk].reshape(len(G),-1).T*float(os.environ.get('SKULL','22'))
p=np.array([0.0,-.3,0,280.,P2[:,0].mean(),P2[:,1].mean(),0.02]);x=x0.copy()
reg=float(sys.argv[1]) if len(sys.argv)>1 else 9.
if TWO:
    cam2=lambda p0,X,w2:least_squares(lambda q:((proj(np.r_[q,0.02],X)[0]-Q2)*w2[:,None]).ravel(),p0[:6],loss='huber',f_scale=3)
    def facing(X,p):   # 0..1: how squarely each landmark's surface faces the second view
        R=proj(p,X)[1];n=(vnormals(V0,T)[ci[idx]]*cb[idx][...,None]).sum(1)@R.T;return np.clip(n[:,2]/np.linalg.norm(n,axis=1)*2+.35,0,1)
    SM=float(os.environ.get('SM','1'));ZD0=float(os.environ.get('ZD','.8'));w2=wv*seen;k_=np.ptp(Q2[seen][:,1])/np.ptp(P2[seen][:,1])
    tries=[cam2(np.array([0.,y,0,p[3]*k_,*Q2[seen].mean(0)]),S0,w2) for y in(-.5,.5)];p2=np.r_[min(tries,key=lambda r:r.cost).x,.02]
    # its painted outline, if traced (ref/<name>_outline.json): 'edge' = far side of the face, 'jump' = nose against the cheek behind it
    OL=f'ref/{TWO}_outline.json';OL=json.load(open(OL)) if os.path.exists(OL) else {};OP=np.array([[*q,k=='jump'] for k in OL for q in OL[k]],float).reshape(-1,3);OW=float(os.environ.get('OUTLINE_W','1'))
    def outline(Vb,p):   # for each traced point: the mesh triangle on that outline, and how far (px, along x) it has to go
        if not len(OP): return np.zeros((0,3),int),np.zeros((0,3)),np.zeros(0)
        xy,R,d=proj(p,Vb);o=OP[:,:2].min(0)-60;S=3;wh=((np.ptp(OP[:,:2],0)+120)*S).astype(int);Z,I,B=raster(np.c_[(xy-o)*S,((Vb-C)@R.T)[:,2]],T,*map(int,wh));t_=[];b_=[];e_=[]
        for x,y,jump in OP:
            k=int((y-o[1])*S);c_=int((x-o[0])*S)
            if jump: a=c_-25*S;dz=Z[k,a:c_+25*S];j=a+int((dz[:-4]-dz[4:]).argmax())+1
            else: j=int(np.where(I[k]>=0)[0].max())
            t_.append(T[I[k,j]]);b_.append(B[k,j]);e_.append(x-(j/S+o[0]))
        return np.array(t_),np.array(b_),np.array(e_)
    EX=[i for i,n in enumerate(names) if n.startswith('expression/')];ex=np.zeros(len(EX))   # the expression may differ between the two
for it in range(25):
    X=S0+np.tensordot(x,A,1)
    r=least_squares(lambda q:((proj(np.r_[q,0.02],X)[0]-P2)*w[:,None]).ravel(),p[:6],loss='huber',f_scale=6);p=np.r_[r.x,.02]
    y0,R,d=proj(p,X);s=p[3]*d
    J=np.stack([np.stack([(a@R.T)[:,0]*s,-(a@R.T)[:,1]*s],1) for a in A])  # K,M,2
    q0=y0-np.tensordot(x,J,1)
    AA=(J*w[None,:,None]).reshape(len(A),-1).T;bb=((P2-q0)*w[:,None]).ravel()
    if not TWO: x=lsq_linear(np.vstack([AA,reg*np.eye(len(A)),SA]),np.r_[bb,reg*x0,SA@x0],bounds=(0,.8)).x;continue
    Xb=X+np.tensordot(ex,A[EX],1);w2=wv*seen*facing(Xb,p2);p2=np.r_[cam2(p2,Xb,w2).x,.02];yb,Rb,db=proj(p2,Xb);sb=p2[3]*db
    Jb=np.stack([np.stack([(a@Rb.T)[:,0]*sb,-(a@Rb.T)[:,1]*sb],1) for a in A]);qb=yb-np.tensordot(x,Jb,1)-np.tensordot(ex,Jb[EX],1)
    k2=(w2*VW*p[3]/p2[3]);e_=np.linalg.norm(Q2-yb,axis=1)*p[3]/p2[3];k2=k2*np.sqrt(np.minimum(1,18/np.maximum(e_,1e-6)))   # same units as the first view; outliers softened
    Ab=(Jb*k2[None,:,None]).reshape(len(A),-1).T;Bb=((Q2-qb)*k2[:,None]).ravel();ne=len(EX);O=lambda a:np.zeros((a,ne))
    to,bo,eo=outline(V0+np.tensordot(x,G,1)+np.tensordot(ex,G[EX],1),p2);ko=OW*VW*p[3]/p2[3];Ao=((G[:,to]*bo[...,None]).sum(2)@Rb[0]*p2[3]*ko).T if len(eo) else np.zeros((0,len(A)));Bo=eo*ko+Ao@x+Ao[:,EX]@ex
    M=np.vstack([np.c_[Ao,Ao[:,EX]],np.c_[AA,O(len(AA))],np.c_[Ab,Ab[:,EX]],np.c_[reg*np.eye(len(A)),O(len(A))],np.c_[SA,O(len(SA))],np.c_[np.zeros((ne,len(A))),reg*np.eye(ne)]])
    sol=lsq_linear(M,np.r_[Bo,bb,Bb,reg*x0,SA@x0,np.zeros(ne)],bounds=(np.r_[np.zeros(len(A)),-.4*np.ones(ne)],np.r_[.8*np.ones(len(A)),.4*np.ones(ne)])).x;x,ex=sol[:len(A)],sol[len(A):]
X=S0+np.tensordot(x,A,1);e=np.linalg.norm(proj(p,X)[0]-P2,axis=1)
print('pose deg',np.degrees(p[:3]),p[3:],'err px',np.median(e),e.max())
for i in np.argsort(-x)[:28]: print(names[i],round(x[i],2),end='; ')
V=V0+np.tensordot(x,G,1)
# residual: symmetric smooth deformation in head frame xy
Vfit=V
for rep in range(4 if TWO else 1):   # two views pull against each other, so settle them in a few passes
    y0,R,d=proj(p,X);res=P2-y0
    dx3=np.stack([res[:,0]/p[3],-res[:,1]/p[3],0*res[:,0]],1)@R
    use=w>.3
    if TWO:   # where both views see a point, move it in depth too: a damped triangulation
        Xe=X+np.tensordot(ex,A[EX],1);w2=wv*seen*facing(Xe,p2);p2=np.r_[cam2(p2,Xe,w2).x,.02];yb,Rb,db=proj(p2,Xe);rb2=Q2-yb
        print('second view: pose deg',np.degrees(p2[:3]),p2[3:],'err px',np.median(np.linalg.norm(rb2,axis=1)[w2>.3]))
        ZD=np.full(478,ZD0);ZD[FE+LIP+[2,97,326,98,327,164,0,18,200,199,57,287,43,273,61,291]]=3.;dz=lambda R_:np.stack([R_[0],-R_[1]])
        for i in range(len(idx)):
            a=min(w[i],1.);b_=min(w2[i],1.)*VW;M=np.vstack([dz(R)*a,dz(Rb)*b_,np.diag([.05,.05,ZD[idx[i]]])]);dx3[i]=np.linalg.lstsq(M,np.r_[res[i]/p[3]*a,np.clip(rb2[i]/p2[3],-.12,.12)*b_,0,0,0],rcond=None)[0]
    Xu,Du=X[use],dx3[use]
    if TWO and len(OP):   # the nose edge moves mostly in depth, which the front view cannot see; the far cheek moves straight in
        to,bo,eo=outline(V+np.tensordot(ex,G[EX],1),p2);iv=np.where(OP[:,2:]>0,[.15,.15,1.],[1.,1.,1.])*Rb[0];Du=np.vstack([Du,iv/(iv@Rb[0])[:,None]*np.clip(eo/p2[3],-.15,.15)[:,None]]);Xu=np.vstack([Xu,(V[to]*bo[...,None]).sum(1)])
        u_=np.unique(np.round(Xu,3),axis=0,return_index=True)[1];Xu,Du=Xu[u_],Du[u_]
    Pm=np.vstack([Xu,Xu*[-1,1,1]]);Dm=np.vstack([Du,Du*[-1,1,1]]);Dm[:,2]*=(1. if TWO else .3)
    hv=bv[V[bv][:,1]>X[:,1].min()-.6]
    anc=np.array([v for v in V[hv] if v[2]<X[:,2].min()-.2 or v[1]<X[:,1].min()-.35])[::6]
    anc=V[sk]
    rb=RBFInterpolator(np.vstack([Pm,anc]),np.vstack([Dm,0*anc]),kernel='thin_plate_spline',smoothing=SM if TWO else .02,neighbors=120)
    allv=np.where((V[:,1]>X[:,1].min()-.6))[0]
    V2=V.copy();dd=rb(V[allv]);q=V[allv]
    fade=lambda a,b,t:np.clip((t-a)/(b-a),0,1)
    m=fade(X[:,2].min()-.1,X[:,2].min()+.35,q[:,2])*fade(X[:,1].min()-.25,X[:,1].min(),q[:,1])*(1-fade(X[:,1].max(),X[:,1].max()+.45,q[:,1]))
    D3=np.zeros_like(V);D3[allv]=dd*m[:,None]*.8
    import scipy.sparse as sp
    e=np.unique(np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1),axis=0);Ad=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(len(V),)*2).tocsr()
    dg=np.maximum(np.asarray(Ad.sum(1)).ravel(),1)[:,None]
    for _ in range(14): D3=.5*D3+.5*(Ad@D3)/dg
    V2=V+D3
    if rep<3 and TWO: V=V2;X=pts(V)
if TWO:   # hair hides the sides of the face in both paintings, so the landmarks there are guesses; the far cheek of the turned view says the lower cheeks are leaner
    q=V2-C;s5=lambda a,b,t:(lambda k:k*k*(3-2*k))(np.clip((t-a)/(b-a),0,1));V2[:,0]-=np.sign(q[:,0])*.055*np.exp(-((q[:,1]+.34)/.30)**2)*s5(.22,.52,np.abs(q[:,0]))*s5(-1.15,-.65,q[:,2])*(np.asarray(Ad.sum(1)).ravel()>0)
if os.environ.get('WHO')=='vincent': V2=V2+.95*(target('cheek/l-cheek-volume-decr')+target('cheek/r-cheek-volume-decr'))+.35*(target('cheek/l-cheek-bones-incr')+target('cheek/r-cheek-bones-incr'))   # the hollow cheeks he painted
if os.environ.get('WHO')=='lisa': V2=V2+.55*(target('cheek/l-cheek-volume-incr')+target('cheek/r-cheek-volume-incr'))   # Leonardo's softer, rounder jaw
if os.environ.get('WHO')=='pearl': V2=V2+.15*(target('cheek/l-cheek-volume-decr')+target('cheek/r-cheek-volume-decr'))+.45*target('head/head-fat-decr')   # a slimmer oval
V=Vfit;Vproj=V2.copy()
WHO=os.environ.get('WHO','lisa')
if WHO=='lisa': V2+=.17*(target('expression/units/caucasian/mouth-corner-puller'))+.05*target('mouth/mouth-angles-up')
V2+=.35*target('neck/neck-scale-vert-decr')+.25*target('nose/nose-trans-backward')
# relax upper-lip/philtrum bumps
um=(np.abs(V2[:,0])<.42)&(V2[:,2]>X[:,2].max()-.75)
lipmid=pts(V2)[[list(idx).index(i) for i in (13,14)]].mean(0);nb=pts(V2)[list(idx).index(2)]
r=np.exp(-((V2[:,1]-(lipmid[1]*.35+nb[1]*.65))/.09)**4)*um*(V2[:,1]>lipmid[1]+.03)*(np.asarray(Ad.sum(1)).ravel()>0)
for _ in range(6): V2=V2+(r[:,None]*.5)*((Ad@V2)/dg-V2)
e2=np.linalg.norm(proj(p,pts(V2))[0]-P2,axis=1);print('\nafter residual',np.median(e2),np.abs(V2-V).max())
print(np.abs(V2-Vproj)[bv].max());np.savez('build/fit.npz',V=V2,Vproj=Vproj,p=p,C=C,**(dict(p2=p2,ex=ex,exd=np.tensordot(ex,G[EX],1)) if TWO else {}))

im,*_=render(V2);im2,*_=render(V2,np.radians(75))
mona=cv2.imread('ref/mona_full.jpg');E,evt,ef,eft=eyes_fit(Vproj);A2=np.vstack([Vproj,E]);TT=np.vstack([T,tris(ef)+len(V2)])
xy,R,d=proj(p,A2);z=((A2-C)@R.T)[:,2];o0=np.array([440,300]);PP=np.c_[xy-o0,z*100]
Z,I,B=raster(PP,TT,900,900);N=vnormals(A2,TT)@R.T;m=I>=0;n=(N[TT[I[m]]]*B[m][...,None]).sum(1)
L=np.array([-.45,.6,.7]);L/=np.linalg.norm(L);r3=np.full((900,900,3),60.);col=np.where((I[m]>=len(T))[:,None],[230,230,230],[150,185,225.]);r3[m]=col*(.3+.75*np.clip(n@L,0,1))[:,None]
mm=mona[300:1200,440:1340]
cv2.imwrite('build/f.png',np.hstack([im,im2,r3.astype(np.uint8)]));cv2.imwrite('build/g.png',np.hstack([mm,(mm*.5+r3*.5).astype(np.uint8)]))
