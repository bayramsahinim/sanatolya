import bpy,numpy as np,cv2,struct,math,sys,os
from mathutils import Matrix,Vector,Euler
B=os.path.abspath('b')+'/';FPS=30;NF=140
rs=np.random.RandomState(7)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.fps=FPS;sc.frame_start=0;sc.frame_end=NF-1
sm=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1))
IM={}
def img(p,cs='sRGB'):
    k=(p,cs)
    if k not in IM:i=bpy.data.images.load(p);i.colorspace_settings.name=cs;IM[k]=i
    return IM[k]
def paper_mat(n,rough=.72,bump=.35,emit=0.,reveal=False):
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;P=N['Principled BSDF'] if 'Principled BSDF' in N else N.new('ShaderNodeBsdfPrincipled');O=[x for x in N if x.type=='OUTPUT_MATERIAL'][0]
    t=N.new('ShaderNodeTexImage');t.image=img(B+f'p/{n}.png');L.new(t.outputs['Color'],P.inputs['Base Color']);P.inputs['Roughness'].default_value=rough;P.inputs['Specular IOR Level'].default_value=.25
    if os.path.exists(B+f'p/{n}_h.png') and bump:
        h=N.new('ShaderNodeTexImage');h.image=img(B+f'p/{n}_h.png','Non-Color');b=N.new('ShaderNodeBump');b.inputs['Strength'].default_value=bump;b.inputs['Distance'].default_value=.02;L.new(h.outputs['Color'],b.inputs['Height']);L.new(b.outputs['Normal'],P.inputs['Normal'])
    # back side is plain paper
    g=N.new('ShaderNodeNewGeometry');d=N.new('ShaderNodeBsdfDiffuse');d.inputs['Color'].default_value=(.62,.57,.48,1);mx=N.new('ShaderNodeMixShader');L.new(g.outputs['Backfacing'],mx.inputs[0]);L.new(P.outputs[0],mx.inputs[1]);L.new(d.outputs[0],mx.inputs[2])
    tr=N.new('ShaderNodeBsdfTransparent');m2=N.new('ShaderNodeMixShader');a=t.outputs['Alpha']
    if reveal:
        uv=N.new('ShaderNodeUVMap');sp=N.new('ShaderNodeSeparateXYZ');L.new(uv.outputs[0],sp.inputs[0]);v=N.new('ShaderNodeValue');v.name='rev';lt=N.new('ShaderNodeMath');lt.operation='LESS_THAN';L.new(sp.outputs[0],lt.inputs[0]);L.new(v.outputs[0],lt.inputs[1]);ml=N.new('ShaderNodeMath');ml.operation='MULTIPLY';L.new(lt.outputs[0],ml.inputs[0]);L.new(a,ml.inputs[1]);a=ml.outputs[0]
    L.new(a,m2.inputs[0]);L.new(tr.outputs[0],m2.inputs[1]);L.new(mx.outputs[0],m2.inputs[2]);L.new(m2.outputs[0],O.inputs['Surface']);return m
MT={}
def mat(n,**k):
    if n not in MT:MT[n]=paper_mat(n,**k)
    return MT[n]
def grid(name,nx,ny):
    u,v=np.meshgrid(np.linspace(0,1,nx+1),np.linspace(0,1,ny+1));V=np.stack([u.ravel()-.5,v.ravel()*0,v.ravel()-.5],1);F=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]
    me=bpy.data.meshes.new(name);me.from_pydata(V.tolist(),[],F);ul=me.uv_layers.new(name='UVMap');UV=np.stack([u.ravel(),v.ravel()],1);co=np.empty(len(me.loops)*2,np.float32);li=np.array([l.vertex_index for l in me.loops]);co[:]=UV[li].ravel();ul.data.foreach_set('uv',co)
    for p in me.polygons:p.use_smooth=True
    o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);return o,V
def pc2(o,A):
    f=B+f'pc/{o.name}.pc2';n,k=A.shape[:2]
    with open(f,'wb') as h:h.write(struct.pack('<12siiffi',b'POINTCACHE2\0',1,k,0.,1.,n));h.write(A.astype('<f4').tobytes())
    m=o.modifiers.new('c','MESH_CACHE');m.cache_format='PC2';m.filepath=f;m.frame_start=0;m.interpolation='LINEAR';m.forward_axis='POS_Y';m.up_axis='POS_Z'
def rot(ax,a):
    ax=np.array(ax,float);ax/=np.linalg.norm(ax);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
