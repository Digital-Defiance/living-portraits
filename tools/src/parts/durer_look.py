# ---------- Dürer: brown wool, marten fur, slashed sleeves
IRIS=([.118,.094,.068],[.120,.082,.044]);SCLERA=[.29,.240,.200]
tw=(np.sin(2*np.pi*(xx*160+yy*160))*.5+np.sin(2*np.pi*xx*320)*.25);crease=-np.abs(nz(S,(22,60)))*.7-np.abs(nz(S,(14,26)))*.35
tC=J('build/t_wool.jpg',nrm(gf(crease,3,mode='wrap')*7+tw*.45+nz(S,1.2)*.35,.7),88)
def cloth(name,c,r=.88,k=.5,tx=None):
    p=dict(baseColorFactor=[*c,1],metallicFactor=0,roughnessFactor=r)
    if tx is not None: p.update(baseColorTexture=dict(index=tx))
    return G.mat(name=name,pbrMetallicRoughness=p,normalTexture=dict(index=tC,scale=k),doubleSided=True)
mCoat=cloth('coat',(.090,.036,.010));mVest=cloth('coat',(.030,.018,.010));mTrs=cloth('coat',(.045,.022,.010));mShirt=cloth('linen',(.76,.73,.65),r=.8,k=.3);mHose=cloth('coat',(.018,.014,.012),r=.75,k=.2)
# the upper sleeve: a band slashed to show the white shirt, edged in black velvet
sl=np.zeros((S,S,3));sl[:]=np.array([34,70,108.])*(1+.08*nz(S,(40,3))[...,None])
band=(yy>.17)&(yy<.40);sl[band]=np.array([34,70,108.])
slit=((yy>.21)&(yy<.36))&(((xx*9+(yy-.28)*3.0)%1)<.48);sl[slit]=(190,205,212)
for y0_ in(.17,.385): sl[(yy>y0_)&(yy<y0_+.025)]=(10,10,12)
tSl=J('build/t_slash.jpg',np.clip(sl,0,255).astype(np.uint8),92)
mUpper=cloth('coat',(1,1,1),tx=tSl);mGown=mSat=mCoat;PUFF=.8;CUFF=.02;CREASE=.6
mShoe=G.mat(name='shoe',pbrMetallicRoughness=dict(baseColorFactor=[.035,.018,.010,1],metallicFactor=0,roughnessFactor=.55))
mFur=G.mat(name='fur',pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.75),doubleSided=True)
sh=jp(B['upperarm01.L']['head']);clav=jp(B['clavicle.L']['head']);print('shoulder',sh,'clav',clav,'C2',C2)
COL=(.10,.72)
def neck_s(X):
    ax=np.abs(X[:,0]);t=1/(1+np.exp(-(X[:,2]-.05)/.22));return X[:,1]-((clav[1]-.35+.75*ss_(.05,.62,ax))*t+(clav[1]+.55)*(1-t)+1.3*.10*np.log1p(np.exp((ax-.66)/.10)))
