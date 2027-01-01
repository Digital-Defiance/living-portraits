# ---------- smooth helper
import scipy.sparse as sp
def adj(T,n):
    e=np.unique(np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1),axis=0);A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr();return sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def clip(P,T,attrs,s):      # keep s<=0
    keepv=s<=0;out=[];P=list(P);at=[list(a) for a in attrs];cache={}
    def cut(a,b):
        k=(min(a,b),max(a,b))
        if k not in cache:
            t=s[a]/(s[a]-s[b]);P.append(P[a]*(1-t)+P[b]*t)
            for l in at: l.append(l[a]*(1-t)+l[b]*t)
            cache[k]=len(P)-1
        return cache[k]
    for t in T:
        k=[keepv[x] for x in t];c=sum(k)
        if c==3: out.append(t)
        elif c==1:
            i=k.index(True);a,b,d=t[i],t[(i+1)%3],t[(i+2)%3];out.append([a,cut(a,b),cut(a,d)])
        elif c==2:
            i=k.index(False);a,b,d=t[i],t[(i+1)%3],t[(i+2)%3];x,y=cut(a,b),cut(a,d);out+= [[x,b,d],[x,d,y]]
    P=np.array(P);T=np.array(out);u=np.unique(T);mp=np.zeros(len(P),int);mp[u]=np.arange(len(u));return P[u],mp[T],[np.array(a)[u] for a in at]
