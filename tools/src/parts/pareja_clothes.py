exec(open('src/parts/posed.py').read(),globals())
# ---------- a worn three-piece suit
waist=jp(B['spine03']['head'])[1]+.25;hipy=jp(B['upperleg01.L']['head'])[1];yA=sh[1]-1.15;print('waist',waist,'hip',hipy,'armpit',yA,'floor',floor)
arm_=[JI[b] for b in order if b.startswith(('upperarm','lowerarm','wrist','finger'))];bodyc=np.array([i for i in bv if i<13380])
def shell(cond,lv,off,it,keep=lambda v:0*v[:,1]):
    ids,Q,F=region(cond);v,q,_,_=subdiv(V[ids],Q,None,lv);T=np.vstack([q[:,[0,1,2]],q[:,[0,2,3]]]);A=adj(T,len(v));n=vnormals(v,T);o=off(v) if callable(off) else off;v2=v+n*np.reshape(o,(-1,1) if np.ndim(o) else ());k=1-keep(v)
    for _ in range(it): v2=v2+(A@v2-v2)*(.55*k)[:,None]
    d=((v2-v)*n).sum(1);v2+=n*np.clip(np.reshape(o,-1)*.55-d,0,1)[:,None];return v2,T,A
def put(name,P,T,uv,mat,k=6):
    n=vnormals(P,T);JJ,WW=wn(P,k);G.mesh('fig_'+name,W2(P),T,n,uv,JJ,WW,mat=mat,skin=0);print(name,len(P));return n
def guv(P,s=.33): return np.c_[np.arctan2(P[:,0],P[:,2])*1.3*s*1.6,P[:,1]*s]
tors=lambda q:V[q][:,1].max()>waist-1.3 and np.abs(V[q][:,0]).max()<sh[0]+.9 and neck_s(V[q]).min()<.5 and armW(q).min()<.75
edgek=lambda v:np.exp(np.minimum(neck_s(v),0)/.25)
# waistcoat
yv=waist+1.55
v,T,A=shell(lambda q:V[q][:,1].max()>waist-2.0 and np.abs(V[q][:,0]).max()<sh[0]+.9 and neck_s(V[q]).min()<.5 and Wf[q][:,arm_].sum(1).min()<.75 and V[q][:,2].mean()>-.5,2,.17,40,edgek);f_=np.sin(v[:,1]*5+np.abs(v[:,0])*3)*.5+np.sin(v[:,1]*9-np.abs(v[:,0])*6)*.3;v+=vnormals(v,T)*(f_*.018*np.clip(1-(v[:,1]-waist)/2,0,1))[:,None]
ax=np.abs(v[:,0]);s=np.maximum.reduce([neck_s(v)-.02,(waist-.95+ax*.25)-v[:,1]]);P,T,_=clip(v,T,[np.zeros((len(v),1))],s);put('vest',P,T,guv(P),mVest);vt_=cKDTree(P[:,:2]*[1,1]);vP=P
def knob(c,d,r):
    a=np.linspace(0,2*np.pi,21);pr=[(0,.45),(.55,.5),(.9,.4),(1,.15),(1,-.3)];d=d/np.linalg.norm(d);x=np.cross([0,1,0],d);x/=np.linalg.norm(x);y=np.cross(d,x);X=np.array([c+r*(q*(np.cos(t)*x+np.sin(t)*y)+h*d*.5) for q,h in pr for t in a]);idx=np.arange(len(X)).reshape(5,21);return X,np.vstack([np.c_[idx[:-1,:-1].ravel(),idx[1:,:-1].ravel(),idx[1:,1:].ravel()],np.c_[idx[:-1,:-1].ravel(),idx[1:,1:].ravel(),idx[:-1,1:].ravel()]])
def front(cloud,x,y): 
    m=(np.abs(cloud[:,0]-x)<.10)&(np.abs(cloud[:,1]-y)<.10)&(cloud[:,2]>0);return np.array([x,y,cloud[m][:,2].max() if m.any() else .9])
