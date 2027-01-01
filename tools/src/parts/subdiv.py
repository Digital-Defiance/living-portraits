# ---------- catmull clark
def subdiv(P,Q,loopuv=None,levels=1,shapes=(),extra=None):
    def run(P,uv):
        me=bpy.data.meshes.new('m');me.from_pydata(P.tolist(),[],[list(map(int,q)) for q in Q])
        if uv is not None: me.uv_layers.new(name='u').data.foreach_set('uv',np.concatenate(uv).ravel())
        ob=bpy.data.objects.new('o',me);bpy.context.scene.collection.objects.link(ob);md=ob.modifiers.new('s','SUBSURF');md.levels=levels;md.render_levels=levels;md.uv_smooth='NONE'
        dg=bpy.context.evaluated_depsgraph_get();e=ob.evaluated_get(dg);m=e.to_mesh()
        a=np.zeros(len(m.vertices)*3);m.vertices.foreach_get('co',a);v=a.reshape(-1,3)
        lv=np.zeros(len(m.loops),int);m.loops.foreach_get('vertex_index',lv);u=None
        if uv is not None: u=np.zeros(len(m.loops)*2);m.uv_layers[0].data.foreach_get('uv',u);u=u.reshape(-1,2)
        e.to_mesh_clear();bpy.data.objects.remove(ob);bpy.data.meshes.remove(me);return v,lv.reshape(-1,4),u
    v,q,u=run(P,loopuv);S=[run(s,None)[0] for s in shapes];return v,q,u,S
def region(mask_face):
    F=[(q,t) for q,t in zip(BF,BFT) if mask_face(q)];ids=np.unique([x for q,_ in F for x in q]);mp=-np.ones(len(V),int);mp[ids]=np.arange(len(ids))
    return ids,[[mp[x] for x in q] for q,_ in F],F
def split_uv(v,q,u,S=()):
    key=np.c_[q.ravel(),np.round(u*65535).astype(int)];un,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel()
    vi=q.ravel()[ix];qq=inv.reshape(-1,4);T=np.vstack([qq[:,[0,1,2]],qq[:,[0,2,3]]]);return vi,u[ix],T
G=GLB();JN=[G.node(name=b.replace('.','_'),translation=[float(x) for x in (JP[i]-(JP[JI[anc(B[b]['parent'])]] if b!='root' else 0))],children=[]) for i,b in enumerate(order)]
for i,b in enumerate(order):
    if b!='root': G.j['nodes'][JN[JI[anc(B[b]['parent'])]]]['children'].append(JN[i])
G.j['scenes'][0]['nodes'].append(JN[0])
ibm=np.tile(np.eye(4),(len(order),1,1));ibm[:,3,:3]=-JP
G.j['skins'].append(dict(joints=JN,inverseBindMatrices=G.acc(ibm.reshape(-1,16).astype('f4'),'MAT4',target=None),skeleton=JN[0]))
for n in G.j['nodes']:
    if n.get('children')==[]: del n['children']
def J(p,img,q=92): cv2.imwrite(p,img,[cv2.IMWRITE_JPEG_QUALITY,q,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]);return G.tex(p)
rd=lambda n:cv2.imread('build/'+n+'.png')
