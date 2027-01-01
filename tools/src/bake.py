import sys;sys.path.insert(0,'src')
from mh import *
import cv2,os
WHO=os.environ.get('WHO','lisa')
CF={'lisa':dict(crop=(560,260,720,860),base=(68,14.5,19),lip=(7.5,1,6),scalp=1,blush=1,keep=1,gain=(.86,.86)),
 'pearl':dict(crop=(440,480,760,860),base=(71,13.5,17),lip=(20,6,6),scalp=0,blush=1.05,keep=.62,gain=(.93,.80)),
 'vincent':dict(crop=(0,0,0,0),base=(64,16,20),lip=(6,1,4),scalp=1,blush=1.3,keep=.8,gain=(.9,.7))}[WHO]
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter as gf
z=np.load('build/fit.npz');V=np.vstack([z['Vproj'],eyes_fit(z['Vproj'])[0]]);p=z['p'];C=z['C']
_,vt,f,ft,g=load_obj(D+'3dobjs/base.obj')
b=[i for i,n in enumerate(g) if n=='body'];T=tris([f[i] for i in b]);TT=tris([ft[i] for i in b])
R=(cv2.Rodrigues(np.array([0,0,p[2]]))[0]@cv2.Rodrigues(np.array([p[0],0,0.]))[0]@cv2.Rodrigues(np.array([0,p[1],0.]))[0])
def proj(X):
    Q=(X-C)@R.T;d=1/(1-Q[...,2]*p[6]);return np.stack([p[4]+Q[...,0]*p[3]*d,p[5]-Q[...,1]*p[3]*d,Q[...,2]],-1)
headtri=(V[T][:,:,1].min(1)>C[1]-2.2)
uvb=vt[TT[headtri]].reshape(-1,2);print('head uv',uvb.min(0),uvb.max(0))
if __name__=='__main__':
    im=np.full((1000,1000,3),255,np.uint8)
    for t,h in zip(TT,headtri): cv2.polylines(im,[(vt[t]*[1000,-1000]+[0,1000]).astype(int)],True,(0,0,200) if h else (180,180,180))
    cv2.imwrite('build/uv.png',im)
def headuv(X):
    """X in base space -> cylindrical front-weighted uv"""
    cx=np.array([0,0,C[2]-.95]);th=np.arctan2(X[...,0],X[...,2]-cx[2])
    u=.5+.5*np.sign(th)*(np.abs(th)/np.pi)**.72
    top=V[T][:,:,1].max()+.02;bot=C[1]-3.0
    t=np.clip((top-X[...,1])/(top-bot),0,1); v=1-t**.93
    return np.stack([u,v],-1)
