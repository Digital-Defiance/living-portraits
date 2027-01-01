# ---------- veil: envelope of hair
HP=W3.reshape(-1,3);HP=HP[HP[:,1]>C2[1]-2.6];rows=[];nu,nv=112,68
def env(o,d,wid=.16):
    r=HP-o;a=r@d;pr=np.linalg.norm(r-a[:,None]*d,axis=1);m=(pr<wid)&(a>0);return np.percentile(a[m],97) if m.sum()>3 else 0
o0=np.array([0,C2[1]+.25,hz-.05]);g_=np.zeros((nv+1,nu+1,3))
for j in range(nv+1):
    e=np.radians(90-158*(j/nv)**.9);ed=np.degrees(e);fm=np.interp(ed,[-60,-10,20,38,47,52],[88,78,68,45,18,0])
    for i in range(nu+1):
        a=(i/nu-.5)*2;f_=np.pi+a*(np.pi-np.radians(fm));d=np.array([np.cos(e)*np.sin(f_),np.sin(e),np.cos(e)*np.cos(f_)]);g_[j,i,0]=env(o0,d);rows.append(d)
R=g_[...,0];R[R<.6]=np.nan
for _ in range(18):
    q=np.pad(R,1,mode='edge');nb=np.nanmean([q[:-2,1:-1],q[2:,1:-1],q[1:-1,:-2],q[1:-1,2:]],0);R=np.where(np.isnan(R),nb,R)
R=np.nan_to_num(R,nan=1.2);R=np.minimum(gf(R,3.6,mode='nearest')+.05,3.1);P=o0+np.array(rows)*R.reshape(-1,1)
idx=np.arange((nv+1)*(nu+1)).reshape(nv+1,nu+1);T=np.vstack([np.c_[idx[:-1,:-1].ravel(),idx[1:,:-1].ravel(),idx[1:,1:].ravel()],np.c_[idx[:-1,:-1].ravel(),idx[1:,1:].ravel(),idx[:-1,1:].ravel()]])
n=vnormals(P,T);n*=np.sign(((P-o0)*n).sum(1).mean());wh=np.clip((P[:,1]-(C2[1]-1.9))/1.25,0,1);JJ=np.tile([JI['head'],JI['spine01'],0,0],(len(P),1));WW=np.c_[wh,1-wh,0*wh,0*wh];uv=np.array([[i/nu,j/nv] for j in range(nv+1) for i in range(nu+1)])
G.mesh('fig_veil',W2(P),T,n,uv,JJ,WW,mat=mVeil,skin=0)
