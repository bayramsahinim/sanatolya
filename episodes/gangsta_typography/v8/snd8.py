import subprocess,numpy as np,wave
from scipy.signal import butter,sosfiltfilt,sosfilt
R=44100;O=4.0;E=11.95
def rd(f,ch=2):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac',str(ch),'-ar',str(R),'-'],capture_output=True).stdout,np.float32).reshape(-1,ch).astype(np.float64)
bp=lambda x,a,b,n=2:sosfilt(butter(n,[a,b],'band',fs=R,output='sos'),x,axis=0)
o=rd('song.mp3');I=sum(rd(f'c/st_{k}.wav') for k in('drums','bass','other'))
N=int(E*R);y=np.zeros((N,2));bar=2.58;n=int(bar*R);L=I[:n].copy();t=np.arange(n)/R;u=t/bar
C=[160,320,700,1600,4000,9000];S=np.stack([sosfiltfilt(butter(2,c,'low',fs=R,output='sos'),L,axis=0) for c in C]);q=np.clip(u**1.3*(len(C)-1),0,len(C)-1.001);k=q.astype(int);w=q-k;ix=np.arange(n);z=S[k,ix]*(1-w)[:,None]+S[k+1,ix]*w[:,None];z*=(.40+.50*u)[:,None];z[:400]*=np.linspace(0,1,400)[:,None];z[-300:]*=np.linspace(1,0,300)[:,None];a=int((O-bar)*R);y[a:a+n]+=z
x=o[:N-int(O*R)].copy();x[:200]*=np.linspace(0,1,200)[:,None];y[int(O*R):int(O*R)+len(x)]+=x
rng=np.random.default_rng(5)
def add(x,at,g,fi=.004,fo=.05):
    x=x*g;a=int(fi*R);b=int(fo*R);x[:a]*=np.linspace(0,1,a)[:,None];x[-b:]*=np.linspace(1,0,b)[:,None];i=int(at*R);m=min(len(x),N-i);y[i:i+m]+=x[:m]
nm=lambda x:x/np.abs(x).max()
# ignition (recording), from the first crank on
ig=nm(rd('sfx/1541.mp3'));e=np.abs(ig).mean(1);s0=np.argmax(e>.08)/R;print('crank at',s0);add(ig[int((s0-.01)*R):int((s0+1.25)*R)].copy(),.46,.42,fo=.45)
add(nm(rd('sfx/1558.mp3'))[int(.05*R):int(.40*R)].copy(),.08,.10)
# the running engine: a recorded idle played faster as the needle climbs
idl=rd('sfx/1535.mp3');idl=nm(idl[int(4.2*R):int(7.8*R)]);tt=np.arange(int(3.35*R))/R;T=tt+1.02
rpm=np.interp(T,[1.0,1.25,1.7,1.85,2.35,2.55,2.85,3.05,3.35,3.55,3.75,3.88,4.05,4.35],[.9,1.15,.95,.99,1.83,2.52,3.43,4.09,5.0,5.41,5.62,5.62,4.2,2.6])
def play(src,rate):
    p=np.cumsum(rate)%(len(src)-2);i=p.astype(int);f=(p-i)[:,None];return src[i]*(1-f)+src[i+1]*f
en=play(idl,rpm/.95)*.8+play(idl[::1]*1.,rpm/.95*.5)*.7;en=bp(en,38,7500);en=np.tanh(en*(1.1+.35*rpm)[:,None]);env=np.interp(T,[1.0,1.15,1.7,1.9,2.6,3.4,3.86,3.95,4.35],[0,.34,.24,.34,.52,.66,.66,.26,0]);en*=env[:,None]*.62;add(en,1.02,1.)
# turbo spooling up: thin whistle with air around it
m=int(1.95*R);t2=np.arange(m)/R;sp=np.interp(t2,[0,.4,1.2,1.8,1.95],[0,.12,.62,1,1]);f=1500+6200*sp**1.25+35*np.sin(2*np.pi*6.5*t2);ph=2*np.pi*np.cumsum(f)/R;air=rng.normal(size=m);ph2=np.cumsum(f)/R*2*np.pi;car=np.stack([sosfilt(butter(2,260,'low',fs=R,output='sos'),rng.normal(size=m))*6 for _ in(0,1)],1)
wh=np.stack([np.sin(ph+.0)+.28*np.sin(ph*1.503+1),np.sin(ph+.5)+.28*np.sin(ph*1.503+1.7)],1)*.50+car*np.stack([np.sin(ph2),np.cos(ph2)],1)*.9;wh*=(sp**1.6)[:,None];add(wh,1.92,.080,fi=.05,fo=.02)
hs=np.stack([bp(rng.normal(size=m),1800,9000) for _ in(0,1)],1)*(sp**2)[:,None];add(hs,1.92,.035,fi=.05,fo=.02)
# blow-off: burst of air, then the flutter "tu-tu-tu"
m=int(.95*R);t3=np.arange(m)/R;air=np.stack([bp(rng.normal(size=m),900,9500) for _ in(0,1)],1);b=np.exp(-t3*7.5)*(1-np.exp(-t3*260));rate=np.interp(t3,[0,.95],[27,15]);p3=np.cumsum(rate)/R;pul=np.exp(-((p3%1)*4.2));fl=pul*np.exp(-t3*3.2)*np.clip((t3-.07)/.03,0,1)
low=np.stack([bp(rng.normal(size=m),260,1500) for _ in(0,1)],1);bo=air*(b*.55+fl*.50)[:,None]+low*(b*.35+fl*.75)[:,None];gl=np.sin(2*np.pi*np.cumsum(np.interp(t3,[0,.25,.95],[7600,2600,1200]))/R)*np.exp(-t3*9)*.25;bo+=gl[:,None];add(bo,3.86,.30,fi=.001,fo=.2)
f=int(.35*R);y[-f:]*=np.linspace(1,0,f)[:,None]**1.4;pk=np.abs(y).max();print('peak',pk,'song',np.abs(o).max());y=np.where(np.abs(y)>.8,np.sign(y)*(.8+.18*np.tanh((np.abs(y)-.8)/.18)),y)
for a in np.arange(0,6,.5):print(round(a,1),round(20*np.log10(np.sqrt((y[int(a*R):int((a+.5)*R)]**2).mean())+1e-9),1),end=' | ')
w=wave.open('mix8.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((y*32767).astype(np.int16).tobytes());w.close()