def bake(S=2048):
    im=cv2.imread('ref/mona_full.jpg');LM=np.load('build/mona_lm.npy')[:,:2]
    x0,y0,W,H=CF['crop'];c=im[y0:y0+H,x0:x0+W].copy();lm=LM-[x0,y0]
    # --- crackle removal
    k=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
    cl=cv2.morphologyEx(c,cv2.MORPH_CLOSE,k(7));cl=cv2.morphologyEx(cl,cv2.MORPH_OPEN,k(7))
    cl=cv2.bilateralFilter(cl,9,30,7);cl=cv2.GaussianBlur(cl,(0,0),1.6)
    fine=cv2.medianBlur(cv2.fastNlMeansDenoisingColored(c,None,9,9,7,21),5)
    # keep crisp detail at eyes, nose base, mouth
    det=np.zeros((H,W),np.float32)
    for ids in ([33,133,159,145],[362,263,386,374],[61,291,0,17],[98,327,2]):
        q=lm[ids];m=q.mean(0);r=np.ptp(q,0)*[.75,1.3]+8
        yy,xx=np.mgrid[:H,:W];det=np.maximum(det,np.exp(-(((xx-m[0])/r[0])**2+((yy-m[1])/r[1])**2)**2))
    c2=(cl*(1-det[...,None]*.75)+fine*det[...,None]*.75).astype(np.uint8)
    # remove painted eyeballs
    em=np.zeros((H,W),np.uint8)
    RE=[33,7,163,144,145,153,154,155,133,173,157,158,159,160,161,246];LE=[263,249,390,373,374,380,381,382,362,398,384,385,386,387,388,466]
    for e in(RE,LE): cv2.fillPoly(em,[np.round(lm[e]).astype(int)],255)
    em=cv2.dilate(em,k(7));c2=cv2.inpaint(c2,em,6,cv2.INPAINT_TELEA)
    # skin mask (coords from 600,330 crop)
    poly=np.array([[118,235],[150,165],[200,118],[250,100],[325,112],[380,150],[425,215],[468,280],[492,350],[490,430],[478,520],[455,585],[415,632],[350,668],[285,678],[225,655],[178,605],[140,545],[112,470],[100,390],[97,300]])+[40,70]
    if WHO!='lisa':
        OV=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109];poly=np.round(lm[OV]).astype(int)
    mk=np.zeros((H,W),np.float32);cv2.fillPoly(mk,[poly],1.)
    if WHO=='pearl':   # keep the turban out of the skin
        q=cv2.cvtColor(cv2.GaussianBlur(c,(0,0),5).astype(np.float32)/255,cv2.COLOR_BGR2LAB);bad=((q[...,2]<4)&(q[...,0]<70)|(q[...,0]<14)).astype(np.uint8);bad[int(lm[159][1]):]&=(np.mgrid[:H,:W][1][int(lm[159][1]):]>lm[263][0]+20).astype(np.uint8);mk*=1-cv2.dilate(bad,k(23));mk=cv2.GaussianBlur(cv2.erode(mk,k(15)),(0,0),11)
    # --- delight + devarnish
    lab=cv2.cvtColor(c2.astype(np.float32)/255,cv2.COLOR_BGR2LAB)
    def low(x,s): return cv2.GaussianBlur(x*mk,(0,0),s)/(cv2.GaussianBlur(mk,(0,0),s)+1e-3)
    Lw=low(lab[...,0],55);Ld=lab[...,0]-Lw*CF['gain'][0];Lm=(Ld*mk).sum()/mk.sum()
    A=lab[...,1];Bc=lab[...,2];ref=lambda x:(x*mk).sum()/mk.sum()
    out=np.stack([CF['base'][0]+(Ld-Lm)*CF['gain'][1],CF['base'][1]+(A-low(A,60))*1.25+(low(A,60)-ref(A))*.25,CF['base'][2]+(Bc-low(Bc,60))*.55+(low(Bc,60)-ref(Bc))*.15],-1).astype(np.float32)
    out[...,0]=np.clip(out[...,0],22,80)
    src=out;cv2.imwrite('build/src.png',np.clip(cv2.cvtColor(src,cv2.COLOR_LAB2BGR)*255,0,255));0
    # zbuffer for visibility
    P=proj(V)-[x0,y0,0];P[:,2]*=1.;Z,_,_=raster(P,T,W,H)
    N=vnormals(V,T)
    uv=headuv(V);tt=T[(V[T][:,:,1].min(1)>C[1]-3.0)];
    # avoid seam-spanning triangles
    tt=tt[np.ptp(uv[tt][:,:,0],axis=1)<.4]
    Rr=np.linalg.norm((V-[0,0,C[2]-.95])[:,[0,2]],axis=1)
    _,I,B=raster(np.c_[uv[:,0]*(S-1),(1-uv[:,1])*(S-1),Rr],tt,S,S)
    m=I>=0;X=np.zeros((S,S,3));X[m]=(V[tt[I[m]]]*B[m][...,None]).sum(1);Nn=np.zeros((S,S,3));Nn[m]=(N[tt[I[m]]]*B[m][...,None]).sum(1)
    def samp(X,N):
        q=proj(X)-[x0,y0,0];mx=q[...,0].astype(np.float32);my=q[...,1].astype(np.float32)
        col=cv2.remap(src,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);w=cv2.remap(mk,mx,my,cv2.INTER_LINEAR)
        zz=cv2.remap(Z.clip(-50,50).astype(np.float32),mx,my,cv2.INTER_NEAREST)
        n=(N@R.T)[...,2]/(np.linalg.norm(N,axis=-1)+1e-9)
        return col,w*np.clip((n-.12)/.45,0,1)**1.3*(q[...,2]>zz-.07)
    c1,w1=samp(X,Nn);c2_,w2=samp(X*[-1,1,1],Nn*[-1,1,1])
    w1=gf(w1,3)*m;w2=gf(w2,3)*m
    # near side (x>0, her left) preferred, continuous crossover; asymmetry kept lightly
    a1=w1**2+1e-6;a2=(w2*.8)**2+1e-7;face=(c1*a1[...,None]+c2_*a2[...,None])/(a1+a2)[...,None]
    cov=np.clip(np.maximum(w1,w2)*1.5,0,1);cov=gf(cov,7)[...,None]
    rng=np.random.default_rng(3);nz=lambda s:(lambda q:(q-q.mean())/q.std())(gf(rng.standard_normal((S,S)),s,mode='wrap'))
    body=np.zeros((S,S,3));body[:]=CF['base']
    # body skin: chest a touch paler, warm at neck and ears
    y=X[...,1];neck=np.exp(-((y-(C[1]-1.15))/.35)**2);body[...,1]+=1.5*neck;body[...,0]+=1.5-2*neck
    # second flattening in uv space removes the painted light/shadow ramp at the edges
    cw=np.clip(np.maximum(w1,w2)*1.6,0,1);d0=gf(cw,60)+1e-3
    inner=gf((cv2.erode((cw>.35).astype(np.float32),k(41))),34)[...,None]
    fl=np.stack([gf(face[...,i]*cw,60)/d0 for i in range(3)],-1)
    keep=np.array([.42,.25,.1])*inner*CF['keep']
    face=body+(face-fl)*np.array([.66,.6,.3])*(.35+.65*inner)+(fl-body)*keep
    cov=np.clip(inner*1.25,0,1)
    alb=face*cov+body*(1-cov)
    # living colour: blood in cheeks, nose tip, chin, lids, lips; mottling; pores
    def blob(ids,r,amp,mir=True):
        cc=np.load('build/cor.npz');P3=np.mean([(V[cc['ci'][i]]*cc['cb'][i][:,None]).sum(0) for i in ids],0)
        o=np.zeros((S,S))
        for s in ([1,-1] if mir else [1]): o+=np.exp(-(((X-P3*[s,1,1])**2).sum(-1)/r**2))
        return amp*np.clip(o,0,1)
    red=blob([425],.42,5.5)+blob([4],.24,2.2,False)+blob([152],.25,2,False)+blob([374],.2,2)+blob([386],.17,2.5)
    red=red*CF['blush'];alb[...,1]+=red;alb[...,2]+=red*.1;alb[...,0]-=red*.35
    # lips mask from landmarks projected
    lp=[61,185,40,39,37,0,267,269,270,409,291,375,321,405,314,17,84,181,91,146]
    LMm=np.zeros((H,W),np.float32);cv2.fillPoly(LMm,[np.round(lm[lp]*[1,1]).astype(int)],1.);LMm=cv2.GaussianBlur(cv2.dilate(LMm,k(5)),(0,0),3.2)
    q=proj(X)-[x0,y0,0];lips=cv2.remap(LMm,q[...,0].astype(np.float32),q[...,1].astype(np.float32),cv2.INTER_LINEAR)*(Nn[...,2]>-.2)*(X[...,2]>C[2]-.4)*(np.abs(X[...,0])<.5)
    alb[...,1]+=lips*CF['lip'][0];alb[...,2]+=lips*CF['lip'][1];alb[...,0]-=lips*CF['lip'][2]
    alb[...,0]+=nz(1.2)*.55+nz(4)*.5+nz(22)*.8;alb[...,1]+=nz(9)*.55+nz(40)*.7;alb[...,2]+=nz(30)*.6
    # freckle-scale pigment
    fr=nz(2.2);alb[...,0]-=np.clip(fr-2.4,0,2)*2.2
    # the line where the lips meet
    cc_=np.load('build/cor.npz');LP=np.array([(V[cc_['ci'][i]]*cc_['cb'][i][:,None]).sum(0) for i in(78,191,80,81,82,13,312,311,310,415,308)]);LP=LP[np.abs(LP[:,1]-np.median(LP[:,1]))<.09];LP=LP[LP[:,2]>np.median(LP[:,2])-.35];hx=np.abs(LP[:,0]);o_=np.argsort(hx);pc=np.polyfit(hx[o_]**2,LP[o_,1],1);xs_=np.linspace(-hx.max()*.97,hx.max()*.97,60);LP=np.c_[xs_,np.polyval(pc,xs_**2),0*xs_]
    from scipy.interpolate import interp1d
    LPd=interp1d(np.linspace(0,1,len(LP)),LP,axis=0)(np.linspace(0,1,160));sel=np.where((m&(np.abs(X[...,1]-LP[:,1].mean())<.12)&(np.abs(X[...,0])<.4)&(X[...,2]>C[2]-.3)));dd=np.full((S,S),9.);dd[sel]=cKDTree(LPd*[1,1,.0]).query(X[sel]*[1,1,.0])[0]
    ln_=np.exp(-(dd/(.034 if WHO=='pearl' else .020))**2)[...,None]*.85;alb=alb*(1-ln_)+np.array([27,17,11.])*ln_
    # scalp: hair colour beyond hairline
    hl=np.load('build/cor.npz');top=(V[hl['ci'][10]]*hl['cb'][10][:,None]).sum(0)
    np.save('build/lm3.npy',np.array([(V[hl['ci'][i]]*hl['cb'][i][:,None]).sum(0) for i in range(478)]))
    ang=np.arctan2(np.abs(X[...,0]),X[...,2]-(C[2]-.95));hy=top[1]+.30-1.05*np.clip(ang/1.2,0,1.6)**2.8
    sc=1/(1+np.exp(-(y-hy-.11*np.clip((ang-.45)/.4,0,1)+nz(4)*.010)/.060));qf=np.clip((y-(C[1]-.75))/.45,0,1);sc*=qf*qf*(3-2*qf)*CF['scalp']
    np.savez('build/hair_line.npz',top=top)
    dark=np.array([14,9,10.]);alb=alb*(1-sc[...,None]*.93)+dark*sc[...,None]*.93
    # dilate into empties
    bgr=np.clip(cv2.cvtColor(alb.astype(np.float32),cv2.COLOR_LAB2BGR)*255,0,255).astype(np.uint8)
    miss=(~m).astype(np.uint8);bl=bgr.copy()
    for _ in range(12):
        dl=cv2.dilate(bl*(1-miss)[...,None],k(5));bl=np.where(miss[...,None]>0,dl,bl);miss=cv2.erode(miss,k(5))
    bl=np.where(miss[...,None]>0,np.array([120,150,190],np.uint8),bl)
    cv2.imwrite('build/skin.png',bl)
    # height -> normal (pores, fine lines, lip creases)
    po=-np.clip(nz(1.7)-.9,0,3)*.5+nz(3.2)*.22+nz(1.0)*.12
    po*=.55+.6*np.clip(red/5,0,1);ln=nz(1);ln=gf(rng.standard_normal((S,S)),[9,1.6]);ln/=ln.std()
    ht=po*(1-lips)*(1-sc)+lips*ln*.75
    gy,gx=np.gradient(ht);st=.55;nn=np.stack([-gx*st,gy*st,np.ones_like(gx)],-1);nn/=np.linalg.norm(nn,axis=-1,keepdims=True)
    cv2.imwrite('build/skin_n.png',((nn*.5+.5)*255).astype(np.uint8)[...,::-1])
    ro=.56+nz(3)*.02-lips*.2-blob([4],.22,.09,False)-blob([9],.4,.07,False)+sc*.3+np.clip(ln_[...,0]*1.6,0,1)*.6+np.exp(-(dd/.055)**2)*.3
    oc=np.ones((S,S))
    cv2.imwrite('build/skin_r.png',np.stack([np.zeros((S,S)),np.clip(ro,.2,1)*255,oc*255],-1).astype(np.uint8))
if __name__=='__main__':
    bake()
    a=cv2.imread('build/src.png');b=cv2.resize(cv2.imread('build/skin.png'),(860,860));b=cv2.imread('build/skin.png')[200:1100,480:1580];cv2.imwrite('build/bk.jpg',b);cv2.imwrite('build/srcv.jpg',a)
