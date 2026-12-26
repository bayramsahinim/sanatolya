import subprocess,numpy as np,wave
from scipy.signal import butter,sosfiltfilt,sosfilt
R=44100;O=3.0
def rd(f):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','2','-ar',str(R),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(np.float64)
o=rd('song.mp3');I=sum(rd(f'c/st_{k}.wav') for k in('drums','bass','other'))
E=10.65;y=np.zeros((int(E*R),2));bar=2.58;n=int(bar*R);L=I[:n].copy()
# the instrumental of the first bar as a run-up, heard as if from inside the car, the filter opening like a DJ mix
t=np.arange(n)/R;u=t/bar;C=[160,320,700,1600,4000,9000];B=[sosfiltfilt(butter(2,c,'low',fs=R,output='sos'),L,axis=0) for c in C];q=np.clip(u**1.3*(len(C)-1),0,len(C)-1.001);k=q.astype(int);w=q-k;S=np.stack(B)
ix=np.arange(n);z=S[k,ix]*(1-w)[:,None]+S[k+1,ix]*w[:,None];z*=(.45+.55*u)[:,None];z[:400]*=np.linspace(0,1,400)[:,None];z[-300:]*=np.linspace(1,0,300)[:,None];a=int((O-bar)*R);y[a:a+n]+=z
x=o[:int((E-O)*R)].copy();x[:200]*=np.linspace(0,1,200)[:,None];y[int(O*R):int(O*R)+len(x)]+=x
# key, starter, engine following the needle
rng=np.random.default_rng(2);tt=np.arange(int(3.7*R))/R
def click(at,f,g):
    m=int(.05*R);c=np.sin(2*np.pi*f*np.arange(m)/R)*np.exp(-np.arange(m)/R*90)+rng.normal(size=m)*np.exp(-np.arange(m)/R*260)*.7;i=int(at*R);y[i:i+m]+=(c*g)[:,None]
click(.18,900,.10);click(.42,520,.16)
rpm=np.interp(tt,[0,.45,.5,.80,.95,1.2,1.35,1.55,1.85,2.05,2.35,2.55,2.75,3.2,3.7],[0,0,.25,.28,.9,1.05,1.7,2.5,3.4,4.1,5.0,5.4,5.6,5.6,5.6]);ph=2*np.pi*np.cumsum(rpm*1000/60*2)/R;env=np.interp(tt,[0,.45,.5,.8,.95,1.3,2.4,2.9,3.35],[0,0,.35,.35,.9,.65,1,.7,0])
no=rng.normal(size=len(tt));e=sum(g*np.sin(ph*m+f) for m,g,f in((.5,.5,0),(1,1,.3),(1.5,.35,1),(2,.5,.7),(3,.22,2),(4,.12,1)))+.35*no*(.5+.5*np.sin(ph));e=np.tanh(e*.9);e=sosfilt(butter(2,1500,'low',fs=R,output='sos'),e);e=sosfilt(butter(2,45,'high',fs=R,output='sos'),e)*env*.085
d=int(.011*R);y[:len(e),0]+=e;y[d:len(e)+d,1]+=e
f=int(.35*R);y[-f:]*=np.linspace(1,0,f)[:,None]**1.4;print('peak',np.abs(y).max(),np.abs(o).max());y=np.clip(y,-.98,.98)
for a,b in((0,.5),(.5,1),(1,2),(2,3),(3,4),(4,7)):print(a,b,round(20*np.log10(np.sqrt((y[int(a*R):int(b*R)]**2).mean())+1e-9),1))
w=wave.open('mix7.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((y*32767).astype(np.int16).tobytes());w.close()