LAY=[0]
def paper(n,cx,cz,w,h,t0=None,rz=0.,tp=None,wind=1.,amp=1.,nx=22,ny=26,sd=0,**mk):
    "sheet that slaps on the wall at t0 and is ripped off by the gust at tp"
    LAY[0]+=1;y0=-.004-.0022*LAY[0];o,V=grid(f'{n}_{LAY[0]}',nx,ny);o.data.materials.append(mat(n,**mk));r=np.random.RandomState(sd+LAY[0]*13)
    X=V[:,0]*w;Z=V[:,2]*h;R2=np.array([[math.cos(rz),-math.sin(rz)],[math.sin(rz),math.cos(rz)]]);al=r.uniform(.5,1.0)*math.pi if r.rand()<.6 else r.uniform(.15,.5)*math.pi;D=np.array([-math.cos(al),-math.sin(al)]) # curl travels from a corner
    s=X*D[0]+Z*D[1];s0,s1=s.min(),s.max();cr=(np.abs(V[:,0]*2)*np.abs(V[:,2]*2))**5;vel=np.array([r.uniform(-13,-7),r.uniform(-5.5,-1.2),r.uniform(-.8,2.0)])*wind;sp=r.uniform(3,8);ax=r.normal(size=3);ph=r.rand(4)*6
    out=np.empty((NF,len(V),3))
    for f in range(NF):
        t=f/FPS;x,z=X.copy(),Z.copy();y=-(.012*cr*r.uniform(1,1)+.004*np.sin(X*9+ph[0])*np.sin(Z*7+ph[1])**2)
        if t0 is not None and t<t0+.6:
            if t<t0:
                k=(t0-t)/.16;y=y-(1.9*min(k,1.6)**1.3)*amp-.55*amp*min(k,1.3)*(.5-V[:,2])**2*h;z=z+.35*k*amp;a=.6*min(k,1.4)*amp;y,z=y*math.cos(a*.0)-0*z,z
                x=x+.12*math.sin(k*3+ph[2])*k
            else:
                q=t-t0;dd=np.hypot(X,Z-h*.5);y=y-.075*amp*math.exp(-9*q)*np.abs(np.sin(9*dd-34*q))
        if tp is not None and t>tp:
            q=t-tp;c=s1-(s1-s0)*1.15*sm(q/.26);R=.16+.10*r.uniform(1,1);d=np.clip(s-c,0,None);th=np.minimum(d/R,math.pi*.92);ex=np.clip(d-R*math.pi*.92,0,None);ns=np.where(d>0,c+R*np.sin(th)-ex*math.cos(.08*math.pi),s);yo=R*(1-np.cos(th))+ex*math.sin(.08*math.pi)
            x=x+(ns-s)*D[0];z=z+(ns-s)*D[1];y=y-yo
            q2=max(0,q-.14);k=sm(q2/.30)
            if q2>0:
                M=rot(ax,sp*q2*k);P=np.stack([x,y+.05*k*np.sin(5*X/w+18*q2+ph[3]),z],1);P=P@M.T;mv=vel*(q2-.10*(1-math.exp(-q2/.10)));x,y,z=P[:,0]+mv[0],P[:,1]+mv[1],P[:,2]+mv[2]
        XZ=np.stack([x,z],1)@R2.T;out[f]=np.stack([XZ[:,0]+cx,y+y0,XZ[:,1]+cz],1)
    pc2(o,out)
    if t0 is not None:
        fr=max(0,int(math.floor((t0-.24)*FPS)));o.hide_render=True;o.keyframe_insert('hide_render',frame=0)
        if fr>0:o.hide_render=False;o.keyframe_insert('hide_render',frame=fr)
        else:o.hide_render=False;o.keyframe_insert('hide_render',frame=0)
    return o
def wipe(n,cx,cz,w,h,t0,t1,rz=0,y=-.02,rough=.5):
    o,V=grid(n,1,1);m=paper_mat(n,rough=rough,bump=0,reveal=True);o.data.materials.append(m);o.location=(cx,y,cz);o.scale=(w,1,h);o.rotation_euler=(0,-rz,0);v=m.node_tree.nodes['rev'].outputs[0]
    v.default_value=-.01;v.keyframe_insert('default_value',frame=t0*FPS);v.default_value=1.01;v.keyframe_insert('default_value',frame=t1*FPS);return o
