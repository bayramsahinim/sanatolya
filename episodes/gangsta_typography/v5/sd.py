# 15.3-22.57  Eazy-E: record, jump back, strapped, fat sack, '78 'Lac, gangsta lean, green
import os;os.environ['NF']='219'
T0=15.3;TAG='D';exec(open('b/lib.py').read())
street(-14,52)
# ---- the record on the wall
RX,RZ=1.25,1.98
bpy.ops.mesh.primitive_cylinder_add(radius=1.42,depth=.03,vertices=160,location=(RX,-.10,RZ),rotation=(math.pi/2,0,0));rec=bpy.context.object
m=bpy.data.materials.new('vinyl');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;p=[x for x in N if x.type=='BSDF_PRINCIPLED'][0];p.inputs['Base Color'].default_value=(.012,.012,.014,1);p.inputs['Roughness'].default_value=.24;tc=N.new('ShaderNodeTexCoord');ln=N.new('ShaderNodeVectorMath');ln.operation='LENGTH';sp=N.new('ShaderNodeSeparateXYZ');cb=N.new('ShaderNodeCombineXYZ');L.new(tc.outputs['Object'],sp.inputs[0]);L.new(sp.outputs[0],cb.inputs[0]);L.new(sp.outputs[1],cb.inputs[1]);L.new(cb.outputs[0],ln.inputs[0])
sn=N.new('ShaderNodeMath');sn.operation='SINE';mu=N.new('ShaderNodeMath');mu.operation='MULTIPLY';mu.inputs[1].default_value=260;L.new(ln.outputs['Value'],mu.inputs[0]);L.new(mu.outputs[0],sn.inputs[0]);bu=N.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.55;bu.inputs['Distance'].default_value=.006;L.new(sn.outputs[0],bu.inputs['Height']);L.new(bu.outputs[0],p.inputs['Normal']);p.inputs['Anisotropic'].default_value=.6;rec.data.materials.append(m)
bpy.ops.mesh.primitive_circle_add(radius=.60,vertices=96,fill_type='NGON',calc_uvs=True);lb=bpy.context.object;lb.data.materials.append(mat('elab',bump=0));lb.parent=rec;lb.location=(0,0,.0165)
bpy.ops.mesh.primitive_cylinder_add(radius=.028,depth=.12,vertices=24);sp_=bpy.context.object;sp_.parent=rec;sp_.data.materials.append(cm)
rec.rotation_mode='XYZ'
for f in range(NF):t=f/FPS;q=min(t,1.05);rec.rotation_euler=(math.pi/2,2.6*(1-math.exp(-t*5))-.0-1.7*math.exp(-3*t)+(0 if t<1.05 else -.9*(1-math.exp(-9*(t-1.05)))) -2.6+1.6*q,0);rec.keyframe_insert('rotation_euler',frame=f)
lin(rec)
wipe('sw5',-.55,2.78,3.6,1.12,-.2,-.1,rz=.04,y=-.125,rough=.35)
chrome('Funky',-2.15,2.55,1.0,T(15.36),.03,.04)
word('dp','DOPE',-2.38,1.80,1.0,T(15.70),.035,.88,dz=.03);pw('s_track',-1.05,1.02,.56,t0=T(16.0),rz=.05,amp=.6)
# ---- jump back
word('jm','JUMP',-3.35,4.42,1.55,T(16.35),.02,.88,amp=1.6);word('bb','BACK',.62,4.42,1.55,T(16.60),.02,.88,amp=1.6)
paper('e1',-4.35,1.75,1.75,2.39,t0=T(16.38),rz=.05);paper('e2',4.35,1.85,1.7,2.32,t0=T(16.62),rz=-.05);paper('pl1',-6.1,2.3,1.4,1.9,rz=-.04);paper('pl2',6.2,2.6,1.4,1.9,rz=.05);paper('pl3',-4.3,4.35,1.2,1.64,rz=-.05);paper('pl1',5.3,4.6,1.2,1.64,rz=.04)
# ---- strapped
def band(cx,cz,w,h,rz,t0,y):
    o,V=grid('band%d'%int(t0*100),1,1);o.data.materials.append(mat('band',rough=.45));o.scale=(w,1,h);o.rotation_euler=(0,-rz,0);d=np.array([math.cos(rz),math.sin(rz)]);s=-1 if rz>0 else 1
    for f in range(NF):q=f/FPS-t0;e=s*13*max(0,-q/.10) if q<0 else .12*math.exp(-14*q)*math.cos(50*q);o.location=(cx+d[0]*e,y-.05*math.exp(-9*max(q,0))*abs(math.sin(40*q)),cz+d[1]*e);o.keyframe_insert('location',frame=f)
    lin(o);hide(o,t0-.1)
