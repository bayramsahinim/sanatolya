import cv2,json,sys,numpy as np
SH=dict(maz=(2,172,452),bus=(1,1760,1850),two=(2,867,997),evo=(1,1293,1480),four=(3,1343,1487),dra=(1,2349,2386),drb=(1,2387,2426),ped=(2,809,838),shi=(3,1038,1075),whe=(2,1161,1203),gau=(2,1244,1278),rea=(2,2181,2214),fol=(3,2225,2322),cro=(1,1092,1150),blk=(2,1925,1969),vs=(2,2154,2181),pro=(1,2129,2178),neo=(1,956,1089),thr=(3,1543,1677))
v=int(sys.argv[1]);S={k:s for k,s in SH.items() if s[0]==v};c=cv2.VideoCapture(f'n/{v}.mov');n=0;L={k:None for k in S};N={k:[] for k in S}
while 1:
    if not c.grab():break
    for k,(q,a,b) in S.items():
        if a<=n<b:
            x=c.retrieve()[1];s=cv2.resize(x,(160,90),interpolation=3).astype(float)
            if L[k] is None or abs(s-L[k]).mean()>.35:cv2.imwrite(f'n/f/{k}{len(N[k]):03d}.png',x,[16,1]);N[k].append(n);L[k]=s
    n+=1
json.dump(N,open(f'n/u{v}.json','w'))
for k in N:print(k,S[k],'unique',len(N[k]),'steps',np.unique(np.diff(N[k]),return_counts=True))
