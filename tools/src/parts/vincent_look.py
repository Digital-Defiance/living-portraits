# ---------- Vincent: colours, neckline
import vin
IRIS=([.060,.105,.090],[.085,.080,.030])
tw=(np.sin(2*np.pi*(xx*160+yy*160))*.5+np.sin(2*np.pi*xx*320)*.25);crease=-np.abs(nz(S,(22,60)))*.7-np.abs(nz(S,(14,26)))*.35
tC=J('build/t_wool.jpg',nrm(gf(crease,3,mode='wrap')*7+tw*.45+nz(S,1.2)*.35,.7),88)
def cloth(name,c,r=.88,k=.5): return G.mat(name=name,pbrMetallicRoughness=dict(baseColorFactor=[*c,1],metallicFactor=0,roughnessFactor=r),normalTexture=dict(index=tC,scale=k),doubleSided=True)
mCoat=cloth('coat',(.105,.155,.165));mVest=cloth('coat',(.090,.135,.140),k=.35);mTrs=cloth('coat',(.075,.095,.115));mShirt=cloth('linen',(.70,.68,.60),k=.3)
mBtn=G.mat(name='button',pbrMetallicRoughness=dict(baseColorFactor=[.06,.085,.10,1],metallicFactor=0,roughnessFactor=.4))
mGown=mSat=mUpper=mCoat;PUFF=.66;CUFF=.0;CREASE=.55
mShoe=G.mat(name='shoe',pbrMetallicRoughness=dict(baseColorFactor=[.035,.022,.014,1],metallicFactor=0,roughnessFactor=.55))
sh=jp(B['upperarm01.L']['head']);clav=jp(B['clavicle.L']['head']);print('shoulder',sh,'clav',clav,'C2',C2)
COL=(.10,.72)
def neck_s(X):
    ax=np.abs(X[:,0]);t=1/(1+np.exp(-(X[:,2]-.05)/.22));return X[:,1]-((clav[1]+.10)*t+(clav[1]+.72)*(1-t)+1.3*.10*np.log1p(np.exp((ax-.66)/.10)))
