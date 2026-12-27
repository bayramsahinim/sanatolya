"which in-between pictures are needed; then draw them"
import sys,os;j=int(sys.argv[1]);J=int(sys.argv[2]);sys.argv=['x','none'];exec(open('td13/movie.py').read().split("\nif __name__=='__main__'")[0])
class Q(Exception):pass
L=set();real=fr
def fr(n,f):L.add((n,)+key(n,f));raise Q
SS=sorted(S,key=lambda s:s[0]);N_=['c1','c2','c6','d7','c8','c9','d11','d13','e2','h3_','h4_','c21','c25','c26','f1','d2','d4']
_x=np.arange(0,62,.01);_y=[T(float(v)) for v in _x];SS=[(float(np.interp(s[0],_y,_x)),)+tuple(s[1:]) for s in SS]
for i,s in enumerate(SS):
    if getattr(s[1],'__name__','') not in N_:continue
    e=SS[i+1];a=s[0]-s[3]-.05;b=e[0]+e[4]+.05
    for k in range(int(a*25),int(b*25)+2):
        try:s[1](k/25)
        except Q:pass
for q in range(4):
    for k in range(int(16.9*25),int(19.05*25)):
        try:
            if k/25>=PN[q][0]-.04:pan(q,k/25)
        except Q:pass
L=sorted(x for x in L if x[2] is not None);fr=real
if J==0:
    from collections import Counter;print(len(L),Counter(x[0] for x in L));raise SystemExit
for x in L[j::J]:
    if not os.path.exists(f'td13/i/{x[0]}{x[1]:03d}_{x[2]:03d}_{x[3]:02d}.jpg'):frk(*x)