# ---------- street
def pbr(n,tile,tint=1.,sat=.25,rough=None,bump=1.):
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;P=[x for x in N if x.type=='BSDF_PRINCIPLED'][0];g=N.new('ShaderNodeNewGeometry');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/tile,)*3;L.new(g.outputs['Position'],mp.inputs[0])
    def T(k,cs):t=N.new('ShaderNodeTexImage');t.image=img(B+f'tex/{n}_{k}.jpg',cs);t.projection='BOX';t.projection_blend=.1;L.new(mp.outputs[0],t.inputs[0]);return t
    d=T('Diffuse','sRGB');h=N.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=sat;h.inputs['Value'].default_value=tint;L.new(d.outputs[0],h.inputs['Color']);L.new(h.outputs[0],P.inputs['Base Color'])
    r=T('Rough','Non-Color');L.new(r.outputs[0],P.inputs['Roughness']);q=T('Displacement','Non-Color');b=N.new('ShaderNodeBump');b.inputs['Strength'].default_value=bump;b.inputs['Distance'].default_value=.03;L.new(q.outputs[0],b.inputs['Height']);L.new(b.outputs[0],P.inputs['Normal']);return m
def box(x0,x1,y0,y1,z0,z1,m):
    me=bpy.data.meshes.new('b');v=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)];me.from_pydata(v,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);o=bpy.data.objects.new('b',me);sc.collection.objects.link(o);me.materials.append(m);return o
WM=pbr('cracked_concrete_wall',3.4,.50,.12);box(-14,20,0,.4,0,9,WM)
GM=pbr('concrete_pavement_02',3.,.34,.1);box(-14,20,-16,.0,-.2,0,GM)
def model(n,loc,rz=0,s=1.):
    a=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=B+f'mod/{n}/{n}.gltf');new=[o for o in bpy.data.objects if o not in a];e=bpy.data.objects.new(n,None);sc.collection.objects.link(e)
    for o in new:
        if o.parent is None:o.parent=e
    e.location=loc;e.rotation_euler=(0,0,rz);e.scale=(s,)*3;return new
# ---------- action
tH=.10
paper('hero',-.92,1.78,2.02,2.21,t0=tH+.02,rz=.035,tp=3.34,nx=30,ny=32,amp=.3)
paper('s_istarted',.98,2.56,1.50,.50,t0=.36,rz=.05,tp=3.42,amp=.6)
xs=[.47,.88,1.21,1.57]
for k,x in enumerate(xs):
    i=cv2.imread(B+f'p/a{k}.png');H=.74;paper(f'a{k}',x,2.0,H*i.shape[1]/i.shape[0],H,t0=.66+.045*k,rz=[.03,-.03,.05,-.02][k],tp=3.46,amp=.5,nx=8,ny=10)
sw=wipe('sw1',.72,1.20,3.25,.98,.93,1.09,rz=.045,y=-.13,rough=.35)
# chrome blackletter
cm=bpy.data.materials.new('chrome');cm.use_nodes=True;p=[x for x in cm.node_tree.nodes if x.type=='BSDF_PRINCIPLED'][0];p.inputs['Metallic'].default_value=1;p.inputs['Roughness'].default_value=.13;p.inputs['Base Color'].default_value=(.86,.87,.90,1)
FT=bpy.data.fonts.load(os.path.abspath('fonts/UnifrakturCook-Bold.ttf') if os.path.exists('fonts/UnifrakturCook-Bold.ttf') else os.path.abspath('fonts/unifrakturmaguntia.ttf'))
def chrome(txt,x0,z0,size,t0,st,rz):
    x=x0
    for k,c in enumerate(txt):
        cu=bpy.data.curves.new(c,'FONT');cu.body=c;cu.font=FT;cu.size=size;cu.extrude=.03;cu.bevel_depth=.016;cu.bevel_resolution=3;cu.resolution_u=10;o=bpy.data.objects.new('ch'+str(k),cu);sc.collection.objects.link(o);cu.materials.append(cm);bpy.context.view_layer.update();w=max(v[0] for v in o.bound_box)
        zz=z0+(x-x0)*math.tan(rz);ti=t0+st*k;f=ti*FPS
        for q,(dy,dr,s) in ((-5,(-2.6,1.2,1.5)),(-2.5,(-1.1,.5,1.2)),(0,(0,0,1.)),(1.5,(-.03,-.05,1.)),(4,(0,0,1.))):
            o.location=(x,-.17+dy,zz);o.rotation_euler=(math.pi/2+dr*.6,-rz+dr*.25,dr*.3);o.scale=(s,)*3
            for a in('location','rotation_euler','scale'):o.keyframe_insert(a,frame=f+q)
        o.hide_render=True;o.keyframe_insert('hide_render',frame=0);o.hide_render=False;o.keyframe_insert('hide_render',frame=int(f-5));x+=w*.985
    return x
