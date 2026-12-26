import cv2,numpy as np,sys
f32=np.float32;cv2.setNumThreads(1)
def rd(i):return cv2.imread(f'v11/ref/f/{i:04d}.png')
Y0,Y1,X0,X1=588,712,70,650
def tmask(x):
    "strokes and glow of the burnt-in caption, looked for only in its own strip; words are centred on x=360"
    c=x[Y0:Y1,X0:X1].astype(np.int16);B,G,R=c[...,0],c[...,1],c[...,2];g=cv2.cvtColor(x[540:760,X0:X1],6)
    mag=np.minimum(R,B)-G;cy=np.minimum(G,B)-R;ye=np.minimum(R,G)-B-np.maximum(0,(R-G)*2);k=cv2.getStructuringElement(2,(27,27));th=cv2.morphologyEx(cv2.GaussianBlur(g,(0,0),1),cv2.MORPH_TOPHAT,k).astype(np.int16)[Y0-540:Y1-540];g=g[Y0-540:Y1-540];sat=c.max(2)-c.min(2)
    def loc(v,t):v=v.astype(f32);return (v-cv2.GaussianBlur(v,(0,0),30))>t
    blue=B-np.maximum(R,G)
    col=((mag>40)&loc(mag,28))|((cy>40)&loc(cy,30))|((ye>70)&loc(ye,45));wh=(th>40)&(sat<85)&(g>105)
    o=np.zeros(col.shape,np.uint8);H_=o.shape[0]
    for m,wm in((col,565),(wh,330)):
        m=cv2.morphologyEx(np.uint8(m)*255,cv2.MORPH_OPEN,np.ones((2,2),np.uint8));n,l,st,ce=cv2.connectedComponentsWithStats(m)
        for a in range(1,n):
            X,Y,Wd,Hh,A=st[a]
            if A<14 or Hh<9 or Hh>84 or Wd>wm or (Y<=1 and Hh>50) or (Y+Hh>=H_-1 and Hh>30) or X<=1 or X+Wd>=X1-X0-1:continue
            if Wd<7 and Hh>62:continue
            o[l==a]=255
    # keep the run of letters that contains the centre
    col_=cv2.dilate(o,np.ones((1,31),np.uint8)).max(0)>0;w0=360-X0
    if not col_[w0-22:w0+23].any():return np.zeros(x.shape[:2],np.uint8),None
    a=w0+int(np.argmin(np.abs(np.where(col_[w0-22:w0+23])[0]-22)))*0
    idx=np.where(col_)[0];a=idx[np.argmin(np.abs(idx-w0))];l=r=a
    while l>0 and col_[l-1]:l-=1
    while r<len(col_)-1 and col_[r+1]:r+=1
    o[:,:l]=0;o[:,r+1:]=0;ys,xs=np.where(o>0)
    if len(xs)<20:return np.zeros(x.shape[:2],np.uint8),None
    e0,e1=w0-xs.min(),xs.max()-w0;yy0,yy1=np.percentile(ys,[3,97]);
    M=np.zeros(x.shape[:2],np.uint8);M[Y0:Y1,X0:X1]=o;return M,(e0,e1,int(yy0)+Y0,int(yy1)+Y0)
CUT=[1,39,94,128,183,241,319,369,434,526,563]
BOX=[(68,92,262,592,668),(93,97,108,594,664),(247,258,92,592,672),(259,272,92,590,668)]
def masks():
    n=562;R=[tmask(rd(i)) if i else None for i in range(1,n+1)];S=np.zeros((n,1280,720),np.uint8);
    # a missing half of a word is mirrored as a box; neighbours showing the same word help each other
    for i in range(n):
        M,b=R[i];M=M.copy()
        if b:
            e0,e1,a,c=b;e=max(e0,e1)
            if e0<e-20 and e<150:M[a:c+1,360-e:360-e0]=255
            if e1<e-20 and e<150:M[a:c+1,360+e1:360+e+1]=255
            for j in(-2,-1,1,2):
                if 0<=i+j<n and R[i+j][1]:
                    q=R[i+j][1]
                    if abs(q[0]-e0)<16 and abs(q[1]-e1)<16 and abs(q[2]-a)<14:M|=R[i+j][0]
        elif 0<i<n-1:
            if R[i-1][1]:M|=R[i-1][0]
            if R[i+1][1]:M|=R[i+1][0]
        ys,xs=np.where(M>0)
        if len(xs):M[int(np.percentile(ys,2)):int(np.percentile(ys,98))+1,xs.min():xs.max()+1]=255   # the whole word as one block
        for a,b_,hw,y0,y1 in BOX:
            if a<=i+1<=b_:M[:]=0;M[y0:y1,360-hw:360+hw]=255
        S[i]=cv2.dilate(M,cv2.getStructuringElement(2,(15,19)))
    return S,[r[1] for r in R]
def shots(n):
    p=None;d=[0]
    for i in range(1,n+1):
        s=cv2.resize(rd(i),(90,160),interpolation=3).astype(f32)
        if p is not None:d.append(np.abs(s-p).mean())
        p=s
    return np.array(d)
if __name__=='__main__':
    S,b=masks();np.savez_compressed('v11/mask.npz',S=np.packbits(S>0,axis=2));print('without text',[i+1 for i in range(562) if not S[i].any()]);o=[]
    for i in list(range(2,560,7)):
        x=rd(i);y=x.copy();y[S[i-1]>0]=(0,255,0);z=np.vstack([x[570:720,95:625],y[570:720,95:625]]);cv2.putText(z,str(i),(4,20),0,.7,(0,255,0),2);o.append(cv2.resize(z,None,fx=.48,fy=.48))
    while len(o)%10:o.append(o[0]*0)
    cv2.imwrite('v11/tm.jpg',np.vstack([np.hstack(o[i:i+10]) for i in range(0,len(o),10)]))
