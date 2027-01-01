# ---------- Vincent: colours, neckline
import vin
IRIS=([.060,.100,.088],[.085,.080,.032]);SCLERA=[.34,.295,.245]
tw=(np.sin(2*np.pi*(xx*160+yy*160))*.5+np.sin(2*np.pi*xx*320)*.25);crease=-np.abs(nz(S,(22,60)))*.7-np.abs(nz(S,(14,26)))*.35
tC=J('build/t_wool.jpg',nrm(gf(crease,3,mode='wrap')*7+tw*.45+nz(S,1.2)*.35,.7),88)
def cloth(name,c,r=.88,k=.5): return G.mat(name=name,pbrMetallicRoughness=dict(baseColorFactor=[*c,1],metallicFactor=0,roughnessFactor=r),normalTexture=dict(index=tC,scale=k),doubleSided=True)
mCoat=cloth('coat',(.105,.155,.165),k=.26);mVest=cloth('coat',(.090,.135,.140),k=.22);mTrs=cloth('coat',(.085,.120,.135),k=.26);mShirt=cloth('linen',(.70,.68,.60),k=.3)
mEdge=cloth('coat',(.022,.045,.115),k=.15)
mBtn=G.mat(name='button',pbrMetallicRoughness=dict(baseColorFactor=[.06,.085,.10,1],metallicFactor=0,roughnessFactor=.4))
mGown=mSat=mUpper=mCoat;PUFF=.66;CUFF=.0;CREASE=.38
mShoe=G.mat(name='shoe',pbrMetallicRoughness=dict(baseColorFactor=[.035,.022,.014,1],metallicFactor=0,roughnessFactor=.55))
sh=jp(B['upperarm01.L']['head']);clav=jp(B['clavicle.L']['head']);print('shoulder',sh,'clav',clav,'C2',C2)
COL=(.10,.72)
def neck_s(X):
    ax=np.abs(X[:,0]);t=1/(1+np.exp(-(X[:,2]-.05)/.22));return X[:,1]-((clav[1]+.10)*t+(clav[1]+.72)*(1-t)+1.3*.10*np.log1p(np.exp((ax-.66)/.10)))

# his left ear is gone by the time of the 1889 portrait: relax it into the side of the head, healed
el_=(V[:,0]>.60)&(((V[:,1]-C2[1]-.10)/.52)**2+((V[:,2]-(C2[2]-.97))/.36)**2<1)&(np.arange(len(V))<13380)
Ed_=np.unique(np.sort(np.concatenate([np.c_[np.array([f[i] for f in BF]),np.array([f[(i+1)%4] for f in BF])] for i in range(4)]),1),axis=0)
Ed_=Ed_[el_[Ed_[:,0]]|el_[Ed_[:,1]]];deg_=np.bincount(Ed_.ravel(),minlength=len(V))[el_]
for it in range(2500):
    ac_=np.zeros_like(V);np.add.at(ac_,Ed_[:,0],V[Ed_[:,1]]);np.add.at(ac_,Ed_[:,1],V[Ed_[:,0]]);V[el_]=ac_[el_]/deg_[:,None]
BN=vnormals(V,BT);print('left ear vertices relaxed',el_.sum())
def scar(v):    # a short, pale-pink healed seam where the ear was
    y=v[:,1]-C2[1]-.08;z=v[:,2]-(C2[2]-.97)-.05*np.sin(y*11)
    return np.exp(-(z/.055)**2-(y/.24)**4)*(v[:,0]>.55)

# a man's coat front: the chest muscles of the base figure would read as a bust under cloth
_c=np.exp(-((np.abs(V[:,0])-.80)/.50)**2-((V[:,1]-(sh[1]-1.35))/.75)**2)*(V[:,2]>.2)*(np.arange(len(V))<13380);V[:,2]-=.26*_c
