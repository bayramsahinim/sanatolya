import openvino as ov,torch,numpy as np,time,sys,cv2;sys.path[:0]=['v11','h3']
from spandrel import ModelLoader
C=ov.Core();im=cv2.imread('h2/k/0095.png')[130:418,430:718,::-1].copy();x=(im.astype(np.float32)/255).transpose(2,0,1)[None]
for n in('1xDeH264_realplksr','4xNomosWebPhoto_RealPLKSR'):
    m=ModelLoader().load_from_file(f'h3/w/{n}.pth').model.eval()
    with torch.no_grad():r=m(torch.from_numpy(x)).numpy();D=torch.export.Dim;e=torch.export.export(m,(torch.from_numpy(x),),dynamic_shapes=({2:D.DYNAMIC,3:D.DYNAMIC},));o=ov.convert_model(e)
    ov.save_model(o,f'h3/w/{n}.xml',compress_to_fp16=False)
    for s in(1,4):
        c=C.compile_model(o,'CPU',{'INFERENCE_PRECISION_HINT':'bf16','NUM_STREAMS':str(s),'INFERENCE_NUM_THREADS':4});q=ov.AsyncInferQueue(c,s);Q=[]
        q.set_callback(lambda a,u:Q.append(a.get_output_tensor(0).data.copy()))
        for k in range(s):q.start_async({0:x})
        q.wait_all();Q.clear();t=time.time()
        for k in range(4):q.start_async({0:x})
        q.wait_all();print(n,'streams',s,'per tile',round((time.time()-t)/4,2),'diff',round(float(np.abs(Q[0]-r).mean()*255),3),flush=True)
