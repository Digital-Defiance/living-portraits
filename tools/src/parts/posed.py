# ---------- cutting clothes on the standing pose: the body rests with its arms raised, but a cloak or a wide collar
# has to fit it with the arms down.  poses/<who>.json holds each bone as it stands in the page (rest -> standing).
_p=json.load(open(f'src/poses/{WHO}.json'));PM=np.array([_p[b.replace('.','_')] for b in order])          # 3x4, metres
def _bl(JJ,WW): return (PM[JJ]*WW[...,None,None]).sum(1)
def stand(X,JJ,WW,N=None):          # rest -> standing
    M=_bl(JJ,WW);Y=np.einsum('nij,nj->ni',M[:,:,:3],W2(X))+M[:,:,3];Y=Y/SC+[0,floor,0]
    if N is None: return Y
    n=np.einsum('nij,nj->ni',M[:,:,:3],N);return Y,n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9)
def unstand(Y,JJ,WW,N):             # standing -> rest, so that the page's skinning puts it back exactly here
    M=_bl(JJ,WW);I=np.linalg.inv(M[:,:,:3]);X=np.einsum('nij,nj->ni',I,W2(Y)-M[:,:,3]);n=np.einsum('nij,nj->ni',I,N);return X/SC+[0,floor,0],n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9)
def put_standing(name,Y,T,uv,D,mat,**k):
    JJ,WW=top4(D);w=np.round(WW*255);w[:,0]+=255-w.sum(1);WW=w/255;X,n=unstand(Y,JJ,WW,vnormals(Y,T));G.mesh('fig_'+name,W2(X),T,n,uv,JJ,WW,mat=mat,skin=0,**k);print(name,len(Y))
def grid(P,NT,NW):
    idx=np.arange((NT+1)*(NW+1)).reshape(NT+1,NW+1);return np.vstack([np.c_[idx[:-1,:-1].ravel(),idx[1:,:-1].ravel(),idx[1:,1:].ravel()],np.c_[idx[:-1,:-1].ravel(),idx[1:,1:].ravel(),idx[:-1,1:].ravel()]])
def weights(n,**k):
    D=np.zeros((n,len(order)))
    for b,w in k.items(): D[:,JI[b]]+=w
    return D
_j,_w=top4(Wf[bv]);bodyS,bodyNS=stand(V[bv],_j,_w,BN[bv]);_arm=lambda s:[JI[b] for b in order if b.endswith(s) and b.startswith(('upperarm','lowerarm','wrist','finger'))]
armSL,armSR=[Wf[bv][:,_arm(s)].sum(1) for s in('.L','.R')]
