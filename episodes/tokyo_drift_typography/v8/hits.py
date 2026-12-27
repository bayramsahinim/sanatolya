import sys,json;sys.argv=['x'];src=open('td7/ons.py').read().split('\nfor f,off')[0];exec(src)
P=[]
for f,off,a,b in(('td7/da.wav',0,-1,30.05),('td7/db.wav',29,30.05,57.6)):
    x,r=ld(f)
    for nm,lo,hi,g in(('k',35,120,1.),('s',180,900,.8),('c',1500,5000,.8)):P+=[(t+off,v*g,nm) for t,v in on(x,r,lo,hi) if a<=t+off<b]
P.sort();G=[]
for t,v,n in P:
    if G and t-G[-1][0]<.075:G[-1][1]+=v;G[-1][2]+=n;continue
    G.append([t,v,n])
O=[]
for t,v,n in G:
    w=min(1.,v/2.4);O.append((round(t,2),round(w,2),n)) if w>.42 else 0
json.dump([(t,w) for t,w,n in O],open('td8/hits.json','w'));print(len(O),[(t,w) for t,w,n in O if t<19]);print([(t,w) for t,w,n in O if t>=19])