band(0,2.4,15,.62,-.42,T(16.95),-.30);band(0,2.4,15,.62,.40,T(17.05),-.33);band(0,2.15,15,1.30,.05,T(17.15),-.36)
a_=set(bpy.data.objects);word('st','STRAPPED',-2.42,2.05,1.12,T(17.17),.015,1.06,amp=.5,dz=.034,rz=(.05,)*8)
for o in set(bpy.data.objects)-a_:o.location.y=-.33
# ---- fat sack drops on the pavement
SX=12.6
sk=card('sack',2.75)
for f in range(NF):
    q=f/FPS-T(17.98);z=5.2*min(1,max(0,-q/.24))**2 if q<0 else 0;k=.26*math.exp(-7*q)*math.cos(17*q) if q>0 else -.12*min(1,max(0,-q/.24));sk.location=(SX+1.1,-1.5,z-.1);h_=2.25*(1-k);sk.scale=(2.25*asp('sack')*(1+k*.8),1,h_);sk.keyframe_insert('location',frame=f);sk.keyframe_insert('scale',frame=f)
lin(sk)
om=plain('puff',(.86,.13,.012),.22);AF=bpy.data.fonts.load(os.path.abspath('fonts/Anton-Regular.ttf'));x=SX-3.0
for k,c in enumerate('FAT'):
    cu=bpy.data.curves.new('fat'+c,'FONT');cu.body=c;cu.font=AF;cu.size=2.35;cu.extrude=.05;cu.bevel_depth=.085;cu.bevel_resolution=6;cu.offset=-.035;cu.resolution_u=12;o=bpy.data.objects.new('fat'+c,cu);sc.collection.objects.link(o);cu.materials.append(om);bpy.context.view_layer.update();w=max(v[0] for v in o.bound_box)
    for f in range(NF):q=f/FPS-T(17.96)-.04*k;s=0.001 if q<0 else 1-math.exp(-9*q)*math.cos(26*q);o.scale=(s,s,s);o.location=(x+w/2*(1-s),-.35,2.02+.35*(1-s));o.rotation_euler=(math.pi/2,[-.06,.04,-.05][k],0);[o.keyframe_insert(z,frame=f) for z in('scale','location','rotation_euler')]
    lin(o);x+=w*.98
