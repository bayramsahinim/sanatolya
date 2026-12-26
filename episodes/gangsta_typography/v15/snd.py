"the band goes on after the last word (two passes of the same loop laid on each other, sample exact) and is turned down slowly"
import soundfile as sf,numpy as np,scipy.signal as S
w,sr=sf.read('v14/song.wav');v,_=sf.read('c/st_vocals.wav');m=min(len(w),len(v));b=w[:m]-v[:m];old,_=sf.read('v14/mix14.wav');T=28.8;n=int(T*sr);I=lambda t:int(round(t*sr));B=.64488
def lag(a,q,near,r=.03):
    "exact distance of two passes"
    x=b[I(a):I(a+q)].mean(1);y=b[I(a-near-r):I(a-near+q+r)].mean(1);c=S.correlate(y,x,'valid')/np.sqrt((x**2).sum()*S.fftconvolve(y**2,np.ones(len(x)),'valid'));k=int(c.argmax());return I(a)-(I(a-near-r)+k),float(c[k])
L1,c1=lag(13.4,2.4,10.318);L2,c2=lag(11.6,2.4,10.318);print('loop',L1/sr,round(c1,3),L2/sr,round(c2,3))
t=np.arange(n);a=lambda s:b[np.clip(s,0,m-1)]
band=.5*(a(t-L1)+a(t-L1-L2));o=np.zeros((n,2));o[:m]=w[:min(m,n)]
g=[float((b[I(q):I(q+.3)]*band[I(q):I(q+.3)]).sum()/(band[I(q):I(q+.3)]**2).sum()) for q in(20.5,21.0,21.4)];g=float(np.median(g));print('level',round(g,3))
x0,x1=21.70,21.84;u=np.clip((t/sr-x0)/(x1-x0),0,1);u=(u*u*(3-2*u))[:,None];o=o*(1-u)+band*g*u
d=v[I(21.33):I(21.80)].copy();e=I(.03);d[:e]*=np.linspace(0,1,e)[:,None];d[-3*e:]*=np.linspace(1,0,3*e)[:,None];print('word',[round(float(v[I(q):I(q+.08)].std()),3) for q in np.arange(21.2,22,.08)])
for j in range(6):
    s=S.sosfilt(S.butter(2,[230+40*j,5200-650*j],'band',fs=sr,output='sos'),d,axis=0)*.62*.74**j*[1-.35*(j%2==0),1-.35*(j%2==1)];p=I(21.33+B*(j+1));o[p:p+len(s)]+=s
s=S.sosfilt(S.butter(2,[380,3000],'band',fs=sr,output='sos'),d,axis=0)*.12*[.6,1];p=I(24.885);o[p:p+len(s)]+=s
ts=t/sr;q=np.clip((ts-24.9)/(28.75-24.9),0,1);o*=((1+np.cos(np.pi*q))/2*(1+.15*np.clip((ts-22)/.8,0,1)))[:,None]
o*=float(np.sqrt((old[I(5):I(18)]**2).mean()/(o[I(5):I(18)]**2).mean()));o[I(21.3):]=np.clip(o[I(21.3):],-.97,.97)
f=I(.15);z=I(21.1);mx=np.clip((t-z)/f,0,1)[:,None];o[:len(old)]=old[:n]*(1-mx[:len(old)])+o[:len(old)]*mx[:len(old)];sf.write('g5/mix.wav',o,sr)
r=lambda x:[(round(float(q),2),round(float(np.sqrt((x[I(q):I(q+.32)]**2).mean())),3)) for q in np.arange(19.8,28.6,.3225)];print(r(o),'peak',abs(o).max())
k=S.sosfilt(S.butter(4,110,'low',fs=sr,output='sos'),b.mean(1));print('kick per beat',[(round(.48+B*j,2),round(float(np.abs(k[I(.44+B*j):I(.44+B*j+.12)]).max()),2)) for j in range(34)])
