# 9.55-15.3  Eazy-E: the trip.  Road runs along +y, everything is printed board and paper
import os;os.environ['NF']='175'
T0=9.55;TAG='C';exec(open('b/lib.py').read())
import mathutils
AM=pbr('asphalt_02',5.,1.0,.1);box(-9,9,-30,260,-.2,0,AM)
SM=pbr('concrete_pavement_02',4.,.42,.2);box(-70,-9,-30,260,-.35,-.05,SM);box(9,70,-30,260,-.35,-.05,SM)
iv=plain('paint',(.72,.62,.46),.8)
for k in range(48):box(-.12,.12,-20+k*4.4,-17.6+k*4.4,.0,.006,iv)
for x in(-6.6,6.6):box(x-.09,x+.09,-30,260,.0,.006,iv)
# printed sky
sk,V=grid('sky',1,1);m=bpy.data.materials.new('sky');m.use_nodes=True;N=m.node_tree.nodes;q=N.new('ShaderNodeEmission');t_=N.new('ShaderNodeTexImage');t_.image=img(B+'p/sky.png');m.node_tree.links.new(t_.outputs[0],q.inputs[0]);q.inputs[1].default_value=.62;m.node_tree.links.new(q.outputs[0],[x for x in N if x.type=='OUTPUT_MATERIAL'][0].inputs[0]);sk.data.materials.append(m);sk.scale=(560,1,280);sk.location=(0,230,88);sk.visible_shadow=False
wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;bg=[x for x in wd.node_tree.nodes if x.type=='BACKGROUND'][0];bg.inputs[0].default_value=(.10,.085,.075,1);bg.inputs[1].default_value=.75
tp,V=grid('top',1,1);tp.data.materials.append(emi('top',(.0072,.0066,.0085),.62)[0]);tp.location=(0,60,226);tp.rotation_euler=(math.pi/2,0,0);tp.scale=(900,1,700);tp.visible_shadow=tp.visible_diffuse=False
wm=plain('wood',(.05,.04,.03),.9)
def at(fn,loc,rx=0):
    "build flat papers, then stand/lay them anywhere"
    a=set(bpy.data.objects);fn();bpy.context.view_layer.update();N_=[o for o in bpy.data.objects if o not in a]
    for o in N_:o.matrix_world=Matrix.Translation(loc)@Matrix.Rotation(rx,4,'X')@o.matrix_world
    return N_
# palms
rs=np.random.RandomState(12);pm=mat('palm',bump=0)
for k in range(15):
    for s in(-1,1):
        h=rs.uniform(8.5,12.5);o=card('palm',h,pm);o.location=(s*rs.uniform(8.2,9.8),8+k*8.5+rs.uniform(-1.5,1.5)+(4 if s>0 else 0),-.3);o.rotation_euler=(0,rs.uniform(-.05,.05),s*-.18)
# lamps along the road, visible heads
for k in range(9):
    s=-1 if k%2 else 1;y=9+k*8.;box(s*7.4-.06,s*7.4+.06,y-.06,y+.06,0,6.4,wm);box(min(s*7.4,s*5.6),max(s*7.4,s*5.6),y-.04,y+.04,6.34,6.44,wm);area((s*5.6,y,6.3),(s*4.0,y,0),.35,310,(1,.70,.40));o=box(s*5.6-.35,s*5.6+.35,y-.14,y+.14,6.24,6.33,emi('hd',(1,.72,.42),9)[0])
# billboard: Eazy-E, oh yeah
BY=17.5;a_=-.20
def bill():
    paper('ebill',0,3.95,7.6,3.8,nx=10,ny=8);wipe('sw4',-1.75,3.95,3.7,1.35,T(9.86),T(9.96),rz=.05,y=-.05);wipe('b_ohyeah',-1.75,3.97,3.2,3.2/asp('b_ohyeah'),T(9.93),T(10.18),rz=.05,y=-.07)