print('chrome end',chrome('Gangsta',-.66,.98,.96,1.06,.035,.045))
wipe('sw2',1.35,.62,1.5,.22,1.50,1.60,rz=.03,y=-.14,rough=.4)
# the wall fills up, from the first poster outwards
names=['mic','down','chain','pl2','mic2','hero2','pl3','chain2','pl1'];K=0;put=[]
for r_,(zc,off) in enumerate(((3.55,0),(1.42,.5),(5.05,.25),(3.0,.8))):
    for c in range(13):
        x=-6.4+1.27*c+off+rs.uniform(-.08,.08);z=zc+rs.uniform(-.12,.12)
        if r_==3 and rs.rand()<.6:continue
        if -2.2<x<2.75 and 0.1<z<3.0:continue
        near=[n for (px,pz,n) in put if abs(px-x)<2.8 and abs(pz-z)<2.3];b=[n for n in names if n not in near] or names;cnt=[sum(q[2]==n for q in put)+2*n.startswith('pl') for n in b];n=b[int(np.argmin(cnt))];put.append((x,z,n))
        K+=1;w=rs.uniform(1.12,1.30);t0=1.66+.075*abs(x-.6)+rs.uniform(0,.2)+.08*(r_>=2);paper(n,x,z,w,w*1.364,t0=min(t0,2.52),rz=rs.uniform(-.07,.07),tp=3.12+.036*max(0,8.5-x)+rs.uniform(0,.12),nx=16,ny=20)
print('posters',K)
# line two
TX=3.05
for n,x,t0,rz in(('s_and',2.72,2.68,.05),('s_this',3.50,2.90,-.03),('s_isthe',4.46,3.14,.035)):
    q=cv2.imread(B+f'p/{n}.png').shape;paper(n,x,3.03,.56*q[1]/q[0],.56,t0=t0,rz=rz,amp=.6)
x=TX-.72
for k in range(6):
    i=cv2.imread(B+f'p/b{k}.png');H=.84;w=H*i.shape[1]/i.shape[0];paper(f'b{k}',x+w/2,2.31,w,H,t0=3.70+.03*k,rz=[.03,-.03,.02,-.035,.04,-.02][k],amp=.5,nx=8,ny=10);x+=w*.86
print('thanks',x);(wipe('sw3',TX+.32,1.50,1.95,.66,3.90,4.02,rz=.05,y=-.15),wipe('iget',TX+.32,1.51,1.50,.64,4.03,4.24,rz=.05,y=-.17))
# portrait under everything
mu,V=grid('mural',1,1);mm=paper_mat('mural',rough=.85,bump=0);mu.data.materials.append(mm);mu.location=(5.74,-.003,2.05);mu.scale=(3.66,1,3.36)
# loose scraps in the gust
for k in range(70):
    o,V=grid(f'scr{k}',4,4);o.data.materials.append(mat(['pl1','pl2','hero','mic','down'][k%5]));s=rs.uniform(.03,.13);t0=3.25+rs.uniform(0,.6);p0=np.array([rs.uniform(1,9),-.1,rs.uniform(.8,4.2)]);v=np.array([rs.uniform(-6,-1.5),rs.uniform(-6,-1),rs.uniform(-.5,1.5)]);ax=rs.normal(size=3);sp=rs.uniform(5,16);A=np.empty((NF,len(V),3))
    for f in range(NF):q=max(0,f/FPS-t0);Q=(V*s+np.array([0,1,0])*(V[:,:1]**2)*s)@rot(ax,sp*q).T;A[f]=Q+p0+v*(1-math.exp(-1.3*q))/1.3+np.array([.15*math.sin(7*q+k),0,-1.0*q*q])
    pc2(o,A);o.hide_render=True;o.keyframe_insert('hide_render',frame=0);o.hide_render=False;o.keyframe_insert('hide_render',frame=int(t0*FPS))
