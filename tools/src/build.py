import sys;sys.path.insert(0,'src')
from mh import *
from glb import GLB
import bake as BK, cv2, bpy
from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter as gf
rng=np.random.default_rng(7)
from scipy.cluster.vq import kmeans2
_,vt,f,ft,g=load_obj(D+'3dobjs/base.obj')
z=np.load('build/fit.npz');V=z['V'].copy();VP=z['Vproj'];C=z['C'].copy()
ub=target('macrodetails/universal-female-young-averagemuscle-averageweight');uw=target('macrodetails/universal-female-young-averagemuscle-maxweight')
fade=np.clip((C[1]-1.6-V[:,1])/.8,0,1)[:,None];V+=.22*(uw-ub)*fade
bi=[i for i,n in enumerate(g) if n=='body'];BF=[f[i] for i in bi];BFT=[ft[i] for i in bi]
BT=tris(BF);bv=np.unique(BT);BN=vnormals(V,BT)
hm=(VP[:,1]>C[1]-.3)&(np.arange(len(V))<13380);hoff=(V-VP)[hm&(VP[:,2]<C[2]-.6)].mean(0);C2=C+hoff
# ---- soft oval jaw: round the bone corner, melt the ridge under the chin; lips, nose and eyes are protected
import scipy.sparse as sp
ss_=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1))
hz_=C2[2]-.95;rel=C2[1]-V[:,1];ax_=np.abs(V[:,0]);isb=np.zeros(len(V),bool);isb[bv]=True
my_=C2[1]-.283                                   # mouth height
prot=np.exp(-(np.maximum(ax_-.16,0)/.13)**2)*ss_(-.20,-.12,V[:,1]-my_)*ss_(hz_+.35,hz_+.6,V[:,2])
ear=np.exp(-(((ax_-.80)/.16)**2+((rel-.02)/.24)**2+((V[:,2]-(hz_-.02))/.30)**2)**2)
wj_=ss_(-.10,.18,rel)*(1-ss_(1.15,1.7,rel))*(1-prot)*(1-np.clip(ear*1.3,0,1))*isb
e_=np.unique(np.sort(np.vstack([BT[:,[0,1]],BT[:,[1,2]],BT[:,[2,0]]]),1),axis=0);Aj=sp.coo_matrix((np.ones(len(e_)*2),(np.r_[e_[:,0],e_[:,1]],np.r_[e_[:,1],e_[:,0]])),shape=(len(V),)*2).tocsr();Aj=sp.diags(1/np.maximum(np.asarray(Aj.sum(1)).ravel(),1))@Aj
go=np.exp(-(((rel-.50)/.30)**2+((V[:,2]-(hz_+.22))/.42)**2))*ss_(.35,.6,ax_)*wj_
V[:,0]*=1-.085*go;V[:,1]+=.055*go
wr_=wj_*(.35+.65*ss_(.05,.35,rel))
for _ in range(38):
    V+=(Aj@V-V)*(.5*wr_)[:,None];V-=(Aj@V-V)*(.44*wr_)[:,None]
V[bv,0]=V[bv,0];BN=vnormals(V,BT)
floor=V[bv][:,1].min();print('head offset',hoff,'floor',floor)
SC=.1
def W2(X): return (X-[0,floor,0])*SC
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
# ---------- catmull clark
def subdiv(P,Q,loopuv=None,levels=1,shapes=(),extra=None):
    def run(P,uv):
        me=bpy.data.meshes.new('m');me.from_pydata(P.tolist(),[],[list(map(int,q)) for q in Q])
        if uv is not None: me.uv_layers.new(name='u').data.foreach_set('uv',np.concatenate(uv).ravel())
        ob=bpy.data.objects.new('o',me);bpy.context.scene.collection.objects.link(ob);md=ob.modifiers.new('s','SUBSURF');md.levels=levels;md.render_levels=levels;md.uv_smooth='NONE'
        dg=bpy.context.evaluated_depsgraph_get();e=ob.evaluated_get(dg);m=e.to_mesh()
        a=np.zeros(len(m.vertices)*3);m.vertices.foreach_get('co',a);v=a.reshape(-1,3)
        lv=np.zeros(len(m.loops),int);m.loops.foreach_get('vertex_index',lv);u=None
        if uv is not None: u=np.zeros(len(m.loops)*2);m.uv_layers[0].data.foreach_get('uv',u);u=u.reshape(-1,2)
        e.to_mesh_clear();bpy.data.objects.remove(ob);bpy.data.meshes.remove(me);return v,lv.reshape(-1,4),u
    v,q,u=run(P,loopuv);S=[run(s,None)[0] for s in shapes];return v,q,u,S
def region(mask_face):
    F=[(q,t) for q,t in zip(BF,BFT) if mask_face(q)];ids=np.unique([x for q,_ in F for x in q]);mp=-np.ones(len(V),int);mp[ids]=np.arange(len(ids))
    return ids,[[mp[x] for x in q] for q,_ in F],F
def split_uv(v,q,u,S=()):
    key=np.c_[q.ravel(),np.round(u*65535).astype(int)];un,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel()
    vi=q.ravel()[ix];qq=inv.reshape(-1,4);T=np.vstack([qq[:,[0,1,2]],qq[:,[0,2,3]]]);return vi,u[ix],T
G=GLB();JN=[G.node(name=b.replace('.','_'),translation=[float(x) for x in (JP[i]-(JP[JI[anc(B[b]['parent'])]] if b!='root' else 0))],children=[]) for i,b in enumerate(order)]
for i,b in enumerate(order):
    if b!='root': G.j['nodes'][JN[JI[anc(B[b]['parent'])]]]['children'].append(JN[i])
