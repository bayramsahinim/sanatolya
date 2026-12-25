import json,urllib.request,os,sys
from concurrent.futures import ThreadPoolExecutor
H={'User-Agent':'generic-image-search/1.0'}
def g(u,f):
    if os.path.exists(f):return
    os.makedirs(os.path.dirname(f),exist_ok=True);b=urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=60).read();open(f,'wb').write(b);print(f,len(b)//1024,flush=True)
def fi(a):return json.load(urllib.request.urlopen(urllib.request.Request('https://api.polyhaven.com/files/'+a,headers=H),timeout=20))
J=[]
for a in sys.argv[1:]:
    k,n=a.split(':');d=fi(n)
    if k=='t':
        for m in('Diffuse','nor_gl','Rough','Displacement'):
            if m in d:J.append((d[m]['4k' if m in('Diffuse','nor_gl') else '2k']['jpg']['url'],f'b/tex/{n}_{m}.jpg'))
    if k=='h':J.append((d['hdri']['2k']['hdr']['url'],f'b/hdr/{n}.hdr'))
    if k=='m':
        q=d['gltf']['1k']['gltf'];J.append((q['url'],f'b/mod/{n}/{n}.gltf'));J+=[(v['url'],f'b/mod/{n}/{p}') for p,v in q['include'].items()]
with ThreadPoolExecutor(4) as x:list(x.map(lambda j:g(*j),J))
