# ---------- hands: nails, knuckle creases and tendons are modelled, pores come from the shader
wr=[jp(B['wrist'+s]['head']) for s in('.L','.R')];el=[jp(B['lowerarm01'+s]['head']) for s in('.L','.R')]
def armT(X,s): a=el[s];d=wr[s]-a;return ((X-a)@d)/(d@d)
nrmz=lambda a:a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-9)
HC=dict(durer=[.50,.30,.20],cecilia=[.60,.38,.27],lisa=[.52,.31,.20],pearl=[.56,.335,.23],vincent=[.50,.275,.17],pareja=[.27,.125,.062])[WHO];HD=dict(durer=.9,cecilia=.5,lisa=.8,pearl=.55,vincent=1.5,pareja=1.1)[WHO]   # colour, how weathered
for s,nm in enumerate('LR'):
    sg=1-2*s
    ids,Q,F=region(lambda q:(V[q][:,0]*sg).min()>2 and armT(V[q],s).min()>.80)
    v,q,_,_=subdiv(V[ids],Q,None,2);T=np.vstack([q[:,[0,1,2]],q[:,[0,2,3]]]);n=vnormals(v,T);JJ,WW=wn(v)
    col=np.tile(HC,(len(v),1)).astype(float);h=np.zeros(len(v));J3=lambda i,j,e='head':jp(B[f'finger{i}-{j}.{nm}'][e])
    across=nrmz(J3(2,1)-J3(5,1));fd=J3(3,2)-wr[s];dor=np.cross(fd,across);dor=dor if dor[0]*sg+dor[1]*.5>0 else -dor;dor=nrmz(dor)
    back=np.clip(n@dor,0,1)
    for i in range(1,6):
        a,b=J3(i,3),J3(i,3,'tail');ax=nrmz(b-a);L_=np.linalg.norm(b-a);dr=dor if i>1 else across*.80+dor*.60;dr=nrmz(dr-ax*(dr@ax));sd_=np.cross(ax,dr)
        rel=v-a;t_=rel@ax/L_;w_=rel@sd_;up=rel@dr;near_=np.linalg.norm(rel-np.outer(t_*L_,ax),axis=1)<.24;tipz=t_[near_&(t_<1.6)].max() if near_.any() else 1
        hw=np.abs(w_[near_&(t_>.4*tipz)&(t_<.8*tipz)]).max()*.74;cy=.66*tipz;sh_=((np.abs(w_)/hw)**2.6+(np.abs(t_-cy)/(.345*tipz))**3.2)
        nail=near_&(up>0)&(n@dr>.15)&(t_>.2);m=np.where(nail,1/(1+np.exp((sh_-1)/.10)),0);rim=np.where(nail,np.exp(-((sh_-1.12)/.22)**2),0)
        h+=m*.009-rim*.011;free=np.where(nail,ss_(.90*tipz,.97*tipz,t_),0);lun=np.where(nail,np.exp(-((t_-.40*tipz)/(.07*tipz))**2-(w_/(hw*.6))**2),0)
        nc=np.array(HC)*[1.10,1.16,1.22];nc=nc*(1-.25*lun[:,None])+np.array([.68,.56,.46])*.25*lun[:,None];nc=nc*(1-.6*free[:,None])+np.array([.66,.56,.44])*.6*free[:,None];col=col*(1-m[:,None])+nc*m[:,None];col*=(1-.22*rim)[:,None]
        col+=(np.exp(-(np.linalg.norm(v-b,axis=1)/.16)**2)*(1-m))[:,None]*[.035,-.030,-.022]
        for j in(1,2,3):                                  # creases over each joint, rosy skin on top
            k=J3(i,j);e=J3(i,j,'tail');x_=nrmz(e-k);r_=v-k;u=r_@x_;rad=np.linalg.norm(r_-np.outer(u,x_),axis=1);nr_=rad<(.22 if j>1 else .30);dd_=dor if i>1 else dr;bk=np.clip(n@dd_,0,1)*nr_;pl=np.clip(-(n@dd_),0,1)*nr_
            g=np.exp(-(u/.085)**2);h+=-(np.abs(np.sin(u*62+1.2*np.sin((r_@np.cross(x_,dd_))*14)))**5)*.0075*g*bk*HD*(j>1)+.014*np.exp(-(u/.10)**2)*bk*(j==1);h-=.010*np.exp(-(u/.014)**2)*pl*(j>1);col+=(g*bk)[:,None]*np.array([.018,-.026,-.022])*(1.1 if j>1 else .9);col*=(1-.12*np.exp(-(u/.014)**2)*pl)[:,None]
    for i in range(2,6):                                  # tendons fan from the wrist
        k=J3(i,1);d=k-wr[s];L_=np.linalg.norm(d);d/=L_;r_=v-wr[s];u=r_@d/L_;lat=np.linalg.norm(r_-np.outer(u*L_,d)-np.outer(r_@dor,dor),axis=1);h+=.013*HD**.5*np.exp(-(lat/.038)**2)*ss_(.15,.5,u)*(1-ss_(.86,1.02,u))*back
    if HD>1: 
        ve=np.abs(np.sin(v@across*9+1.5*np.sin(v@nrmz(fd)*4)))**14*back*ss_(.1,.3,(v-wr[s])@nrmz(fd)/np.linalg.norm(fd))*(1-ss_(.5,.8,(v-wr[s])@nrmz(fd)/np.linalg.norm(fd)));h+=ve*.007;col+=ve[:,None]*[-.03,-.008,.0]
    v=v+n*h[:,None];n=vnormals(v,T)
    G.mesh('fig_hand_'+nm,W2(v),T,n,None,JJ,WW,col=np.clip(col,0,1),mat=mHand,skin=0);print('hand',len(v))