# ---------- foreground
model('spray_paint_bottles',(-.2,-.55,0),.4,1.3);model('wooden_crate_01',(6.9,-.75,0),.3)
# utility pole and wires
wm=bpy.data.materials.new('wood');p=[x for x in wm.node_tree.nodes if x.type=='BSDF_PRINCIPLED'][0];p.inputs['Base Color'].default_value=(.045,.035,.028,1);p.inputs['Roughness'].default_value=.9
bpy.ops.mesh.primitive_cylinder_add(radius=.13,depth=9,location=(4.7,-5.1,4.5),vertices=24);bpy.context.object.data.materials.append(wm);box(3.65,5.75,-5.2,-5.05,6.1,6.25,wm)
for k,(x0,y0,z0,x1,y1,z1) in enumerate(((-12,-1.2,5.2,16,-1.6,5.5),(-12,-1.6,5.7,16,-1.0,5.2),(-12,-2.2,4.95,16,-1.2,6.0))):
    cu=bpy.data.curves.new('w','CURVE');cu.dimensions='3D';cu.bevel_depth=.012;q=cu.splines.new('POLY');q.points.add(24)
    for i in range(25):a=i/24;q.points[i].co=(x0+(x1-x0)*a,y0+(y1-y0)*a,z0+(z1-z0)*a-1.0*4*a*(1-a)*.45,1)
    o=bpy.data.objects.new('w',cu);sc.collection.objects.link(o);cu.materials.append(wm)
# palms that only exist as shadows
for gx,gz,gw in((1.2,2.9,3.6),(7.6,2.8,3.5)):
    o,V=grid(f'gobo{gx}',1,1);o.data.materials.append(paper_mat('gobo',bump=0));gi=cv2.imread(B+'p/gobo.png').shape;o.location=(gx,-1.0,gz);o.scale=(gw,1,gw*gi[0]/gi[1]);o.visible_camera=False;o.visible_glossy=False;o.visible_diffuse=False
