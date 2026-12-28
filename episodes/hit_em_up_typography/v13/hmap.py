# which clip picture belongs to which moment: (from,to) -> letter, first picture, steps per film frame; N: in-between steps
import numpy as np,sys
FPS_=24000/1001;T0_=13.09
def fi(t):return int(round((t-T0_)*FPS_))
SH=dict(M=(54.20,59.62,2.,3),U=(59.05,61.75,4.,3),V=(60.90,63.55,4.,3),S=(66.30,68.35,2.,4),H=(67.90,69.75,5.,4),E=(69.30,71.45,43.,4),X=(64.75,68.72,8.,8))
def pos(k,t):
    "position in the clip pictures, in twenty-fourths"
    i=fi(t)
    if k=='W':
        a,b=fi(70.85),fi(72.35);p=24*7+(i-a)*4 if i<b else 24*7+(b-a)*4+(i-b)*8;return min(max(p,24*7),24*21)
    if k=='O':   # as in the clip while he sings, then slower and slower until he bursts
        j=i-fi(64.30);p=24*(fi(64.30)-fi(62.80));q=24*max(i-fi(62.80),4)
        return q if j<=0 else p+sum(max(8,24-4*n) for n in range(1,j+1))
    t0,t1,p0,n=SH[k];top=dict(M=45,U=25,V=25,S=15,H=18,E=55,X=18)[k];return int(min(max(p0*24+(i-fi(t0))*24//n,0),24*top))
def need():
    "all in-between pictures, those of one shot together"
    L=[]
    for k in(sys.argv[3] if len(sys.argv)>3 and sys.argv[0].endswith('hsl.py') else 'MUVXO'):
        a,b=(70.85,73.35) if k=='W' else (64.25,64.86) if k=='O' else SH[k][:2];s=set()
        for i in range(fi(a),fi(b)+1):
            p=pos(k,T0_+i/FPS_)
            if p%24:s.add(p)
        L+=[(k,p) for p in sorted(s)]
    return L
if __name__=='__main__':
    import collections;L=need();print(len(L),collections.Counter(k for k,_ in L))
