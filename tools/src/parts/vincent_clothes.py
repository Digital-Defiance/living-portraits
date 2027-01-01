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
# shirt, seen at the throat, with a soft standing collar
v,T,A=shell(lambda q:tors(q) and V[q][:,2].mean()>-.4,2,.07,16,edgek);P,T,_=clip(v,T,[np.zeros((len(v),1))],np.maximum(neck_s(v),waist+.9-v[:,1]));put('shirt',P,T,guv(P),mShirt)
P,T,n,uv,JJ,WW=band(.13,2*np.pi-.13,.34,-.16,[.06,.085,.11,.12,.10],rip=.004);G.mesh('fig_collar',W2(P),T,n,uv,JJ,WW,mat=mShirt,skin=0)
# waistcoat
yv=waist+1.85
v,T,A=shell(lambda q:V[q][:,1].max()>waist-2.0 and np.abs(V[q][:,0]).max()<sh[0]+.9 and neck_s(V[q]).min()<.5 and Wf[q][:,arm_].sum(1).min()<.75 and V[q][:,2].mean()>-.5,2,.17,40,edgek);f_=np.sin(v[:,1]*5+np.abs(v[:,0])*3)*.5+np.sin(v[:,1]*9-np.abs(v[:,0])*6)*.3;v+=vnormals(v,T)*(f_*.018*np.clip(1-(v[:,1]-waist)/2,0,1))[:,None]
ax=np.abs(v[:,0]);s=np.maximum.reduce([v[:,1]-(yv+ax*2.3),neck_s(v)+.05,(waist-.95+ax*.25)-v[:,1]]);P,T,_=clip(v,T,[np.zeros((len(v),1))],s);put('vest',P,T,guv(P),mVest);vt_=cKDTree(P[:,:2]*[1,1]);vP=P
def knob(c,d,r):
    a=np.linspace(0,2*np.pi,21);pr=[(0,.45),(.55,.5),(.9,.4),(1,.15),(1,-.3)];d=d/np.linalg.norm(d);x=np.cross([0,1,0],d);x/=np.linalg.norm(x);y=np.cross(d,x);X=np.array([c+r*(q*(np.cos(t)*x+np.sin(t)*y)+h*d*.5) for q,h in pr for t in a]);idx=np.arange(len(X)).reshape(5,21);return X,np.vstack([np.c_[idx[:-1,:-1].ravel(),idx[1:,:-1].ravel(),idx[1:,1:].ravel()],np.c_[idx[:-1,:-1].ravel(),idx[1:,1:].ravel(),idx[:-1,1:].ravel()]])
def front(cloud,x,y): 
    m=(np.abs(cloud[:,0]-x)<.10)&(np.abs(cloud[:,1]-y)<.10)&(cloud[:,2]>0);return np.array([x,y,cloud[m][:,2].max() if m.any() else .9])
X=[];T_=[]
for y in np.linspace(yv-.16,waist-.70,7): a_,b_=knob(front(vP,.0,y)+[0,0,.012],np.array([0,.05,1.]),.062);T_.append(b_+sum(map(len,X)));X.append(a_)
P=np.vstack(X);put('buttons',P,np.vstack(T_),None,mBtn)
# coat: shoulders from the body, the rest as a hanging surface
def aw_(X): i,w=near(X,6);return (Wf[i][:,:,arm_].sum(2)*w).sum(1)
v,T,A=shell(tors,2,lambda v:.30-.16*edgek(v)-.10*np.clip(aw_(v)/.6,0,1),70,edgek);cs_=v.copy();op=lambda y:np.interp(y,[hipy-.9,hipy,waist,waist+1.5,clav[1]-.4,clav[1]+.3],[1.05,.80,.60,.46,.40,.34])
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
for j in range(1,NY+1):   # cloth falls from the chest instead of tucking in beneath it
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
# lapels and turned-down collar
cT=cKDTree(coatP);cN=np.vstack([vnormals(P,T),np.zeros_like(cs_)]);
Nsh=vnormals(cs_,np.vstack([t for t in [shell(tors,2,0.,0)[1]]]));cN[len(P):]=Nsh
_cl=coatP;_cn=cN;_,u8=np.unique(np.floor(_cl/.07).astype(int),axis=0,return_index=True);_cl=_cl[u8];_cn=_cn[u8];cT=cKDTree(_cl)
def onto(X,h,lim=.5):    # height over the highest cloth underneath, looking along the smoothed normal
    d,i=cT.query(X,k=90);w=np.exp(-(d/.24)**2)+1e-9;w/=w.sum(1,keepdims=True);n=(_cn[i]*w[...,None]).sum(1);n/=np.linalg.norm(n,axis=1,keepdims=True);r_=_cl[i]-X[:,None];q=(r_*n[:,None]).sum(2);lat=np.sqrt(np.maximum((r_**2).sum(2)-q*q,0));m=(lat<.12)&(q<lim);top=np.where(m,q,-9).max(1);top=np.where(top<-8,(q*w).sum(1),top);return X+n*(h+top)[:,None],n
