# ---------- bodice
waist=jp(B['spine03']['head'])[1]+.25;print('waist',waist)
armcut=lambda X:np.abs(X[:,0])-(sh[0]+.28)
far_=WHO=='pearl'   # the girl's jacket carries on under the sleeve
ids,Q,F=region(lambda q:V[q][:,1].max()>waist-1.2 and V[q][:,1].min()<clav[1]+.6 and np.abs(V[q][:,0]).max()<sh[0]+(1.7 if far_ else .9) and neck_s(V[q]).min()<.5 and V[q][:,1].min()>waist-1.4 and (armW(q).min()<.75 or (far_ and V[q][:,1].min()>sh[1]-1.3)))
v,q,_,_=subdiv(V[ids],Q,None,2);T=np.vstack([q[:,[0,1,2]],q[:,[0,2,3]]]);A=adj(T,len(v));n=vnormals(v,T)
JJ,WW=wn(v);y=v[:,1]
edge=np.exp(np.minimum(neck_s(v),0)/.35)         # hugging near neckline
LOOSE=globals().get('LOOSE',(.13,60,.035));v2=v+n*(LOOSE[0]-(LOOSE[0]-.05)*edge)[:,None]
for it in range(LOOSE[1]):                              # cloth bridges the bust and loses anatomy
    L=A@v2-v2;v2=v2+L*(.55*(1-edge)**1.5)[:,None]
n=vnormals(v2,T);d=((v2-v)*vnormals(v,T)).sum(1);v2+=n*np.clip(.06-d,0,1)[:,None]*(1-.4*edge)[:,None]
th=np.arctan2(v2[:,0],v2[:,2]);fold=np.sin(th*21+2*np.sin(y*1.3+th*3))*.5+np.sin(th*34+1.7*np.sin(y*2+1))*.35
v2+=vnormals(v2,T)*(fold*LOOSE[2]*np.clip(-neck_s(v2)/1.0,0,1)*np.clip(1-np.abs(v2[:,0])/ (sh[0]),0,1)**.5)[:,None]
n=vnormals(v2,T);s=np.maximum(neck_s(v2),waist-.55-v2[:,1])
if WHO=='pearl':   # a clean armhole instead of a flap
    up_=[JI[b] for b in order if b.startswith(('upperarm','lowerarm','wrist','finger'))]
    i_,w_=near(v2,6);aw=(Wf[i_][:,:,up_].sum(2)*w_).sum(1)
    for _ in range(14): aw=A@aw
    # the cloth hangs: each level of the jacket is one rounded outline, falling straight from the fullest point
    NA_,NY_=180,80;yt,yb_=clav[1]-.15,waist-.9;ta=np.arctan2(v2[:,0],v2[:,2]);tr_=np.hypot(v2[:,0],v2[:,2]);ok_=aw<.35;tk=cKDTree(np.c_[np.sin(ta),np.cos(ta),v2[:,1]*.9][ok_]);ga=np.linspace(-np.pi,np.pi,NA_,endpoint=False);gy=np.linspace(yt,yb_,NY_);GA,GY=np.meshgrid(ga,gy);d_,ii=tk.query(np.c_[np.sin(GA).ravel(),np.cos(GA).ravel(),GY.ravel()*.9],k=12);w_=1/(d_+.03)**2;Rg=((tr_[ok_][ii]*w_).sum(1)/w_.sum(1)).reshape(GA.shape)
    sm=lambda X,s:gf(np.pad(X,((0,0),(60,60)),mode='wrap'),s,mode='nearest')[:,60:-60]
    for _ in range(5): Rg=np.maximum(sm(Rg,(5,13)),Rg*.35+sm(Rg,(4,9))*.65)
    acc=np.maximum.accumulate(Rg,0);dn=np.clip((clav[1]-1.0-GY)/3.4,0,1);Rg=np.maximum(Rg,acc*(1-.30*dn)-.02);Rg=sm(Rg,(4,8))
    Rg+=(np.sin(GA*9+1.6*np.sin(GY*1.1+GA*2))*.5+np.sin(GA*15+2*np.sin(GY*.8))*.3)*.030*ss_(clav[1]-.8,clav[1]-2.6,GY)
    from scipy.interpolate import RegularGridInterpolator as RI
    fR=RI((-gy,np.r_[ga,np.pi]),np.c_[Rg,Rg[:,:1]],bounds_error=False,fill_value=None);rn=fR(np.c_[-np.clip(v2[:,1],yb_,yt),ta]);k_=(1-ss_(.10,.34,aw))*ss_(clav[1]-.35,clav[1]-1.1,v2[:,1]);rn=tr_+(rn-tr_)*k_;v2=np.c_[np.sin(ta)*rn,v2[:,1],np.cos(ta)*rn]
    for _ in range(6): v2=v2+(A@v2-v2)*(.5*(1-edge))[:,None]
    n=vnormals(v2,T);q_=ss_(.24,.60,aw)[:,None];v2=v2*(1-q_)+(v+vnormals(v,T)*.015)*q_;n=vnormals(v2,T);s=np.maximum(np.maximum(neck_s(v2)+.14,waist-.55-v2[:,1]),aw-.985)
uv=np.c_[th/(2*np.pi)+.5,np.clip(-neck_s(v2),0,99)/6.5]
sm=th>np.pi*2   # seam at back: duplicate
seam=np.ptp(th[T],axis=1)>np.pi
P,T3,(n3,uv3,W3)=clip(v2,T[~seam],[n,uv,(lambda M:M)(np.zeros((len(v2),1)))],s)
Ps,Ts,(ns,uvs,_)=clip(v2,T[seam],[n,np.c_[np.where(uv[:,0]<.5,uv[:,0]+1,uv[:,0]),uv[:,1]],np.zeros((len(v2),1))],s) if seam.any() else (P[:0],T3[:0],(n3[:0],uv3[:0],0))
P=np.vstack([P,Ps]);T3=np.vstack([T3,Ts+len(P)-len(Ps)]);n3=np.vstack([n3,ns]);n3/=np.linalg.norm(n3,axis=1,keepdims=True);uv3=np.vstack([uv3,uvs])
JJ,WW=wn(P,6);uv3[:,0]*=1.0
G.mesh('fig_bodice',W2(P),T3,n3,uv3,JJ,WW,mat=mBod,skin=0);print('bodice',len(P),len(T3));bodP,bodN=P,n3
