# ---------- Juan de Pareja: colours, neckline
import vin
IRIS=([.050,.024,.011],[.048,.024,.010]);SCLERA=[.31,.25,.205]
tw=(np.sin(2*np.pi*(xx*160+yy*160))*.5+np.sin(2*np.pi*xx*320)*.25);crease=-np.abs(nz(S,(22,60)))*.7-np.abs(nz(S,(14,26)))*.35
tC=J('build/t_wool.jpg',nrm(gf(crease,3,mode='wrap')*7+tw*.45+nz(S,1.2)*.35,.7),88)
def cloth(name,c,r=.88,k=.5): return G.mat(name=name,pbrMetallicRoughness=dict(baseColorFactor=[*c,1],metallicFactor=0,roughnessFactor=r),normalTexture=dict(index=tC,scale=k),doubleSided=True)
mCoat=cloth('coat',(.034,.036,.027));mVest=mCoat;mTrs=cloth('coat',(.030,.030,.026));LINEN=[.40,.36,.29];mShirt=cloth('linen',LINEN,r=.85,k=.3);mCloak=cloth('coat',(.026,.027,.020));mHose=cloth('coat',(.022,.022,.024),r=.75,k=.2)
mBtn=G.mat(name='button',pbrMetallicRoughness=dict(baseColorFactor=[.028,.026,.022,1],metallicFactor=0,roughnessFactor=.4))
mUpper=cloth('coat',(.020,.021,.020),r=.8);mGown=mCoat;mSat=mUpper;PUFF=.66;TUCK=(.28,.55,.18);CUFF=.0;CREASE=.55
mShoe=G.mat(name='shoe',pbrMetallicRoughness=dict(baseColorFactor=[.035,.022,.014,1],metallicFactor=0,roughnessFactor=.55))
sh=jp(B['upperarm01.L']['head']);clav=jp(B['clavicle.L']['head']);print('shoulder',sh,'clav',clav,'C2',C2)
COL=(.10,.72)
def neck_s(X):
    ax=np.abs(X[:,0]);t=1/(1+np.exp(-(X[:,2]-.05)/.22));return X[:,1]-((clav[1]+.10)*t+(clav[1]+.72)*(1-t)+1.3*.10*np.log1p(np.exp((ax-.66)/.10)))


# a man's coat front: the chest muscles of the base figure would read as a bust under cloth
_c=np.exp(-((np.abs(V[:,0])-.80)/.50)**2-((V[:,1]-(sh[1]-1.35))/.75)**2)*(V[:,2]>.2)*(np.arange(len(V))<13380);V[:,2]-=.26*_c
