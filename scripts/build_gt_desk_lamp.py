"""Original parametric bench lamp. Run from a clean Blender 4.5.18 background session."""
import argparse
from pathlib import Path
import sys
from math import sin, cos, radians as rad, pi, tau
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "gt_architect_desk_lamp.blend"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--overwrite', action='store_true')
opts = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
assert bpy.app.version == (4,5,18) and bpy.app.background
assert not bpy.context.preferences.filepaths.use_scripts_auto_execute
if DEST.is_symlink() or (DEST.exists() and not opts.overwrite):
    parser.error('Refusing to replace the project. Use --overwrite on a regular file.')
D = bpy.data
S = bpy.context.scene
for obj in list(D.objects):
    D.objects.remove(obj, do_unlink=True)
for coll in list(D.collections):
    D.collections.remove(coll)
D.orphans_purge(do_recursive=True)
S.name = "No. 27   |   Articulated task light"
S.unit_settings.system = 'METRIC'
S.unit_settings.scale_length = 1
S.unit_settings.length_unit = 'MILLIMETERS'
S.frame_start, S.frame_end, S.render.fps = 1,120,24
S.render.engine = 'CYCLES'
S.cycles.samples = 64
S.cycles.device = 'GPU'
S.render.filepath = '//previews/'
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1920,1080,100
S.view_settings.view_transform = 'AgX'
S.view_settings.look = 'AgX - Medium High Contrast'
S.world.use_nodes = True
world = S.world.node_tree
tex = world.nodes.new('ShaderNodeTexCoord')
xyz = world.nodes.new('ShaderNodeSeparateXYZ')
sky = world.nodes.new('ShaderNodeValToRGB')
tex.location, xyz.location, sky.location = (-970,130), (-745,130), (-535,130)
sky.color_ramp.elements[0].color = (.065,.074,.085,1)
sky.color_ramp.elements[1].color = (.32,.42,.59,1)
world.links.new(tex.outputs['Generated'],xyz.inputs[0])
world.links.new(xyz.outputs['Z'],sky.inputs[0])
world.links.new(sky.outputs[0],world.nodes['Background'].inputs[0])
world.nodes['Background'].inputs[1].default_value = .14
collections = []
for title in ('01_Weighted_Base_Switch','02_Parallel_Arms_Springs','03_Joints_Fasteners',
              '04_LampHead_Bulb_Optics','05_Braided_Cord_Plug'):
    group = D.collections.new(title)
    S.collection.children.link(group)
    collections.append(group)
base,arm,joint,head,cord = collections
O = (0,0,0)
Y = (pi/2,0,0)
X = (0,pi/2,0)
def mm(p):
    return Vector(p)*.001

def pbr(name,rgb,metal,rough,grain=0,coat=0,style=''):
    mat=D.materials.new(name)
    mat.diffuse_color=(*rgb,1)
    mat.use_nodes=True
    nt=mat.node_tree
    bs=nt.nodes['Principled BSDF']
    def node(kind,x,y):
        t=nt.nodes.new('ShaderNode'+kind)
        t.location=(x,y)
        return t
    def link(a,b):
        nt.links.new(a,b)
    for key,value in [('Base Color',(*rgb,1)),('Metallic',metal),('Roughness',rough),('Coat Weight',coat)]:
        bs.inputs[key].default_value=value
    if style=='glass':
        bs.inputs['Transmission Weight'].default_value=1
        bs.inputs['IOR'].default_value=1.46
    if style=='brushed':
        bs.inputs['Anisotropic'].default_value=.62
    if grain:
        coord=node('TexCoord',-1300,120)
        uv=coord.outputs['Object']
        if style=='weave':
            # Sweep UVs run along the spline in U, around the jacket in V.
            # Integer repeats on the circumference keep the tracer continuous.
            waves=[]
            for i,rot in enumerate((pi/4,-pi/4,pi/4)):
                m=node('Mapping',-1080,390-i*460)
                m.inputs['Rotation'].default_value[2]=rot
                repeats=3 if i==2 else 9
                scale=repeats*tau/(10*cos(rot))
                m.inputs['Scale'].default_value=(scale*44,scale,1)
                link(coord.outputs['UV'],m.inputs[0])
                w=node('TexWave',-840,390-i*460)
                w.inputs['Scale'].default_value=1
                link(m.outputs[0],w.inputs[0])
                waves.append(w.outputs[0])
            mix=node('Math',-605,125)
            mix.operation='MULTIPLY'
            for i,out in enumerate(waves[:2]):
                link(out,mix.inputs[i])
            height=mix.outputs[0]
            ramp=node('ValToRGB',-360,435)
            ramp.color_ramp.elements[0].color=(.009,.013,.016,1)
            ramp.color_ramp.elements[1].color=(.58,.296,.078,1)
            ramp.color_ramp.elements.new(.69).color=(.052,.046,.037,1)
            tracer=node('Math',-605,-140)
            tracer.operation='MULTIPLY_ADD'
            link(waves[2],tracer.inputs[0])
            tracer.inputs[1].default_value=.77
            relief=node('Math',-605,-350)
            relief.operation='MULTIPLY'
            relief.inputs[1].default_value=.35
            link(height,relief.inputs[0])
            link(relief.outputs[0],tracer.inputs[2])
            link(tracer.outputs[0],ramp.inputs[0])
            link(ramp.outputs[0],bs.inputs['Base Color'])
        else:
            if style=='brushed':
                m=node('Mapping',-1030,100)
                m.inputs['Scale'].default_value=(5,5,.055)
                link(uv,m.inputs[0])
                uv=m.outputs[0]
            noise=node('TexNoise',-760,100)
            noise.inputs['Scale'].default_value=grain
            noise.inputs['Detail'].default_value=2.2
            link(uv,noise.inputs['Vector'])
            height=noise.outputs['Fac']
            remap=node('MapRange',-450,425)
            remap.inputs[3].default_value=rough*.79
            remap.inputs[4].default_value=rough*1.17
            link(height,remap.inputs[0])
            link(remap.outputs[0],bs.inputs['Roughness'])
        bump=node('Bump',-350,-80)
        bump.inputs['Strength'].default_value=.44 if style=='weave' else .16
        bump.inputs['Distance'].default_value=.00027 if style=='weave' else .000048
        link(height,bump.inputs['Height'])
        link(bump.outputs[0],bs.inputs['Normal'])
    return mat

