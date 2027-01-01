import json,struct,numpy as np
class GLB:
    def __init__(s): s.b=bytearray();s.j=dict(asset={'version':'2.0','generator':'lisa'},scene=0,scenes=[{'nodes':[]}],nodes=[],meshes=[],accessors=[],bufferViews=[],materials=[],textures=[],images=[],samplers=[{'magFilter':9729,'minFilter':9987,'wrapS':10497,'wrapT':10497}],skins=[],buffers=[{}],extensionsUsed=['KHR_mesh_quantization'],extensionsRequired=['KHR_mesh_quantization'])
    def view(s,by,target=None,stride=None):
        while len(s.b)%4: s.b.append(0)
        o=len(s.b);s.b+=by;v=dict(buffer=0,byteOffset=o,byteLength=len(by))
        if target:v['target']=target
        if stride:v['byteStride']=stride
        s.j['bufferViews'].append(v);return len(s.j['bufferViews'])-1
    def acc(s,a,typ,norm=False,target=34962,mm=False):
        ct={'f4':5126,'u2':5123,'u4':5125,'i1':5120,'u1':5121,'i2':5122}[a.dtype.str[1:]]
        stride=None;raw=a
        if a.ndim==2:
            r=a.itemsize*a.shape[1]
            if r%4: raw=np.zeros((len(a),a.shape[1]+(4-r%4)//a.itemsize),a.dtype);raw[:,:a.shape[1]]=a;stride=raw.itemsize*raw.shape[1]
        d=dict(bufferView=s.view(raw.tobytes(),target,stride if target==34962 else None),componentType=ct,count=len(a),type=typ)
        if norm:d['normalized']=True
        if mm:d['min']=[float(x) for x in a.min(0)];d['max']=[float(x) for x in a.max(0)]
        s.j['accessors'].append(d);return len(s.j['accessors'])-1
    def sparse(s,d):
        i=np.where(np.abs(d).max(1)>2e-6)[0]
        if len(i)==0: i=np.array([0])
        v=d[i].astype('f4');lo=np.minimum(v.min(0),0);hi=np.maximum(v.max(0),0)
        s.j['accessors'].append(dict(componentType=5126,count=len(d),type='VEC3',min=[float(x) for x in lo],max=[float(x) for x in hi],sparse=dict(count=len(i),indices=dict(bufferView=s.view(i.astype('u4').tobytes()),componentType=5125),values=dict(bufferView=s.view(v.tobytes())))))
        return len(s.j['accessors'])-1
    def tex(s,path):
        by=open(path,'rb').read();mt='image/png' if path.endswith('png') else 'image/jpeg'
        s.j['images'].append(dict(bufferView=s.view(by),mimeType=mt));s.j['textures'].append(dict(source=len(s.j['images'])-1,sampler=0));return len(s.j['textures'])-1
    def mat(s,**k): s.j['materials'].append(k);return len(s.j['materials'])-1
    def node(s,**k): s.j['nodes'].append(k);return len(s.j['nodes'])-1
    def mesh(s,name,P,T,N=None,uv=None,J=None,W=None,col=None,tan=None,mat=0,morph=None,skin=None,extras=None):
        a={'POSITION':s.acc(P.astype('f4'),'VEC3',mm=True)}
        if N is not None:a['NORMAL']=s.acc(np.round(np.clip(N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12),-1,1)*32767).astype('i2'),'VEC3',True)
        if tan is not None:a['TANGENT']=s.acc(np.round(np.clip(np.c_[tan,np.ones(len(tan))],-1,1)*32767).astype('i2'),'VEC4',True)
        if uv is not None:a['TEXCOORD_0']=s.acc(uv.astype('f4'),'VEC2')
        if col is not None:a['COLOR_0']=s.acc(np.round(np.clip(col,0,1)*255).astype('u1'),'VEC4' if col.shape[1]==4 else 'VEC3',True)
        if J is not None:
            w=np.round(W*255).astype(int);w[:,0]+=255-w.sum(1)
            a['JOINTS_0']=s.acc(J.astype('u1'),'VEC4');a['WEIGHTS_0']=s.acc(w.astype('u1'),'VEC4',True)
        it=T.astype('u2' if len(P)<65535 else 'u4').ravel()
        p=dict(attributes=a,indices=s.acc(it,'SCALAR',target=34963),material=mat);m=dict(name=name,primitives=[p])
        if morph:
            p['targets']=[{'POSITION':s.sparse(d)} for d in morph.values()]
            m['weights']=[0]*len(morph);m['extras']={'targetNames':list(morph)}
        s.j['meshes'].append(m);n=dict(name=name,mesh=len(s.j['meshes'])-1)
        if skin is not None:n['skin']=skin
        if extras:n['extras']=extras
        i=s.node(**n);s.j['scenes'][0]['nodes'].append(i);return i
    def save(s,p):
        while len(s.b)%4:s.b.append(0)
        s.j['buffers'][0]['byteLength']=len(s.b);j={k:v for k,v in s.j.items() if v!=[]}
        js=json.dumps(j,separators=(',',':'),allow_nan=False).encode();js+=b' '*(-len(js)%4)
        with open(p,'wb') as f:
            f.write(struct.pack('<4sII',b'glTF',2,28+len(js)+len(s.b)));f.write(struct.pack('<I4s',len(js),b'JSON'));f.write(js);f.write(struct.pack('<I4s',len(s.b),b'BIN\0'));f.write(s.b)
