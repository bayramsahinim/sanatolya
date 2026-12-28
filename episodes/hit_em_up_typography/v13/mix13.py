import numpy as np,soundfile as sf
R=44100;s,r=sf.read('h/s.wav');assert r==R
i4,_=sf.read('h/i40.wav');a,b=13.09-38*1001/24000,68.60;n=int((b-a)*R);t=a+np.arange(n)/R;o=int(a*R);x=s[o:o+n].copy()
y=np.zeros_like(x);k=o-40*R;lo=max(0,-k);m=min(n,len(i4)-k);y[lo:m]=i4[k+lo:k+m]
c=lambda q,l=.6:float(np.corrcoef(x[int((q-a)*R):int((q-a+l)*R),0],y[int((q-a)*R):int((q-a+l)*R),0])[0,1]);print('lag check',c(56.3,.3),c(64.0,.3))
C=64.345;u=np.clip((t-C)/.05,0,1)[:,None];u=u*u*(3-2*u);x=x*(1-u)+y*u
f=np.clip((t-66.1)/(68.57-66.1),0,1);x*=(np.cos(f*np.pi/2)**1.5)[:,None];x[:176]*=np.linspace(0,1,176)[:,None]
p=np.abs(x).max();old,_=sf.read('h7/mix12.wav');q=slice(int(5*R),int(30*R));g=float((old[q]*x[q]).sum()/(x[q]**2).sum());x*=g;m=int((53.9-a)*R);d=np.abs(x[:m]-old[:m]).max();print('peak',p,'gain',g,'difference to the old mix before 53.9:',d)
v=np.convolve((i4[:,0]**2)[int(33*R):int(37*R)],np.ones(2205)/2205,'same')**.5;print('instrumental 73-77',v[::4410].round(3))
sf.write('h7/mix13.wav',x,R,subtype='PCM_24')
