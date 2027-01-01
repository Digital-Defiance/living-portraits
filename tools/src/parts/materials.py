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
mCap=G.mat(name='haircap',pbrMetallicRoughness=dict(baseColorFactor=[.040,.018,.0085,1] if WHO=='lisa' else [.018,.008,.004,1],metallicFactor=0,roughnessFactor=.62 if WHO=='lisa' else .8),doubleSided=True)
SCLERA=[.43,.38,.32] if WHO=='lisa' else None
mLash=G.mat(name='lash',pbrMetallicRoughness=dict(baseColorFactor=[.03,.015,.01,1],metallicFactor=0,roughnessFactor=.8),doubleSided=True)
mShoe=G.mat(name='shoe',pbrMetallicRoughness=dict(baseColorFactor=[.06,.02,.012,1],metallicFactor=0,roughnessFactor=.5))
