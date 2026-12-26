"the ending: band plays one more bar under the last word, breathes, and lands on the home chord"
import soundfile as sf,numpy as np,scipy.signal as S
w,sr=sf.read('ak/song.wav');ib,_=sf.read('ak/ib.wav');vb,_=sf.read('ak/vb.wav');S0=67.08;B=.64063;T=31.0;n=int(T*sr);I=lambda t:int(round(t*sr));o=np.zeros((n,2));F=lambda t:I(t+S0-78)
bp=lambda x,a,b:S.sosfilt(S.butter(2,[a,b],'band',fs=sr,output='sos'),x,axis=0)
def add(x,t,g=1.):p=I(t);j=min(n,p+len(x));o[p:j]+=x[:j-p]*g
def fade(x,a,b):
    x=x.copy();a,b=I(a),I(b)
    if a:x[:a]*=np.linspace(0,1,a)[:,None]
    if b:x[-b:]*=np.linspace(1,0,b)[:,None]
    return x
def room(x,sec,dec,lo=160,hi=5200,seed=2):
    t=np.arange(I(sec))/sr;r=np.random.default_rng(seed).normal(size=(len(t),2))*np.exp(-t*dec)[:,None]*np.clip(t/.012,0,1)[:,None];r=bp(r,lo,hi);r/=np.sqrt((r**2).sum(0));return np.stack([S.fftconvolve(x[:,i],r[:,i]) for i in(0,1)],1)
C1,ST,HIT=25.26,27.215,27.88
add(fade(w[I(S0):I(S0+C1+.03)],0,.03),0)
k=float(np.sqrt((w[I(S0+24):I(S0+25)]**2).mean()/((ib+vb)[F(24):F(25)]**2).mean()));print('gain of the separated band',round(k,3))
band=ib[F(C1):F(ST)+I(.05)]*k;add(fade(band,.03,.05),C1);add(fade(vb[F(C1):F(C1)+I(.14)]*k,.03,.10),C1)
# the band stops on the last beat: only its room and the word are left
add(room(fade(ib[F(ST-.5):F(ST)]*k,.05,.02),1.0,5.0)*.30,ST-.5)
word=bp(fade(vb[F(24.34):F(25.24)]*k,.01,.06),170,7000);last=None
for j,g in enumerate((.80,.62,.50)):
    d=bp(word,170+60*j,7000-1500*j);p=(-.35,.35,0.)[j];d=d*[1-max(0,p),1+min(0,p)];add(d,24.34+B*(2.0+j)+.035-.0,g);add(room(d,1.6,3.2,seed=5+j)*.35,24.34+B*(2.0+j)+.035,g)
# breath in before the last stroke
m=I(.60);x=room(fade(ib[F(25.30):F(25.9)]*k,.0,.05),1.2,3.4)[:I(1.2)][::-1][-m:];add(x*(np.linspace(0,1,m)**2.2)[:,None],HIT-.60,.9)
# the last stroke: beginning of the bar on the home chord, long hall, deep note under it
h=ib[F(25.315):F(25.315)+I(.62)]*k;h=fade(h,.002,.30);add(h,HIT,1.25);tail=room(ib[F(25.32):F(25.90)]*k,4.2,1.15,120,4200,9);add(fade(tail[:I(3.4)],.01,1.4),HIT,1.15)
t=np.arange(I(3.0))/sr;f0=51.9+0*t;ph=2*np.pi*np.cumsum(f0+46*np.exp(-t*26))/sr;sub=(np.sin(ph)*np.exp(-t*1.7)*np.clip(t/.003,0,1))[:,None]*[.42,.42];add(sub,HIT)
nz=np.random.default_rng(3).normal(size=(I(1.6),2))*np.exp(-np.arange(I(1.6))/sr*4.2)[:,None];add(bp(nz,900,7500),HIT,.055)
add(room(bp(word,300,3800)*1.,3.,1.5,300,3500,12)*.20,HIT+.02)
o[-I(.9):]*=(np.linspace(1,0,I(.9))**1.3)[:,None];o[:I(.004)]*=np.linspace(0,1,I(.004))[:,None]
# the film before the ending keeps the loudness it had; only the ending is caught by a soft ceiling
old,_=sf.read('ak/mix.wav');g=float(np.sqrt((old[I(5):I(20)]**2).mean()/(o[I(5):I(20)]**2).mean()));o*=g;pk=.80;e=I(C1);y=o[e:];a=np.abs(y).max(1);env=S.sosfiltfilt(S.butter(1,18,'low',fs=sr,output='sos'),np.maximum.accumulate(a[::1])*0+np.array(__import__('scipy.ndimage',fromlist=['x']).maximum_filter1d(a,I(.012))));y=y*np.minimum(1,pk/np.maximum(env,1e-6))[:,None];o[e:]=np.clip(y,-.89,.89)
sf.write('ak3/mix.wav',o,sr)
print('difference to before (until 24 s)',float(np.abs(o[:I(24)]-old[:I(24)]).max()));print([(round(float(x),1),round(float(np.sqrt((o[I(x):I(x+.2)]**2).mean())),3)) for x in np.arange(23.4,31.3,.2)],'peak',abs(o[e:]).max(),abs(o[:e]).max())
