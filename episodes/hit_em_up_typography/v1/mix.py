import numpy as np,soundfile as sf
R=44100;s,r=sf.read('h/s.wav');assert r==R
i0,_=sf.read('h/i0.wav');i4,_=sf.read('h/i40.wav')
a,b=28.236,68.2;n=int((b-a)*R);t=a+np.arange(n)/R;o=int(a*R);x=s[o:o+n].copy()
def ins(st,off):
    y=np.zeros_like(x);k=o-int(off*R);lo=max(0,-k);m=min(n,len(st)-k);y[lo:m]=st[k+lo:k+m];return y
I0,I4=ins(i0,0.),ins(i4,40.);print('stem lag check',[float(np.corrcoef(x[int((q-a)*R):int((q-a+.3)*R),0],J[int((q-a)*R):int((q-a+.3)*R),0])[0,1]) for q,J in((36.,I0),(56.5,I4),(66,I4))])
u=np.clip((t-28.34)/.03,0,1)[:,None];x=I0*(1-u)+x*u
u=np.clip((t-64.55)/.35,0,1)[:,None];x=x*(1-u)+I4*u
f=np.clip((t-65.4)/(68.15-65.4),0,1);g=np.cos(f*np.pi/2)**1.6;x*=g[:,None];x[:int(.004*R)]*=np.linspace(0,1,int(.004*R))[:,None]
p=np.abs(x).max();x*=min(10**(4.2/20),.91/p);sf.write('h/mix.wav',x,R,subtype='PCM_24')
for q in np.arange(63.5,68.2,.4):y=x[int((q-a)*R):int((q-a+.4)*R)];print(f'{q:.1f}:{20*np.log10(np.sqrt((y*y).mean())+1e-9):.0f}',end=' ')