iron=pbr('01  Graphite • sand cast',(.034,.046,.054),.49,.39,1750,.16)
paint=pbr('02  Deep petrol • satin enamel',(.016,.079,.086),.39,.27,2800,.36)
alu=pbr('03  Smoked aluminium • linear brush',(.26,.307,.325),.86,.285,970,.1,'brushed')
gold=pbr('04  Knurled warm brass',(.62,.317,.079),.89,.25,3200,.14)
rubber=pbr('05  Carbon rubber',(.011,.015,.019),0,.63,2400)
china=pbr('06  E27 • glazed porcelain',(.91,.83,.69),0,.19,0,.48)
glass=pbr('07  Borosilicate • IOR 1.46',(.992,.998,1),0,.038,0,0,'glass')
braid=pbr('08  Diagonal two-ply nylon',(.025,.021,.019),0,.58,1,0,'weave')
chrome=pbr('09  Pivot • nickel',(.59,.64,.68),.96,.18)
wire=pbr('10  Blue tempered spring steel',(.26,.305,.33),.92,.205)
ivory=pbr('11  Warm ivory • reflector',(.92,.805,.602),.38,.235,0,.27)
ink=pbr('12  Inlaid vermilion',(.81,.072,.018),.13,.26,0,.32)
tungsten=pbr('13  Drawn tungsten',(.25,.102,.026),.68,.37)
def attach(name,data,parent,loc=O,rot=O,mat=None,group=None):
    obj=D.objects.new(name,data)
    (group or S.collection).objects.link(obj)
    obj.parent=parent
    obj.location=mm(loc)
    obj.rotation_euler=rot
    if mat:
        data.materials.append(mat)
    if data is None:
        obj.empty_display_type='PLAIN_AXES'
        obj.empty_display_size=.009
    return obj

def pivot(name,parent,loc,group=arm,rot=O):
    return attach(name,None,parent,loc,rot,None,group)

def mesh(name,v,f,mat,parent,loc,group,rot=O,smooth=False):
    me=D.meshes.new(name)
    me.from_pydata([mm(x) for x in v],[],f)
    me.update()
    if smooth:
        for poly in me.polygons:
            poly.use_smooth=True
    return attach(name,me,parent,loc,rot,mat,group)

def edge(o,width,segments=3):
    if width:
        b=o.modifiers.new('Machined edge','BEVEL')
        b.width=width*.001
        b.segments=segments
        b.limit_method='ANGLE'
        b.angle_limit=rad(29)
        b.harden_normals=True
    return o

def skin(o,width):
    m=o.modifiers.new('Wall thickness','SOLIDIFY')
    m.thickness=width*.001
    m.offset=-1
    m.use_even_offset=True
    return o

def rings(n,k):
    return [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
            for j in range(k-1) for i in range(n)]