for sg in(1,-1):
    y0,y1=clav[1]+.02,waist+.55;NT,NW=90,24;P=[];h=[]
    for j in range(NT+1):
        t_=j/NT;y=y0+(y1-y0)*t_;w=np.interp(t_,[0,.20,.235,.25,.27,.6,1],[.40,.50,.53,.44,.66,.42,.02])
        for i in range(NW+1): u=i/NW;x=op(y)-.05+w*u;P.append([sg*x,y+.10*u*(1-t_),1.2-.3*u]);h.append(.045+.075*np.sin(np.pi*min(1,u*1.0+.04))**.7*(1-.5*t_)*(u<1)+.0)
    P=np.array(P);
    for _ in range(4): P,_n=onto(P,np.array(h))
    idx=np.arange(len(P)).reshape(NT+1,NW+1);T=np.vstack([np.c_[idx[:-1,:-1].ravel(),idx[1:,:-1].ravel(),idx[1:,1:].ravel()],np.c_[idx[:-1,:-1].ravel(),idx[1:,1:].ravel(),idx[:-1,1:].ravel()]])
    if (vnormals(P,T)*_n).sum()<0: T=T[:,::-1]
    put('lapel_'+('L' if sg>0 else 'R'),P,T,P[:,:2]*.33,mCoat)
    g_=P.reshape(NT+1,NW+1,3);o_=_n.reshape(NT+1,NW+1,3)[:,-1];e_=g_[:,-1]-g_[:,-4];e_/=np.linalg.norm(e_,axis=1,keepdims=True)+1e-9;f8=np.clip((1-np.arange(NT+1)/NT)*6,.15,1)[:,None]   # the dark blue line he drew round the lapel
    E_=np.stack([g_[:,-1]-e_*.030*f8+o_*.012,g_[:,-1]+o_*.022,g_[:,-1]+e_*.016*f8+o_*.004],1).reshape(-1,3);ix=np.arange(len(E_)).reshape(NT+1,3);t8=np.vstack([np.c_[ix[:-1,:-1].ravel(),ix[1:,:-1].ravel(),ix[1:,1:].ravel()],np.c_[ix[:-1,:-1].ravel(),ix[1:,1:].ravel(),ix[:-1,1:].ravel()]])
    if (vnormals(E_,t8)*np.repeat(o_,3,0)).sum()<0: t8=t8[:,::-1]
    put('lapel_edge_'+('L' if sg>0 else 'R'),E_,t8,E_[:,:2]*.33,mEdge)
v=V[bodyc];NT,NW=120,18;P=[]
for j in range(NT+1):
    a=np.radians(38+(322-38)*j/NT);d=np.array([np.sin(a),0,np.cos(a)]);b_=np.cos(a)*.5+.5
    for i in range(NW+1):
        u=i/NW;s_=.30-.66*u;r=.70+.10*np.sin(u*3.1)+.42*max(0,u-.25)**1.1;ye=(clav[1]+.10)*b_+(clav[1]+.72)*(1-b_)+s_*(.75+.25*(1-b_));P.append([d[0]*r,ye,d[2]*r*.95-.02+.12*(b_-.5)])
P=np.array(P);tb=cKDTree(v);d_,i_=tb.query(P,k=4);p_=v[i_].mean(1);n_=BN[bodyc][i_].mean(1);n_/=np.linalg.norm(n_,axis=1,keepdims=True);hh=((P-p_)*n_).sum(1);uu=np.tile(np.arange(NW+1)/NW,NT+1);P+=n_*(np.interp(uu,[0,.15,.5,1],[.20,.30,.36,.36])-hh)[:,None];idx=np.arange(len(P)).reshape(NT+1,NW+1);T=np.vstack([np.c_[idx[:-1,:-1].ravel(),idx[1:,:-1].ravel(),idx[1:,1:].ravel()],np.c_[idx[:-1,:-1].ravel(),idx[1:,1:].ravel(),idx[:-1,1:].ravel()]]);A=adj(T,len(P))
for _ in range(12): P+=(A@P-P)*.5
if (vnormals(P,T)*n_).sum()<0: T=T[:,::-1]
put('coat_collar',P,T,P[:,[0,1]]*.33,mCoat)
# trousers
ank=[jp(B['foot'+s]['head']) for s in('.L','.R')];kn=[jp(B['lowerleg01'+s]['head']) for s in('.L','.R')];hp_=[jp(B['upperleg01'+s]['head']) for s in('.L','.R')]
v,T,A=shell(lambda q:V[q][:,1].max()<waist+.5 and V[q][:,1].min()>floor+.35 and Wf[q][:,arm_].sum(1).max()<.3,2,.16,34)
for s in(0,1):
    m=(v[:,0]>0)==(s==0);y=v[m,1];c=np.stack([np.interp(y,[ank[s][1],kn[s][1],hp_[s][1]],[a_[k] for a_ in(ank[s],kn[s],hp_[s])]) for k in(0,2)],1);d=v[m][:,[0,2]]-c;r=np.linalg.norm(d,axis=1)+1e-9;rm=np.interp(y,[floor+.5,floor+1.2,kn[s][1],kn[s][1]+1.2,kn[s][1]+2],[.80,.74,.70,.60,0]);a=np.arctan2(d[:,0],d[:,1])
    f_=.030*np.sin(y*11+1.5*np.sin(a*2+s))*np.exp(-((y-floor-1.1)/.55)**2)+.022*np.sin(y*9+2*np.sin(a+1))*np.exp(-((y-kn[s][1])/.6)**2)+.02*np.cos(a*2)*0;v[m]=np.c_[c[:,0]+d[:,0]/r*(np.maximum(r,rm)+f_),y,c[:,1]+d[:,1]/r*(np.maximum(r,rm)+f_)]
for _ in range(5): v+=(A@v-v)*.5
P,T,_=clip(v,T,[np.zeros((len(v),1))],floor+.62-v[:,1]);put('trousers',P,T,np.c_[np.arctan2(P[:,0]-np.sign(P[:,0]),P[:,2])*.6,P[:,1]*.33],mTrs)