wipe('sw4',SX-1.6,1.18,3.2,1.0,T(18.36),T(18.46),rz=.03,y=-.03);pw('s_sack',SX-1.6,1.18,.84,t0=T(18.42),rz=.04,amp=.7)
for px,pz,w,n,rz in((SX-3.9,2.4,1.5,'e2',.04),(SX+3.55,2.7,1.5,'e1',-.04),(SX-4.0,4.3,1.3,'pl1',-.05),(SX+3.5,4.6,1.3,'pl2',.04)):paper(n,px,pz,w,w*1.364,rz=rz)
rs=np.random.RandomState(5)
def bills(n,cen,t0,up,spread,s0=.34):
    for k in range(n):
        o,V=grid(f'bill{t0:.2f}_{k}',5,2);o.data.materials.append(mat('bill',bump=0));s=s0*rs.uniform(.8,1.15);v=np.array([rs.uniform(-1,1)*spread,rs.uniform(-2.2,.1),rs.uniform(*up)]);ax=rs.normal(size=3);sp=rs.uniform(3,8);p0=np.array(cen)+rs.uniform(-.25,.25,3)*spread*.6;V=V*np.array([s*2.33,0,s]);V[:,1]=.25*s*np.sin(V[:,0]/s*2);A=np.empty((NF,len(V),3));u=t0+rs.uniform(0,.14)
        for f in range(NF):q=max(0,f/FPS-u);A[f]=V@rot(ax,1+sp*q).T+p0+v*(1-math.exp(-1.6*q))/1.6+np.array([.12*math.sin(6*q+k),0,-1.5*q*q])
        pc2(o,A);hide(o,u,t0+1.7)
