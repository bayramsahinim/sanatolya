"which moment of the clip stands at film time t: real speed while he sings on camera, slow motion where a shot is shorter than its scene"
FC=24000/1001;S0=67.08
def _e(t,t0,t1,f0,f1,p=2.4):
    u=min(1,max(0,(t-t0)/(t1-t0)));return f0+(f1-f0)*(1-(1-u)**p)
def _l(t,t0,t1,f0,f1):u=min(1,max(0,(t-t0)/(t1-t0)));return f0+(f1-f0)*u
def sy(t,o):return float(round((t+S0+o)*FC))
def pos(k,t):
    if k=='A':return _l(t,2.86,3.5,3158,sy(3.5,61.47)) if t<3.5 else min(3200,sy(t,61.47))
    if k=='B':return max(4643,sy(t,122.9)) if t<5.0 else _e(t,5.0,6.14,sy(5.0,122.9),4682)
    if k=='D2':return _l(t,14.9,15.4,3443,sy(15.4,61.47)) if t<15.4 else sy(t,61.47) if t<15.9 else _e(t,15.9,16.62,sy(15.9,61.47),3471)
    if k=='E1':return _l(t,19.62,20.6,E0F,sy(20.6,61.47)) if t<20.6 else sy(t,61.47) if t<20.95 else _e(t,20.95,21.74,sy(20.95,61.47),3593)
    if k=='G':return _l(t,12.92,15.2,3688,3722)
    if k=='C':return _l(t,5.88,8.6,4995,5023)
    if k=='F':return _l(t,21.42,26.6,5117,5145)
E0F=3564
USE=dict(A=(2.86,4.7),B=(4.3,6.2),D2=(14.86,16.64),E1=(19.6,21.76),G=(12.9,15.24),C=(5.84,8.72),F=(21.4,26.8))
def q8(x):return round(x*8)/8
def need():
    s=set()
    for k,(a,b) in USE.items():
        for n in range(int(a*25)-1,int(b*25)+2):s.add(q8(pos(k,n/25)))
    return sorted(s)
if __name__=='__main__':
    n=need();print(len(n),sum(x%1>0 for x in n))