# coat: shoulders from the body, the rest as a hanging surface
def aw_(X): i,w=near(X,6);return (Wf[i][:,:,arm_].sum(2)*w).sum(1)
v,T,A=shell(tors,2,lambda v:.30-.16*edgek(v)-.10*np.clip(aw_(v)/.6,0,1),70,edgek);cs_=v.copy();op=lambda y:np.interp(y,[hipy-.9,hipy,waist-.2,waist+.2],[.55,.30,.02,0])
ax=np.abs(v[:,0]);awv=aw_(v)
for _ in range(10): awv=A@awv
v=v-vnormals(v,T)*(.05*ss_(.34,.50,awv))[:,None]   # the armhole edge turns in to meet the sleeve
s=np.maximum.reduce([awv-.50,neck_s(v)-.04,(yA-.05)-v[:,1],np.where(v[:,2]>.1,op(v[:,1])-ax,-1)]);P,T,_=clip(v,T,[np.zeros((len(v),1))],s);put('coat_top',P,T,guv(P),mCoat)
NA,NY=200,90;yb=hipy-.72;cl=np.vstack([cs_[cs_[:,1]>waist-.9]]);lg=V[bodyc];lg=lg[(lg[:,1]<waist+.2)&(lg[:,1]>yb-.6)&(np.abs(lg[:,0])<2.1)];am=armW(bodyc)[None] if 0 else None
lw_=Wf[bodyc][:,[JI[b] for b in order if b.startswith(('upperarm','lowerarm','wrist','finger'))]].sum(1);lg=V[bodyc][(V[bodyc][:,1]<waist+.2)&(V[bodyc][:,1]>yb-.6)&(lw_<.2)]
ang=np.linspace(-np.pi,np.pi,NA+1);ys=np.linspace(yA+.02,yb,NY+1);R=np.zeros((NY+1,NA+1))
ca=np.arctan2(cl[:,0],cl[:,2]);cr=np.hypot(cl[:,0],cl[:,2]);la=np.arctan2(lg[:,0],lg[:,2]);lr=np.hypot(lg[:,0],lg[:,2])
for j,y in enumerate(ys):
    w0=np.exp(-((cl[:,1]-y)/.10)**2) if y>waist-.5 else None;m2=np.abs(lg[:,1]-y)<.35;t_=np.clip((waist-.05-y)/.6,0,1)
    for i,a in enumerate(ang):
        r1=r2=0
        if w0 is not None: d=np.angle(np.exp(1j*(ca-a)));w=w0*np.exp(-(d/.07)**2)+1e-12;r1=(cr*w).sum()/w.sum()
        if t_>0 and m2.any(): d=np.angle(np.exp(1j*(la[m2]-a)));q=lr[m2]*np.cos(np.clip(d*1.1,-1.55,1.55));r2=q.max()+.24
        R[j,i]=r1*(1-t_)+r2*t_ if w0 is not None else r2
R=np.maximum.accumulate(np.where(ys[:,None]<waist-.1,R,0),0)*(ys[:,None]<waist-.1)+np.where(ys[:,None]<waist-.1,0,R)
for j in range(1,NY+1):
    R[j]=np.maximum(R[j],R[j-1]-.011-.25*(1-ss_(.15,.75,np.cos(ang))))
R=np.c_[gf(np.pad(R[:,:-1],((0,0),(30,30)),mode='wrap'),(2.2,3),mode='nearest')[:,30:-30],np.zeros(NY+1)];R[:,-1]=R[:,0];hang=np.clip((waist-ys)/(waist-yb),0,1)[:,None];R+=hang*.10+hang*.045*np.sin(ang*5+1)[None]+.02*np.sin(ang*9+ys[:,None]*1.5)
NC=168;P=[];uv=[]
for j,y in enumerate(ys):
    r0=np.interp(0,ang,R[j]);ao=np.arcsin(np.clip(op(y)/r0,0,.95))
    for i in range(NC+1): a=ao+(2*np.pi-2*ao)*i/NC;a2=(a+np.pi)%(2*np.pi)-np.pi;r=np.interp(a2,ang,R[j]);edge_=min(i,NC-i)/NC;P.append([np.sin(a)*r,y,np.cos(a)*r+.03*np.exp(-edge_/.02)]);uv.append([a*.7,y*.33])
