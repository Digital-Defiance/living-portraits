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
fade=np.clip((C[1]-1.6-V[:,1])/.8,0,1)[:,None];V+=dict(lisa=.22,pearl=-.10).get(WHO,0)*(uw-ub)*fade
if WHO=='pearl': V+=.85*target('breast/female-young-averagemuscle-averageweight-mincup-averagefirmness')*fade   # a loose jacket over a slight figure
if WHO=='pearl':
    dc=.22*(target('cheek/l-cheek-volume-incr')+target('cheek/r-cheek-volume-incr'));dc*=.45;V+=dc;VP=VP+dc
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
