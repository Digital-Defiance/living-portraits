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
IR=globals().get('IRIS',([.105,.043,.016],[.10,.05,.012]))
iris=np.array(IR[0])*(.45+.95*fib[...,None])*(1-.45*q_[...,None]**3)+np.array(IR[1])*np.exp(-((q_-.42)/.13)**2)[...,None]*(.5+.8*vn(70,4))[...,None]
limb=np.clip((q_-.80)/.2,0,1)[...,None];iris=iris*(1-.85*limb)
pup=1/(1+np.exp((q_-.36-.02*vn(40,6))/.018));iris*=(1-pup)[...,None]
scl=np.array(globals().get('SCLERA',[.52,.475,.44]))*(1-.13*np.clip((rr_-.5)*2,0,1)[...,None]);vein=np.clip(np.abs(gf(rng.standard_normal((E_,E_)),7)*30)*-1+.12,0,1)*np.clip((rr_-.62)*3,0,1);scl=scl-vein[...,None]*np.array([.1,.6,.6]);scl=scl*np.array([1,.975,.95])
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
    p_,t_2,n_,u_2=eyeball(r*.985);mi=G.mesh('fig_eyeball_'+nm,p_,t_2,n_,u_2,mat=mEye);G.j['scenes'][0]['nodes'].remove(mi)
    i=G.node(name='eye_'+nm,children=[mi],translation=[float(x) for x in c-hp],extras=dict(r=float(r)));G.j['nodes'][JN[JI['head']]].setdefault('children',[]).append(i)
G.save('build/figure.glb');import os;print('MB',os.path.getsize('build/figure.glb')/1e6,'height',(V[bv][:,1].max()-floor)*SC)