P=np.array(P);idx=np.arange(len(P)).reshape(NY+1,NC+1);T=np.vstack([np.c_[idx[:-1,:-1].ravel(),idx[1:,:-1].ravel(),idx[1:,1:].ravel()],np.c_[idx[:-1,:-1].ravel(),idx[1:,1:].ravel(),idx[:-1,1:].ravel()]])
nn_=vnormals(P,T)
if (nn_*P*[1,0,1]).sum(1).mean()<0: T=T[:,::-1]
# weights: torso bones above the waist, then hanging from the hips with a little of each thigh
JJ,WW=wn(P,6);D_=np.zeros((len(P),len(order)));np.add.at(D_,(np.arange(len(P))[:,None],JJ),WW);tl_=np.clip((waist-P[:,1])/1.0,0,1);tg_=np.clip((hipy+.3-P[:,1])/1.9,0,1)*.62;H=np.zeros_like(D_);sd=.5+.5*np.tanh(P[:,0]*1.6);fz=np.ones(len(P));H[:,JI['root']]=1-tg_;H[:,JI['upperleg01.L']]=tg_*sd;H[:,JI['upperleg01.R']]=tg_*(1-sd)
D_[:,JI['spine03']]+=D_[:,arm_].sum(1);D_[:,arm_]=0;JJ,WW=top4(D_*(1-tl_)[:,None]+H*tl_[:,None]);G.mesh('fig_coat',W2(P),T,vnormals(P,T),np.array(uv),JJ,WW,mat=mCoat,skin=0);coatP=np.vstack([P,cs_])
X=[];T_=[]
for y in np.linspace(clav[1]-.75,waist-.15,17): a_,b_=knob(front(coatP,.0,y)+[.07,0,.012],np.array([0,.05,1.]),.040);T_.append(b_+sum(map(len,X)));X.append(a_)
P=np.vstack(X);put('buttons',P,np.vstack(T_),None,mBtn)
# ---- the sleeve cap: a short stiff wing round the top of his right arm, as painted
si=1;sg=-1;a0=sh*[sg,1,1];e0=el[si]
ids,Q,F=region(lambda q:(V[q][:,0]*sg).min()>.8 and armW(q).max()>.15 and neck_s(V[q]).min()<.3 and V[q][:,1].max()<sh[1]+1.3 and armT(V[q],si).max()<.1)
v,q,_,_=subdiv(V[ids],Q,None,2);T=np.vstack([q[:,[0,1,2]],q[:,[0,2,3]]]);A=adj(T,len(v));n=vnormals(v,T);tu=((v-a0)@(e0-a0))/((e0-a0)@(e0-a0));awv=aw_(v)
for _ in range(16): awv=A@awv;
for _ in range(10): tu=A@tu
inn=np.clip((awv-.34)/.30,0,1);v2=v+n*(.31+.05*np.clip(tu/.3,0,1)+.03*np.sin(np.pi*inn))[:,None]
for _ in range(26): v2+=(A@v2-v2)*.5
v2+=vnormals(v2,T)*(.05+.06*np.clip(tu/.3,0,1))[:,None]
P,T,_=clip(v2,T,[np.zeros((len(v2),1))],np.maximum(.34-awv,tu-.30));put('wing',P,T,guv(P),mCoat);wJ,wW=wn(P,6);wingS,wingN=stand(P,wJ,wW,vnormals(P,T))
# ---- the cloak, cut on the standing body: over the left shoulder and arm, and down the back
tJ,tW=wn(cs_,6);cs_n=vnormals(cs_,shell(tors,2,0.,0)[1]);csS,csN=stand(cs_,tJ,tW,cs_n)
keep_=(armSR<.3)&(bodyS[:,1]<clav[1]+.55);cl3=np.vstack([bodyS[keep_]+bodyNS[keep_]*.34,csS[csS[:,0]>-1.7]+csN[csS[:,0]>-1.7]*.05])
o_=np.array([.25,sh[1]-1.0,-.05]);NE,NL,NA=46,80,150;yb2=hipy-2.5;E_=np.linspace(1,0,NE+1)**1.0*np.radians(55);A0=lambda t:np.radians(np.interp(t,[0,.35,1],[24,33,30]));A1=lambda t:np.radians(np.interp(t,[0,.4,1],[226,246,236]))
rel_=cl3-o_;Rr=np.zeros((NE+NL+1,NA+1));dirs=np.zeros((NE+NL+1,NA+1,3));ylev=np.r_[np.full(NE+1,o_[1]),np.linspace(o_[1],yb2,NL+1)[1:]]
for j in range(NE+NL+1):
    t_=j/(NE+NL);a=A0(t_)+(A1(t_)-A0(t_))*np.linspace(0,1,NA+1);e=E_[j] if j<=NE else 0;d=np.c_[np.sin(a)*np.cos(e),np.full(NA+1,np.sin(e)),np.cos(a)*np.cos(e)];dirs[j]=d
    if j<NE: u_=rel_/np.linalg.norm(rel_,axis=1,keepdims=True);c=u_@d.T;q=np.where(c>np.cos(np.radians(9+17*(1-min(1,e/.55)) if e<.55 else 9)),rel_@d.T,0);Rr[j]=q.max(0)
    else:
        m=np.abs(cl3[:,1]-ylev[j])<.30;h=rel_[m][:,[0,2]];q=h@d[:,[0,2]].T;Rr[j]=q.max(0)
