import cv2,mediapipe as mp,numpy as np
from mediapipe.tasks import python as P
from mediapipe.tasks.python import vision as V
im=cv2.imread('ref/mona_full.jpg');h,w=im.shape[:2]
o=V.FaceLandmarkerOptions(base_options=P.BaseOptions(model_asset_path='ref/face.task'),output_facial_transformation_matrixes=True)
r=V.FaceLandmarker.create_from_options(o).detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=im[:,:,::-1].copy()))
L=np.array([[p.x*w,p.y*h,p.z*w] for p in r.face_landmarks[0]]);np.save('build/mona_lm.npy',L);print(L.shape,r.facial_transformation_matrixes[0])
v=im.copy()
for i,p in enumerate(L): cv2.circle(v,(int(p[0]),int(p[1])),2,(0,255,0),-1)
cv2.imwrite('build/lm.jpg',v[330:1080,600:1200])
