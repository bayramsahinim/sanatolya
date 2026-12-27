# are the beats on one line? low drum onsets of the finished sound against the grid
import soundfile as sf,numpy as np,scipy.signal as ss
o,sr=sf.read('td2/mix.wav');m=np.abs(ss.sosfilt(ss.butter(4,[1500,8000],'band',fs=sr,output='sos'),o.sum(1)));e=ss.resample_poly(m,1,40);r=sr/40;e=np.maximum(0,np.diff(np.convolve(e,np.ones(12)/12,'same')));B=1.889765/4
for a,b in((2,16.4),(17,39.2),(39.8,54.6),(54.9,57.5)):
    c=[]
    for d in np.arange(-.2,.25,.002):
        q=np.arange(np.ceil((a-d)/B),(b-d)/B)*B+d;c.append((sum(e[max(0,int(x*r)-3):int(x*r)+4].sum() for x in q),round(float(d),3)))
    print(a,b,sorted(c)[-3:])
