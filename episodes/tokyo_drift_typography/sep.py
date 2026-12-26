import torch,sys,soundfile as sf,numpy as np
from demucs.pretrained import get_model
from demucs.apply import apply_model
torch.set_num_threads(2);a,b,k=float(sys.argv[1]),float(sys.argv[2]),sys.argv[3]
y,s=sf.read('td/song.wav',start=int(a*44100),stop=int(b*44100));m=get_model('htdemucs');m=m.models[0] if hasattr(m,'models') else m;m.eval()
x=torch.tensor(y.T,dtype=torch.float32)[None];r=x.mean();d=x.std()
with torch.inference_mode():o=apply_model(m,(x-r)/d,split=True,overlap=.1,device='cpu')[0]*d+r
for n in('vocals','drums'):sf.write(f'td/{n[0]}{k}.wav',o[m.sources.index(n)].T.numpy(),s)
