# 4.55-9.55  Tupac: the cord writes "hello", the lights come on, a lowrider passes
import os;os.environ['NF']='152'
T0=4.55;TAG='B';exec(open('b/lib.py').read())
street(-4,46)
# phone on the wall; its cord writes the word
model('korean_public_payphone_01',(1.05,-.02,1.12),0,1.) if os.environ.get('PHONE') else None
blk=plain('cord',(.012,.012,.014),.28)
o=card('w0',.01);o.hide_render=True
def stroke():
    "one unbroken cursive line: h e l l o"
    P=[(-1.2,-.55),(-.75,-.35),(-.3,.0),(.05,.55),(.22,1.15),(.12,1.42),(-.02,1.2),(-.05,.6),(-.05,.02),(.03,.38),(.22,.60),(.36,.42),(.38,.12),(.52,.02),(.72,.16),(.96,.36),(1.0,.56),(.86,.62),(.74,.40),(.80,.10),(1.0,.02),(1.22,.20),(1.46,.75),(1.56,1.25),(1.46,1.42),(1.34,1.2),(1.32,.6),(1.38,.1),(1.54,.03),(1.74,.25),(1.98,.80),(2.06,1.25),(1.96,1.42),(1.84,1.2),(1.82,.6),(1.88,.1),(2.04,.03),(2.22,.2),(2.42,.52),(2.62,.62),(2.44,.55),(2.34,.30),(2.46,.05),(2.68,.04),(2.82,.30),(2.72,.56),(2.60,.60),(2.80,.50),(3.1,.55),(3.6,.35),(4.4,-.7),(5.4,-1.38),(6.8,-1.5),(8.4,-1.42),(9.6,-1.3)]
    return np.array(P)
from scipy.interpolate import CubicSpline
S=stroke();u=np.r_[0,np.cumsum(np.hypot(*np.diff(S,axis=0).T)**.5)];Q=CubicSpline(u,S)(np.linspace(0,u[-1],700));L_=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))];Q=np.stack([np.interp(np.linspace(0,L_[-1],900),L_,Q[:,k]) for k in(0,1)],1)
def cable(name,Q,sc_,ox,oz,rad,y,mt,t0,t1,coil=0.):
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=rad;cu.bevel_resolution=3;q=cu.splines.new('POLY');n=len(Q);q.points.add(n-1)
    for i,(a,b) in enumerate(Q):q.points[i].co=(ox+a*sc_,y-.05*math.sin(i*.045)**2,oz+b*sc_,1)
    o=bpy.data.objects.new(name,cu);sc.collection.objects.link(o);cu.materials.append(mt);cu.bevel_factor_mapping_end='SPLINE';cu.bevel_factor_end=0;cu.keyframe_insert('bevel_factor_end',frame=t0*FPS);return cu
cu=cable('cord',Q,.92,1.75,1.72,.038,-.13,plain('red',(.80,.115,.01),.25),T(4.50),0)
hw=float(np.interp(3.0,Q[300:,0],np.linspace(300/900,1,600)));cu.bevel_factor_end=.66;cu.keyframe_insert('bevel_factor_end',frame=T(5.02)*FPS);cu.bevel_factor_end=1.;cu.keyframe_insert('bevel_factor_end',frame=T(6.0)*FPS)
wipe('sw5',2.95,2.28,4.2,2.0,T(4.50),T(4.66),rz=.02,y=-.012,rough=.8)
# old rotary handset picture as a paper cut-out at the start of the cord
hp=pw('phone',.72,1.75,1.75,t0=T(4.6),rz=-.05,amp=.35)
pw('s_let',2.25,1.04,.56,t0=T(5.25),rz=.04,amp=.6);pw('s_know',3.52,1.02,.62,t0=T(5.62),rz=-.03,amp=.6)
# the light finds him: one lamp after another, then the portrait
X=9.6
pw('tbig',X+1.45,1.95,3.7,t0=None,rz=-.012)
paper('t2',5.75,2.75,1.35,1.84,rz=.03);paper('t3',13.0,3.1,1.2,1.64,rz=-.04);paper('t1',13.1,1.35,1.25,1.70,rz=.03)
pw('s_its',X-1.75,3.05,.52,t0=T(6.02),rz=.05,amp=.5)
word('on','ON',X-2.35,2.32,1.0,T(6.08),.04)
wipe('sw4',X-1.35,1.22,2.9,.98,T(6.36),T(6.48),rz=.04,y=-.024,rough=.35)
pw('s_for',X-2.40,1.28,.46,t0=T(6.46),rz=.05,amp=.5,)
chrome('Life',X-1.98,.98,.98,T(6.60),.05,.04)
# West Side: letters as tall as the wall, the car passes in front of them
x=word('w','WEST',15.1,3.05,1.75,T(7.50),.05,.88);x2=word('sd','SIDE',19.9,3.05,1.75,T(7.78),.05,.88);print('ws',x,x2)
for n,px,pz,s,rz in(('t1',14.2,1.25,1.25,.04),('t3',24.9,3.1,1.35,-.05),('t2',25.3,1.35,1.2,.03),('pl3',13.4,3.1,1.2,-.04)):paper(n,px,pz,s,s*1.364,rz=rz)
wipe('sw1',28.5,2.95,4.6,1.55,T(8.36),T(8.5),rz=.03,y=-.06,rough=.4);wipe('b_tonight',28.55,2.92,3.9,3.9/asp('b_tonight'),T(8.44),T(8.72),rz=.03,y=-.08);pw('s_ride',27.0,4.02,.72,t0=T(8.2),rz=.05,amp=.6)
car=card('low',2.35);hide(car,T(7.3));car.location=(9,-1.9,-.05)
from scipy.interpolate import PchipInterpolator as PC
cx=PC([7.3,7.62,8.2,8.65,9.1,9.4,9.7],[11.5,15.6,19.9,26.0,28.6,31.6,39.])
for f in range(NF):
    t=T0+f/FPS;hop=.34*abs(math.sin((t-7.6)*math.pi/.65))**.7 if t>7.55 else 0;rk=.055*math.sin((t-7.6)*2*math.pi/.65);car.location=(cx(t),-1.9,-.06+hop*.55);car.rotation_euler=(0,-rk,0);car.keyframe_insert('location',frame=f);car.keyframe_insert('rotation_euler',frame=f)