def spin(name,profile,mat,parent=None,loc=O,group=base,rot=O,n=80,cap=True,bevel=0):
    v=[(r*cos(tau*i/n),r*sin(tau*i/n),z) for r,z in profile for i in range(n)]
    f=rings(n,len(profile))
    if cap:
        f.extend([tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))])
    obj=mesh(name,v,f,mat,parent,loc,group,rot,n>10)
    if cap:
        for p in obj.data.polygons[-2:]:
            p.use_smooth=False
    return edge(obj,bevel)

def cyl(name,r,h,mat,parent,loc,group=base,rot=O,b=.45,n=64):
    return spin(name,[(r,-h/2),(r,h/2)],mat,parent,loc,group,rot,n,True,b)

def block(name,size,mat,parent,loc,group,bevel=1,rot=O):
    a,b,c=[s/2 for s in size]
    v=[(x,y,z) for z in (-c,c) for x,y in [(-a,-b),(a,-b),(a,b),(-a,b)]]
    return edge(mesh(name,v,rings(4,2)+[(3,2,1,0),(4,5,6,7)],mat,parent,loc,group,rot),bevel,4)

def path(name,pts,r,mat,parent,group,kind='BEZIER'):
    data=D.curves.new(name,'CURVE')
    data.dimensions='3D'
    data.resolution_u=20
    data.bevel_depth=r*.001
    data.bevel_resolution=4
    data.use_fill_caps=True
    sp=data.splines.new(kind)
    if kind=='BEZIER':
        sp.bezier_points.add(len(pts)-1)
        for p,co in zip(sp.bezier_points,pts):
            p.co=mm(co)
            p.handle_left_type=p.handle_right_type='AUTO'
    else:
        sp.points.add(len(pts)-1)
        for p,co in zip(sp.points,pts):
            p.co=(*mm(co),1)
    return attach(name,data,parent,O,O,mat,group)

def driver(owner,key,expression,source,index=-1):
    d=owner.driver_add(key,index).driver
    v=d.variables.new()
    v.name='u'
    if isinstance(source,tuple):
        v.type='LOC_DIFF'
        for t,obj in zip(v.targets,source):
            t.id=obj
    else:
        v.type='SINGLE_PROP'
        v.targets[0].id=source
        v.targets[0].data_path='rotation_euler[2]'
    d.expression=expression
    return d

# A broad low plinth, enamel shoulder and a recessed instrument dial.
cyl('Non-slip foot',102,4,rubber,None,(0,0,2),b=1.2)
spin('Cast counterweight',[(103,4),(108,5),(110,7),(110,16),(109,18),(106,19),(102,19),
      (102,21),(98,24),(90,29),(83,31),(78,31.4)],iron,bevel=.7,n=144)
cyl('Perimeter brass fillet',102.6,1.35,gold,None,(0,0,19.85),b=.3,n=144)
cyl('Top enamel inset',78,1.8,paint,None,(0,0,32),b=.76,n=128)
cyl('Pedestal mounting plate',34,4,alu,None,(-22,0,34.5),b=1.3)
spin('Bearing housing',[(29,0),(29,3),(25,6),(21,12),(21,20)],iron,None,(-22,0,36),bevel=1)
cyl('Bearing witness ring',21.55,2,gold,None,(-22,0,56.7),b=.34)
for i in range(3):
    a=tau*i/3
    cyl('Flange screw %d'%i,2.35,1.3,chrome,None,(-22+31*cos(a),31*sin(a),37),n=6,b=.2)
cyl('Dial bezel',21.6,2,gold,None,(33,-34,33.8))
cyl('Recessed chapter ring',20.75,.35,iron,None,(33,-34,34.72),b=.12)
dial=pivot('CTRL • Dimmer',None,(33,-34,35),base)
cyl('Dial skirt',15.8,3,iron,dial,(0,0,1.5))
# Staggered diamond peaks around the cylindrical grip.
n=96
v=[]
for j in range(11):
    for i in range(n):
        r=15.35 if (i+j)%2 and 0<j<10 else 14.66
        v.append((r*cos(tau*i/n),r*sin(tau*i/n),3+1.18*j))