lo=slice(NE,None);Rr[lo]=np.maximum.accumulate(Rr[lo],0)                       # cloth falls straight from the widest point
Rr=gf(Rr,(4,4),mode='nearest');t_=np.arange(NE+NL+1)[:,None]/(NE+NL);s_=np.linspace(0,1,NA+1)[None];fall=ss_(.18,.85,t_)
fold=np.sin(s_*30+1.3*np.sin(s_*9)+t_*2.2)*.6+np.sin(s_*57-t_*3+1)*.3;fold=np.where(fold>0,fold,fold*.55)
Rr+=.05+fall*.22+fold*(.035+.17*fall)+.05*np.exp(-s_/.02)*(1-.4*t_)
P=dirs*Rr[...,None]+o_;P[:,:,1]+=(ylev-o_[1])[:,None];P[NE:,:,1]-=.10*np.sin(s_*5)*t_[NE:]
P=P.reshape(-1,3);T=grid(P,NE+NL,NA);A=adj(T,len(P))
for _ in range(3): P+=(A@P-P)*.35
if (vnormals(P,T)*(P-o_)*[1,0,1]).sum()<0: T=T[:,::-1]
ang_=np.degrees(np.arctan2(P[:,0]-o_[0],P[:,2]-o_[2]));aim=np.exp(-((ang_-88)/38)**2);ely=stand(el[0][None],*wn(el[0][None],4))[0][1]
dn=ss_(sh[1]-.9,ely,P[:,1]);wa=.88*aim*dn;lowr=ss_(ely+.5,ely-1.2,P[:,1]);hg=ss_(waist+.6,waist-1.4,P[:,1])*(1-wa)
D=weights(len(P),**{'spine01':(1-wa)*(1-hg),'root':hg,'upperarm02.L':wa*(1-lowr),'lowerarm02.L':wa*lowr});cS=P.copy();cNs=vnormals(P,T)
put_standing('cloak',P,T,np.c_[np.tile(np.linspace(0,1,NA+1),NE+NL+1)*2.2,np.repeat(np.arange(NE+NL+1)/(NE+NL),NA+1)*2.4],D,mCloak)
# ---- the falling collar, laid over coat, cloak and cap, with a narrow worked edge of lace
kc=(cS[:,1]>clav[1]-2.2);cloud=np.vstack([csS,cS[kc],wingS]);cnn=np.vstack([csN,cNs[kc],wingN]);cT=cKDTree(cloud)
_,u8=np.unique(np.floor(cloud/.07).astype(int),axis=0,return_index=True);cloud=cloud[u8];cnn=cnn[u8];cT=cKDTree(cloud)
def onto(X,h,lim=.75):    # height over the highest cloth underneath, looking along the smoothed normal
    d,i=cT.query(X,k=110);w=np.exp(-(d/.28)**2)+1e-9;w/=w.sum(1,keepdims=True);n=(cnn[i]*w[...,None]).sum(1);n/=np.linalg.norm(n,axis=1,keepdims=True);r_=cloud[i]-X[:,None];q=(r_*n[:,None]).sum(2);lat=np.sqrt(np.maximum((r_**2).sum(2)-q*q,0));m=(lat<.13)&(q<lim);top=np.where(m,q,-9).max(1);top=np.where(top<-8,(q*w).sum(1),top);return X+n*(h+top)[:,None],n
