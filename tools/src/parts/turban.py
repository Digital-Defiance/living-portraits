# ---------- turban: the band edge follows the one traced off the painting
hz=C2[2]-.95;o0=np.array([0,C2[1]+.25,hz-.05])
hid=np.array([i for i in bv if V[i,1]>C2[1]-1.1]);tm=np.zeros(len(V),bool);tm[hid]=True;tm[em_>.30]=False;ht_=BT[tm[BT].all(1)]
rng2=np.random.default_rng(4);ar=np.linalg.norm(np.cross(V[ht_[:,1]]-V[ht_[:,0]],V[ht_[:,2]]-V[ht_[:,0]]),axis=1)
ti=rng2.choice(len(ht_),90000,p=ar/ar.sum());HPs=(V[ht_[ti]]*rng2.dirichlet([1,1,1],90000)[...,None]).sum(1)-o0
rl=np.linalg.norm(HPs,axis=1);hdT=cKDTree(HPs/rl[:,None])
def headR(d):
    i=hdT.query_ball_point(d,.055);return np.array([np.percentile(rl[k],92) if len(k) else np.nan for k in i])
def fillaz(r):   # bridge the gap the ear leaves, from the head on either side of it
    k=~np.isnan(r);return np.interp(np.arange(len(r)),np.where(k)[0],r[k]) if k.any() else r
nu,nv=360,110;az=np.linspace(-np.pi,np.pi,nu+1);R0=np.array([1.15+0*a for a in az])
for _ in range(6):
    e0=np.arctan2(C2[1]+edge_y(az)-o0[1],R0);d=np.c_[np.sin(az)*np.cos(e0),np.sin(e0),np.cos(az)*np.cos(e0)];R0=fillaz(headR(d))*np.cos(e0)
def dirs(a,e): return np.stack([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)],-1)
vv=np.linspace(0,1,nv+1);Aa,Vv=np.meshgrid(az,vv);Ee=e0[None]*(1-Vv)+np.pi/2*Vv
Dg=dirs(Aa,Ee);Rh=headR(Dg.reshape(-1,3)).reshape(Aa.shape);Rh=np.array([fillaz(r) for r in Rh])
def wr(X,s):
    q=gf(np.pad(X[:,:-1],((0,0),(40,40)),mode='wrap'),s,mode='nearest')[:,40:-40];return np.c_[q,q[:,:1]]
Rs=np.maximum(wr(Rh,(7,10))-.02,wr(Rh,(3,5)));Rs[:,-1]=Rs[:,0]
# folds run from the brow back and down behind the ear, on both sides
back=np.clip((np.abs(Aa)-.5)/1.6,0,1);ab_=np.sqrt(Aa**2+.09);q=Vv*7.5+2.5*np.tanh(ab_/2.5)*1.25+.35*np.sin(np.sin(Aa)*2.3+1)+.25*np.sin(Vv*9+1.7*np.sin(Aa))
rg=lambda x:(1-np.abs(np.sin(x)))**1.6
fold=rg(q*1.55)*.055+rg(q*3.4+1+np.sin(Aa*3)*.6)*.028+rg(q*6.1+2)*.010
lip=1-np.exp(-Vv/.030);thk=(.03+.065*lip)*(1+.5*back)+.06*np.clip(1-Vv*4,0,1)*np.sin(np.clip(Vv*4,0,1)*np.pi)
R=Rs+thk+1.3*fold*(.35+.65*np.clip(Vv*7,0,1))*np.clip((1-Vv)*3,0,1);R[-1]=R[-1].mean();R=wr(R,(.7,.7));R[:,-1]=R[:,0]
def grid(P,nu,nv): 
    idx=np.arange((nv+1)*(nu+1)).reshape(nv+1,nu+1);return np.vstack([np.c_[idx[:-1,:-1].ravel(),idx[1:,1:].ravel(),idx[1:,:-1].ravel()],np.c_[idx[:-1,:-1].ravel(),idx[:-1,1:].ravel(),idx[1:,1:].ravel()]])