for k in range(3):model('modular_chainlink_fence',(-8,-1.2,0)) if 0 else None
# ---------- light: sodium lamp from upper left, cold fill, camera flash on the hits
wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;N=wd.node_tree.nodes;bg=[x for x in N if x.type=='BACKGROUND'][0];e=N.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(B+'hdr/cobblestone_street_night.hdr');wd.node_tree.links.new(e.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.16
def area(loc,to,size,pw,col,keys=None):
    l=bpy.data.lights.new('a','AREA');l.size=size;l.energy=pw;l.color=col;o=bpy.data.objects.new('a',l);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    for f,v in keys or []:l.energy=v*pw;l.keyframe_insert('energy',frame=f*FPS)
    return o
area((-3.6,-5.2,5.9),(-.1,0,1.8),.07,330,(1,.76,.50));area((9.6,-5.2,6.0),(5.2,0,2.1),.07,430,(1,.80,.57));area((2.4,-9,4.2),(2.5,0,2.),3.,95,(.62,.78,1.))
fl=[(0,0)]
for h,a in((.12,1),(.36,.5),(.66,.6),(1.06,1.2),(1.79,.9),(2.41,.9),(3.72,.45),(4.05,.4)):fl+=[(h-.034,0),(h,a),(h+.05,a*.45),(h+.16,0)]
FL=area((0,-4,2.2),(0,0,1.9),.5,150,(1,.97,.92),fl)
for loc,sz,e_ in(((.6,-4.2,3.9),(3.2,.55),5.),((-2.2,-3.2,1.4),(.35,2.4),3.),((3.4,-3.4,1.2),(.5,2.),2.2),((.6,-3.,-.0),(4,.25),2.),((.4,-9.5,2.6),(9,2.6),1.1)):
    m=bpy.data.materials.new('sb');m.use_nodes=True;N=m.node_tree.nodes;q=N.new('ShaderNodeEmission');q.inputs[0].default_value=(.95,.97,1,1);q.inputs[1].default_value=e_;m.node_tree.links.new(q.outputs[0],[x for x in N if x.type=='OUTPUT_MATERIAL'][0].inputs[0]);o,V=grid('sb%d'%int(loc[0]*10),1,1);o.data.materials.append(m);o.location=loc;o.scale=(sz[0],1,sz[1]);o.rotation_euler=((Vector((.6,0,1.2))-Vector(loc)).to_track_quat('Y','Z')).to_euler();o.visible_camera=o.visible_diffuse=o.visible_shadow=False
# ---------- one camera
cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);sc.collection.objects.link(cam);sc.camera=cam;cd.lens=32;cd.dof.use_dof=True;cd.dof.aperture_fstop=1.6
KC=[(0,(-.75,-2.15,1.62),(-.8,0,1.74),-.05,32),(.30,(-.32,-2.95,1.72),(-.08,0,1.82),-.02,32),(.95,(.36,-3.45,1.66),(.24,0,1.74),.012,32),(1.55,(.66,-3.62,1.60),(.36,0,1.66),.03,32),(2.12,(3.1,-8.6,1.75),(1.7,0,2.35),-.03,27),(2.62,(3.7,-6.4,1.78),(2.9,0,2.5),-.012,28),(3.2,(3.72,-4.6,1.95),(3.5,0,2.55),.012,30),(3.72,(4.2,-4.7,1.95),(4.2,0,2.22),.02,30),(4.36,(4.42,-4.15,2.0),(4.45,0,2.17),-.006,31),(4.58,(8.4,-3.8,1.95),(9.8,0,2.05),.03,31)]
from scipy.interpolate import PchipInterpolator as PI
T=np.array([k[0] for k in KC]);PP=PI(T,np.array([k[1] for k in KC]));TT=PI(T,np.array([k[2] for k in KC]));RR=PI(T,[k[3] for k in KC]);LL=PI(T,[k[4] for k in KC]);prev=None
hits=[(.12,1.),(.36,.35),(.70,.4),(1.06,.8),(1.5,.35),(1.79,.5),(2.41,.5),(2.7,.25),(3.72,1.1),(4.05,.4)]
for f in range(-1,NF+1):
    t=max(0,f/FPS);p=PP(t).copy();g=TT(t).copy();p+=.018*np.array([math.sin(t*2.3+1),.6*math.sin(t*1.7),math.sin(t*3.1)]);g+=.012*np.array([math.sin(t*4.1),0,math.sin(t*3.3+2)]);ro=float(RR(t))+.004*math.sin(t*5)
    for h,a in hits:
        q=t-h
        if 0<=q<.4:e_=a*math.exp(-11*q);g[2]+=.045*e_*math.cos(44*q);g[0]+=.03*e_*math.sin(37*q);ro+=.010*e_*math.cos(40*q);p[1]+=.05*e_
    M=(Vector(g)-Vector(p)).to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(ro,3,'Z');e=M.to_euler('XYZ',prev) if prev else M.to_euler();prev=e;cam.location=p;cam.rotation_euler=e;cd.lens=float(LL(t));cd.dof.focus_distance=float(-p[1]-.05)
    cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f);cd.keyframe_insert('lens',frame=f);cd.dof.keyframe_insert('focus_distance',frame=f);FL.location=(p[0]+.5,p[1]+.2,p[2]+.6);FL.keyframe_insert('location',frame=f)
def lin(id_):
    a=id_.animation_data.action
    for l in a.layers:
        for s in l.strips:
            for b in s.channelbags:
                for fc in b.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
lin(cam);lin(cd);lin(FL)
# ---------- render
sc.render.engine='CYCLES';C=sc.cycles;C.device='CPU';C.samples=int(os.environ.get('SPP','28'));C.use_adaptive_sampling=True;C.adaptive_threshold=.05;C.use_denoising=True;C.denoiser='OPENIMAGEDENOISE';C.max_bounces=5;C.diffuse_bounces=1;C.glossy_bounces=2;C.transparent_max_bounces=16;C.caustics_reflective=False;C.caustics_refractive=False
sc.render.use_motion_blur=True;sc.render.motion_blur_shutter=.55;sc.render.use_persistent_data=True;R=float(os.environ.get('RES','1'));sc.render.resolution_x=round(1920*R);sc.render.resolution_y=round(1080*R);sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=float(os.environ.get('EV','.75'))
sc.render.image_settings.file_format='PNG'
C.denoising_quality='FAST';C.denoising_prefilter='FAST';C.transparent_max_bounces=8;C.max_bounces=2;C.glossy_bounces=1;C.use_adaptive_sampling=False
import time
fs=[int(round(float(x)*FPS)) for x in sys.argv[2:]] if sys.argv[1]=='t' else range(int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]) if len(sys.argv)>4 else 1)
for f in fs:
    q=time.time();sc.frame_set(f);sc.render.filepath=B+f"{os.environ.get('OUT','out')}/{f:04d}.png";bpy.ops.render.render(write_still=True);print('F',f,round(time.time()-q,1),flush=True)