f=[]
for i,(a,b,c,d) in enumerate(rings(n,11)):
    f.extend([(a,b,c),(a,c,d)] if (i+i//n)%2 else [(a,b,d),(b,c,d)])
mesh('Diamond knurled grip',v,f+[(tuple(reversed(range(n)))),tuple(range(n*10,n*11))],gold,dial,O,base)
cyl('Brass crown',14.75,2.6,gold,dial,(0,0,15.45),b=.86)
cyl('Satin dial face',12.55,.46,iron,dial,(0,0,16.8),b=.19)
block('Dial needle',(1.65,10.2,.54),ink,dial,(0,9.5,17.13),base,.21)
block('Needle return',(1.6,.58,2.65),ink,dial,(0,14.68,15.75),base,.21)
# A single inlay with radial graduation marks.
ticks=[]
faces=[]
for j in range(31):
    a=rad(-135+j*9)
    t=len(ticks)
    w=.47 if j%5==0 else .26
    end=20.2 if j%5==0 else 18.9
    ticks.extend([(x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),0)
                  for x,y in [(-w,16.8),(w,16.8),(w,end),(-w,end)]])
    faces.append(tuple(range(t,t+4)))
skin(mesh('Engraved dial scale',ticks,faces,ivory,None,(33,-34,34.99),base),.12)
cyl('Toggle hex socket',8,3.8,gold,None,(-11,-55,34.6),n=6)
cyl('Toggle boot',5.6,5,rubber,None,(-11,-55,38))
toggle=pivot('Power lever',None,(-11,-55,39),base)
spin('Toggle stem',[(2.9,0),(2.1,5),(2.9,12),(3,16),(1.9,17)],chrome,toggle,bevel=.5)
cyl('Switch red tip',3.05,5.5,ink,toggle,(0,0,16.6),b=1)
block('Plate undercut',(41,17,.85),iron,None,(42,26,33.18),base,.38)
block('Brass identification plate',(39.8,15.8,1.15),gold,None,(42,26,33.93),base,.53)
block('Plate recessed bed',(27.6,12.4,.24),iron,None,(42,26,34.52),base,.11)
block('Plate raised field',(26.8,11.65,.36),gold,None,(42,26,34.68),base,.16)
for i in (-1,1):
    cyl('Plate rivet %d'%i,1.36,.84,chrome,None,(42+i*16.4,26,34.69),b=.35)
for i in range(3):
    block('Plate incision %d'%i,(15-i*3.6,.76,.14),iron,None,(39-i*1.8,23+i*3,34.84),base,.055)
    block('Plate index %d'%i,(.74,6.65,.14),iron,None,(49+i*1.7,26,34.84),base,.055)

# Both four-bars have a floating coupler parallel to the fixed fork.
def limit(ctrl,axis,lo,hi):
    m=ctrl.constraints.new('LIMIT_ROTATION')
    m.name='Travel • %d to %d deg'%(lo,hi)
    m.owner_space='LOCAL'
    m.use_transform_limit=True
    for a in 'xyz':
        setattr(m,'use_limit_'+a,True)
    setattr(m,'min_'+axis,rad(lo))
    setattr(m,'max_'+axis,rad(hi))
    ctrl['min_deg'],ctrl['max_deg']=lo,hi
    return ctrl

def match(obj,target):
    c=obj.constraints.new('COPY_ROTATION')
    c.target=target
    c.owner_space=c.target_space='WORLD'
    return obj

yaw=limit(pivot('CTRL • Turntable',None,(-22,0,91)),'z',-180,180)
low=limit(pivot('CTRL • Lower',yaw,O),'y',-44,-12)
high=limit(pivot('CTRL • Elbow',low,(0,0,335)),'y',72,111)
tilt=limit(pivot('CTRL • Shade',high,(0,0,305),head),'y',-110,-64)
elbow=match(pivot('Elbow floating plate',low,(0,0,335)),yaw)
wrist=match(pivot('Wrist floating plate',high,(0,0,305)),yaw)
low2=match(pivot('Lower return',yaw,(-36,0,0)),low)
high2=match(pivot('Upper return',elbow,(0,0,36)),high)
spin('Azimuth sleeve',[(19,-34),(19,-29),(17,-27),(17,-11),(15,-8)],alu,yaw,O,arm,bevel=.8)
block('Fork bridge',(48,35,11),iron,yaw,(-11,0,-12),arm,3)
# Convex machined side cheeks mirrored through the central plane.
def cheek(name,parent,outline,y,thickness):
    # Coordinates are in the XZ plane, counter-clockwise from the front.
    count=len(outline)
    v=[(x,t,z) for t in (y+thickness/2,y-thickness/2) for x,z in outline]
    f=rings(count,2)+[tuple(reversed(range(count))),tuple(range(count,count*2))]
    o=mesh(name,v,f,paint,parent,O,joint)
    mirror=o.modifiers.new('Opposed cheeks','MIRROR')
    mirror.use_axis=(False,True,False)
    edge(o,1.45,4)
cheek('Base fork',yaw,[(-46,-6),(-39,-15),(10,-15),(12,4),(5,12),(-40,12),(-46,7)],18,5)
cheek('Triangular elbow',elbow,[(-61,-28),(-55,-34),(-46,-33),(8,-11),(12,-5),(12,39),(5,47),(-5,47),(-56,-9)],18,5)
cheek('End clevis',wrist,[(-12,-4),(-6,-11),(6,-11),(12,-4),(12,39),(5,47),(-5,47),(-12,39)],18,5)

for name,ctrl,L,offset,w in [('Lower A',low,335,11,15),('Lower B',low2,335,11,12),
                              ('Upper A',high,305,25,14),('Upper B',high2,305,25,11)]:
    for side in (-1,1):
        # Rounded extrusion with a recessed narrow web and end bearing bosses.
        suffix=' • near' if side==-1 else ' • far'
        rail=block(name+suffix,(w,7,L),alu,ctrl,(0,offset*side,L/2),arm,2.2)
        rail['span_mm']=L
        block(name+' web'+suffix,(w*.36,.68,L-34),iron,ctrl,(0,side*(offset+3.49),L/2),arm,.32)
        for z in (0,L):
            cyl(name+' eye '+str(z)+suffix,w*.64,7.4,alu,ctrl,(0,side*offset,z),arm,Y,.75,40)

def axle(label,p,x,z,length,wing=False):
    a=pivot(label,p,(x,0,z),joint)
    cyl(label+' • cross pin',5.8,length*2+5,chrome,a,O,joint,Y)
    for s in (-1,1):
        cyl(label+' • fibre seal '+str(s),10.1,1.35,rubber,a,(0,s*(length+.65),0),joint,Y,.25)
        cyl(label+' • thrust washer '+str(s),8.9,1.95,gold,a,(0,s*(length+2.28),0),joint,Y,.35)
        if s==1 or not wing:
            cyl(label+' • hex '+str(s),7.35,5,chrome,a,(0,s*(length+5.58),0),joint,Y,.55,6)
            cyl(label+' • keyway '+str(s),3,.25,iron,a,(0,s*(length+8.05),0),joint,Y,.08,6)
    if wing:
        cyl(label+' • wing hub',7.15,9,chrome,a,(0,-length-7,0),joint,Y,1)
        for side in (-1,1):
            block(label+' • butterfly '+str(side),(16,5.8,9),chrome,a,(side*11,-length-9,side*5.3),
                  joint,2.65,(0,-.46,side*-.19))
        cyl(label+' • stud',3.9,2,gold,a,(0,-length-12,0),joint,Y,.5)
axle('A1',yaw,0,0,21,True)
axle('A2',yaw,-36,0,21)
axle('B1',elbow,0,0,29,True)
axle('B2',elbow,-36,0,21)
axle('B3',elbow,0,36,29)
axle('C1',wrist,0,0,29,True)
axle('C2',wrist,0,36,29)
cyl('Elbow damping drum',14,15,iron,elbow,O,joint,Y,1)
cyl('Upper cross spacer',9,31,alu,elbow,(0,0,36),joint,Y)

# Anchor points live on separate carriers. Pitch, not wire thickness, changes.
def stud(label,parent,x,z,near,far,side):
    p=pivot(label,parent,(x,side*far,z))
    cyl(label+' • standoff',3.15,far-near+4,chrome,p,(0,side*((near-far)/2+1),0),arm,Y,.35)
    cyl(label+' • shoulder',5.65,3.2,gold,p,(0,side*(near-far+1.3),0),arm,Y,.38)
    cyl(label+' • keeper',4.6,2.15,gold,p,(0,side*3.35,0),arm,Y,.38)
    return p

def spring(i,start,end,turns,radius,gauge):
    name='Spring %d'%i
    me=D.meshes.new(name+' • wire section')
    n=12
    # Reserve a straight axial allowance at each pin, outside the working turns.
    allowance=12.5
    me.from_pydata([mm((radius+gauge*cos(tau*j/n),0,allowance+gauge*sin(tau*j/n))) for j in range(n)],
                   [(j,(j+1)%n) for j in range(n)],[])
    o=attach(name,me,start,O,O,wire,arm)
    o['turns']=turns
    o['end_allowance_mm']=allowance
    c=o.constraints.new('TRACK_TO')
    c.target=end
    c.track_axis='TRACK_Z'
    c.up_axis='UP_Y'
    m=o.modifiers.new('Variable pitch','SCREW')
    m.axis='Z'
    m.iterations=turns
    m.steps=m.render_steps=32
    m.angle=tau
    m.use_smooth_shade=True
    m.use_normal_calculate=True
    m.use_normal_flip=True
    driver(m,'screw_offset',f'(u-{2*allowance*.001})/{turns}',(start,end))
    # Local X follows the cross pin. Bend the wire from the tangent of
    # the helix into a 248-degree eye in the YZ plane behind the keeper.
    tip=match(pivot(name+' tip',end,O),o)
    eye=3.38+gauge
    step=rad(62)
    handle=4/3*eye*sin(step/4)/cos(step/4)
    for parent,tag,sign in [(o,'foot',1),(tip,'cap',-1)]:
        knots=[((radius,0,allowance),(0,-4.1,-.4)),
               ((1.4,-eye,allowance-4.6),(-1.55,0,-2.5))]
        for j in range(5):
            a=step*j
            knots.append(((0,-eye*cos(a),-eye*sin(a)),(0,handle*sin(a),-handle*cos(a))))
        def orient(p):
            return (p[0],sign*p[1],sign*p[2])
        hook=path(name+' '+tag,[orient(pt) for pt,_ in knots],gauge,wire,parent,arm)
        for bp,(_,tangent) in zip(hook.data.splines[0].bezier_points,knots):
            bp.handle_left_type=bp.handle_right_type='FREE'
            delta=mm(orient(tangent))
            bp.handle_left=bp.co-delta
            bp.handle_right=bp.co+delta

for i,s in enumerate((-1,1),1):
    spring(i,stud('S%d start'%i,low2,0,164,14,42,s),
           stud('S%d end'%i,elbow,-52,-22,20,42,s),36,6.3,1.24)
# Third spring runs above the upper return.
block('Upper spring lug',(12,7,36),alu,elbow,(0,-18,54),arm,2.5)
spring(3,stud('S3 start',elbow,0,66,21,42,-1),
       stud('S3 end',high2,0,187,28,42,-1),39,5.7,1.12)

# The local optical axis points down -Z, the yoke is the shade pivot.
cyl('Head trunnion',12.2,30,iron,tilt,O,head,Y,1.6)
spin('Socket cap',[(31,-54),(31,-32),(30,-27),(25,-22),(16,-20),(12,-15),(10,-6)],
     paint,tilt,O,head,bevel=1.2)
for i in range(3):
    cyl('Cap rib %d'%i,31.85,1.5,gold if i==0 else iron,tilt,(0,0,-49+i*5),head,b=.5)
shade=spin('Spun aluminium bell',[(90,-208),(90,-205),(88.5,-200),(66,-112),(62,-96),
           (60,-85),(58.6,-74),(56,-64),(52,-58),(48,-55),(43,-53),(35,-52),(26,-52)],
           paint,tilt,O,head,n=160,cap=False)
skin(shade,1.6)
# A stepped punch opens a matching, wider throat through the reflector.
# Between slots the parabolic ribs remain joined at both ends.
rotor=pivot('Vent index • 15 deg',tilt,O,head,(0,0,tau/24))
profile=[(-105,28.6,45.9,2.65),(-68,28.6,45.9,2.65),(-61,34,46,2.2),(-42,34,46,2.2)]
tool_vertices=[(x+w*cos(t),w*sin(t),z) for z,inner,outer,w in profile
               for x,a in [(outer,-pi/2),(inner,pi/2)] for t in [a+pi*j/10 for j in range(11)]]
punch=mesh('Vent array tool',tool_vertices,
           rings(22,4)+[tuple(reversed(range(22))),tuple(range(66,88))],None,tilt,O,head)
punch.display_type='WIRE'
punch.hide_render=True
punch.hide_set(True)
arr=punch.modifiers.new('Crown • 24 vents','ARRAY')
arr.use_relative_offset=False
arr.use_constant_offset=False
arr.use_object_offset=True
arr.offset_object=rotor
arr.count=24
cut=shade.modifiers.new('Pierced ventilation','BOOLEAN')
cut.operation='DIFFERENCE'
cut.solver='EXACT'
cut.object=punch
edge(shade,.33,2)
def bead(name,r,z,g,mat):
    spin(name,[(r+g*cos(tau*i/12),z+g*sin(tau*i/12)) for i in range(13)],mat,tilt,O,head,n=128,cap=False)
bead('Rolled brass lip',89.4,-207.6,2.05,gold)
bead('Shoulder piping',60,-85,.94,gold)
# Separate shallow parabolic reflector plus the rolled inner enamel liner.
reflector=skin(spin('Parabolic reflector',[(r,-69-.012*(r*r-23**2)) for r in range(55,22,-2)],
     ivory,tilt,O,head,n=144,cap=False),1.15)
throat=reflector.modifiers.new('Matched airflow channels','BOOLEAN')
throat.operation='DIFFERENCE'
throat.solver='EXACT'
throat.object=punch
edge(reflector,.22,2)
skin(spin('Ivory liner',[(87.65,-207),(87,-203),(62,-109),(59,-98),(54,-96)],ivory,tilt,O,head,n=128,cap=False),.85)
spin('E27 porcelain',[(17,-112),(19,-110),(19,-106),(17,-105),(17,-102),(19,-101),(19,-97),
      (17,-96),(17,-93),(19,-92),(19,-88),(17,-87),(18,-75),(25,-73),(25,-66),(21,-64),(21,-52)],
      china,tilt,O,head,bevel=.6)
cyl('E27 ferrule',13.3,17,gold,tilt,(0,0,-117),head)
path('E27 helical contact',[(13.4*cos(i*tau/48),13.4*sin(i*tau/48),-125+i*3.63/48)
                             for i in range(48*4+1)],1.03,gold,tilt,head,'POLY')
bulb=spin('A60 clear envelope',[(.42,-195),(5,-194.7),(14,-192),(22,-187),(28,-179),
     (30.7,-169),(30.1,-160),(27,-150),(21,-143),(15,-135),(13,-129),(12.8,-124),(12.7,-123)],
     glass,tilt,O,head,n=48)
sub=bulb.modifiers.new('Blown curvature','SUBSURF')
sub.levels=sub.render_levels=2
skin(bulb,.72)
bulb.visible_shadow=False
spin('Glass stem',[(2,-160),(3,-156),(3,-144),(7,-130),(9,-124)],glass,tilt,O,head,bevel=.65)
for s in (-1,1):
    path('Lead '+str(s),[(s*3,0,-126),(s*4,0,-149),(s*14,0,-160),(s*14,0,-168)],.49,wire,tilt,head)
    path('Suspension '+str(s),[(0,0,-152),(s*5,0,-161),(s*5,0,-175)],.23,chrome,tilt,head)
filament=[]
for j in range(24*16+1):
    x=-14+28*j/(24*16)
    a=j*tau/16
    filament.append((x,1.02*sin(a),-168-7*cos(x*pi/28)+1.02*cos(a)))
path('Coiled tungsten',filament,.205,tungsten,tilt,head,'POLY')
nt=tungsten.node_tree
bb=nt.nodes.new('ShaderNodeBlackbody')
bb.location=(-370,-340)
bs=nt.nodes['Principled BSDF']
nt.links.new(bb.outputs[0],bs.inputs['Emission Color'])
u='min(max((u+2.35619449)/4.71238898,0),1)'
driver(bb.inputs[0],'default_value','2700+2300*'+u,dial)
driver(bs.inputs['Emission Strength'],'default_value','140*'+u+'*'+u,dial)
spot=D.lights.new('Variable beam','SPOT')
spot.spot_size=rad(82)
spot.spot_blend=.65
spot.shadow_soft_size=.024
beam=attach('Lamp • spot',spot,tilt,(0,0,-196),O,None,head)
glow=D.lights.new('Filament spill','POINT')
glow.shadow_soft_size=.012
source=attach('Lamp • filament_glow',glow,tilt,(0,0,-168),O,None,head)
# The coiled wire is the visible emitter. Keep finite sampling spheres
# out of specular and refracted paths through the thin glass envelope.
for emitter in (source,beam):
    emitter.visible_transmission=False
    emitter.visible_glossy=False
# Normalized scene-linear approximation of the blackbody chromaticity.
for light,watts in [(spot,36.0),(glow,6.5)]:
    driver(light,'energy',f'{watts}*{u}*{u}',dial)
    for i,expr in enumerate(('1',f'.413+.422*{u}-.045*{u}*{u}',f'.10+.367*{u}+.158*{u}*{u}')):
        driver(light,'color',expr,dial,i)

# Flexible braided lead, split strain relief and two-pin body.
lead=path('Braided power lead',[(-99,0,12),(-141,0,12),(-188,9,3.45),(-220,50,3.45),
     (-201,106,3.45),(-144,135,3.45),(-78,145,3.45),(-8,143,3.45),(61,126,3.45),
     (137,89,3.45),(173,33,3.45),(165,-45,3.45),(178,-95,3.45),(235,-109,10),
     (249,-109,10)],3.45,braid,None,cord)
lead.data.twist_mode='Z_UP'
lead.data.bevel_resolution=8
for bp in lead.data.splines[0].bezier_points:
    left,right=bp.handle_left.copy(),bp.handle_right.copy()
    bp.handle_left_type=bp.handle_right_type='FREE'
    left.z=right.z=bp.co.z
    if bp.co.z>.009:
        left.y=right.y=bp.co.y
    bp.handle_left,bp.handle_right=left,right
cyl('Cable gland',7.4,14,rubber,None,(-110,0,12),cord,X,1)
cyl('Gland ferrule',7.7,3,gold,None,(-114,0,12),cord,X,.6)
for i in range(6):
    cyl('Flex boot %d'%i,6.9-i*.45,3.4,rubber,None,(-118-i*4.25,0,12),cord,X,.7)
cyl('Cable clasp',5.1,9,alu,None,(-149,1,10.8),cord,(0,1.41,-.08),.7)
plug=pivot('Two-pole plug',None,(247,-109,10),cord)
cyl('Plug relief',6,19,rubber,plug,(3,0,0),cord,X,1.6)
block('Moulded plug',(40,33,20),iron,plug,(27,0,0),cord,6)
block('Insulating face',(5,34,19),rubber,plug,(46,0,0),cord,2)
for i in range(4):
    block('Plug grip %d'%i,(2.15,33.8,20.65),rubber,plug,(17+5*i,0,.325),cord,.98)
for s in (-1,1):
    cyl('Electrode '+str(s),2.2,20,gold,plug,(58,9.5*s,0),cord,X,.85,32)
    cyl('Insulator '+str(s),2.45,7,rubber,plug,(51,9.5*s,0),cord,X,.32,32)

for obj,axis,keys in [
    (yaw,2,[(1,0),(24,0),(71,-8),(97,3),(120,0)]),
    (low,1,[(1,-31),(24,-31),(48,-18),(72,-22),(96,-26),(120,-26)]),
    (high,1,[(1,87),(48,87),(72,96),(96,90),(120,90)]),
    (tilt,1,[(1,-83),(48,-91),(72,-107),(96,-90),(120,-90)]),
    (dial,2,[(1,-135),(8,-135),(18,-135+270*500/2300),(24,-15),(72,-15),(96,135),(120,135)]),
    (toggle,0,[(1,-21),(7,-21),(10,21),(120,21)])]:
    for frame,degrees in keys:
        obj.rotation_euler[axis]=rad(degrees)
        obj.keyframe_insert(data_path='rotation_euler',index=axis,frame=frame)
for frame,label in [(1,'Standby'),(24,'Warm'),(48,'Lift'),(72,'Reach'),(96,'Daylight'),(120,'Hold')]:
    S.timeline_markers.new(label,frame=frame)
S.frame_set(96)
bpy.context.view_layer.update()
# Studio equipment is linked at scene root, outside the five part collections.
def aim(o,focus):
    o.rotation_euler=(mm(focus)-o.location).to_track_quat('-Z','Y').to_euler()
for name,loc,power,size,color in [
    ('Key • silk',(-465,-590,896),8.5,.61,(1,.845,.676)),
    ('Fill • window',(615,-330,610),3.2,.45,(.642,.797,1)),
    ('Rim • strip',(-225,473,754),14.5,.63,(.754,.89,1))]:
    data=D.lights.new(name,'AREA')
    data.energy=power
    data.shape='RECTANGLE'
    data.size=size
    data.size_y=size*(.165 if name.startswith('Rim') else .69)
    data.color=color
    lamp=attach(name,data,None,loc)
    if name.startswith('Rim'):
        lamp.visible_diffuse=False
    aim(lamp,(0,0,300))
    lamp.hide_set(True)
floor=pbr('Studio • limestone',(.11,.12,.135),0,.72,1350)
floor.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.24
# Revolve a tangent quarter circle. The flat disk and the cove share a ring.
profile=[(1150+1200*sin(i*pi/96),1200*(1-cos(i*pi/96))) for i in range(49)]
profile.append((2350,5000))
n=192
v=[(r*cos(tau*i/n),r*sin(tau*i/n),z) for r,z in profile for i in range(n)]
faces=[tuple(range(n))]+[tuple(reversed(q)) for q in rings(n,len(profile))]
cove=mesh('Studio • cyclorama',v,faces,floor,None,O,None,smooth=True)
cove.data.polygons[0].use_smooth=False
cam=attach('Studio • camera',D.cameras.new('Portrait lens'),None,(820,-1820,845))
cam.data.lens=54
cam.data.clip_start=.01
aim(cam,(8,0,283))
S.camera=cam
cam.hide_set(True)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active
        space.overlay.show_overlays=False
        space.shading.color_type='MATERIAL'
        space.shading.show_cavity=True
        space.clip_start=.001
        space.region_3d.view_location=mm((0,0,275))
        space.region_3d.view_distance=1.06
        space.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
        space.region_3d.view_perspective='ORTHO'
for scr in list(D.screens) + [s for ws in D.workspaces for s in ws.screens]:
    for area in scr.areas:
        for space in area.spaces:
            if space.type=='FILE_BROWSER' and getattr(space,'params',None):
                # Overwrite fixed C-buffer tail before resetting to clean relative dir.
                space.params.directory=b'//' + b'_' * 256
                space.params.directory=b'//'
                if hasattr(space.params,'filename'):
                    space.params.filename='_' * 128
                    space.params.filename=''
bpy.context.preferences.filepaths.save_version=0
bpy.ops.file.pack_all()
print('Blender',bpy.app.version_string,'objects',len(S.objects),'frame',S.frame_current)
print('resources',list(bpy.utils.blend_paths(absolute=False,packed=False)))
assert opts.overwrite or not DEST.exists()
assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(DEST),compress=True,relative_remap=False)
