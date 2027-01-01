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
P0=V[ids];v,q,u,SS=subdiv(P0,Q,luv,2,[P0+d[ids] for d in shp.values()])
vi,uu,T=split_uv(v,q,u);n=vnormals(v,np.vstack([q[:,[0,1,2]],q[:,[0,2,3]]]))
JJ,WW=wn(v);
G.mesh('fig_skin',W2(v[vi]),T,n[vi],np.c_[uu[:,0],1-uu[:,1]],JJ[vi],WW[vi],mat=mSkin,skin=0,morph={k:((s-v)*SC)[vi] for k,s in zip(shp,SS)});print('skin',len(vi),len(T))