# Vermeer's two blues: pale where the light falls on the band, deep ultramarine behind, with a ragged border, darker in every fold
bd_=np.abs(Aa)+.55*(Vv-.25)+.16*np.sin(Vv*23+3*np.sin(Aa*2))+.09*np.sin(Vv*57+Aa*9);mx_=ss_(.78,1.10,bd_)[...,None];fd_=np.clip(fold/.085,0,1)[...,None]
tc_=(np.array([.235,.345,.52])*(1-mx_)+np.array([.040,.082,.235])*mx_)*(.52+.62*fd_)
P=(o0+Dg*R[...,None]).reshape(-1,3);T=grid(P,nu,nv);n=vnormals(P,T);e_=np.arange(nv+1)*(nu+1);m=n[e_]+n[e_+nu];n[e_]=m;n[e_+nu]=m;n[-(nu+1):]=[0,1,0]
if ((P-o0)*n).sum(1).mean()<0: n=-n;T=T[:,::-1]
hd1=lambda k:(np.tile([JI['head'],0,0,0],(k,1)),np.tile([1.,0,0,0],(k,1)))
JJ,WW=hd1(len(P));G.mesh('fig_turban',W2(P),T,n,np.c_[Aa.ravel()/np.pi*1.5+Vv.ravel()*2,Vv.ravel()*2.2],JJ,WW,col=np.clip(tc_.reshape(-1,3),0,1),mat=mBlue,skin=0);print('turban',len(P))
from scipy.interpolate import RegularGridInterpolator
Ri=RegularGridInterpolator((vv,az),R,bounds_error=False,fill_value=None)
def wrapR(d):
    a=np.arctan2(d[...,0],d[...,2]);e=np.arcsin(np.clip(d[...,1],-1,1));e1=np.interp(a,az,e0);return Ri(np.stack([np.clip((e-e1)/(np.pi/2-e1),0,1),a],-1))
# ---------- yellow cloth: over the crown into a knot, then the long tail
yel=np.array([.64,.415,.17]);blu=np.array([.30,.40,.60])
nu2,nv2=150,90;S_,W_=np.meshgrid(np.linspace(0,1,nu2+1),np.linspace(-1,1,nv2+1));
el=np.radians(56+(158-56)*S_);hw=np.interp(S_,[0,.10,.25,.5,.8,1],[.10,.42,.62,.68,.48,.30])
off_=W_*hw+.10*np.sin(S_*np.pi)
D=np.stack([np.sin(off_),np.sin(el)*np.cos(off_),np.cos(el)*np.cos(off_)],-1)
arch=np.sqrt(np.clip(1-W_**2,0,1));bump=np.interp(S_,[0,.08,.4,.72,.9,1],[.10,.12,.17,.30,.34,.26])
q=W_*4.2+S_*3.2+.5*np.sin(S_*5+W_*2);fo=rg(q*1.0)*.06+rg(q*2.1+1)*.026+rg(q*4.1)*.008
ends=np.clip(S_/.30,0,1);ends=ends*ends*(3-2*ends)
RR=wrapR(D)-.07+(bump*arch**.8+(.05+fo)*np.clip(arch*2.2,0,1))*ends;P=(o0+D*RR[...,None]).reshape(-1,3);T=grid(P,nu2,nv2);n=vnormals(P,T)
if ((P-o0)*n).sum(1).mean()<0:n=-n;T=T[:,::-1]
JJ,WW=hd1(len(P));cv_=(.55+.52*np.clip(fo/.08,0,1)).ravel()[:,None];uvx=np.c_[W_.ravel()*1.2,S_.ravel()*0]
G.mesh('fig_crown',W2(P),T,n,uvx,JJ,WW,col=np.clip(yel*cv_,0,1),mat=mTail,skin=0)
kn=o0+dirs(np.pi,np.radians(30))*(wrapR(dirs(np.pi,np.radians(30))[None])[0]+.10)
back_z=lambda y:V[bv][(np.abs(V[bv][:,1]-y)<.25)&(np.abs(V[bv][:,0]-.4)<.45)][:,2].min()
ys=[kn[1]+.22,kn[1]+.05,kn[1]-.45,C2[1]-.55,C2[1]-.95,C2[1]-1.4,C2[1]-1.85];zs=[kn[2]+.18,kn[2]-.16,kn[2]-.22]+[min(back_z(y)-.34,kn[2]+.25) for y in ys[3:]];xs=[0,.08,.20,.34,.44,.52,.57]
cs=CubicSpline(np.linspace(0,1,len(ys)),np.c_[xs,ys,zs]);nu3,nv3=170,120;s=np.linspace(0,1,nv3+1);cl_=cs(s);cl_[:,2]=gf(cl_[:,2],5);tn=np.gradient(cl_,axis=0);tn/=np.linalg.norm(tn,axis=1,keepdims=True)
sx=np.array([1.,0,0]);bx=sx-tn*(tn@sx)[:,None];bx/=np.linalg.norm(bx,axis=1,keepdims=True);bz=np.cross(tn,bx)
wd=np.interp(s,[0,.08,.2,.5,.93,1],[.19,.25,.24,.29,.37,.37]);dp=np.interp(s,[0,.08,.2,.5,1],[.16,.21,.15,.115,.12]);P=[];co=[]
for j in range(nv3+1):
    th=np.linspace(0,2*np.pi,nu3+1);pl=(.55*np.sin(th*8+1.4*np.sin(s[j]*4))+.4*np.sin(th*13+2+s[j]*3)+.25*np.sin(th*21+s[j]*5));a_=.055+.030*s[j]
    x=np.cos(th)*(wd[j]+pl*a_*.35);z=np.sin(th)*(dp[j])+np.sin(th)*pl*a_*1.1+.05*np.sin(np.cos(th)*7+s[j]*3)*s[j]
    hem=.06*np.sin(th*5+1)*np.clip((s[j]-.85)/.15,0,1);P.append(cl_[j]+bx[j]*x[:,None]+bz[j]*z[:,None]+tn[j]*hem[:,None])
    k=1/(1+np.exp(-(s[j]-.80+.025*np.sin(th*3+1)+.012*np.sin(th*11))/.008));sd=np.clip(.80+.42*pl,.30,1.2);co.append((yel*(1-k[:,None])+blu*k[:,None])*sd[:,None])
