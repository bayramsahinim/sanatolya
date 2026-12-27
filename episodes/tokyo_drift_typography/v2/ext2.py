import cv2,glob,os
c=cv2.VideoCapture('uploads/clip.mp4')
c.set(1,1236)
for i in range(1236,1264):
    q,x=c.read();cv2.imwrite(f'td2/fr/{i:05d}.png',x[70:470])
