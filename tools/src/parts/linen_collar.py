# ---------- a smooth band of linen laid round the neck: angle x height, pressed onto the body, so no ragged edge
def band(a0,a1,hi,lo,offs,NT=150,NW=22,rip=.010):
    bi_=np.array([i for i in bv if i<13380]);tb=cKDTree(V[bi_]);P=[];u=np.tile(np.arange(NW+1)/NW,NT+1)
    for j in range(NT+1):
        a=a0+(a1-a0)*j/NT;b_=.5+.5*np.cos(a)
        for i in range(NW+1):
            w=i/NW;s_=hi+(lo-hi)*w;r=.56+.50*max(0,w-.30)**1.15;yl=(clav[1]+COL[0])*b_+(clav[1]+COL[1])*(1-b_);P.append([np.sin(a)*r,yl+s_*(.95 if b_>.5 else .80),np.cos(a)*r+.02-.16*(1-b_)+.16*b_])
    P=np.array(P);aa=np.repeat(a0+(a1-a0)*np.arange(NT+1)/NT,NW+1);tgt=np.interp(u,np.linspace(0,1,len(offs)),offs)+rip*np.sin(aa*9+1.5*np.sin(aa*4))*u;idx=np.arange(len(P)).reshape(NT+1,NW+1);T=np.vstack([np.c_[idx[:-1,:-1].ravel(),idx[1:,:-1].ravel(),idx[1:,1:].ravel()],np.c_[idx[:-1,:-1].ravel(),idx[1:,1:].ravel(),idx[:-1,1:].ravel()]]);A=adj(T,len(P))
    def press(P):
        d,i=tb.query(P,k=10);w=1/(d+.06)**2;w/=w.sum(1,keepdims=True);p=(V[bi_][i]*w[...,None]).sum(1);n=(BN[bi_][i]*w[...,None]).sum(1);n/=np.linalg.norm(n,axis=1,keepdims=True);return P+n*(tgt-((P-p)*n).sum(1))[:,None],n
    closed=abs(a1-a0-2*np.pi)<1e-6;g=lambda X:X.reshape(NT+1,NW+1,3)
    for it in range(10):
        P,n=press(P);X=g(P).copy()
        if closed: X[0]=X[-1]=(X[0]+X[-1])/2
        pad=np.concatenate([X[-4:-1],X,X[1:4]] if closed else [X[:1]]*3+[X]+[X[-1:]]*3);X=gf(pad,(1.6,.9,0),mode='nearest')[3:-3];P=X.reshape(-1,3)
    if (vnormals(P,T)*n).sum()<0: T=T[:,::-1]
    nn=vnormals(P,T)
    if closed: X=nn.reshape(NT+1,NW+1,3);m=X[0]+X[-1];m/=np.linalg.norm(m,axis=1,keepdims=True);X[0]=X[-1]=m;nn=X.reshape(-1,3)
    JJ,WW=wn(P,8);return P,T,nn,np.c_[aa*.9,u*.35],JJ,WW
