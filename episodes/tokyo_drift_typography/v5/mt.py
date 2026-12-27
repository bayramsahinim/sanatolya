s=open('td3/mat.py').read();exec(s[:s.index("for n in('s2a'")])
for n in('por','sup','smi','kan','gun','poi','drf','fin','lift','duo','han','akh'):
    if os.path.exists(f'td5/ph/{n}_m.png'):continue
    x=cv2.imread(f'td5/ph/{n}.png');q=x.shape[1]/cv2.imread(f'td5/ph/{n}0.png').shape[1]
    if n=='gun':x=x[int(14*q):int(466*q),int(12*q):int(620*q)]
    t=time.time();mk=matte(x);cv2.imwrite(f'td5/ph/{n}_m.png',np.uint8(mk*255));print(n,round(time.time()-t,1),flush=True)
