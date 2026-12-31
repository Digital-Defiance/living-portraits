import sys;sys.path.insert(0,'src')
from mh import *
import cv2,mediapipe as mp
from mediapipe.tasks import python as P
from mediapipe.tasks.python import vision as Vi
from scipy.optimize import lsq_linear
o=Vi.FaceLandmarkerOptions(base_options=P.BaseOptions(model_asset_path='ref/face.task'))
lmk=Vi.FaceLandmarker.create_from_options(o)
V0,vt,f,ft,g=base_body()
bf=[q for q,n in zip(f,g) if n=='body']; T=tris(bf)
bv=np.unique(T); 
def render(V,yaw=0,S=900,eyes=True):
    E,evt,ef,eft=eyes_fit(V); Te=tris(ef)
    A=np.vstack([V,E]);TT=np.vstack([T,Te+len(V)])
    c=np.array([0,V[bv][:,1].max()-1.15,0]);R=cv2.Rodrigues(np.array([0,yaw,0.]))[0]
    Q=(A-c)@R.T; s=S/3.0
    PP=np.stack([S/2+Q[:,0]*s,S/2-Q[:,1]*s,Q[:,2]],1)
    Z,I,B=raster(PP,TT,S,S)
    N=vnormals(A,TT)@R.T
    m=I>=0;n=(N[TT[I[m]]]*B[m][...,None]).sum(1)
    img=np.full((S,S,3),90.);L=np.array([-.35,.5,.8]);L/=np.linalg.norm(L)
    alb=np.array([[150,185,225]]*len(V)+[[235,235,240]]*len(E),float)
    # lips / iris / brows tint
    tex=cv2.imread(D+'eyes/materials/brown_eye.png')
    col=(alb[TT[I[m]]]*B[m][...,None]).sum(1)
    ei=I[m]-len(T);em=ei>=0
    Tet=tris(eft);uv=(evt[Tet[ei[em]]]*B[m][em][...,None]).sum(1);h,w=tex.shape[:2]
    col[em]=tex[np.clip(((1-uv[:,1]%1)*h).astype(int),0,h-1),np.clip((uv[:,0]%1*w).astype(int),0,w-1)]
    img[m]=col*(0.35+0.7*np.clip(n@L,0,1))[:,None]
    return np.clip(img,0,255).astype(np.uint8),PP,TT,I,B
if __name__=='__main__':
    # correspondence averaged from several yaws
    acc=np.zeros((478,3));wt=np.zeros(478);cor=[]
    im,PP,TT,I,B=render(V0);cv2.imwrite('build/r0.png',im)
    r=lmk.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=im[:,:,::-1].copy()))
    print('faces',len(r.face_landmarks))
    S=im.shape[0];ci=[];cb=[];ok=[]
    for i,p in enumerate(r.face_landmarks[0]):
        x,y=int(round(p.x*S)),int(round(p.y*S));k=I[y,x]
        ok.append(k>=0 and k<len(T));ci.append(TT[k]);cb.append(B[y,x]);cv2.circle(im,(x,y),2,(0,255,0),-1)
    ok=np.array(ok);print('on body',ok.sum());np.savez('build/cor.npz',ci=ci,cb=cb,ok=ok);cv2.imwrite('build/r0lm.png',im)
