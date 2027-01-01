# ---------- white collar standing round the neck
ids,Q,F=region(lambda q:np.abs(V[q][:,0]).max()<1.9 and neck_s(V[q]).max()>-.75 and neck_s(V[q]).min()<.7 and V[q][:,1].max()<C2[1]-.75 and armW(q).min()<.6)
v,q,_,_=subdiv(V[ids],Q,None,3);T=np.vstack([q[:,[0,1,2]],q[:,[0,2,3]]]);A=adj(T,len(v));n=vnormals(v,T);s0=neck_s(v)
for _ in range(20): n=A@n
n/=np.linalg.norm(n,axis=1,keepdims=True)
an=np.arctan2(v[:,0],v[:,2]+.1);k_=np.clip((s0+.3)/.6,0,1)
rip=(np.sin(an*7+1.2)+.6*np.sin(an*13+2.1*np.sin(an*3)))*.012
P=v+n*(np.interp(s0,[-.30,-.22,-.05,.10,.25,.32],[.11,.20,.215,.20,.18,.11])+rip*(1-k_*.4))[:,None]
for _ in range(10): P+=(A@P-P)*.5
P,T,(an,)=clip(P,T,[an[:,None]],np.maximum(s0-.31,-.28-s0));n=vnormals(P,T);JJ,WW=wn(P,6)
G.mesh('fig_collar',W2(P),T,n,np.c_[an[:,0]*1.4,P[:,1]*.5],JJ,WW,mat=mLinen,skin=0);print('collar',len(P))
# ---------- short skirts of the jacket over the gown
NU2,NV2=192,14;skR=np.hypot(SKP[:,0],SKP[:,2]).reshape(NV+1,NU+1);P=[];top=waist-.42
for j in range(NV2+1):
    t=j/NV2
    for i in range(NU2+1):
        a=2*np.pi*(i%NU2)/NU2-np.pi;d=np.angle(np.exp(1j*(tt-a)));w=np.exp(-(d/.12)**2)+1e-9;r0=(rr*w).sum()/w.sum()+.045
        fl=(np.sin(a*18+1.1*np.sin(a*4))*.5+np.sin(a*11+2)*.5)*.075*t
        y=top+.30-(1.53+.06*np.sin(a*3+1))*t;tk=np.clip((yw-y)/(yw-floor-.12),0,1);rs=np.interp(tk*NV,np.arange(NV+1),skR[:,i*NU//NU2]*(1-(i*NU/NU2)%1)+skR[:,min(i*NU//NU2+1,NU)]*((i*NU/NU2)%1));P.append([np.sin(a)*(rs-.10+.56*np.clip(t*1.6,0,1)**.7+.06*t+fl),y,np.cos(a)*(rs-.10+.56*np.clip(t*1.6,0,1)**.7+.06*t+fl)])
P=np.array(P);idx=np.arange((NV2+1)*(NU2+1)).reshape(NV2+1,NU2+1);T=np.vstack([np.c_[idx[:-1,:-1].ravel(),idx[1:,:-1].ravel(),idx[1:,1:].ravel()],np.c_[idx[:-1,:-1].ravel(),idx[1:,1:].ravel(),idx[:-1,1:].ravel()]])
n=vnormals(P,T);e=np.arange(NV2+1)*(NU2+1);m=(n[e]+n[e+NU2]);m/=np.linalg.norm(m,axis=1,keepdims=True);n[e]=m;n[e+NU2]=m
tv=np.repeat(np.arange(NV2+1)/NV2,NU2+1);JJ=np.tile([JI['spine04'],JI['root'],0,0],(len(P),1));w=np.clip(1-tv*2.2,0,1);WW=np.c_[w,1-w,0*w,0*w];uv=np.array([[i/NU2*4,j/NV2*.6] for j in range(NV2+1) for i in range(NU2+1)])
G.mesh('fig_peplum',W2(P),T,n,uv,JJ,WW,mat=mJak,skin=0)
