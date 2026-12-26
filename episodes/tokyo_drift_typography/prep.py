import sys,cv2,numpy as np
f32=np.float32;RED=np.array([.085,.045,.86],f32)
def G(x,s):return cv2.GaussianBlur(x,(0,0),s)
def paint(x,car=True,lo=1.,hi=99.,gm=.85,blue=False,st=.42):
    "black and white, and every coloured panel of a car becomes the red of the page"
    b=x.astype(f32)/255;l=b@f32([.18,.50,.32]);u=l[::4,::4];p,q=np.percentile(u,[lo,hi]);g=np.clip((l-p)/(q-p),0,1)**gm;g=.5*g+.5*g*g*(3-2*g);g=np.clip(g+.35*(g-G(g,2.)),0,1);o=g[...,None]*f32([.985,.985,1.])
    if car:
        h=cv2.cvtColor(b,cv2.COLOR_BGR2HSV);H,S,V=h[...,0],h[...,1],h[...,2];w=((H<58)|(H>335)).astype(f32)
        if blue:w=np.maximum(w,((H>195)&(H<262)).astype(f32))
        m=G(w*np.clip((S-st)/.2,0,1)*np.clip((V-.12)/.15,0,1),1.2);v=np.clip(V/np.percentile(V[m>.5],88) if (m>.5).sum()>500 else V,0,1.25);c=RED*(v[...,None]**1.15)*1.06+np.clip(v-.92,0,1)[...,None]*.9;o=o*(1-m[...,None])+c*m[...,None]
    return np.clip(o,0,1.05)
if __name__=='__main__':
    OFF=dict(evo=(0,0),z=(797,0),rx=(1652,0),post=(2507,0),sky=(0,480),duo=(724,480),guy=(1595,480),lean=(2450,480),wide=(0,960),face=(1138,960),pair=(1993,960))
    ER=dict(rx=[[(1182,0),(2000,0),(2000,87),(1500,84),(1420,87),(1355,88),(1300,108),(1182,108)]],
     sky=[[(0,343),(235,343),(235,419),(170,423),(130,432),(100,460),(60,481),(30,493),(0,505)],[(398,438),(483,437),(478,466),(395,464)],[(300,385),(362,385),(364,400),(360,437),(300,440)]],
     guy=[[(1140,343),(1449,343),(1449,480),(1500,545),(1500,570),(1481,595),(1476,690),(1140,690)]],
     lean=[[(1893,440),(1985,440),(1985,541),(1940,540),(1893,537)]],
     wide=[[(0,686),(140,686),(131,860),(133,1030),(0,1030)],[(577,765),(660,765),(660,882),(612,888),(590,878),(574,850)]],
     )
    PX=dict(face=[(1084,300),(1082,350),(1085,410),(1110,470),(1135,530),(1141,555),(1128,575),(1103,588),(1101,600),(1115,625),(1114,640),(1105,655),(1119,680),(1106,720),(1119,770),(1113,795),(1096,820),(1060,835),(1000,850),(970,870),(950,900),(935,930),(905,955),(880,990),(858,1030),(880,1080),(920,1160),(960,1240),(990,1325),(1328,1325),(1370,1210),(1410,1140),(1470,1070),(1520,1010),(1520,940),(1498,890),(1465,830),(1432,787),(1300,785),(1240,765),(1222,740),(1212,650),(1195,600),(1195,520),(1160,460),(1185,350),(1190,300)])
    R=[]
    for k,(ox,oy) in OFF.items():
        if len(sys.argv)>1 and k not in sys.argv[1:]:continue
        x=cv2.imread(f'td/p/{k}.png');a=cv2.imread(f'td/p/{k}_a.png',0).astype(f32)/255;h,w=a.shape;s=h/480
        a=np.clip((a-.45)/.45,0,1);q=np.zeros((h,w),np.uint8)
        for p in ER.get(k,[]):cv2.fillPoly(q,[np.int32([((u*3600/2576-ox)*s,(v*1440/1030-oy)*s) for u,v in p])],255)
        if k in PX:cv2.fillPoly(q,[np.int32(PX[k])],255)
        a=a*(1-G(q.astype(f32)/255,2.));o=paint(x,k not in('guy','face','pair'),blue=k=='sky')
        n,L,st,_=cv2.connectedComponentsWithStats(np.uint8(a>.3));keep=[i for i in range(1,n) if st[i,4]>.0025*h*w];a=a*G(np.isin(L,keep).astype(f32),1.5) if k!='post' else a
        np.save(f'td/p/{k}.npy',np.dstack([o,a]).astype(np.float16));y=o*a[...,None]+np.array([.94,.955,.965])*(1-a[...,None]);R.append(cv2.resize(np.uint8(np.clip(y,0,1)*255),(int(w*480/h),480),interpolation=3))
    if len(sys.argv)>1:sys.exit()
    row=lambda r:(lambda z:cv2.copyMakeBorder(z,0,0,0,max(0,3600-z.shape[1]),cv2.BORDER_CONSTANT)[:,:3600])(np.hstack(r))
    cv2.imwrite('td/f/ph2.jpg',np.vstack([row(R[:4]),row(R[4:8]),row(R[8:])]))