nk=(bodyS[:,1]>clav[1]-.3)&(bodyS[:,1]<clav[1]+1.5)&(armSL+armSR<.05);nkP=bodyS[nk];nc=np.array([0,0,nkP[(nkP[:,1]>clav[1]+.6)&(nkP[:,1]<clav[1]+1.0)][:,2].mean()])
NT,NW=420,34;qq=np.arange(NT+1)/NT;uu=np.arange(NW+1)/NW;P=np.zeros((NT+1,NW+1,3));ring=np.zeros((NT+1,3))
for j in range(NT+1):
    g0=np.radians(5+13*uu);a=g0+(2*np.pi-2*g0)*qq[j];aa=a[0];b_=np.cos(aa)*.5+.5;yr=clav[1]+.30*b_+.86*(1-b_);d=np.array([np.sin(aa),0,np.cos(aa)]);rel=nkP-nc;m=(np.abs(nkP[:,1]-yr)<.14);rr=(rel[m]@d).max()+.09;ring[j]=nc+d*rr+[0,yr,0]
    side=np.sin(a)**2;b2=np.cos(a)*.5+.5;reach=1.12+.50*side+.16*b2;r=rr+(reach-rr)*uu;P[j]=np.c_[np.sin(a)*r,yr+.06*np.sin(np.pi*np.minimum(uu*4,1))-(.34+.75*b2**2)*uu**1.25-.14*side*uu,np.cos(a)*r*(.94-.06*uu)+nc[2]*(1-uu)]
h=(.055+.05*np.sin(np.pi*np.minimum(1,uu*1.25))[None]+.020*np.sin(qq*61+2*np.sin(qq*17))[:,None]*uu[None]).reshape(-1);pin=ss_(.34,.04,uu)[None,:,None];T=grid(P,NT,NW);A=adj(T,(NT+1)*(NW+1));S0=P.copy()
for it in range(9):
    F_,nF=onto(P.reshape(-1,3),h);P=F_.reshape(P.shape)*(1-pin)+S0*pin
    if it<8:
        X=P.reshape(-1,3)
        for _ in range(6): X=X+(A@X-X)*.45
        P=X.reshape(P.shape)
from scipy.ndimage import grey_dilation
for it in range(3):       # bridge the steps beneath it: smooth, then lift in one soft swell wherever something would show through
    X=P.reshape(-1,3)
    for _ in range(60): X=X+(A@X-X)*.5*(1-pin*np.ones(P.shape)).reshape(-1,3)
    F_,nF=onto(X,h);df=((F_-X)*nF).sum(1).reshape(NT+1,NW+1);df=gf(grey_dilation(np.pad(df,((40,40),(0,0)),mode='edge'),(21,5)),(9,2.5),mode='nearest')[40:-40];nG=gf(nF.reshape(P.shape),(6,2,0),mode='nearest');P=X.reshape(P.shape)+nG*(df*(1-pin[...,0]))[...,None]
if (vnormals(P.reshape(-1,3),T)*nF).sum()<0: T=T[:,::-1]
def cw(P):
    lat=ss_(.35,1.5,np.abs(P[:,0]))*.45;top_=ss_(clav[1]+.15,clav[1]+.95,P[:,1])*np.exp(-(np.hypot(P[:,0],P[:,2]-nc[2])/.95)**6)*.45;return weights(len(P),**{'neck01':top_,'spine01':(1-top_)*(1-lat),'clavicle.L':(1-top_)*lat*(P[:,0]>0),'clavicle.R':(1-top_)*lat*(P[:,0]<=0)})