for o in at(bill,(4.55,BY,0)):o.matrix_world=Matrix.Translation((4.55,BY,0))@Matrix.Rotation(a_,4,'Z')@Matrix.Translation((-4.55,-BY,0))@o.matrix_world
box(1.6,1.75,BY+.35,BY+.5,0,2.2,wm);box(7.2,7.35,BY-.3,BY-.15,0,2.2,wm);area((3.4,BY-4.2,6.6),(4.5,BY,3.9),.4,520,(1,.84,.62))
# LET'S TAKE A / TRIP straddles the road
TY=43.
at(lambda:pw('s_lta',0,6.95,1.55,t0=T(10.62),rz=.03,amp=1.6),(0,TY-.4,0))
w=sum(5.4*asp(f'tr{i}')*.86 for i in range(4));at(lambda:word('tr','TRIP',-w/2-.1,3.1,5.4,T(11.35),.05,.86,amp=1.8),(0,TY,0));area((-4,TY-11,8.5),(0,TY,3.6),.5,1300,(1,.86,.66),[(0,0),(T(10.6),0),(T(10.64),.6),(T(11.34),.6),(T(11.37),1.5),(T(11.5),1)])
# lean back: words hang in the sky between the crowns
P0=Vector((0,52.,1.35));th=math.radians(47);C1=P0+Vector((0,math.cos(th),math.sin(th)))*10.5
w=sum(2.3*asp(f'sb{i}')*.86 for i in range(3));w2=sum(2.3*asp(f'bk{i}')*.86 for i in range(4))
SB=at(lambda:(pw('s_just',-2.35,2.35,.95,t0=T(12.2),rz=.05,amp=1.),word('sb','SIT',-3.05,.72,2.3,T(12.35),.04,.86,amp=1.),word('bk','BACK',-3.05,-1.65,2.3,T(12.74),.04,.86,amp=1.)),C1,th)
ez=card('ezcut',5.4);ez.matrix_world=Matrix.Translation(C1)@Matrix.Rotation(th,4,'X')@Matrix.Translation((3.15,-.15,-3.05))@Matrix.Diagonal((5.4*asp('ezcut'),1,5.4,1))
def crowns(C,a,L):
    r_=[]
    for x,z,h,ro in L:o=card('palm',h,pm);o.matrix_world=Matrix.Translation(C)@Matrix.Rotation(a,4,'X')@Matrix.Translation((x,.6,z))@Matrix.Rotation(ro,4,'Y')@Matrix.Diagonal((h*asp('palm'),1,h,1));r_.append(o)
    return r_
for o in crowns(C1,th,((-6.6,-9.,11.5,.10),(7.6,-9.5,10.8,-.12),(-1.2,-13.2,9.,.03))):hide(o,T(11.9),T(13.07))
for o in SB+[ez]:hide(o,None,T(13.07))
hide(ez,T(12.0))
area(P0+Vector((-3.5,-2.,2.5)),C1,.5,520,(1,.86,.66),[(0,0),(T(12.1),0),(T(12.25),1),(T(13.95),1),(T(14.1),0)])
# LIGHT: a lamp as large as the moon goes on behind the letters
t2=math.radians(66);P1=Vector((0,57.,1.35));C2=P1+Vector((0,math.cos(t2),math.sin(t2)))*14.
bpy.ops.mesh.primitive_circle_add(radius=4.1,vertices=128,fill_type='NGON');dk=bpy.context.object;em,eq=emi('moon',(1,.76,.46),0);dk.data.materials.append(em);dk.matrix_world=Matrix.Translation(C2+Vector((-.9,math.cos(t2),math.sin(t2)))*1.2)@Matrix.Rotation(t2+math.pi/2,4,'X')
for t,v in((0,0),(T(13.07),0),(T(13.1),1.9),(T(13.15),.2),(T(13.21),1.3),(T(13.28),.5),(T(13.36),.85),(T(14.3),.8)):eq.inputs[1].default_value=v;eq.inputs[1].keyframe_insert('default_value',frame=t*FPS)
w=sum(2.7*asp(f'lt{i}')*.86 for i in range(5));at(lambda:word('lt','LIGHT',-w/2-1.0,0,2.7,-5,0,.86),C2,t2)
hide_=[o for o in bpy.data.objects if o.name.startswith('lt')]
ez2=card('ezcut',6.6);ez2.matrix_world=Matrix.Translation(C2)@Matrix.Rotation(t2,4,'X')@Matrix.Translation((4.1,-1.2,-5.2))@Matrix.Diagonal((6.6*asp('ezcut'),1,6.6,1));area(P1+Vector((-5,-1.,4)),C2+Vector((3,0,0)),.6,900,(1,.80,.52),[(0,0),(T(13.05),0),(T(13.1),1),(T(14.2),1),(T(14.36),0)])
for o in hide_:o.animation_data_clear()
for o in hide_+[dk,ez2]+crowns(C2,t2,((-8.0,-12.,13.5,.12),(8.4,-12.5,14.,-.13),(4.6,-15.5,11.,-.05))):hide(o,T(13.07),T(14.36))
# DON'T SLIP: down on the asphalt, the letters skid in
RY=61.5;area((-3.,RY-3,5.),(0,RY,0),.12,520,(1,.84,.60),[(0,0),(T(13.9),0),(T(14.1),1)])
at(lambda:pw('s_dont',-.75,1.08,1.08,t0=T(14.4),rz=.06,amp=.6),(0,RY,.012),-math.pi/2)
gi=cv2.imread(B+'p/gobo.png').shape;palmshadow(0,2.9,1.);gb=[q for q in bpy.data.objects if q.name.startswith('gobo')][-1];l_=Vector((-3.,RY-3,5.));tg=Vector((.1,RY-1.15,0));gb.matrix_world=Matrix.Translation(l_+(tg-l_)*.52)@(tg-l_).to_track_quat('Y','Z').to_matrix().to_4x4()@Matrix.Diagonal((2.3,1,2.3*gi[0]/gi[1],1))
x=-2.25
for i in range(4):
    a=1.75*asp(f'so{i}');n0=set(bpy.data.objects);paper(f'so{i}',0,0,a,1.75,rz=0,nx=4,ny=4);o=[q for q in bpy.data.objects if q not in n0][0];cx_=x+a/2;x+=a*.88;t1=T(14.75)+.035*i;R=np.random.RandomState(30+i);rz=[.10,-.07,.16,-.12][i]
    for f in range(NF):
        q=f/FPS-t1;d=max(0,.55-q)/.55 if q<.55 else 0;s=8.5*d**3;o.matrix_world=Matrix.Translation((cx_+s+.25*max(0,q)*0,RY-.25+.25*math.sin(s*1.3+i),.02+.004*i))@Matrix.Rotation(-math.pi/2,4,'X')@Matrix.Rotation(-(rz+1.1*d*d*(-1)**i),4,'Y');o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
    lin(o);hide(o,t1-.0)
