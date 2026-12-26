import sys;sys.path.insert(0,'v11')
from lam import *
def msk(i,g=9):
    m=np.zeros((1280,720),np.uint8);m[480:820]=cv2.imread(f'v11/m2/{i:04d}.png',0);t=tight(i);m=np.maximum(m,t)
    # only what belongs to the word itself
    ys,xs=np.where(t>0)
    if len(xs):
        b=np.zeros_like(m);b[max(0,int(np.percentile(ys,1))-16):int(np.percentile(ys,99))+18]=255;m&=b
    return cv2.dilate(m,cv2.getStructuringElement(2,(g,g)))
if __name__=='__main__':
    if sys.argv[1]=='t':
        z=[]
        for i in map(int,sys.argv[2:]):
            m=msk(i);x=rd(i);g=x.copy();g[m>0]=(0,255,0);y=lama(i,m);q=np.vstack([v[500:780,160:560] for v in(x,g,cv2.imread(f'v11/mg/{i:04d}.png'),y)]);cv2.putText(q,str(i),(4,24),0,.9,(0,255,0),2);z.append(q)
        cv2.imwrite(f'v11/lt{sys.argv[2]}.jpg',np.hstack(z))
    else:
        for a in sys.argv[2:]:
            a,b=map(int,a.split('-'))
            for i in range(a,b+1):
                m=msk(i)
                if 351<=i<=368:                                              # lips stay as filmed, only the cheek is repaired
                    import lam;m[:,372:]=0;f=f'v11/cl_old/{i:04d}.png';o_=lam.rd;lam.rd=lambda j:cv2.imread(f);y=lama(i,cv2.dilate(m,np.ones((5,5),np.uint8)));lam.rd=o_
                else:y=lama(i,m)
                cv2.imwrite(f'v11/mg/{i:04d}.png',y)
