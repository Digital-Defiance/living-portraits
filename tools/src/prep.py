# Scales the painting for one person and finds the 478 face landmarks on it.  prep.py <painting.jpg> <scale> [name]
# A second likeness of the same person gets its own name (see fit2.py); the main painting is 'mona'.
import cv2,mediapipe as mp,numpy as np,sys
from mediapipe.tasks import python as P
from mediapipe.tasks.python import vision as V
im=cv2.imread(sys.argv[1]);k=float(sys.argv[2]);name=sys.argv[3] if len(sys.argv)>3 else 'mona'
o=V.FaceLandmarkerOptions(base_options=P.BaseOptions(model_asset_path='ref/face.task'),min_face_detection_confidence=.2,min_face_presence_confidence=.2);D=V.FaceLandmarker.create_from_options(o);h,w=im.shape[:2]
for s in(1,.5,.25):   # thick brushwork reads as a face only from a distance
    q=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA) if s<1 else im;r=D.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=q[:,:,::-1].copy()))
    if r.face_landmarks: break
L=np.array([[p.x*w,p.y*h,p.z*w] for p in r.face_landmarks[0]])*k;np.save(f'build/{name}_lm.npy',L)
if k!=1: im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
cv2.imwrite(f'ref/{name}_full.jpg',im,[1,95])
