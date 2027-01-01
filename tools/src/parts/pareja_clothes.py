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
X=[];T_=[]
for y in np.linspace(clav[1]-.55,waist-.35,14): a_,b_=knob(front(vP,.0,y)+[0,0,.012],np.array([0,.05,1.]),.040);T_.append(b_+sum(map(len,X)));X.append(a_)
P=np.vstack(X);put('buttons',P,np.vstack(T_),None,mBtn)
# coat: shoulders from the body, the rest as a hanging surface
def aw_(X): i,w=near(X,6);return (Wf[i][:,:,arm_].sum(2)*w).sum(1)
v,T,A=shell(tors,2,lambda v:.30-.16*edgek(v)-.10*np.clip(aw_(v)/.6,0,1),70,edgek);cs_=v.copy();op=lambda y:np.interp(y,[hipy-.9,hipy,waist-.2,waist+.2],[.55,.30,.02,0])
ax=np.abs(v[:,0]);awv=aw_(v)
for _ in range(10): awv=A@awv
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
# the falling collar: flat linen over the shoulders, its edge cut into points
cT=cKDTree(coatP);cN=np.vstack([vnormals(P,T),vnormals(cs_,shell(tors,2,0.,0)[1])])
def onto(X,h):
    d,i=cT.query(X,k=10);w=1/(d+.04)**2;w/=w.sum(1,keepdims=True);p=(coatP[i]*w[...,None]).sum(1);n=(cN[i]*w[...,None]).sum(1);n/=np.linalg.norm(n,axis=1,keepdims=True);return X+n*(h-((X-p)*n).sum(1))[:,None],n
def grid(P,NT,NW):
    idx=np.arange(len(P)).reshape(NT+1,NW+1);return np.vstack([np.c_[idx[:-1,:-1].ravel(),idx[1:,:-1].ravel(),idx[1:,1:].ravel()],np.c_[idx[:-1,:-1].ravel(),idx[1:,1:].ravel(),idx[:-1,1:].ravel()]])
NT,NW=460,26;P=[];h=[]
for j in range(NT+1):
    a=np.radians(7+346*j/NT);d=np.array([np.sin(a),0,np.cos(a)]);b_=np.cos(a)*.5+.5;side=np.sin(a)**2
    tooth=1-abs((j*38/NT)%1*2-1);reach=1.02+.62*side+.06*b_+.15*tooth**1.4;under=np.clip((np.sin(a)-.55)/.25,0,1)*np.clip((.75-np.cos(a))/.4,0,1);reach=reach*(1-under)+min(reach,1.12)*under
    for i in range(NW+1):
        u=i/NW;r=.52+(reach-.52)*u;yb_=clav[1]+.38*(1-b_)+.18;y=yb_-(.42+.52*b_**2)*u**1.3-.10*side*u
        P.append([d[0]*r,y,d[2]*r*(.90-.12*u)+.02]);h.append((.19+.05*np.sin(np.pi*min(1,u*1.3))+.012*np.sin(a*23)*u)*(1-.35*under))
P=np.array(P);h=np.array(h);A=adj(grid(P,NT,NW),len(P))
for it in range(7):
    P,_n=onto(P,h)
    if it<6:
        for _ in range(2): P+=(A@P-P)*.35
# the torn-looking lace edge: uneven points, cut after the smoothing so they stay crisp
Q_=P.reshape(NT+1,NW+1,3);q_=np.arange(NT+1)/NT;ph_=q_*47+.9*np.sin(q_*31)+.5*np.sin(q_*73+1);tri_=1-np.abs((ph_%1)*2-1);cut_=.20*tri_**.8*(.65+.35*np.sin(q_*57+2))+.035*(1-np.abs(((ph_*3)%1)*2-1))-.06
e_=Q_[:,-1]-Q_[:,-7];e_/=np.linalg.norm(e_,axis=1,keepdims=True)+1e-9;u_=np.clip((np.arange(NW+1)/NW-.72)/.28,0,1)**1.2;P=(Q_+e_[:,None]*(cut_[:,None]*u_[None])[...,None]).reshape(-1,3)
T=grid(P,NT,NW)
if (vnormals(P,T)*_n).sum()<0: T=T[:,::-1]
put('collar',P,T,P[:,[0,1]]*.5,mShirt)
# the strap across the chest, and a cloak thrown over his left shoulder
NT,NW=80,8;P=[]
for j in range(NT+1):
    t_=j/NT;x=.86-1.55*t_;y=(clav[1]-.35)*(1-t_)+(waist-.35)*t_
    for i in range(NW+1): P.append([x+.30*(i/NW-.5),y+.30*(i/NW-.5),1.3])