bills(16,(SX+1.1,-1.5,1.95),T(18.0),(1.5,5.),2.4)
# ---- '78 'Lac
C=24.2
word('n78',"'78",C-3.75,3.5,1.95,T(19.2),.05,.86,amp=1.2);wipe('sw1',C+1.75,3.42,3.6,1.45,T(19.72),T(19.84),rz=.03,y=-.03,rough=.35);chrome("'Lac",C+.52,2.93,1.95,T(19.86),.05,.03)
word('cl','CLEAN',C+4.3,3.3,1.35,T(20.56),.035,.86,amp=1.)
paper('e2',C-4.7,2.2,1.4,1.9,rz=.04);paper('e1',C+9.9,3.45,1.6,2.18,rz=-.05);paper('pl3',C+5.0,1.55,1.3,1.77,rz=.04);paper('e2',C+7.0,1.45,1.35,1.84,rz=-.03)
pw('s_gang',C+13.3,3.86,.84,t0=T(21.1),rz=.02,amp=.8);word('ln','LEAN',C+12.25,2.70,1.6,T(21.62),.035,.88,amp=1.2)
from scipy.interpolate import PchipInterpolator as PC
car=card('lac',2.3);px=PC([19.0,19.25,19.5,20.42,20.7,21.0,21.24,21.9,22.6],[C-9,C-.6,C+.7,C+1.2,C+5.9,C+6.3,C+10.0,C+10.5,C+10.8]);tl=PC([19,20.9,21.25,21.65,21.95,22.6],[0,0,.05,.17,.21,.21])
for f in range(NF):t=T0+f/FPS;hop=.16*abs(math.sin((t-19.2)*math.pi/.65))**.7 if t<21.6 else 0;car.location=(float(px(max(19,t))),-1.9,-.08+hop);car.rotation_euler=(0,.05*math.sin((t-19.2)*2*math.pi/1.3)*(t<21)+float(tl(max(19,t))),0);car.keyframe_insert('location',frame=f);car.keyframe_insert('rotation_euler',frame=f)
lin(car);hide(car,T(18.98))
# ---- green
G_=C+19.2
paper('ebill',G_+.95,2.4,7.4,3.7,rz=.01,nx=8,ny=6);wipe('sw5',G_-.95,2.05,4.0,1.45,T(21.9),T(21.98),rz=.03,y=-.24,rough=.5);setattr(pw('s_igot',G_-1.95,3.05,.66,t0=T(22.0),rz=.05,amp=.5),'location',(0,-.09,0));wipe('b_green',G_-.95,2.02,3.5,3.5/asp('b_green'),T(22.06),T(22.22),rz=.04,y=-.27)
bills(26,(G_+3.3,-1.3,4.2),T(21.84),(-4.,-.5),2.6,.34)
world(.13);soft(-.6);soft(C+1.2);soft(SX-1.2);palmshadow(-6.4,3.0,3.6);palmshadow(SX+4.6,2.9,3.6);palmshadow(C-5.2,2.9,3.7);palmshadow(C+7.2,3.1,3.7)
def lamp(x,pw_,col=(1,.78,.52),keys=None,s=-3.2,sz=.08):area((x+s,-4.8,5.9),(x,0,1.9),sz,pw_,col,keys)
lamp(-.6,330);lamp(4.4,240);lamp(SX,360);lamp(C-1,330);lamp(C+5.2,280);lamp(C+12.2,520);lamp(G_+.4,420,(.42,1.,.40),[(0,0),(T(21.84),0),(T(21.9),1)]);area((G_+3,-6,3),(G_+1,0,2),2,160,(.55,1,.5),[(0,0),(T(21.84),0),(T(21.9),1)])
# a gleam runs over the car on "clean"
area((C+3.9,-4.5,4.5),(C+3.9,-1.9,1.2),.3,130,(1,.95,.85),[(0,0),(T(20.58),0),(T(20.66),1),(T(20.95),.8),(T(21.2),0)])
hh=((15.36,.5),(15.7,.6),(16.0,.35),(16.35,1.),(16.6,1.),(16.95,.7),(17.05,.6),(17.16,1.),(17.98,1.5),(18.42,.6),(19.2,.9),(19.86,.7),(20.6,.6),(21.1,.6),(21.62,.8),(22.0,.7))
FL=flash([(T(t),a*.8) for t,a in hh if t not in(17.05,17.98)])
cx=lambda t:float(px(t))
camera([(0,(RX+.2,-1.35,RZ+.1),(RX,0,RZ),1.9,28),(T(15.55),(.05,-3.55,2.0),(-.10,0,2.03),.10,28),(T(16.25),(.02,-3.95,1.95),(-.15,0,2.02),-.02,28),(T(16.36),(.02,-3.85,1.95),(-.12,0,2.02),-.02,28),(T(16.52),(0,-6.4,1.9),(0,0,2.75),.03,27),(T(16.61),(0,-6.5,1.9),(0,0,2.78),.02,27),(T(16.80),(0,-8.3,1.8),(0,0,2.98),-.025,27),(T(17.2),(0,-7.1,1.8),(0,0,2.6),.02,28),(T(17.72),(.15,-6.6,1.8),(.1,0,2.45),.035,28),(T(17.98),(SX-.3,-6.4,1.5),(SX,0,2.05),-.03,28),(T(18.5),(SX+.05,-6.0,1.45),(SX+.0,0,1.88),.01,28),(T(18.98),(SX+.3,-5.7,1.45),(SX+.1,0,1.88),.025,28),(T(19.24),(C-1.2,-6.7,1.35),(C-.9,0,2.3),-.03,28),(T(19.8),(C-.35,-6.6,1.3),(C-.25,0,2.3),.0,28),(T(20.4),(C+.4,-6.5,1.3),(C+.3,0,2.3),.012,28),(T(20.47),(C+.55,-6.5,1.3),(C+.5,0,2.3),.012,28),(T(20.68),(C+5.7,-6.3,1.3),(C+5.8,0,2.35),.02,28),(T(21.0),(C+6.1,-6.1,1.3),(C+6.15,0,2.35),.0,28),(T(21.19),(C+11.3,-6.4,1.3),(C+11.5,0,2.4),-.03,28),(T(21.5),(C+11.6,-6.35,1.3),(C+11.65,0,2.4),-.07,28),(T(21.75),(C+11.9,-6.3,1.3),(C+11.8,0,2.35),-.21,28),(T(21.88),(C+12.5,-6.3,1.35),(C+12.5,0,2.35),-.20,28),(T(22.06),(G_+.1,-6.0,1.7),(G_+.2,0,2.3),.03,28),(T(22.6),(G_+.25,-5.1,1.75),(G_+.3,0,2.3),-.01,28)],[(T(t),a) for t,a in hh],FL)
render()