X=P.reshape(-1,3);arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,-1],axis=0),axis=1))];put_standing('collar',X,T,X[:,[0,1]]*.5,cw(X),mShirt)
# lace: a strip of scallops and eyelets cut out by a mask
H,Wd=256,4096;rl=np.random.default_rng(4);ns=34;cuts=np.cumsum(rl.uniform(.75,1.3,ns));cuts=np.r_[0,cuts/cuts[-1]]*Wd;xp=np.arange(Wd);k_=np.clip(np.searchsorted(cuts,xp,side='right')-1,0,ns-1);f=(xp-cuts[k_])/(cuts[k_+1]-cuts[k_]);dep=rl.uniform(.72,1.,ns)[k_];ske=rl.uniform(-.10,.10,ns)[k_];f2=np.clip(f+ske*np.sin(np.pi*f),0,1)
edge=(.36+.60*np.sin(np.pi*f2)**.62*dep);edge+=.030*np.abs(np.sin(np.pi*f2*7))-.02;V_=np.arange(H)[:,None]/H;ins=(edge[None]-V_)                # v=0 at the linen, 1 at the tips
cw_=(cuts[k_+1]-cuts[k_]);hole=np.zeros((H,Wd))
def spot(cx,cy,rx,ry): return np.hypot((f2[None]-cx)*cw_[None]/H/rx,(V_-cy*edge[None]/.9)/ry)
for cx,cy,r in((.5,.56,.105),(.27,.40,.065),(.73,.40,.065),(.5,.27,.060),(.36,.66,.042),(.64,.66,.042),(.12,.22,.045),(.88,.22,.045),(.5,.80,.045),(.31,.17,.04),(.69,.17,.04)): hole=np.maximum(hole,1.25-spot(cx,cy,r,r))
al=np.clip(ins*H/2+.5,0,1)*np.clip(1-(hole-.25)*9,0,1);thr=.5+.5*np.sin(xp*.55)[None]*np.sin(V_*H*.55);sh_=(.90+.10*thr)*(.80+.20*np.clip(ins*14,0,1))*(1-.22*np.clip(hole,0,.25)*4*.6);im=np.dstack([sh_*240,sh_*248,sh_*252,al*255]).astype(np.uint8);cv2.imwrite('build/t_lace.png',im,[cv2.IMWRITE_PNG_COMPRESSION,9])
mLace=G.mat(name='linen',pbrMetallicRoughness=dict(baseColorTexture=dict(index=G.tex('build/t_lace.png')),baseColorFactor=LINEN+[1],metallicFactor=0,roughnessFactor=.85),alphaMode='MASK',alphaCutoff=.5,doubleSided=True)
NL_=10;e_=P[:,-1]-P[:,-4];e_/=np.linalg.norm(e_,axis=1,keepdims=True);e_=gf(e_,(4,0),mode='nearest');lw=.36;Lp=P[:,-1][:,None]+e_[:,None]*(np.linspace(-.02,lw,NL_+1)[None,:,None]);X=Lp.reshape(-1,3);hl=np.tile(np.linspace(.085,.045,NL_+1),NT+1)
for it in range(4):
    Y,nn2=onto(X,hl);kk=np.tile(np.linspace(0,1,NL_+1)**.7,NT+1)[:,None];X=X*(1-kk)+Y*kk
X=gf(X.reshape(NT+1,NL_+1,3),(2.0,.8,0),mode='nearest');X[:,0]=P[:,-1];T=grid(X,NT,NL_);X=X.reshape(-1,3)
if (vnormals(X,T)*nn2).sum()<0: T=T[:,::-1]
put_standing('collar_lace',X,T,np.c_[np.repeat(arc/arc[-1],NL_+1),np.tile(np.linspace(.02,.97,NL_+1),NT+1)],cw(X),mLace)
# trousers
ank=[jp(B['foot'+s]['head']) for s in('.L','.R')];kn=[jp(B['lowerleg01'+s]['head']) for s in('.L','.R')];hp_=[jp(B['upperleg01'+s]['head']) for s in('.L','.R')]
v,T,A=shell(lambda q:V[q][:,1].max()<waist+.5 and V[q][:,1].min()>floor+.35 and Wf[q][:,arm_].sum(1).max()<.3,2,.16,34)
for s in(0,1):
    m=(v[:,0]>0)==(s==0);y=v[m,1];c=np.stack([np.interp(y,[ank[s][1],kn[s][1],hp_[s][1]],[a_[k] for a_ in(ank[s],kn[s],hp_[s])]) for k in(0,2)],1);d=v[m][:,[0,2]]-c;r=np.linalg.norm(d,axis=1)+1e-9;rm=np.interp(y,[floor+.5,kn[s][1]-1.6,kn[s][1]-.6,kn[s][1],kn[s][1]+1.2,kn[s][1]+2],[0,0,.40,.78,.96,0]);a=np.arctan2(d[:,0],d[:,1])
    f_=.030*np.sin(y*11+1.5*np.sin(a*2+s))*np.exp(-((y-floor-1.1)/.55)**2)+.022*np.sin(y*9+2*np.sin(a+1))*np.exp(-((y-kn[s][1])/.6)**2)+.02*np.cos(a*2)*0;v[m]=np.c_[c[:,0]+d[:,0]/r*(np.maximum(r,rm)+f_),y,c[:,1]+d[:,1]/r*(np.maximum(r,rm)+f_)]
for _ in range(5): v+=(A@v-v)*.5
kny=(kn[0][1]+kn[1][1])/2-.35
T0_=T
for nm_,s_,m_ in(('trousers',kny-v[:,1],mTrs),('hose',v[:,1]-kny-.06,mHose)):
    P,T,_=clip(v,T0_,[np.zeros((len(v),1))],np.maximum(s_,floor+.62-v[:,1]));put(nm_,P,T,np.c_[np.arctan2(P[:,0]-np.sign(P[:,0]),P[:,2])*.6,P[:,1]*.33],m_)
