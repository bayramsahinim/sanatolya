"the ending, only from the record itself: the song runs on into its own instrumental bars and is turned down slowly"
import soundfile as sf,numpy as np,scipy.signal as S
w,sr=sf.read('ak/song.wav');vb,_=sf.read('ak/vb.wav');vo,_=sf.read('ak/vo.wav');S0=67.08;B=.64063;T=31.0;I=lambda t:int(round(t*sr));n=I(T);OFF=I(107.63-.03744)
a=w[I(S0):I(S0)+n].copy();b=w[I(S0)+OFF:I(S0)+OFF+n].copy()
q=I(S0)+OFF+np.arange(n)-I(197);k=(q>=0)&(q<len(vo));late=np.clip((np.arange(n)/sr-29.2)/.1,0,1);b[k]-=vo[q[k]]*late[k][:,None]          # the singer comes back there: not in our film
x0,x1=I(25.34),I(25.53);r=slice(I(25.32),I(25.5));ma=S.sosfiltfilt(S.butter(3,200,'low',fs=sr,output='sos'),a[I(25.2):I(25.6)],axis=0);mb=S.sosfiltfilt(S.butter(3,200,'low',fs=sr,output='sos'),b[I(25.2):I(25.6)],axis=0);g=float((ma*mb).sum()/(mb*mb).sum());print('level of the outro against our bar',round(g,3))
u=np.clip((np.arange(n)-x0)/(x1-x0),0,1);u=(u*u*(3-2*u))[:,None];o=a*(1-u)+b*g*u
word=vb[I(24.34+S0-78):I(25.24+S0-78)].copy();e=I(.05);word[:e]*=np.linspace(0,1,e)[:,None];word[-2*e:]*=np.linspace(1,0,2*e)[:,None]
for j,gg in enumerate((.36,.24,.15)):
    d=S.sosfilt(S.butter(2,[260,3600-700*j],'band',fs=sr,output='sos'),word,axis=0)*gg*[1-.35*(j==0),1-.35*(j==1)];p=I(24.34+B*(2+j));o[p:p+len(d)]+=d
t=np.arange(n)/sr;v=np.clip((t-26.9)/(30.95-26.9),0,1);o*=((1+np.cos(np.pi*v))/2*(1+.20*np.clip((t-25.5)/.9,0,1)))[:,None];o[:I(.004)]*=np.linspace(0,1,I(.004))[:,None]
old,_=sf.read('ak/mix.wav');o*=float(np.sqrt((old[I(5):I(20)]**2).mean()/(o[I(5):I(20)]**2).mean()));sf.write('ak3/mix3.wav',o,sr)
print('same as before until 24 s:',float(np.abs(o[:I(24)]-old[:I(24)]).max()),'peak',round(float(abs(o).max()),3));print([(round(float(x),1),round(float(np.sqrt((o[I(x):I(x+.32)]**2).mean())),3)) for x in np.arange(23.4,30.9,.32)])
d=np.abs(np.diff(o.mean(1)));print('largest jump 25.2-25.7',round(float(d[I(25.2):I(25.7)].max()),3),'elsewhere 20-25',round(float(d[I(20):I(25)].max()),3))
