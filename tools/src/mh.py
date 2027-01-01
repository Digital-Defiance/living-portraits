import numpy as np, json, glob, os
from numba import njit
D='mh/makehuman/data/'
def load_obj(p):
    v=[];vt=[];f=[];ft=[];g=[];cur=''
    for l in open(p):
        s=l.split()
        if not s: continue
        if s[0]=='v': v.append([float(x) for x in s[1:4]])
        elif s[0]=='vt': vt.append([float(x) for x in s[1:3]])
        elif s[0]=='g': cur=s[1]
        elif s[0]=='f':
            a=[x.split('/') for x in s[1:]]
            f.append([int(x[0])-1 for x in a]); ft.append([int(x[1])-1 if len(x)>1 and x[1] else 0 for x in a]); g.append(cur)
    return np.array(v),np.array(vt),f,ft,np.array(g)
def target(name,n=19158):
    d=np.zeros((n,3))
    for l in open(D+'targets/'+name+'.target'):
        if l[0]=='#' or not l.strip(): continue
        s=l.split(); d[int(s[0])]=[float(x) for x in s[1:4]]
    return d
def tris(f):
    o=[]
    for q in f:
        o.append([q[0],q[1],q[2]])
        if len(q)==4 and q[3]!=q[0]: o.append([q[0],q[2],q[3]])
    return np.array(o)
def vnormals(v,t):
    n=np.zeros_like(v);c=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
    for i in range(3): np.add.at(n,t[:,i],c)
    return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
@njit(cache=True)
def raster(P,T,W,H):
    """P: Nx3 pixel x,y, depth (bigger=closer)."""
    Z=np.full((H,W),-1e18);I=np.full((H,W),-1,np.int32);B=np.zeros((H,W,3),np.float32)
    for k in range(len(T)):
        a=P[T[k,0]];b=P[T[k,1]];c=P[T[k,2]]
        den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(den)<1e-12: continue
        x0=max(0,int(np.floor(min(a[0],b[0],c[0]))));x1=min(W-1,int(np.ceil(max(a[0],b[0],c[0]))))
        y0=max(0,int(np.floor(min(a[1],b[1],c[1]))));y1=min(H-1,int(np.ceil(max(a[1],b[1],c[1]))))
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                u=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/den
                w=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/den
                r=1-u-w
                if u<-1e-6 or w<-1e-6 or r<-1e-6: continue
                z=u*a[2]+w*b[2]+r*c[2]
                if z>Z[y,x]:
                    Z[y,x]=z;I[y,x]=k;B[y,x,0]=u;B[y,x,1]=w;B[y,x,2]=r
    return Z,I,B
def eyes_fit(V):
    """fit high-poly eyes"""
    ev,evt,ef,eft,_=load_obj(D+'eyes/high-poly/high-poly.obj')
    L=open(D+'eyes/high-poly/high-poly.mhclo').read().split('\n');sc={}
    i=[k for k,l in enumerate(L) if l.startswith('verts')][0]
    for l in L[:i]:
        s=l.split()
        if s and s[0] in('x_scale','y_scale','z_scale'): sc[s[0][0]]=(int(s[1]),int(s[2]),float(s[3]))
    S=np.array([abs(V[sc[a][0],k]-V[sc[a][1],k])/sc[a][2] for k,a in enumerate('xyz')])
    out=[]
    for l in L[i+1:i+1+len(ev)]:
        s=l.split()
        if len(s)==1: out.append(V[int(s[0])]);continue
        ii=[int(x) for x in s[:3]];w=[float(x) for x in s[3:6]];o=np.array([float(x) for x in s[6:9]])
        out.append(sum(V[a]*b for a,b in zip(ii,w))+o*S)
    return np.array(out),evt,ef,eft
def base_body():
    v,vt,f,ft,g=load_obj(D+'3dobjs/base.obj')
    M='macrodetails/'
    if os.environ.get('WHO')=='vincent':   # a lean man of thirty-six
        y,o=.72,.28;V=v+y*target(M+'caucasian-male-young')+o*target(M+'caucasian-male-old')
        for s,k in(('young',y),('old',o)):
            for w,q in(('averageweight',.45),('minweight',.55)): V=V+k*q*target(M+f'universal-male-{s}-averagemuscle-{w}')
        return V,vt,f,ft,g
    if os.environ.get('WHO')=='pareja':   # a sturdy man of about forty, of mixed African and Spanish descent
        V=v.copy()
        for e in('african','caucasian'): V+=.5*(.65*target(M+e+'-male-young')+.35*target(M+e+'-male-old'))
        for s,k in(('young',.65),('old',.35)): V+=k*target(M+f'universal-male-{s}-averagemuscle-averageweight')
        return V,vt,f,ft,g
    if os.environ.get('WHO')=='durer':   # a slim man of twenty-eight
        V=v+target(M+'caucasian-male-young')+.7*target(M+'universal-male-young-averagemuscle-averageweight')+.3*target(M+'universal-male-young-averagemuscle-minweight')
        return V,vt,f,ft,g
    if os.environ.get('WHO')=='cecilia':   # a slight girl of sixteen or seventeen
        V=v+target(M+'caucasian-female-young')+.75*target(M+'universal-female-young-averagemuscle-averageweight')+.25*target(M+'universal-female-young-averagemuscle-minweight')
        return V,vt,f,ft,g
    V=v+target(M+'caucasian-female-young')+target(M+'universal-female-young-averagemuscle-averageweight')\
      +0.55*target(M+'proportions/female-young-averagemuscle-averageweight-idealproportions')
    return V,vt,f,ft,g