for k,(zz,hh) in enumerate(((.42,.16),(-.55,.18))):
    n0=set(bpy.data.objects);wipe('sw2',0,0,9.5,hh,T(14.34)+.07*k,T(14.92),y=0);o=[q for q in bpy.data.objects if q not in n0][0];o.matrix_world=Matrix.Translation((2.2,RY+zz,.012))@Matrix.Rotation(-math.pi/2,4,'X')@Matrix.Rotation(math.pi,4,'Y')@Matrix.Diagonal((9.5,1,hh,1))
D=lambda P,th,d:tuple(P+Vector((0,math.cos(th),math.sin(th)))*d)
h=[(T(t),a) for t,a in((9.95,.7),(10.62,.5),(11.35,1.2),(12.2,.4),(12.35,.6),(12.75,.7),(13.1,.7),(14.4,.6),(14.76,1.))]
FL=flash([(T(t),a) for t,a in((14.42,.6),(15.0,.4))],120)
camera([(0,(-1.2,-3.,1.3),(-9,3,1.6),.06,26),(T(9.8),(-.8,1.,1.25),(1.6,14,2.6),.02,28),(T(10.1),(-.5,3.8,1.25),(3.2,16,3.3),-.02,31),(T(10.45),(-.3,6.6,1.3),(3.1,18,3.5),-.03,33),(T(10.72),(-.1,10.5,1.35),(.2,40,5.0),.02,42),(T(11.35),(0,18.5,1.4),(0,43,4.1),.0,36),(T(11.75),(0,25,1.35),(0,46,3.7),-.012,28),(T(12.1),(.35,44,1.3),(.3,60,6.),-.03,24),(T(12.32),(0,50.5,1.35),D(P0,th,10.5),-.02,27),(T(12.85),tuple(P0),D(P0,th,10.5),.02,28),(T(13.02),(0,53.,1.35),D(P0+Vector((0,1,0)),th+.06,11),.02,28),(T(13.3),(0,56.4,1.35),D(P1,t2,13),-.02,27),(T(14.0),tuple(P1),D(P1,t2,13),.04,30),(T(14.38),(0,RY-1.7,4.7),(0,RY+.05,0),.02,28),(T(14.8),(0.,RY-1.5,4.55),(0,RY+.08,0),-.03,28),(T(15.08),(.12,RY-1.3,4.1),(.05,RY+.08,0),-.20,28),(T(15.38),(.3,RY-.9,2.3),(.25,RY,0),-1.5,28)],h,FL,fst=2.4,focus=[(0,14),(T(10.4),10.5),(T(10.72),32),(T(11.35),24),(T(11.75),18),(T(12.05),9),(T(12.3),10.4),(T(13.02),10.),(T(13.3),14.),(T(14.05),14.),(T(14.35),4.9),(T(15.08),4.3),(T(15.38),2.4)],shake=1.6)
render()
