# ---------- shoulder caps: coat and sleeve move apart when the arms hang, so one smooth piece bridges them.
#   inner: how far onto the body it reaches (share of arm weight), low: where it ends along the upper arm,
#   sink: True runs it down into the sleeve unseen, False ends it in a clean edge lying on the sleeve
CAP=dict(vincent=dict(mat=mCoat if WHO=='vincent' else 0,sides='LR',inner=.20,low=.50,sink=True,off=.25),
         durer=dict(mat=mCoat if WHO=='durer' else 0,sides='LR',inner=.16,low=.10,sink=False,off=.31),
         cecilia=dict(mat=mUpper if WHO=='cecilia' else 0,sides='R',inner=.16,low=.50,sink=True,off=.10))[WHO]
upA=[JI[b] for b in order if b.startswith(('upperarm','lowerarm','wrist','finger'))]
for si,nm in enumerate('LR'):
    if nm not in CAP['sides']: continue
    sg=1-2*si;a0=sh*[sg,1,1];e0=el[si];qa=lambda q:Wf[q][:,upA].sum(1)
    ids,Q,F=region(lambda q:(V[q][:,0]*sg).min()>.45 and armW(q).max()>.03 and neck_s(V[q]).min()<.5 and V[q][:,1].max()<sh[1]+1.5 and armT(V[q],si).max()<.15 and V[q][:,1].min()>e0[1]-.4)
    v,q,_,_=subdiv(V[ids],Q,None,2);T=np.vstack([q[:,[0,1,2]],q[:,[0,2,3]]]);A=adj(T,len(v));n=vnormals(v,T);tu=((v-a0)@(e0-a0))/((e0-a0)@(e0-a0))
    iu,wu=near(v,6);au=(Wf[iu][:,:,upA].sum(2)*wu).sum(1)
    for _ in range(25): au=A@au;tu=A@tu
    if CAP['sink']:   # hug coat and sleeve: a little above both at the seam, then gently under the sleeve
        arm=globals().get('PUFF',1)*np.interp(tu,[-.4,0,.45,.62],[.13,.20,.32,.28]);k=ss_(.25,.70,au);off=CAP['off']*(1-k)+arm*k+.055-.16*ss_(.02,CAP['low'],tu)
    else: off=CAP['off']+.01+.05*np.clip(tu/.3,0,1)
    v2=v+n*off[:,None]
    for _ in range(26): v2+=(A@v2-v2)*.5
    d=off-((v2-v)*n).sum(1)          # smoothing shrinks a round shoulder: give back what it took, evenly
    for _ in range(30): d=A@d
    v2+=vnormals(v2,T)*d[:,None]
    D=np.zeros((len(v),len(order)));jj,ww=wn(v,6);np.add.at(D,(np.arange(len(v))[:,None],jj),ww)
    for _ in range(12): D=A@D
    s=np.maximum.reduce([CAP['inner']-au,tu-CAP['low'],neck_s(v2)+(.34 if WHO=='cecilia' else .10)]);P,T,(D,)=clip(v2,T,[D],s);n=vnormals(P,T);JJ,WW=top4(D)
    G.mesh('fig_cap_'+nm,W2(P),T,n,np.c_[np.arctan2(P[:,0],P[:,2])*.7,P[:,1]*.33] if WHO!='cecilia' else np.c_[P[:,2]*.35,P[:,1]*.1],JJ,WW,mat=CAP['mat'],skin=0);print('cap',nm,len(P))
