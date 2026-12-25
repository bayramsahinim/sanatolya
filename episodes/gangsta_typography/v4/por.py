from e3 import *
def portrait(k,h=1200,lo=(16,8,10),mid=(92,88,120),hi=(214,232,250),rimc=(60,120,255),src=None,msk=None):
    im=cv2.imread(src or f'v2/{k}_n.png');m=cv2.imread(msk or f'ph/{k}_a.png',0).astype(np.float32)/255
    s=h/im.shape[0];im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC);m=cv2.resize(m,(im.shape[1],im.shape[0]),interpolation=cv2.INTER_CUBIC)
    m=np.clip((cv2.GaussianBlur(m,(0,0),2)-.62)*4+.5,0,1)
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32);v=g[m>.8];a,b=np.percentile(v,[1,99]);g=np.clip((g-a)/(b-a),0,1)
    g=np.clip(g+.55*(g-cv2.GaussianBlur(g,(0,0),h*.02))+.5*(g-cv2.GaussianBlur(g,(0,0),2)),0,1);g=g**1.12
    # shirts must not burn out: compress highlights
    g=np.where(g>.72,.72+(g-.72)*.62,g);H0,W0=g.shape
    g=np.clip(g+(cv2.GaussianBlur(np.random.default_rng(3).normal(0,1,(H0,W0)).astype(np.float32),(0,0),1.1))*.035,0,1)
    c=np.dstack([np.interp(g,[0,.5,.95],[lo[i]/255,mid[i]/255,hi[i]/255]) for i in range(3)]).astype(np.float32)
    y=np.linspace(0,1,H0)[:,None,None];c*=1-.55*np.clip((y-.62)/.38,0,1)**1.3      # falls into shadow at the bottom
    c=rim(c,m,np.array(rimc)/255,s=h*.012,k=1.5);P=90;c=cv2.copyMakeBorder(c,P,P,P,P,cv2.BORDER_REPLICATE);m=cv2.copyMakeBorder(m,P,0,P,P,cv2.BORDER_CONSTANT);m=cv2.copyMakeBorder(m,0,P,0,0,cv2.BORDER_CONSTANT)
    fade=np.ones(m.shape[0],np.float32);hh=m.shape[0];ys=np.where(m.max(1)>.5)[0].max();yy_=np.arange(hh);fade=np.clip((ys-yy_)/(h*.10),0,1)[:,None].astype(np.float32);m=m*fade
    gl=np.clip(cv2.GaussianBlur(m,(0,0),26)*1.0,0,1)*.55
    return over(rgba(tuple(int(q*.9) for q in rimc),gl*(1-m)),rgba(c.astype(np.float32),m))
if __name__=='__main__':
    r=[]
    for k,rc in(('cube',(40,90,255)),('pac',(90,190,255)),('eazy',(255,170,70))):
        a=portrait(k,1100,rimc=rc);v=show(a,(22,14,30));r.append(cv2.resize(v,(int(v.shape[1]*1000/v.shape[0]),1000)))
    cv2.imwrite('v2/por.jpg',np.hstack(r))
