# ---------- head skin
E='expression/units/caucasian/'
blink=target(E+'eye-left-closure')+target(E+'eye-right-closure')
smile=target(E+'mouth-corner-puller')*.8+(target(E+'eye-left-slit')+target(E+'eye-right-slit'))*.3
brow=target(E+'eyebrows-left-inner-up')+target(E+'eyebrows-right-inner-up')
mopen=target(E+'mouth-parling')
shp={'blink':blink,'smile':smile,'browUp':brow,'speak':mopen}
ylo=clav[1]-2.0
ids,Q,F=region(lambda q:V[q][:,1].min()>ylo and np.abs(V[q][:,0]).max()<sh[0]+.5 and neck_s(V[q]).max()>(-.7 if np.abs(V[q][:,0]).max()<1.05 else .02))
uvv=BK.headuv(VP);luv=[]
for q,_ in F:
    u=uvv[q].copy()
    if np.ptp(u[:,0])>.5: u[u[:,0]<.5,0]+=1
    luv.append(u)
P0=V[ids]
if WHO in('durer','pareja'): P0=P0+.35*(target('mouth/mouth-upperlip-volume-incr')+target('mouth/mouth-lowerlip-volume-incr'))[ids]   # his full lips
v,q,u,SS=subdiv(P0,Q,luv,2,[P0+d[ids] for d in shp.values()])
vi,uu,T=split_uv(v,q,u);n=vnormals(v,np.vstack([q[:,[0,1,2]],q[:,[0,2,3]]]))
JJ,WW=wn(v);skc=None
if WHO!='lisa':   # the inside of the mouth is in shadow
    lp_=np.load('build/lm3.npy')+hoff;my0=(lp_[13][1]+lp_[14][1])/2;mk_=np.where((np.abs(v[:,0])<.5)&(np.abs(v[:,1]-my0)<.3)&(v[:,2]>C2[2]-1.2))[0];tm_=cKDTree(v[mk_][:,:2]);zl=np.array([v[mk_[i]][:,2].max() for i in tm_.query_ball_point(v[mk_][:,:2],.035)]);oc_=ss_(.022,.060,zl-v[mk_][:,2])*(np.abs(v[mk_][:,1]-my0)<.17)*(1-ss_(.30,.37,np.abs(v[mk_][:,0])));skc=np.ones((len(v),3));skc[mk_]=1-oc_[:,None]*np.array([.90,.965,.965])*{'cecilia':.55,'pareja':.55,'vincent':.55,'pearl':.65}.get(WHO,1);print('mouth verts shaded',(oc_>.5).sum())

if WHO=='vincent':
    sc_=scar(v);skc=skc*(1-sc_[:,None]*np.array([.05,.28,.25]));v=v+n*(sc_*.012)[:,None];n=vnormals(v,np.vstack([q[:,[0,1,2]],q[:,[0,2,3]]]))
G.mesh('fig_skin',W2(v[vi]),T,n[vi],np.c_[uu[:,0],1-uu[:,1]],JJ[vi],WW[vi],col=None if skc is None else skc[vi],mat=mSkin,skin=0,morph={k:((s-v)*SC)[vi] for k,s in zip(shp,SS)});print('skin',len(vi),len(T))
