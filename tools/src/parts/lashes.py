# ---------- lashes
lm3=np.load('build/lm3.npy')+0;lids={'U':[[33,246,161,160,159,158,157,173,133],[263,466,388,387,386,385,384,398,362]],'D':[[33,7,163,144,145,153,154,155,133],[263,249,390,373,374,380,381,382,362]]}
ev=eyes_fit(V)[0];P=[];T=[];DB=[];n=[]
for kk,(ud,nl,ln) in enumerate((('U',46,.046),('D',26,.018))):
    for si,l in enumerate(lids[ud] if (ud=='U' or WHO=='lisa') else []):
        ec=ev[(ev[:,0]>0)==(si==1)].mean(0)
        pt=lm3[l]+hoff
        near_=bv[(np.linalg.norm(V[bv]-ec,axis=1)<.55)];tr=cKDTree(V[near_])
        cs=CubicSpline(np.linspace(0,1,9),pt)
        for u_ in np.linspace(.04,.97,nl):
            p=cs(u_)
            d,i=tr.query(p,k=3);w=1/(d+.01);w/=w.sum();vi_=near_[i];db=(blink[vi_]*w[:,None]).sum(0)
            out=p-ec;out/=np.linalg.norm(out);L_=ln*(.7+.5*rng.random())*(1.25-.7*u_);up=1 if ud=='U' else -1
            sdv=np.array([(1 if si==1 else -1)*(.5-u_)*.9,0,0]);r=p+out*.004;m_=r+(out*.75+[0,.05*up,0]+sdv*.5)*L_*.55;e_=m_+(out*.45+np.array([0,.75*up,0])+sdv*.6)*L_*.55;x_=np.array([.0016,0,0]);b=len(P)
            P+=[r-x_,r+x_,m_-x_*.7,m_+x_*.7,e_];T+=[[b,b+1,b+2],[b+1,b+3,b+2],[b+2,b+3,b+4]];DB+=[db]*5;n+=[out]*5
P=np.array(P);n=np.array(n);JJ=np.zeros((len(P),4),int);JJ[:,0]=JI['head'];WW=np.zeros((len(P),4));WW[:,0]=1
G.mesh('fig_lashes',W2(P),np.array(T),n,None,JJ,WW,mat=mLash,skin=0,morph={'blink':np.array(DB)*SC})