P=np.array(P).reshape(-1,3);co=np.array(co).reshape(-1,3);T=grid(P,nu3,nv3);n=vnormals(P,T);e_=np.arange(nv3+1)*(nu3+1);m=n[e_]+n[e_+nu3];n[e_]=m;n[e_+nu3]=m
ce=np.repeat(cl_,nu3+1,0)
if ((P-ce)*n).sum(1).mean()<0:n=-n;T=T[:,::-1]
sv=np.repeat(s,nu3+1);w=np.clip(1-(sv-.12)/.75,0,1);w=w*w*(3-2*w);JJ=np.tile([JI['head'],JI['spine01'],JI['neck02'],0],(len(P),1));wm=np.minimum(w,1-w)*.7;WW=np.c_[w-wm/2,1-w-wm/2,wm,0*w]
G.mesh('fig_tail',W2(P),T,n,np.c_[np.tile(np.linspace(0,1,nu3+1)*2,nv3+1),sv],JJ,WW,col=np.clip(co,0,1),mat=mTail,skin=0);print('tail',len(P))
# ---------- the pearl, on both ears, hung from its own node so it can swing
for sg,nm in((1,'L'),(-1,'R')):
    e=V[bv];k=np.array([i for i in bv if i<13380 and V0_[i,0]*sg>.80 and abs(V0_[i,2]-hz)<.40 and abs(V0_[i,1]-C2[1])<.85]);k=k[np.argsort(V0_[k,1])[:4]];lo=V[k].mean(0)+[sg*.02,0,0];print('lobe',nm,lo-C2)
    piv=lo+[sg*.012,.045,.02];r=.086;L_=.10
    a=np.linspace(0,np.pi,41);b=np.linspace(0,2*np.pi,49);Al,Be=np.meshgrid(a,b,indexing='ij');drop=1+.20*np.exp(-(Al/.42)**2)
    X=np.stack([np.sin(Al)*np.cos(Be),np.cos(Al)*drop,np.sin(Al)*np.sin(Be)],-1).reshape(-1,3)*r-[0,L_+r,0];T=grid(X,48,40);n=vnormals(X,T);c_=X+[0,L_+r,0]
    if (c_*n).sum(1).mean()<0:n=-n;T=T[:,::-1]
    m1=G.mesh('fig_pearl_'+nm,X*SC,T,n,mat=mPearl);G.j['scenes'][0]['nodes'].remove(m1)
    a=np.linspace(0,2*np.pi,33);b=np.linspace(0,2*np.pi,13);Al,Be=np.meshgrid(a,b,indexing='ij');rr1,rr2=.048,.0085
    X=np.stack([(0*Al)+np.sin(Be)*rr2,np.cos(Al)*(rr1+rr2*np.cos(Be))-.055,np.sin(Al)*(rr1+rr2*np.cos(Be))],-1).reshape(-1,3);T=grid(X,12,32);n=vnormals(X,T)
    m2=G.mesh('fig_hook_'+nm,X*SC,T,n,mat=mGold);G.j['scenes'][0]['nodes'].remove(m2)
    i=G.node(name='pearl_'+nm,children=[m1,m2],translation=[float(x) for x in (W2(piv[None])[0]-JP[JI['head']])]);G.j['nodes'][JN[JI['head']]].setdefault('children',[]).append(i)
