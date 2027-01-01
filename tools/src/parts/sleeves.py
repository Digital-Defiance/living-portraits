# ---------- sleeves
for si,nm in enumerate('LR'):
    sg=1-2*si;a0=sh*[sg,1,1];e0=el[si];w0=wr[si]
    ids,Q,F=region(lambda q:(V[q][:,0]*sg).min()>.8 and armW(q).max()>.22 and neck_s(V[q]).min()<.3 and armT(V[q],si).max()<1.02 and V[q][:,1].max()<sh[1]+1.2 and V[q][:,1].min()>w0[1]-1)
    v,q,_,_=subdiv(V[ids],Q,None,2);T=np.vstack([q[:,[0,1,2]],q[:,[0,2,3]]]);n=vnormals(v,T);JJ,WW=wn(v)
    tl=armT(v,si);tu=((v-a0)@(e0-a0))/((e0-a0)@(e0-a0));low=tl>0
    along=np.where(low,1+tl,np.minimum(tu,1))          # 0 shoulder,1 elbow,2 wrist
    ax=(w0-a0)/np.linalg.norm(w0-a0);p1=np.cross(ax,[0,0,1.]);p1/=np.linalg.norm(p1);p2=np.cross(ax,p1)
    cen=np.where(low[:,None],e0+(w0-e0)*tl[:,None],a0+(e0-a0)*np.minimum(tu,1)[:,None]);r=v-cen;an=np.arctan2(r@p2,r@p1)
    A=adj(T,len(v))
    puff=globals().get('PUFF',1)*np.interp(along,[-.4,0,.45,.62,1,1.35,1.8,1.95,2.05],[.13,.20,.32,.28,.30,.28,.20,.10,.03])
    v2=v+n*puff[:,None]
    for _ in range(14): v2=v2+(A@v2-v2)*.4
    uvx=an/(2*np.pi)+.5;uvy=along*1.15
    hx=(uvx*S).astype(int)%S;hy=(uvy*S*.8).astype(int)%S
    fa=np.interp(along,[-.3,.1,.5,.75,1,1.9,2.02],[0,.015,.03,.04,.05,.05,.0])
    ring=np.sin(along*30+2.2*np.sin(an+along*5)+1.3*np.sin(2*an-along*9))
    v2+=vnormals(v2,T)*((gf(satH,5,mode='wrap')[hy,hx]+.45*ring)*fa*.75*globals().get('CREASE',1))[:,None]
    if 'TUCK' in globals():   # the top of the sleeve dives under the coat along one smooth line
        iu,wu=near(v,6);au=(Wf[iu][:,:,[JI[b] for b in order if b.startswith(('upperarm','lowerarm','wrist','finger'))]].sum(2)*wu).sum(1)
        for _ in range(25): au=A@au
        v2-=vnormals(v2,T)*(TUCK[2]*(1-ss_(TUCK[0],TUCK[1],au)))[:,None]
    n=vnormals(v2,T);T=T[np.ptp(an[T],axis=1)<np.pi] if False else T
    # triplanar-free uv: duplicate seam
    sm=np.ptp(uvx[T],axis=1)>.5;uv=np.c_[uvx,uvy*.8];uvB=uv.copy();uvB[uvB[:,0]<.5,0]+=1
    P=np.vstack([v2,v2]);uv=np.vstack([uv,uvB]);n=np.vstack([n,n]);JJ=np.vstack([JJ,JJ]);WW=np.vstack([WW,WW]);T=np.where(sm[:,None],T+len(v2),T)
    al0_=np.r_[along,along];D_=np.zeros((len(P),len(order)));np.add.at(D_,(np.arange(len(P))[:,None],JJ),WW);P0_,T0_,n0_,uv0_,JW0_=P,T,n,uv,D_
    for nm2,sg_,mt in(('upper',1,globals().get('mUpper',mGown)),('lower',-1,mSat)):
        PP,t,(n,uv,JW,al)=clip(P0_,T0_,[n0_,uv0_,JW0_,al0_[:,None]],np.maximum((al0_-(.64 if sg_>0 else .5))*sg_,neck_s(P0_)+.03));al=al[:,0];P=PP;n=n/np.linalg.norm(n,axis=1,keepdims=True);JJ,WW=top4(JW);uq=np.unique(t);mp=np.zeros(len(P),int);mp[uq]=np.arange(len(uq));X=P[uq].copy()
        if nm2=='upper': X+=n[uq]*(globals().get('CUFF',.10)*np.clip((al[uq]-.35)/.27,0,1))[:,None]
        if WHO!='lisa' and 'TUCK' not in globals(): iu,wu=near(P[uq],6);au=(Wf[iu][:,:,[JI[b] for b in order if b.startswith(('upperarm','lowerarm','wrist','finger'))]].sum(2)*wu).sum(1);X-=n[uq]*(.30*(1-ss_(.05,.36,au)))[:,None]   # the inner edge tucks under the body of the jacket
        G.mesh(f'fig_sleeve_{nm2}_{nm}',W2(X),mp[t],n[uq],uv[uq]*([1.5,1.5] if mt==mGown else [1,1.]),JJ[uq],WW[uq],mat=mt,skin=0)
    print('sleeve',len(P))