lin(car)
# head lamp glow travelling with the car
hl=bpy.data.lights.new('hl','SPOT');hl.energy=900;hl.spot_size=1.0;hl.spot_blend=.8;hl.color=(1,.86,.62);ho=bpy.data.objects.new('hl',hl);sc.collection.objects.link(ho);ho.parent=car;ho.location=(.48/1,-.2,.38);ho.rotation_euler=(math.radians(80),0,math.radians(-62))
world(.13);soft(X-1.6);palmshadow(17.4,2.7,3.6);palmshadow(24.2,2.9,3.9)
def lamp(x,t0,pw_,col=(1,.78,.52),to=None,keys=None):
    k=keys or [(max(0,T(t0)-.03),0),(T(t0),1.6),(T(t0)+.05,.35),(T(t0)+.10,1.15),(T(t0)+.2,1)];area((x-3.2,-4.6,5.9),(to or x,0,1.9),.08,pw_,col,k)
lamp(2.2,0,330,keys=[(0,1),(T(7.4),1),(T(7.5),0)]);lamp(5.9,5.97,240);lamp(8.0,6.03,220);lamp(X+.2,6.08,300);lamp(17.2,7.2,250);lamp(22.6,7.25,250)
NIGHT=[(0,1),(T(8.35),1),(T(8.6),1)]
lamp(29.4,8.36,300,(.60,.76,1.));area((20,-10,4),(20,0,2),4,120,(.62,.78,1.))
h=[(T(t),a) for t,a in((4.62,.5),(5.25,.35),(5.62,.4),(6.08,1.1),(6.60,.8),(7.55,.8),(7.80,.7),(8.2,.4),(8.46,.8))]
FL=flash([(T(t),a) for t,a in((4.62,.5),(5.62,.4),(6.08,1.),(6.6,.8),(7.55,.7),(8.46,.6))])
camera([(0,(-3.4,-3.4,1.9),(-2.2,0,2.0),.03,31),(T(4.80),(2.0,-3.9,1.85),(2.25,0,1.95),-.02,31),(T(5.3),(2.5,-4.0,1.8),(2.6,0,1.9),.012,31),(T(5.85),(2.95,-3.9,1.75),(2.95,0,1.85),.02,31),(T(6.2),(X-.3,-5.2,1.9),(X-.15,0,2.05),-.03,30),(T(6.7),(X+.02,-4.85,1.8),(X+.0,0,2.02),.0,30),(T(7.25),(X+.15,-4.6,1.75),(X+.08,0,2.02),.014,30),(T(7.62),(16.2,-7.0,1.5),(16.9,0,2.3),-.035,28),(T(8.2),(20.6,-7.3,1.25),(20.7,0,2.2),.0,28),(T(8.65),(26.4,-6.9,1.2),(26.9,0,2.25),.03,28),(T(9.2),(28.2,-6.4,1.2),(28.4,0,2.25),.01,28),(T(9.62),(36.5,-5.2,1.3),(38.5,0,1.6),-.05,28)],h,FL)
render()
