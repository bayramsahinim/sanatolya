src=open('td5/pg.py').read();src=src[:src.index("for n in('sup'")];exec(src);r=lambda v,a,b:np.clip((v-a)/(b-a),0,1)
for n in('duo',):
    s=cv2.imread(f'td5/ph/{n}0.png');x=cv2.imread(f'td5/ph/{n}.png');q=x.shape[1]/s.shape[1]
    if n=='gun':x=x[int(14*q):int(466*q),int(12*q):int(620*q)]
    if n=='hul':x=x[int(8*q):int(716*q)]
    x=x.astype(f32)/255;h,w=x.shape[:2];l=x@f32([.18,.50,.32])
    if n=='kan':l=x@f32([.10,.30,.60])
    a,b=np.percentile(l,(1,99.2 if n in('akh','drf') else 98.8));g=np.clip((l-a)/(b-a),0,1);g=g**(.8 if n in('gun','kan') else 1.);g=.45*g+.55*g*g*(3-2*g);y=g[...,None]*f32([1.,.985,.985]);hs=cv2.cvtColor(cv2.bilateralFilter(x,9,.1,7),cv2.COLOR_BGR2HSV);H_=((hs[...,0]+180)%360)-180;S_=hs[...,1];V_=hs[...,2]
    if n in('duo'):
        if n=='akh':
            P=[cv2.resize(p,(w,h),interpolation=cv2.INTER_CUBIC) for p in find(s,n)];yy=np.mgrid[0:h,0:w][0]/h;c=np.clip(G(cv2.dilate(P[1],np.ones((25,25))),8)*1.4-.1,0,1)*(yy>.55);k=r(H_,-18,-10)*r(H_,34,27)*r(S_,.45,.62)*r(V_,.10,.22)*c
        if n=='duo':yy,xx=np.mgrid[0:h,0:w]/f32(w/800.);k=r(H_,-26,-18)*r(H_,31,27)*r(S_,.70,.82)*r(V_,.10,.2)*((xx>488)&(((yy>186)&~((xx>655)&(xx<722)&(yy>250)&(yy<284)))|((yy<128)&(xx>585)&(xx<700))))
        if n=='drf':k=r(H_,-28,-20)*r(H_,16,9)*r(S_,.38,.55)*r(V_,.16,.3)
        if n=='hul':P=[cv2.resize(cv2.resize(p,(s.shape[1],s.shape[0]))[8:716],(w,h),interpolation=cv2.INTER_CUBIC) for p in find(s,n)];k=r(H_,85,100)*r(H_,185,172)*r(S_,.35,.5)*r(V_,.12,.25)*(np.mgrid[0:h,0:w][0]<h*.44)*(1-person(x,P[0]))
        e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7));k=G(cv2.morphologyEx(cv2.morphologyEx(f32(k),cv2.MORPH_CLOSE,e),cv2.MORPH_OPEN,e),1.2);v=x.max(2);v=np.clip(v/np.percentile(v[k>.5],92),0,1.15);k=k[...,None];rr=(.05+.95*v**.95)[...,None];y=y*(1-k)+k*(RED*np.clip(rr,0,1.1)+np.clip(g[...,None]-.75,0,1)*1.3)
    np.save(f'td5/p/{n}.npy',np.clip(y,0,1).astype(np.float16));q=np.uint8(np.clip(y,0,1)*255);R.append(cv2.resize(q,(int(w*620/h),620),interpolation=3));print(n,q.shape,flush=True)
cv2.imwrite('td5/f/ph4.jpg',np.hstack(R),[1,92])
