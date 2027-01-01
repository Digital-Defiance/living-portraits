# ---------- hands
wr=[jp(B['wrist'+s]['head']) for s in('.L','.R')];el=[jp(B['lowerarm01'+s]['head']) for s in('.L','.R')]
def armT(X,s): a=el[s];d=wr[s]-a;return ((X-a)@d)/(d@d)
for s,nm in enumerate('LR'):
    sg=1-2*s
    ids,Q,F=region(lambda q:(V[q][:,0]*sg).min()>2 and armT(V[q],s).min()>.80)
    v,q,_,_=subdiv(V[ids],Q,None,1);T=np.vstack([q[:,[0,1,2]],q[:,[0,2,3]]]);n=vnormals(v,T);JJ,WW=wn(v)
    col=np.tile([.52,.31,.20],(len(v),1))
    tips=[];
    for i in range(1,6):
        a=jp(B[f'finger{i}-3.{nm}']['head']);b=jp(B[f'finger{i}-3.{nm}']['tail']);d=np.linalg.norm(v-b,axis=1);col+=np.exp(-(d/.16)**2)[:,None]*[.05,-.045,-.035]
        for j in(1,2): kn=jp(B[f'finger{i}-{j+0}.{nm}']['tail']);col+=np.exp(-(np.linalg.norm(v-kn,axis=1)/.13)**2)[:,None]*[.02,-.03,-.025]
        # nails : dorsal side near tip
        ax=(b-a)/np.linalg.norm(b-a);pal=np.array([0,0,1.])
    col*=1+.05*(rng.standard_normal(len(v))[:,None])*0
    G.mesh('fig_hand_'+nm,W2(v),T,n,None,JJ,WW,col=col,mat=mHand,skin=0);print('hand',len(v))
