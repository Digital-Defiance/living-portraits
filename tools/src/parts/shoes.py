# ---------- shoes
for si,nm in enumerate('LR'):
    sg=1-2*si;ids,Q,F=region(lambda q:(V[q][:,0]*sg).min()>0 and V[q][:,1].max()<floor+1.0)
    v,q,_,_=subdiv(V[ids],Q,None,0);T=np.vstack([q[:,[0,1,2]],q[:,[0,2,3]]]);A=adj(T,len(v));v2=v+vnormals(v,T)*.09
    for _ in range(25): v2+= (A@v2-v2)*.5
    v2+=vnormals(v2,T)*.1;v2[:,1]=np.maximum(v2[:,1],floor-.02);JJ,WW=wn(v2);G.mesh('fig_shoe_'+nm,W2(v2),T,vnormals(v2,T),None,JJ,WW,mat=mShoe,skin=0)
