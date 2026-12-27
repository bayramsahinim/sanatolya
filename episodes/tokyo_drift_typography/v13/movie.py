"New in v13, on top of ../v12: film shots run at an even speed, in-between pictures come from a learned model"
TL=json.load(open('td13/tl.json'))
def tidx(n):
    "film time of every stored picture; a doubled one gets the time it should have had"
    q=TL[n];return np.interp(np.arange(q['n']),q['K'],q['M'])
def rn(n,t,t0,t1,f0,f1):
    "even speed in film time from picture f0 to picture f1"
    T=tidx(n)+np.arange(TL[n]['n'])*1e-6;I=np.arange(len(T));a,b=np.interp((f0,f1),I,T);return float(np.interp(a+(b-a)*cl((t-t0)/(t1-t0)),T,I))
_RS=[None]
def rife(a,b,k):
    if _RS[0] is None:
        import onnxruntime as ort;o=ort.SessionOptions();o.intra_op_num_threads=int(os.environ.get('RT','1'));_RS[0]=ort.InferenceSession('rife/rife49.onnx',o)
    p=lambda x:np.ascontiguousarray(cv2.copyMakeBorder(x,0,8,0,0,cv2.BORDER_REPLICATE)[...,::-1].transpose(2,0,1)[None]).astype(f32)
    return np.ascontiguousarray(_RS[0].run(None,{'img0':p(a),'img1':p(b),'timestep':np.array([k],f32)})[0][0].transpose(1,2,0)[:1080,:,::-1]).clip(0,1)
def key(n,f):
    q=TL[n];u=float(np.interp(f,np.arange(q['n']),tidx(n)));M=q['M'];j=min(int(np.searchsorted(M,u+1e-6,side='right'))-1,len(M)-2);k=round((u-M[j])/(M[j+1]-M[j])*48)
    if k<=1:return q['K'][j],None,0
    if k>=47:return q['K'][j+1],None,0
    return q['K'][j],q['K'][j+1],k
@lru_cache(6)
def frk(n,a,b,k):
    if b is None:return ng(n,a)
    p=f'td13/i/{n}{a:03d}_{b:03d}_{k:02d}.jpg'
    if not os.path.exists(p):
        y=rife(ng(n,a),ng(n,b),k/48);z=f'{p[:-4]}_{os.getpid()}.jpg';cv2.imwrite(z,np.uint8(y*255+.5),[1,98,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,0x111111]);os.replace(z,p)
    return cv2.imread(p).astype(f32)/255
def fr(n,f):return frk(n,*key(n,f))
def nq(t,n,f,path=((0,960,540),),z=1.035,sh=.7):
    c=NFR[n];f=min(max(f,0),c-1)
    a=[p[0] for p in path];cx=float(np.interp(f,a,[p[1] for p in path]));cy=float(np.interp(f,a,[p[2] for p in path]));g,h=W/2/z,H/2/z;return lay_full(fr(n,f),z,min(max(cx,g),1920-g),min(max(cy,h),1080-h),hand(t,sh))