G.j['scenes'][0]['nodes'].append(JN[0])
ibm=np.tile(np.eye(4),(len(order),1,1));ibm[:,3,:3]=-JP
G.j['skins'].append(dict(joints=JN,inverseBindMatrices=G.acc(ibm.reshape(-1,16).astype('f4'),'MAT4',target=None),skeleton=JN[0]))
for n in G.j['nodes']:
    if n.get('children')==[]: del n['children']
def J(p,img,q=92): cv2.imwrite(p,img,[cv2.IMWRITE_JPEG_QUALITY,q,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]);return G.tex(p)
rd=lambda n:cv2.imread('build/'+n+'.png')
# ---------- materials
tS=J('build/t_skin.jpg',rd('skin'),93);tN=J('build/t_skin_n.jpg',rd('skin_n'),90);tR=J('build/t_skin_r.jpg',cv2.resize(rd('skin_r'),(1024,1024)),88)
mSkin=G.mat(name='skin',pbrMetallicRoughness=dict(baseColorTexture=dict(index=tS),metallicRoughnessTexture=dict(index=tR),metallicFactor=0,roughnessFactor=1,baseColorFactor=[.93,.85,.74,1]),normalTexture=dict(index=tN,scale=.8))
mHand=G.mat(name='hands',pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.55))
nz=lambda S,s:(lambda q:(q-q.mean())/q.std())(gf(rng.standard_normal((S,S)),s,mode='wrap'))
def nrm(h,st):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))/2;gy=(np.roll(h,-1,0)-np.roll(h,1,0))/2;n=np.stack([-gx*st,gy*st,np.ones_like(h)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);return ((n*.5+.5)*255).astype(np.uint8)[...,::-1]
S=1024;yy,xx=np.mgrid[:S,:S]/S
warp=nz(S,(120,30))*.35+nz(S,(60,14))*.12
gather=np.abs(np.sin(np.pi*(xx*26+warp)))**.75+.4*np.abs(np.sin(np.pi*(xx*61+warp*2.3)))
weave=np.sin(2*np.pi*xx*256)*np.sin(2*np.pi*yy*256)
tG=J('build/t_gather.jpg',nrm(gather*9+weave*.35+nz(S,2)*.3,.55),88)
# satin: ridged diagonal wrinkles
w1=nz(S,(16,52));w2=nz(S,(10,30));h=-np.abs(w1)*1.0-np.abs(w2)*.45;h=gf(h,2,mode='wrap')
satH=h;tW=J('build/t_satin.jpg',nrm(h*11+weave*.12,.8),88)
# bodice colour: v=0 at neckline -> embroidery band
band=np.zeros((S,S,3));base=np.array([26,40,44.])[::-1]*0+np.array([36,50,52.]) # BGR dark olive
band[:]=base*(1+.08*nz(S,(40,3))[...,None])
bw=.05  # band height in v
by=yy/bw;mm=by<1
u=xx*48
k1=np.abs(by-.5-.27*np.sin(2*np.pi*u));k2=np.abs(by-.5+.27*np.sin(2*np.pi*u));k3=np.abs(np.hypot((u*2%1)-.5,(by-.5)*1.1)-.24)
gold=np.maximum.reduce([np.exp(-(k1/.075)**2),np.exp(-(k2/.075)**2),.8*np.exp(-(k3/.06)**2),np.exp(-((by-.06)/.05)**2),np.exp(-((by-.95)/.045)**2)])*mm
band=band*(1-gold[...,None])+np.array([62,120,165.])*gold[...,None]*(.75+.3*np.sin(yy*S*1.3)[...,None])
tB=J('build/t_bodice.jpg',np.clip(band,0,255).astype(np.uint8),92)
mBod=G.mat(name='bodice',pbrMetallicRoughness=dict(baseColorTexture=dict(index=tB),metallicFactor=0,roughnessFactor=.78),normalTexture=dict(index=tG,scale=.8),doubleSided=True)
mGown=G.mat(name='gown',pbrMetallicRoughness=dict(baseColorFactor=[.034,.031,.018,1],metallicFactor=0,roughnessFactor=.8),normalTexture=dict(index=tG,scale=.5),doubleSided=True)
mSat=G.mat(name='satin',pbrMetallicRoughness=dict(baseColorFactor=[.36,.165,.035,1],metallicFactor=0,roughnessFactor=.42),normalTexture=dict(index=tW,scale=1),doubleSided=True)
mShawl=G.mat(name='shawl',pbrMetallicRoughness=dict(baseColorFactor=[.085,.075,.04,1],metallicFactor=0,roughnessFactor=.7),normalTexture=dict(index=tG,scale=.4),doubleSided=True)
mVeil=G.mat(name='veil',pbrMetallicRoughness=dict(baseColorFactor=[.03,.017,.008,.16],metallicFactor=0,roughnessFactor=.6),alphaMode='BLEND',doubleSided=True)
mHair=G.mat(name='hair',pbrMetallicRoughness=dict(baseColorFactor=[.15,.055,.024,1],metallicFactor=0,roughnessFactor=.45),doubleSided=True)
mCap=G.mat(name='haircap',pbrMetallicRoughness=dict(baseColorFactor=[.018,.008,.004,1],metallicFactor=0,roughnessFactor=.8),doubleSided=True)
mLash=G.mat(name='lash',pbrMetallicRoughness=dict(baseColorFactor=[.03,.015,.01,1],metallicFactor=0,roughnessFactor=.8),doubleSided=True)
mShoe=G.mat(name='shoe',pbrMetallicRoughness=dict(baseColorFactor=[.06,.02,.012,1],metallicFactor=0,roughnessFactor=.5))
# ---------- neckline
sh=jp(B['upperarm01.L']['head']);clav=jp(B['clavicle.L']['head']);print('shoulder',sh,'clav',clav,'C2',C2)
def neck_s(X):   # >0 = above neckline (skin), signed vertical-ish distance
    ax=np.abs(X[:,0]);fr=X[:,2]>.0
    yf=clav[1]-1.12+.55*np.clip(ax/1.15,0,2)**3.2     # front scoop
    yb=clav[1]-.35+.25*np.clip(ax/1.2,0,2)**3
    t=1/(1+np.exp(-(X[:,2]-.05)/.26));return X[:,1]-(yf*t+yb*(1-t)+3.4*.10*np.log1p(np.exp((ax-1.02)/.10)))
# ---------- head skin
E='expression/units/caucasian/'
blink=target(E+'eye-left-closure')+target(E+'eye-right-closure')
smile=target(E+'mouth-corner-puller')*.8+(target(E+'eye-left-slit')+target(E+'eye-right-slit'))*.3
brow=target(E+'eyebrows-left-inner-up')+target(E+'eyebrows-right-inner-up')
mopen=target(E+'mouth-parling')
shp={'blink':blink,'smile':smile,'browUp':brow,'speak':mopen}
ylo=clav[1]-2.0
ids,Q,F=region(lambda q:V[q][:,1].min()>ylo and np.abs(V[q][:,0]).max()<sh[0]+.5 and neck_s(V[q]).max()>(-.7 if np.abs(V[q][:,0]).max()<1.05 else .02))
uvv=BK.headuv(VP);luv=[]
for q,_ in F:
    u=uvv[q].copy()
    if np.ptp(u[:,0])>.5: u[u[:,0]<.5,0]+=1
    luv.append(u)
P0=V[ids];v,q,u,SS=subdiv(P0,Q,luv,2,[P0+d[ids] for d in shp.values()])
vi,uu,T=split_uv(v,q,u);n=vnormals(v,np.vstack([q[:,[0,1,2]],q[:,[0,2,3]]]))
JJ,WW=wn(v);
G.mesh('Lisa_skin',W2(v[vi]),T,n[vi],np.c_[uu[:,0],1-uu[:,1]],JJ[vi],WW[vi],mat=mSkin,skin=0,morph={k:((s-v)*SC)[vi] for k,s in zip(shp,SS)});print('skin',len(vi),len(T))
# ---------- hands
wr=[jp(B['wrist'+s]['head']) for s in('.L','.R')];el=[jp(B['lowerarm01'+s]['head']) for s in('.L','.R')]
def armT(X,s): a=el[s];d=wr[s]-a;return ((X-a)@d)/(d@d)
for s,nm in enumerate('LR'):
    sg=1-2*s
    ids,Q,F=region(lambda q:(V[q][:,0]*sg).min()>2 and armT(V[q],s).min()>.80)
    v,q,_,_=subdiv(V[ids],Q,None,1);T=np.vstack([q[:,[0,1,2]],q[:,[0,2,3]]]);n=vnormals(v,T);JJ,WW=wn(v)
    col=np.tile([.52,.31,.20],(len(v),1))
    tips=[];
    for i in range(1,6):
        a=jp(B[f'finger{i}-3.{nm}']['head']);b=jp(B[f'finger{i}-3.{nm}']['tail']);d=np.linalg.norm(v-b,axis=1);col+=np.exp(-(d/.16)**2)[:,None]*[.05,-.045,-.035]
        for j in(1,2): kn=jp(B[f'finger{i}-{j+0}.{nm}']['tail']);col+=np.exp(-(np.linalg.norm(v-kn,axis=1)/.13)**2)[:,None]*[.02,-.03,-.025]
        # nails : dorsal side near tip
        ax=(b-a)/np.linalg.norm(b-a);pal=np.array([0,0,1.])
    col*=1+.05*(rng.standard_normal(len(v))[:,None])*0
    G.mesh('Lisa_hand_'+nm,W2(v),T,n,None,JJ,WW,col=col,mat=mHand,skin=0);print('hand',len(v))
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
# ---------- bodice
waist=jp(B['spine03']['head'])[1]+.25;print('waist',waist)
armcut=lambda X:np.abs(X[:,0])-(sh[0]+.28)
ids,Q,F=region(lambda q:V[q][:,1].max()>waist-1.2 and V[q][:,1].min()<clav[1]+.6 and np.abs(V[q][:,0]).max()<sh[0]+.9 and neck_s(V[q]).min()<.5 and V[q][:,1].min()>waist-1.4 and armW(q).min()<.75)
v,q,_,_=subdiv(V[ids],Q,None,2);T=np.vstack([q[:,[0,1,2]],q[:,[0,2,3]]]);A=adj(T,len(v));n=vnormals(v,T)
JJ,WW=wn(v);y=v[:,1]
edge=np.exp(np.minimum(neck_s(v),0)/.35)         # hugging near neckline
v2=v+n*(.13-.08*edge)[:,None]
for it in range(60):                              # cloth bridges the bust and loses anatomy
    L=A@v2-v2;v2=v2+L*(.55*(1-edge)**1.5)[:,None]
n=vnormals(v2,T);d=((v2-v)*vnormals(v,T)).sum(1);v2+=n*np.clip(.06-d,0,1)[:,None]*(1-.4*edge)[:,None]
th=np.arctan2(v2[:,0],v2[:,2]);fold=np.sin(th*21+2*np.sin(y*1.3+th*3))*.5+np.sin(th*34+1.7*np.sin(y*2+1))*.35
v2+=vnormals(v2,T)*(fold*.035*np.clip(-neck_s(v2)/1.0,0,1)*np.clip(1-np.abs(v2[:,0])/ (sh[0]),0,1)**.5)[:,None]
n=vnormals(v2,T);s=np.maximum(neck_s(v2),waist-.55-v2[:,1])
uv=np.c_[th/(2*np.pi)+.5,np.clip(-neck_s(v2),0,99)/6.5]
sm=th>np.pi*2   # seam at back: duplicate
seam=np.ptp(th[T],axis=1)>np.pi
P,T3,(n3,uv3,W3)=clip(v2,T[~seam],[n,uv,(lambda M:M)(np.zeros((len(v2),1)))],s)
Ps,Ts,(ns,uvs,_)=clip(v2,T[seam],[n,np.c_[np.where(uv[:,0]<.5,uv[:,0]+1,uv[:,0]),uv[:,1]],np.zeros((len(v2),1))],s) if seam.any() else (P[:0],T3[:0],(n3[:0],uv3[:0],0))
P=np.vstack([P,Ps]);T3=np.vstack([T3,Ts+len(P)-len(Ps)]);n3=np.vstack([n3,ns]);n3/=np.linalg.norm(n3,axis=1,keepdims=True);uv3=np.vstack([uv3,uvs])
JJ,WW=wn(P,6);uv3[:,0]*=1.0
G.mesh('Lisa_bodice',W2(P),T3,n3,uv3,JJ,WW,mat=mBod,skin=0);print('bodice',len(P),len(T3));bodP,bodN=P,n3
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
    puff=np.interp(along,[-.4,0,.45,.62,1,1.35,1.8,1.95,2.05],[.13,.20,.32,.28,.30,.28,.20,.10,.03])
    v2=v+n*puff[:,None]
    for _ in range(14): v2=v2+(A@v2-v2)*.4
    uvx=an/(2*np.pi)+.5;uvy=along*1.15
    hx=(uvx*S).astype(int)%S;hy=(uvy*S*.8).astype(int)%S
    fa=np.interp(along,[-.3,.1,.5,.75,1,1.9,2.02],[0,.015,.03,.04,.05,.05,.0])
    ring=np.sin(along*30+2.2*np.sin(an+along*5)+1.3*np.sin(2*an-along*9))
    v2+=vnormals(v2,T)*((gf(satH,5,mode='wrap')[hy,hx]+.45*ring)*fa*.75)[:,None]
    n=vnormals(v2,T);T=T[np.ptp(an[T],axis=1)<np.pi] if False else T
    # triplanar-free uv: duplicate seam
    sm=np.ptp(uvx[T],axis=1)>.5;uv=np.c_[uvx,uvy*.8];uvB=uv.copy();uvB[uvB[:,0]<.5,0]+=1
    P=np.vstack([v2,v2]);uv=np.vstack([uv,uvB]);n=np.vstack([n,n]);JJ=np.vstack([JJ,JJ]);WW=np.vstack([WW,WW]);T=np.where(sm[:,None],T+len(v2),T)
    al0_=np.r_[along,along];D_=np.zeros((len(P),len(order)));np.add.at(D_,(np.arange(len(P))[:,None],JJ),WW);P0_,T0_,n0_,uv0_,JW0_=P,T,n,uv,D_
    for nm2,sg_,mt in(('upper',1,mGown),('lower',-1,mSat)):
        PP,t,(n,uv,JW,al)=clip(P0_,T0_,[n0_,uv0_,JW0_,al0_[:,None]],np.maximum((al0_-(.64 if sg_>0 else .5))*sg_,neck_s(P0_)+.03));al=al[:,0];P=PP;n=n/np.linalg.norm(n,axis=1,keepdims=True);JJ,WW=top4(JW);uq=np.unique(t);mp=np.zeros(len(P),int);mp[uq]=np.arange(len(uq));X=P[uq].copy()
        if nm2=='upper': X+=n[uq]*(.10*np.clip((al[uq]-.35)/.27,0,1))[:,None]
        G.mesh(f'Lisa_sleeve_{nm2}_{nm}',W2(X),mp[t],n[uq],uv[uq]*([1.5,1.5] if mt==mGown else [1,1.]),JJ[uq],WW[uq],mat=mt,skin=0)
    print('sleeve',len(P))
# ---------- shoes
for si,nm in enumerate('LR'):
    sg=1-2*si;ids,Q,F=region(lambda q:(V[q][:,0]*sg).min()>0 and V[q][:,1].max()<floor+1.0)
    v,q,_,_=subdiv(V[ids],Q,None,0);T=np.vstack([q[:,[0,1,2]],q[:,[0,2,3]]]);A=adj(T,len(v));v2=v+vnormals(v,T)*.09
    for _ in range(25): v2+= (A@v2-v2)*.5
    v2+=vnormals(v2,T)*.1;v2[:,1]=np.maximum(v2[:,1],floor-.02);JJ,WW=wn(v2);G.mesh('Lisa_shoe_'+nm,W2(v2),T,vnormals(v2,T),None,JJ,WW,mat=mShoe,skin=0)
# ---------- skirt grid
NU,NV=64,18;yw=waist-.35
prof=bodP[np.abs(bodP[:,1]-yw)<.25];tt=np.arctan2(prof[:,0],prof[:,2]);rr=np.hypot(prof[:,0],prof[:,2])
hips=V[bv];P=[]
for j in range(NV+1):
    t=j/NV;y=yw+(floor+.12-yw)*t
    for i in range(NU+1):
        a=2*np.pi*(i%NU)/NU-np.pi;d=np.angle(np.exp(1j*(tt-a)));w=np.exp(-(d/.12)**2)+1e-9;r0=(rr*w).sum()/w.sum()+.07
        sl=hips[(np.abs(hips[:,1]-y)<.6)&(np.abs(hips[:,0])<2.4)];dd=np.angle(np.exp(1j*(np.arctan2(sl[:,0],sl[:,2])-a)));q=np.hypot(sl[:,0],sl[:,2])*np.cos(np.clip(dd*1.2,-1.5,1.5));rb=q.max()+.16 if y>floor+7 else 0
        fl=r0+(4.1-r0)*(t**1.15)*(1.12 if abs(a)>1.6 else 1);r=max(fl,rb)
        P.append([np.sin(a)*r,y,np.cos(a)*r])
P=np.array(P);idx=np.arange((NV+1)*(NU+1)).reshape(NV+1,NU+1);T=np.vstack([np.c_[idx[:-1,:-1].ravel(),idx[1:,:-1].ravel(),idx[1:,1:].ravel()],np.c_[idx[:-1,:-1].ravel(),idx[1:,1:].ravel(),idx[:-1,1:].ravel()]])
uv=np.array([[i/NU*3,j/NV*2] for j in range(NV+1) for i in range(NU+1)]);JJ=np.zeros((len(P),4),int);WW=np.zeros((len(P),4));WW[:,0]=1
tv=np.array([j/NV for j in range(NV+1) for i in range(NU+1)]);JJ[:,0]=JI['root'];JJ[:,1]=JI['spine04'];JJ[:,2]=JI['upperleg02.L'];JJ[:,3]=JI['upperleg02.R']
wL=np.clip(tv-.2,0,1)*.5*(.5+.5*np.tanh(P[:,0]*1.2));wR=np.clip(tv-.2,0,1)*.5*(.5-.5*np.tanh(P[:,0]*1.2));wS=np.clip(1-tv*6,0,1)*.9;WW=np.c_[1-wL-wR-wS,wS,wL,wR]
o=np.argsort(-WW,1);JJ=np.take_along_axis(JJ,o,1);WW=np.take_along_axis(WW,o,1)
G.mesh('Lisa_skirt',W2(P),T,vnormals(P,T),uv,JJ,WW,mat=mGown,skin=0,extras=dict(nu=NU,nv=NV))
# ---------- hair -------------------------------------------------
hz=C2[2]-.95;scalp=np.array([i for i in bv if V[i,1]>C2[1]-1.0 and i<13380])
def hairline(X):
    top=np.load('build/hair_line.npz')['top']+hoff
    an=np.arctan2(np.abs(X[:,0]),X[:,2]-hz);return top[1]+.30-1.05*np.clip(an/1.2,0,1.6)**2.8
st=[t for t in BT if V[t][:,1].min()>C2[1]-.42 and hairline(V[t]).max()<V[t][:,1].max()+.03 and not(abs(V[t][:,0]).min()>.78 and V[t][:,2].mean()>hz-.75 and V[t][:,1].max()<C2[1]+.45)]
st=np.array(st);ar=np.linalg.norm(np.cross(V[st[:,1]]-V[st[:,0]],V[st[:,2]]-V[st[:,0]]),axis=1)
NS=3500;ti=rng.choice(len(st),NS,p=ar/ar.sum());bb=rng.dirichlet([1,1,1],NS);root=(V[st[ti]]*bb[...,None]).sum(1);ok=root[:,1]>hairline(root);root=root[ok]
# dense front hairline & parting rows
nf=760;an=np.linspace(-1.75,1.75,nf);
fr=[]
hd=cKDTree(V[scalp]);SN=BN
for a in an:
    for k in range(60):
        yy_=C2[1]+1.4-k*.03
        # cast from axis outward: nearest scalp vertex in the direction
        d=np.array([np.sin(a),0,np.cos(a)]);c=scalp[np.argmin(np.linalg.norm((V[scalp]-[0,yy_,hz])-d*((V[scalp]-[0,yy_,hz])@d)[:,None],axis=1)+10*(((V[scalp]-[0,yy_,hz])@d)<0))]
        r=(V[c]-[0,yy_,hz])@d;p=np.array([0,yy_,hz])+d*r
        if yy_<hairline(p[None])[0]+.03: fr.append(p);break
root=np.vstack([root,np.array(fr)+rng.normal(0,.016,(len(fr),3))]);root=root[rng.permutation(len(root))];print('strands',len(root))
bt=cKDTree(V[bv])
def push(X,off):
    d,i=bt.query(X,k=3);i=bv[i];w=1/(d+.03);w/=w.sum(1,keepdims=True);p=(V[i]*w[...,None]).sum(1);n=(BN[i]*w[...,None]).sum(1);n/=np.linalg.norm(n,axis=1,keepdims=True)
    h=((X-p)*n).sum(1);return X+n*np.clip(off-h,0,None)[:,None],n,h
N=len(root);side=np.where(np.abs(root[:,0])<.01,rng.choice([-1,1],N),np.sign(root[:,0]));an0=np.arctan2(np.abs(root[:,0]),root[:,2]-hz)
frontness=np.clip(1.3-an0/1.75,0,1)
layer=rng.uniform(0,1,N);Lh=rng.uniform(4.1,5.3,N)*(1-.10*layer);K=26;ds=Lh/K
X=root.copy();pth=[X.copy()];nr=[push(X,0)[1]]
cl=rng.integers(0,70,N);tgx=side*np.where(frontness>.32,1.02+.42*rng.uniform(0,1,N),-.10+1.05*rng.uniform(0,1,N));dr=np.zeros((N,3))
for k in range(K):
    onhead=np.clip((X[:,1]-(C2[1]-.55))/.45,0,1)[:,None]
    head=np.c_[side*np.where(frontness>.32,1.0,.12),-.62*np.ones(N),-.42*(1-.75*frontness)]
    ear=np.clip((np.abs(X[:,0])-.45)/.3,0,1)[:,None];zt=np.where(frontness>.32,hz+.62*frontness-.30*layer,-.6);head=head*(1-ear)+np.c_[np.clip(side*.92-X[:,0],-.4,.4)*.6,-np.ones(N),np.clip(zt-X[:,2],-.7,.7)*.7]*ear
    tz=np.where(frontness>.32,.55+.55*layer,-1.15-.2*layer)
    fallv=np.c_[np.clip(tgx-X[:,0],-.5,.5)*.45,-np.ones(N),np.clip(tz-X[:,2],-.8,.8)*.42]
    d=head*onhead+fallv*(1-onhead);dr=.55*dr+.45*d if k else d
    d=dr/np.linalg.norm(dr,axis=1,keepdims=True);X=X+d*ds[:,None]
    low_=np.clip((C2[1]+.75-X[:,1])/.6,0,1);off=np.where(onhead[:,0]>.02,.04+.13*layer*np.clip(k/5,0,1)+low_*(.07+.10*layer),.12+.17*layer+.36*((side>0)&(frontness>.32))*np.clip((clav[1]+.5-X[:,1])/.5,0,1));X,n,h=push(X,off)
    pth.append(X.copy());nr.append(n)
Pth=np.stack(pth,1);Nr=np.stack(nr,1)       # N,K+1,3
for _ in range(3): Pth[:,1:-1]=.5*Pth[:,1:-1]+.25*(Pth[:,2:]+Pth[:,:-2])
# waves -> ringlets below the cheek
km=np.where(side>0,0,1)
mid=np.c_[Pth[:,-7],Pth[:,13]*.6];cl=np.zeros(N,int)
for q_ in(0,1):
    m=km==q_;_,l_=kmeans2(mid[m],34,seed=3+q_,minit='++');cl[m]=l_+q_*35
t=np.arange(K+1)/K;lenw=np.clip((C2[1]+.1-Pth[...,1])/2.2,0,1)
tan=np.gradient(Pth,axis=1);tan/=np.linalg.norm(tan,axis=2,keepdims=True)
bn=np.cross(tan,Nr);bn/=np.linalg.norm(bn,axis=2,keepdims=True)+1e-9
ph=rng.uniform(0,6.28,70)[cl]+rng.normal(0,.30,N);fq=(rng.uniform(1.5,2.1,70)[cl])
arg=(Pth[...,1]*fq[:,None]*2.6+ph[:,None]);am=.006+.17*lenw**1.0*rng.uniform(.75,1.15,(N,1))
fr_=rng.normal(0,1,(N,1))*.03*lenw
W3=Pth+bn*(np.sin(arg)*am)[...,None]+Nr*((np.cos(arg)*.65+.65)*am)[...,None]+bn*fr_[...,None]
# gather into clumps toward the tips
for c in range(70):
    for s in(-1,1):
        m=(cl==c)&(side==s)
        if m.sum()>2:
            ce=W3[m].mean(0);w=(np.clip(lenw[m]*1.5,0,1)*.62)[...,None];W3[m]=W3[m]*(1-w)+ce*w
W3=W3.astype(float)
bad=((np.abs(W3[...,0])<.62)&(W3[...,1]<C2[1]-.35)&(W3[...,2]>.35)&(W3[...,1]>clav[1]-.2)).any(1)|((np.abs(W3[...,0])<.60)&(W3[...,1]<hairline(root)[:,None]-.35)&(W3[...,2]>hz+.6)).any(1)
print('dropped',bad.sum());W3,Nr,root,lenw,layer,cl=[x[~bad] for x in(W3,Nr,root,lenw,layer,cl)];N=len(W3)
tan=np.gradient(W3,axis=1);tan/=np.linalg.norm(tan,axis=2,keepdims=True)
bn=np.cross(tan,Nr);bn/=np.linalg.norm(bn,axis=2,keepdims=True)+1e-9
rot=rng.uniform(-.5,.5,N)[:,None,None];bn2=bn*np.cos(rot)+Nr*np.sin(rot)
wd=(.0085*(1-.75*t**3)*np.clip(.35+t*6,0,1))[None,:,None]*rng.uniform(.8,1.5,N)[:,None,None]*1.25
A1=W3-bn2*wd;A2=W3+bn2*wd;P=np.stack([A1,A2],2).reshape(-1,3);n=np.repeat(Nr[:,:,None],2,2).reshape(-1,3);tg=np.repeat(tan[:,:,None],2,2).reshape(-1,3)
b0=(np.arange(N)[:,None]*(K+1)*2+np.arange(K)[None]*2).ravel();T=np.vstack([np.c_[b0,b0+2,b0+1],np.c_[b0+1,b0+2,b0+3]])
var=rng.uniform(.6,1.35,N)*(1+.0*N);cA=np.array([.040,.0165,.0075]);cT=np.array([.105,.036,.014])
col=(cA*(1-lenw[...,None])+cT*lenw[...,None])*var[:,None,None];col=np.clip(col/[.15,.055,.024],0,1);col=np.concatenate([col,(.45+.55*layer)[:,None,None]*np.ones((N,K+1,1))],2);col=np.repeat(col[:,:,None],2,2).reshape(-1,4)
# weights: head on scalp -> neck -> chest
yh=np.repeat(W3[:,:,None,1],2,2).ravel();wh=np.clip((yh-(C2[1]-1.9))/1.25,0,1);wh=wh*wh*(3-2*wh);JJ=np.tile([JI['head'],JI['spine01'],JI['neck02'],0],(len(P),1));wm=np.minimum(wh,1-wh)*.8;WW=np.c_[wh-wm/2,1-wh-wm/2,wm,0*wh]
uv=np.stack(np.broadcast_arrays(np.arange(2)[None,None]*1.,t[None,:,None]*np.ones((N,1,1))),-1).reshape(-1,2)
col8=col.copy();G.mesh('Lisa_hair',W2(P),T,n,None,JJ,WW,col=col8[:,:4],tan=tg,mat=mHair,skin=0);print('hair',len(P),len(T))
# under-cap
st=st[np.array([ (V[t][:,1]-hairline(V[t])).min()>.09 for t in st])];cu=np.unique(st);mp=np.zeros(len(V),int);mp[cu]=np.arange(len(cu));cp=V[cu]+BN[cu]*.035;JJ,WW=wn(cp);G.mesh('Lisa_haircap',W2(cp),mp[st],BN[cu],None,JJ,WW,mat=mCap,skin=0)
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
G.mesh('Lisa_veil',W2(P),T,n,uv,JJ,WW,mat=mVeil,skin=0)
# ---------- shawl over the left shoulder
def surf(X,off):
    X,_,_=push(X,off);return X
cp=np.array([[1.0,waist+.9,-1.5],[1.45,sh[1]-.7,-1.3],[1.45,sh[1]+.35,-.6],[1.42,sh[1]+.62,.05],[1.2,sh[1]+.1,.75],[.75,sh[1]-.85,1.25],[.05,sh[1]-1.9,1.55],[-.75,waist+.75,1.45],[-1.35,waist+.1,1.0]])
cs=CubicSpline(np.linspace(0,1,len(cp)),cp);nu,nv=220,60;P=[]
btree=cKDTree(bodP)
for i in range(nu+1):
    t_=i/nu;c=cs(t_);tn=cs(t_,1);tn/=np.linalg.norm(tn);_,ii=bt.query(c,k=6);nn=BN[bv[ii]].mean(0);nn/=np.linalg.norm(nn);b=np.cross(tn,nn);b/=np.linalg.norm(b);wd_=.50+.22*np.sin(np.pi*t_)
    for j in range(nv+1):
        s_=j/nv*2-1;P.append(c+b*s_*wd_)
P=np.array(P);
_,ii=btree.query(P,k=5);bp=bodP[ii].mean(1);bnn=bodN[ii].mean(1);bnn/=np.linalg.norm(bnn,axis=1,keepdims=True);P2,n,h=push(P,.0);hh=((P-bp)*bnn).sum(1);P=P-bnn*hh[:,None]
s_=np.tile(np.arange(nv+1)/nv*2-1,nu+1);t_=np.repeat(np.arange(nu+1)/nu,nv+1)
P,_,_=push(P,.12);fo=(.5+.5*np.sin(s_*15+3.0*np.sin(t_*6)+1.2*np.sin(t_*11+s_*2)))**1.3*.13+(.5+.5*np.sin(s_*31+4*np.sin(t_*5+1)+s_*3))*.022+.10*np.sqrt(np.clip(1-s_**2,0,1))+.035;tap_=np.clip((1-np.abs(s_))/.16,0,1)*np.clip(np.minimum(t_,1-t_)/.05,0,1);tap_=tap_*tap_*(3-2*tap_);fo=fo*.62*tap_-.03*(1-tap_)
idx=np.arange((nu+1)*(nv+1)).reshape(nu+1,nv+1);T=np.vstack([np.c_[idx[:-1,:-1].ravel(),idx[1:,:-1].ravel(),idx[1:,1:].ravel()],np.c_[idx[:-1,:-1].ravel(),idx[1:,1:].ravel(),idx[:-1,1:].ravel()]])
Ag=adj(T,len(P))
for _ in range(70): P+=(Ag@P-P)*.5
_,ii=btree.query(P,k=4);bp=bodP[ii].mean(1);bnn=bodN[ii].mean(1);bnn/=np.linalg.norm(bnn,axis=1,keepdims=True);P+=bnn*np.clip(.05-((P-bp)*bnn).sum(1),0,1)[:,None]
P+=bnn*fo[:,None]
for _ in range(14): P+=(Ag@P-P)*.5
n=vnormals(P,T);n*=np.sign((n*bnn).sum(1).mean());JJ,WW=wn(P,6)
if ((vnormals(P,T)*n).sum(1).mean()<0): T=T[:,::-1]
G.mesh('Lisa_shawl',W2(P),T,n,np.c_[s_*.2,t_*2],JJ,WW,mat=mShawl,skin=0)
# ---------- lashes
lm3=np.load('build/lm3.npy')+0;lids={'U':[[33,246,161,160,159,158,157,173,133],[263,466,388,387,386,385,384,398,362]],'D':[[33,7,163,144,145,153,154,155,133],[263,249,390,373,374,380,381,382,362]]}
ev=eyes_fit(V)[0];P=[];T=[];DB=[];n=[]
for kk,(ud,nl,ln) in enumerate((('U',46,.046),('D',26,.018))):
    for si,l in enumerate(lids[ud]):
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
G.mesh('Lisa_lashes',W2(P),np.array(T),n,None,JJ,WW,mat=mLash,skin=0,morph={'blink':np.array(DB)*SC})
# ---------- eye placement
eyes=[]
for s in(1,-1):
    e=ev[ev[:,0]*s>0];c0,r0=None,None
    A_=np.c_[2*e,np.ones(len(e))];sol=np.linalg.lstsq(A_,(e**2).sum(1),rcond=None)[0];c=sol[:3];r=np.sqrt(sol[3]+c@c);eyes.append((W2(c[None])[0],r*SC));print('eye',c,r,'lid front z',(lm3[159 if s<0 else 386]+hoff))
hp=JP[JI['head']]
# eye texture: planar, front hemisphere
E_=1024;ey,ex=np.mgrid[:E_,:E_]/E_*2-1;ey=-ey;rr_=np.hypot(ex,ey);aa=np.arctan2(ey,ex);ir=.50
def vn(f,seed):
    r=np.random.default_rng(seed);t_=(aa+np.pi)/(2*np.pi)*f;q=r.random(f+1);q[-1]=q[0];i=np.floor(t_).astype(int)%f;w=t_%1;w=w*w*(3-2*w);return q[i]*(1-w)+q[i+1]*w
fib=.5*vn(180,1)+.3*vn(90,2)+.2*vn(300,3)
q_=np.clip(rr_/ir,0,1)
iris=np.array([.105,.043,.016])*(.45+.95*fib[...,None])*(1-.45*q_[...,None]**3)+np.array([.10,.05,.012])*np.exp(-((q_-.42)/.13)**2)[...,None]*(.5+.8*vn(70,4))[...,None]
limb=np.clip((q_-.80)/.2,0,1)[...,None];iris=iris*(1-.85*limb)
pup=1/(1+np.exp((q_-.36-.02*vn(40,6))/.018));iris*=(1-pup)[...,None]
scl=np.array([.52,.475,.44])*(1-.13*np.clip((rr_-.5)*2,0,1)[...,None]);vein=np.clip(np.abs(gf(rng.standard_normal((E_,E_)),7)*30)*-1+.12,0,1)*np.clip((rr_-.62)*3,0,1);scl=scl-vein[...,None]*np.array([.1,.6,.6]);scl=scl*np.array([1,.975,.95])
w_=1/(1+np.exp((rr_-ir)/.012));et=scl*(1-w_[...,None])+iris*w_[...,None]
et*=(1-.55*np.clip((ey-.12)/.45,0,1)**1.2)[...,None]*(1-.2*np.clip((-ey-.3)/.4,0,1))[...,None]
et=np.where(et<=.0031308,et*12.92,1.055*np.clip(et,1e-6,1)**(1/2.4)-.055)
tE=J('build/t_eye.jpg',np.clip(et[...,::-1]*255,0,255).astype(np.uint8),93)
mEye=G.mat(name='eye',pbrMetallicRoughness=dict(baseColorTexture=dict(index=tE),metallicFactor=0,roughnessFactor=.12))
def eyeball(r):
    P=[];n1,n2=40,28
    for i in range(n2+1):
        a=np.pi*.62*(i/n2)
        for j in range(n1+1):
            b=2*np.pi*j/n1;d=np.array([np.sin(a)*np.cos(b),np.sin(a)*np.sin(b),np.cos(a)]);bul=.075*np.clip(1-(np.sin(a)/.52)**2,0,1) if a<1.5 else 0;P.append(d*(1+bul))
    P=np.array(P);idx=np.arange(len(P)).reshape(n2+1,n1+1);T=np.vstack([np.c_[idx[:-1,:-1].ravel(),idx[1:,:-1].ravel(),idx[1:,1:].ravel()],np.c_[idx[:-1,:-1].ravel(),idx[1:,1:].ravel(),idx[:-1,1:].ravel()]])
    uv=np.c_[.5+P[:,0]/np.maximum(1,np.linalg.norm(P,axis=1))*.5,.5-P[:,1]/np.maximum(1,np.linalg.norm(P,axis=1))*.5];n=vnormals(P,T);n*=np.sign((n*P).sum(1))[:,None];return P*r,T,n,uv
for (c,r),nm in zip(eyes,'LR'):
    p_,t_2,n_,u_2=eyeball(r*.985);mi=G.mesh('Lisa_eyeball_'+nm,p_,t_2,n_,u_2,mat=mEye);G.j['scenes'][0]['nodes'].remove(mi)
    i=G.node(name='eye_'+nm,children=[mi],translation=[float(x) for x in c-hp],extras=dict(r=float(r)));G.j['nodes'][JN[JI['head']]].setdefault('children',[]).append(i)
G.save('build/lisa.glb');import os;print('MB',os.path.getsize('build/lisa.glb')/1e6,'height',(V[bv][:,1].max()-floor)*SC)
