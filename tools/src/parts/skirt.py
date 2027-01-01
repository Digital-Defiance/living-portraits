# ---------- skirt grid
NU,NV=64,18;yw=waist-.35
prof=bodP[np.abs(bodP[:,1]-yw)<.25];tt=np.arctan2(prof[:,0],prof[:,2]);rr=np.hypot(prof[:,0],prof[:,2])
hips=V[bv];P=[]
for j in range(NV+1):
    t=j/NV;y=yw+(floor+.12-yw)*t
    for i in range(NU+1):
        a=2*np.pi*(i%NU)/NU-np.pi;d=np.angle(np.exp(1j*(tt-a)));w=np.exp(-(d/.12)**2)+1e-9;r0=(rr*w).sum()/w.sum()+.07
        sl=hips[(np.abs(hips[:,1]-y)<.6)&(np.abs(hips[:,0])<2.4)];dd=np.angle(np.exp(1j*(np.arctan2(sl[:,0],sl[:,2])-a)));q=np.hypot(sl[:,0],sl[:,2])*np.cos(np.clip(dd*1.2,-1.5,1.5));rb=q.max()+.16 if y>floor+7 else 0
        fl=r0+(4.1-r0)*(t**1.15)*(1.12 if abs(a)>1.6 else 1);r=max(fl,rb)
        P.append([np.sin(a)*r,y,np.cos(a)*r])
P=np.array(P);SKP=P.copy();idx=np.arange((NV+1)*(NU+1)).reshape(NV+1,NU+1);T=np.vstack([np.c_[idx[:-1,:-1].ravel(),idx[1:,:-1].ravel(),idx[1:,1:].ravel()],np.c_[idx[:-1,:-1].ravel(),idx[1:,1:].ravel(),idx[:-1,1:].ravel()]])
uv=np.array([[i/NU*3,j/NV*2] for j in range(NV+1) for i in range(NU+1)]);JJ=np.zeros((len(P),4),int);WW=np.zeros((len(P),4));WW[:,0]=1
tv=np.array([j/NV for j in range(NV+1) for i in range(NU+1)]);JJ[:,0]=JI['root'];JJ[:,1]=JI['spine04'];JJ[:,2]=JI['upperleg02.L'];JJ[:,3]=JI['upperleg02.R']
wL=np.clip(tv-.2,0,1)*.5*(.5+.5*np.tanh(P[:,0]*1.2));wR=np.clip(tv-.2,0,1)*.5*(.5-.5*np.tanh(P[:,0]*1.2));wS=np.clip(1-tv*6,0,1)*.9;WW=np.c_[1-wL-wR-wS,wS,wL,wR]
o=np.argsort(-WW,1);JJ=np.take_along_axis(JJ,o,1);WW=np.take_along_axis(WW,o,1)
G.mesh('fig_skirt',W2(P),T,vnormals(P,T),uv,JJ,WW,mat=mGown,skin=0,extras=dict(nu=NU,nv=NV))
