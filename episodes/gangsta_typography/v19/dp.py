"which source picture stands at which film frame, so that the mouth opens on the syllables and rests in the gaps (half frames)"
import json,numpy as np,soundfile as sf
from scipy.signal import butter,sosfiltfilt
from scipy.ndimage import gaussian_filter1d as g1,maximum_filter1d as mx
R={int(k):v for k,v in json.load(open('lip/o.json')).items()}
v,sr=sf.read('c/st_vocals.wav');v=v.mean(1) if v.ndim>1 else v;s=sosfiltfilt(butter(4,[250,3200],'band',fs=sr,output='sos'),v)
N=720;h=sr//100;e=np.sqrt(np.add.reduceat(s[:len(s)//h*h]**2,np.arange(0,len(s)//h*h,h))/h);e=g1(e,1.6);loc=np.maximum(mx(e,90),e.max()*.12);E=np.clip((e/loc-.12)/.62,0,1)
T=np.array([np.interp((n/25+.020+.03)*100,np.arange(len(E)),E) for n in range(N)])                # lips lead the sound a little
S={5:(302,317.5,10.80,13.0,None),6:(320,367,12.52,15.28,17),7:(370,432,14.56,17.48,15),8:(435,524,17.28,21.36,12),9:(527,561,20.84,23.04,None)}
out={}
for k,(a,b,t0,t1,lim) in S.items():
    P=np.arange(a*2,b*2+1)/2;I=np.arange(int(a)-1,int(b)+2);o=np.array([R.get(i,np.nan) for i in I]);bad=np.isnan(o)
    if k==6:bad|=(I>=326)&(I<=343)
    o=np.interp(I,I[~bad],np.clip(o[~bad],0,16));o=np.interp(P,I,o);un=np.interp(P,I,bad.astype(float))
    lo,hi=np.percentile(o[un<.5],[8,90]);o=np.clip((o-lo)/(hi-lo),0,1);n0,n1=int(round(t0*25)),int(round(t1*25));F=np.arange(n0,n1);V=np.arange(-3,6);M=len(P)
    ac,tu={5:(.12,.0),6:(.06,.05),7:(.02,.05),8:(.03,.02),9:(.06,.0)}[k];D=np.full((M,len(V)),1e9);B=[]
    def cost(n):
        c=(o-T[n])**2*(1-un)+.22*un
        if lim:c=c+5*(np.clip(np.abs(P-n)-lim,0,None)/4)**2
        if k==8 and n/25>20.95:c=c+(np.clip(516-P,0,None)/3)**2
        if k==9 and n/25<21.3:c=c+(np.clip(P-536,0,None)/3)**2
        return c
    vc=.012*(V-2.)**2+(.12 if k==6 else .06)*(V==0);D[:]=cost(n0)[:,None]
    for n in F[1:]:
        c=cost(n);Q=np.full_like(D,1e9);bk=np.zeros(D.shape,int)
        for j,w in enumerate(V):
            best=np.full(M,1e9);arg=np.zeros(M,int)
            for i in range(max(0,j-2),min(len(V),j+3)):
                x=D[:,i]+ac*(V[i]-w)**2+tu*(V[i]*w<0)+tu*(V[i]>0)*(w<=0);m=x<best;best[m]=x[m];arg[m]=i
            src=np.arange(M)-w;ok=(src>=0)&(src<M);Q[ok,j]=best[src[ok]]+vc[j]+c[ok];bk[ok,j]=arg[src[ok]]
        B.append(bk);D=Q
    p,j=np.unravel_index(D.argmin(),D.shape);path=[p]
    for bk in B[::-1]:i=bk[p,j];p-=V[j];j=i;path.append(p)
    path=path[::-1];q=P[path];base=np.clip(F,a,b)
    if k==5:base=np.interp(F/25,[10.96,12.96],[300,317.5])
    r=lambda z:round(float(np.corrcoef(np.interp(z,P,o),T[F])[0,1]),2);err=lambda z:round(float(np.abs(np.interp(z,P,o)-T[F]).mean()),2)
    print('shot',k,'corr before',r(base),'after',r(q),'error',err(base),'->',err(q),'max shift',np.abs(q-F).max() if lim else '-','turns',int((np.diff(np.sign(np.diff(q)))!=0).sum()))
    out[k]={int(n):float(x) for n,x in zip(F,q)}
json.dump(out,open('g9/pos.json','w'))
