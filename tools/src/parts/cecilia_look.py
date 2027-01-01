# ---------- Cecilia: a square Milanese neckline, crimson wool, a blue mantle
IRIS=([.085,.050,.022],[.110,.066,.028]);SCLERA=[.36,.315,.275]
sh=jp(B['upperarm01.L']['head']);clav=jp(B['clavicle.L']['head']);print('shoulder',sh,'clav',clav,'C2',C2)
def neck_s(X):   # >0 = bare skin: wide and square in front, higher behind
    ax=np.abs(X[:,0]);t=1/(1+np.exp(-(X[:,2]-.05)/.26))
    yf=clav[1]-1.02+.90*ss_(.72,1.12,ax);yb=clav[1]-.45
    return X[:,1]-(yf*t+yb*(1-t)+3.4*.10*np.log1p(np.exp((ax-1.08)/.10)))
def flat(name,col,rough=.8,nt=None,sc=.5,**k):
    d=dict(name=name,pbrMetallicRoughness=dict(baseColorFactor=[*col,1],metallicFactor=0,roughnessFactor=rough),doubleSided=True,**k)
    if nt is not None:d['normalTexture']=dict(index=nt,scale=sc)
    return G.mat(**d)
st_=np.zeros((S,S,3));st_[:]=np.array([22,22,88.])*(1+.10*nz(S,(40,3))[...,None])
for y0_,h_ in((.004,.016),(.052,.004),(.075,.004),(.098,.004),(.121,.004),(.144,.004),(.167,.004)):
    m_=(np.abs(yy-y0_-h_/2)<h_/2)&((np.abs(xx-.5)<.11)|(y0_<.01));st_[m_]=np.array([14,11,16.])
m_=(yy<.022)&(np.abs(((xx*150)%1)-.5)<.22);st_[m_]=np.array([50,130,170.])
tB2=J('build/t_stripe.jpg',np.clip(st_,0,255).astype(np.uint8),92)
mBod=G.mat(name='bodice',pbrMetallicRoughness=dict(baseColorTexture=dict(index=tB2),metallicFactor=0,roughnessFactor=.8),normalTexture=dict(index=tG,scale=.5),doubleSided=True)
mGown=flat('gown',(.115,.012,.010),.82,tG,.5);mUpper=flat('bodice',(.16,.018,.014),.75,tG,.6);mSat=flat('satin',(.20,.028,.018),.55,tW,.7)
mBlue=flat('coat',(.012,.062,.125),.7,tG,.35);mBead=flat('bead',(.006,.005,.005),.34);mBand=flat('band',(.012,.008,.006),.6)
mHair=flat('hair',(.36,.23,.115),.5);mCap=flat('haircap',(.17,.105,.050),.8);mVeil=flat('veiledge',(.42,.29,.12),.6);mFur=G.mat(name='fur',pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.75),doubleSided=True)
PUFF=.45;CUFF=.03;CREASE=.6;LOOSE=(.11,60,.02);COL=(.30,.70)
