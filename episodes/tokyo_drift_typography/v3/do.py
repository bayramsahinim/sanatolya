"grade all the shots; a car the finder missed in one frame is taken from the frames beside it"
import sys,cv2,numpy as np;sys.path.insert(0,'td3');from paint import *;P.update(R=(56,.26,.46,.05,.78,1),T=(56,.34,.55,.08,.72,1))
j,n=int(sys.argv[1]),int(sys.argv[2]);cv2.setNumThreads(1);FR=[int(v) for v in sys.argv[4].split(':')] if len(sys.argv)>4 else None;only=sys.argv[3] if len(sys.argv)>3 else None
def ramp(v,a,b):return np.clip((v-a)/(b-a),0,1)
def rules(k,i):
    "by hand, frame by frame: where the coloured car is, and how pale it may be in the smoke"
    if k=='K':
        a,b=(float(np.interp(i,(6517,6519,6527,6535,6543),v)) for v in((92,88,104,82,74),(345,342,294,288,284)));y0=68 if i<6540 else 76;return (lambda x,y:ramp(x,a-4,a+3)*(1-ramp(x,b-3,b+4))*ramp(y,y0-3,y0+4)),(.34,.56,0.)
    if k=='C' and i<=2972:
        w_=float(np.interp(i,(2889,2912,2918,2940,2950),(0,0,1,1,0)));o_=(.72,.9,0.) if i>=2937 else (.36,.56,0.);lm=None
        if 2913<=i<=2935:X0,Y0=(float(np.interp(i,(2917,2922,2926,2929,2932),v)) for v in((182,178,143,131,107),(119,124,140,146,152)));lm=lambda x,y:ramp(np.hypot((x-X0)/30,(y-Y0)/17),.85,1.25)
        return lm,o_+(.15-.075*w_,.42-.19*w_,.035-.02*w_,24+10*w_)
    if k=='D':
        g=float(ramp(i,4922,4927)*(1-ramp(i,4942,4947)));y0=float(np.interp(i,(4924,4928,4932,4936,4940,4944),(122,124,119,115,122,126)));fade=1-float(ramp(i,4967,4977));return (lambda x,y:(1-g+g*ramp(y,y0-4,y0+5))*fade),(.9,.95,0.)+tuple(float(np.interp(i,(4946,4954,4962),v)) for v in((.15,.13,.07),(.42,.38,.22),(.03,.022,.010),(24,30,60)))+(g*.95,)
    if k!='A':return None,None
    if i<1854:
        b=float(np.interp(i,(1826,1831,1836,1841,1846),(215,200,152,92,-20)));return (lambda x,y:ramp(x,b-3,b+3)),(.38,.60,0.)
    b=float(np.interp(i,(1856,1861,1866,1871,1876,1881,1886,1891,1896,1901,1906,1911,1916,1921,1926,1931,1936,1941,1946,1951,1961,1972),(188,208,228,240,243,225,212,203,190,178,175,172,180,198,230,262,297,325,335,350,345,336)))
    return (lambda x,y:(1-ramp(x,b-3,b+4))*(ramp(y,88,94) if i>=1934 else 1.)*(1-ramp(i,1978,1995))),tuple(float(np.interp(i,(1955,1966,1975,1985,1998),v)) for v in((.36,.26,.12,.05,.04),(.58,.44,.26,.13,.10),(0,0,1,1,1)))
SH=dict(G=(262,320),H=(408,457),R=(1385,1412),A=(1826,2001),F=(2612,2678),C=(2889,3020),D=(4914,4984),T=(5542,5606),K=(6517,6546))
for k,(a,b) in SH.items():
    if only and k not in only:continue
    I=list(range(a,b));car={i:cv2.imread(f'td3/car/{i:05d}.png',0) for i in I};car={i:(np.zeros((400,960),np.uint8) if c is None else c) for i,c in car.items()};ar=np.array([(car[i]>127).mean() for i in I]);w=[white(cv2.imread(f'td3/src/{i:05d}.png'),0) for i in I];w=np.convolve(np.pad(w,12,'edge'),np.ones(25)/25,'valid')
    for q,i in enumerate(I):
        if q%n!=j or (FR and not FR[0]<=i<FR[1]):continue
        lo,hi=max(0,q-3),min(len(I),q+4);c=car[i]
        if ar[q]<.75*np.median(ar[lo:hi]):c=np.maximum(c,car[I[lo+int(np.argmin(abs(ar[lo:hi]-np.median(ar[lo:hi]))))]])
        if k=='C' and 2937<=i<=2950:c=c.copy();c[int(c.shape[0]*.24):,int(c.shape[1]*.62):]=255
        elif k=='C' and 2950<i<=2972:c=np.full_like(c,255)   # the car fills the picture here
        y,_=paint(cv2.imread(f'td3/hi/{i:05d}.jpg'),c,k,w[q],*rules(k,i));cv2.imwrite(f'td3/g/{i:05d}.jpg',np.uint8(np.clip(cv2.resize(y,(1920,800),interpolation=cv2.INTER_AREA if y.shape[1]>1920 else cv2.INTER_CUBIC),0,1)*255),[1,95])
    if j==0:print(k,'car area',np.round(ar[::max(1,len(ar)//10)],2).tolist(),flush=True)
