import numpy as np,soundfile as sf
R=44100;s,r=sf.read('h/s.wav');assert r==R
i0,_=sf.read('h/i0.wav');i4,_=sf.read('h/i40.wav')
a,b=13.09-38*1001/24000,57.9;n=int((b-a)*R);t=a+np.arange(n)/R;o=int(a*R);x=s[o:o+n].copy()
def ins(st,off):
    y=np.zeros_like(x);k=o-int(off*R);lo=max(0,-k);m=min(n,len(st)-k);y[lo:m]=st[k+lo:k+m];return y
I0,I4=ins(i0,0.),ins(i4,40.);print('stem lag check',[float(np.corrcoef(x[int((q-a)*R):int((q-a+.3)*R),0],J[int((q-a)*R):int((q-a+.3)*R),0])[0,1]) for q,J in((14.,I0),(43.,I4),(56.5,I4))])
u=np.clip((t-53.985)/.05,0,1)[:,None];u=u*u*(3-2*u);x=x*(1-u)+I4*u
f=np.clip((t-55.2)/(57.88-55.2),0,1);x*=(np.cos(f*np.pi/2)**1.5)[:,None];x[:176]*=np.linspace(0,1,176)[:,None]
p=np.abs(x).max();print('peak',p);x*=min(10**(4.2/20),.91/p);sf.write('h7/mix.wav',x,R,subtype='PCM_24')
