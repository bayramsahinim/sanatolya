import sys,numpy as np;sys.argv=['x','s'];sys.path[:0]=['h2','h']
ns={'__name__':'mv'};exec(compile(open('h2/movie.py').read(),'mv','exec'),ns);N=[]
def pic(n):N.append(n);raise KeyError
ns['pic']=pic
for i in range(ns['N']):
    t=ns['T0']+i/ns['FPS'];f=ns['film'](t)
    if t>45.9 and not 46.46<=f<47.085:
        k=int(np.searchsorted(ns['KT'],f,'right'))-1;N+=[f'k{k:04d}',f'k{k+1:04d}'];continue
    for q in{f}|{x for tc,_,_ in ns['RUN'] if tc-.13<=f<tc+.17 for x in(min(f,tc-.002),max(f,tc+.002),f-.02,f+.02)}:
        try:ns['layer'].__wrapped__(round(q,4))
        except KeyError:pass
L=list(dict.fromkeys(N));open('h3/need.txt','w').write('\n'.join(L));print(len(L),L[0],L[-1])