P=np.array(P)
for _ in range(5): P,_n=onto(P,.20)
T=grid(P,NT,NW)
if (vnormals(P,T)*_n).sum()<0: T=T[:,::-1]
put('strap',P,T,P[:,:2]*.6,mStrap)
NA,NY=130,110;yt=clav[1]+.22;yb2=hipy-2.0;P=[];h=[]
for j in range(NY+1):
    t_=j/NY;y=yt+(yb2-yt)*t_
    for i in range(NA+1):
        s=i/NA;a=np.radians(38+(232-38)*s);low=np.clip((waist+.9-y)/1.8,0,1);fold=(.13*np.sin(s*21+y*.9)+.07*np.sin(s*43-y*1.7))*(.32+t_)
        r=1.75+.45*t_+fold;P.append([np.sin(a)*r,y-.55*s**2*(1-t_)-.25*(1-s)**3*(1-t_),np.cos(a)*r*.78]);h.append(.20+.05*max(0,1-t_*3)+1.1*t_*low+fold*1.1)
P=np.array(P);h=np.array(h);T=grid(P,NY,NA)
Q_=P.copy()
for _ in range(4): Q_,_n=onto(Q_,h)
w_=np.clip((P[:,1]-(waist+.2))/1.6,0,1)[:,None];P=Q_*w_+P*(1-w_);A=adj(T,len(P))
for _ in range(5): P+=(A@P-P)*.35
if (vnormals(P,T)*P*[1,0,1]).sum()<0: T=T[:,::-1]
JJ,WW=wn(P,8);D_=np.zeros((len(P),len(order)));np.add.at(D_,(np.arange(len(P))[:,None],JJ),WW);tl_=np.clip((waist+.4-P[:,1])/1.4,0,1);D_[:,JI['spine03']]+=D_[:,arm_].sum(1);D_[:,arm_]=0;H=np.zeros_like(D_);H[:,JI['root']]=1;JJ,WW=top4(D_*(1-tl_)[:,None]+H*tl_[:,None]);G.mesh('fig_cloak',W2(P),T,vnormals(P,T),P[:,[0,1]]*.33,JJ,WW,mat=mCloak,skin=0);print('cloak',len(P))
# trousers
ank=[jp(B['foot'+s]['head']) for s in('.L','.R')];kn=[jp(B['lowerleg01'+s]['head']) for s in('.L','.R')];hp_=[jp(B['upperleg01'+s]['head']) for s in('.L','.R')]
v,T,A=shell(lambda q:V[q][:,1].max()<waist+.5 and V[q][:,1].min()>floor+.35 and Wf[q][:,arm_].sum(1).max()<.3,2,.16,34)
for s in(0,1):
    m=(v[:,0]>0)==(s==0);y=v[m,1];c=np.stack([np.interp(y,[ank[s][1],kn[s][1],hp_[s][1]],[a_[k] for a_ in(ank[s],kn[s],hp_[s])]) for k in(0,2)],1);d=v[m][:,[0,2]]-c;r=np.linalg.norm(d,axis=1)+1e-9;rm=np.interp(y,[floor+.5,kn[s][1]-1.6,kn[s][1]-.6,kn[s][1],kn[s][1]+1.2,kn[s][1]+2],[0,0,.40,.66,.66,0]);a=np.arctan2(d[:,0],d[:,1])
    f_=.030*np.sin(y*11+1.5*np.sin(a*2+s))*np.exp(-((y-floor-1.1)/.55)**2)+.022*np.sin(y*9+2*np.sin(a+1))*np.exp(-((y-kn[s][1])/.6)**2)+.02*np.cos(a*2)*0;v[m]=np.c_[c[:,0]+d[:,0]/r*(np.maximum(r,rm)+f_),y,c[:,1]+d[:,1]/r*(np.maximum(r,rm)+f_)]
for _ in range(5): v+=(A@v-v)*.5
kny=(kn[0][1]+kn[1][1])/2-.35
T0_=T
for nm_,s_,m_ in(('trousers',kny-v[:,1],mTrs),('hose',v[:,1]-kny-.06,mHose)):
    P,T,_=clip(v,T0_,[np.zeros((len(v),1))],np.maximum(s_,floor+.62-v[:,1]));put(nm_,P,T,np.c_[np.arctan2(P[:,0]-np.sign(P[:,0]),P[:,2])*.6,P[:,1]*.33],m_)
