# ---------- the girl: colours, neckline
IRIS=([.050,.043,.036],[.060,.050,.034]);SCLERA=[.44,.40,.365]
tJ=J('build/t_wool.jpg',nrm(gf(-np.abs(nz(S,(110,34)))*.8-np.abs(nz(S,(50,20)))*.3,5,mode='wrap')*13+nz(S,1.1)*.22,.7),88)
mJak=G.mat(name='jacket',pbrMetallicRoughness=dict(baseColorFactor=[.235,.125,.036,1],metallicFactor=0,roughnessFactor=.82),normalTexture=dict(index=tJ,scale=1.7),doubleSided=True)
mBod=mSat=mUpper=mJak;PUFF=.74;CUFF=.012;CREASE=.42;LOOSE=(.23,170,.016);COL=(.34,.78)
mGown=G.mat(name='gown',pbrMetallicRoughness=dict(baseColorFactor=[.030,.045,.085,1],metallicFactor=0,roughnessFactor=.82),normalTexture=dict(index=tG,scale=.5),doubleSided=True)
mLinen=G.mat(name='linen',pbrMetallicRoughness=dict(baseColorFactor=[.74,.71,.64,1],metallicFactor=0,roughnessFactor=.85),normalTexture=dict(index=tG,scale=.18),doubleSided=True)
mBlue=G.mat(name='turban',pbrMetallicRoughness=dict(baseColorFactor=[1,1,1,1],metallicFactor=0,roughnessFactor=.72),normalTexture=dict(index=tG,scale=.45),doubleSided=True)
mTail=G.mat(name='tail',pbrMetallicRoughness=dict(baseColorFactor=[1,1,1,1],metallicFactor=0,roughnessFactor=.7),normalTexture=dict(index=tG,scale=.25),doubleSided=True)
mPearl=G.mat(name='pearl',pbrMetallicRoughness=dict(baseColorFactor=[.80,.79,.76,1],metallicFactor=.35,roughnessFactor=.16))
mGold=G.mat(name='gold',pbrMetallicRoughness=dict(baseColorFactor=[.75,.48,.16,1],metallicFactor=1,roughnessFactor=.3))
sh=jp(B['upperarm01.L']['head']);clav=jp(B['clavicle.L']['head']);print('shoulder',sh,'clav',clav,'C2',C2)
V0_=V.copy();em_=np.exp(-(((np.abs(V[:,0])-.88)/.24)**2+((V[:,1]-C2[1]-.13)/.50)**2+((V[:,2]-(C2[2]-.97))/.40)**2)**2)*(np.arange(len(V))<13380);V[:,1]-=.15*em_
ea_=np.exp(-(((np.abs(V[:,0])-.86)/.20)**2+((V[:,1]-C2[1]+.05)/.62)**2+((V[:,2]-(C2[2]-.97))/.42)**2)**2)*ss_(-.06,.12,V[:,1]-C2[1])*(np.arange(len(V))<13380)
V[:,0]-=np.sign(V[:,0])*np.clip(np.abs(V[:,0])-.76,0,1)*.80*np.clip(ea_*1.6,0,1);BN=vnormals(V,BT)   # the band presses the ears flat
from scipy.interpolate import PchipInterpolator
eY_=PchipInterpolator([0,14,26,36,48,60,70,80,92,102,112,128,150,180],[.70,.68,.60,.49,.34,.19,.09,.03,.00,-.06,-.22,-.40,-.47,-.49]);edge_y=lambda a:eY_(np.clip(np.degrees(np.abs(a)),0,180))
# her hair is bound tight: the crown under the cloth is lower and further back than the bare base head
c0_=np.array([0,C2[1]+.25,C2[2]-1.0]);r_=V-c0_;az_=np.arctan2(r_[:,0],r_[:,2]);up_=V[:,1]-(C2[1]+edge_y(az_))
k_=ss_(-.02,.75,up_)*(np.arange(len(V))<13380)*(V[:,1]>C2[1]-.6);V=c0_+r_*(1-k_*(.125+.05*np.clip(np.cos(az_),0,1)))[:,None];BN=vnormals(V,BT)
def neck_s(X):   # high neckline: the jacket closes round the neck under a linen collar
    ax=np.abs(X[:,0]);t=1/(1+np.exp(-(X[:,2]-.05)/.22))
    return X[:,1]-((clav[1]+.34)*t+(clav[1]+.78)*(1-t)+1.5*.10*np.log1p(np.exp((ax-.58)/.10)))
