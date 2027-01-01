# ---------- skeleton
sk=json.load(open(D+'rigs/default.mhskel'));wj=json.load(open(D+'rigs/default_weights.mhw'))['weights'];B=sk['bones']
Side=lambda l:[x+s for x in l for s in('.L','.R')]
keep=['root','spine05','spine04','spine03','spine02','spine01','neck01','neck02','neck03','head']+Side(['clavicle','shoulder01','upperarm01','upperarm02','lowerarm01','lowerarm02','wrist','upperleg01','upperleg02','lowerleg01','lowerleg02','foot']+[f'finger{i}-{j}' for i in range(1,6) for j in(1,2,3)])
def anc(b):
    while b not in keep: b=B[b]['parent']
    return b
def jp(n): return V[sk['joints'][n]].mean(0)
order=[];
def add(b):
    if b in order: return
    if b!='root': add(anc(B[b]['parent']))
    order.append(b)
for b in keep: add(b)
JI={b:i for i,b in enumerate(order)};JP=np.array([W2(jp(B[b]['head'])) for b in order])
Wf=np.zeros((len(V),len(order)))
for b,l in wj.items():
    a=np.array(l);
    if len(a): Wf[a[:,0].astype(int),JI[anc(b)]]+=a[:,1]
Wf/=Wf.sum(1,keepdims=True)+1e-9
armW=lambda q:Wf[q][:,[JI[b] for b in order if b.startswith(('upperarm','lowerarm','wrist','finger','shoulder01'))]].sum(1);tree=cKDTree(V[bv]);
def top4(w):
    J=np.argsort(-w,1)[:,:4];q=np.take_along_axis(w,J,1);return J,q/(q.sum(1,keepdims=True)+1e-9)
def near(X,k=4,mask=None):
    ids=bv if mask is None else bv[mask[bv]];t=tree if mask is None else cKDTree(V[ids])
    d,i=t.query(X,k=k);w=1/(d+.02)**2;w/=w.sum(1,keepdims=True);return ids[i],w
def wn(X,k=4,mask=None):
    i,w=near(X,k,mask);return top4((Wf[i]*w[...,None]).sum(1))
