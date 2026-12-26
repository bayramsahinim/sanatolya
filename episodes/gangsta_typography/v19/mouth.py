import cv2,numpy as np,mediapipe as mp,json
from mediapipe.tasks.python import vision,BaseOptions
D=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path='lip/face.task'),num_faces=1,min_face_detection_confidence=.2,min_face_presence_confidence=.2))
R={}
for i in range(241,564):
    x=cv2.imread(f'v11/mg/{i:04d}.png')
    if x is None:continue
    r=D.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=x[...,::-1].copy()))
    if not r.face_landmarks:continue
    p=np.array([(q.x*x.shape[1],q.y*x.shape[0]) for q in r.face_landmarks[0]]);R[i]=float(np.linalg.norm(p[13]-p[14])/np.linalg.norm(p[10]-p[152])*100)
json.dump(R,open('lip/o.json','w'));print(len(R))
