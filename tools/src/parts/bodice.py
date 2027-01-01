# ---------- bodice
waist=jp(B['spine03']['head'])[1]+.25;print('waist',waist)
armcut=lambda X:np.abs(X[:,0])-(sh[0]+.28)
ids,Q,F=region(lambda q:V[q][:,1].max()>waist-1.2 and V[q][:,1].min()<clav[1]+.6 and np.abs(V[q][:,0]).max()<sh[0]+.9 and neck_s(V[q]).min()<.5 and V[q][:,1].min()>waist-1.4 and armW(q).min()<.75)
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
uv=np.c_[th/(2*np.pi)+.5,np.clip(-neck_s(v2),0,99)/6.5]
sm=th>np.pi*2   # seam at back: duplicate
seam=np.ptp(th[T],axis=1)>np.pi
P,T3,(n3,uv3,W3)=clip(v2,T[~seam],[n,uv,(lambda M:M)(np.zeros((len(v2),1)))],s)
Ps,Ts,(ns,uvs,_)=clip(v2,T[seam],[n,np.c_[np.where(uv[:,0]<.5,uv[:,0]+1,uv[:,0]),uv[:,1]],np.zeros((len(v2),1))],s) if seam.any() else (P[:0],T3[:0],(n3[:0],uv3[:0],0))
P=np.vstack([P,Ps]);T3=np.vstack([T3,Ts+len(P)-len(Ps)]);n3=np.vstack([n3,ns]);n3/=np.linalg.norm(n3,axis=1,keepdims=True);uv3=np.vstack([uv3,uvs])
JJ,WW=wn(P,6);uv3[:,0]*=1.0
G.mesh('fig_bodice',W2(P),T3,n3,uv3,JJ,WW,mat=mBod,skin=0);print('bodice',len(P),len(T3));bodP,bodN=P,n3
