"""Read-only acceptance tests for the native mechanical desk lamp."""
import argparse
import json
import math
from collections import Counter
from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[1]
GT=ROOT/'gt_architect_desk_lamp.blend'
checks=('integrity','editability','complexity','kinematics','animation')
parser=argparse.ArgumentParser()
for k in checks:
    parser.add_argument('--check-'+k,action='store_true',dest=k)
parser.add_argument('--metrics',action='store_true',help='Record local results under work/evidence')
parser.add_argument('--check-clearance',action='store_true',help='Run geometry and full-motion checks')
opts=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
selected=[k for k in checks if getattr(opts,k) or (opts.check_clearance and k in ('editability','animation'))] or list(checks)
assert bpy.app.version==(4,5,18) and bpy.app.background and not bpy.context.preferences.filepaths.use_scripts_auto_execute
assert GT.is_file()
if not bpy.data.filepath:
    bpy.ops.wm.open_mainfile(filepath=str(GT),load_ui=False,use_scripts=False)
assert Path(bpy.data.filepath).resolve()==GT
D=bpy.data
S=bpy.context.scene
g=bpy.context.evaluated_depsgraph_get()
names=['01_Weighted_Base_Switch','02_Parallel_Arms_Springs','03_Joints_Fasteners',
       '04_LampHead_Bulb_Optics','05_Braided_Cord_Plug']
controls=['CTRL • Turntable','CTRL • Lower','CTRL • Elbow','CTRL • Shade']
limits=[(-180,180),(-44,-12),(72,111),(-110,-64)]
groups=[D.collections[k] for k in names]
assert set(S.collection.children)==set(groups)
def ev(n):
    return S.objects[n].evaluated_get(g)
def pos(n):
    return ev(n).matrix_world.translation
def vertices(ob):
    """Evaluated local coordinates, including bevel surfaces on live curves."""
    try:
        me=ob.to_mesh()
        xyz=np.empty((len(me.vertices),3),np.float32)
        me.vertices.foreach_get('co',xyz.ravel())
        assert len(xyz) and np.isfinite(xyz).all(),ob.name
        return xyz
    finally:
        ob.to_mesh_clear()

def interval_mm(name,axis,space=None):
    ob=ev(name)
    world=ob.matrix_world if space is None else space@ob.matrix_world
    row=np.asarray(world[axis],dtype=np.float64)
    values=np.einsum('ij,j->i',vertices(ob),row[:3])+row[3]
    return (float(values.min()*1000),float(values.max()*1000))

def contact():
    limits_mm={'Non-slip foot':(-.2,.2),'Moulded plug':(-.3,.5),
               'Braided power lead':(-.5,.2),**{'Plug grip %d'%i:(-.2,.2) for i in range(4)}}
    floor={}
    for name,(lo,hi) in limits_mm.items():
        bottom=interval_mm(name,2)[0]
        assert lo<=bottom<=hi,(name,bottom)
        floor[name]=bottom
    lead=ev('Braided power lead')
    assert abs(lead.data.bevel_depth-.00345)<1e-7
    assert all(abs(p.co.z-.00345)<1e-7 for p in lead.data.splines[0].bezier_points[2:-2])
    gap=interval_mm('Engraved dial scale',2)[0]-interval_mm('Top enamel inset',2)[1]
    assert gap>0 and interval_mm('Engraved dial scale',2)[1]>interval_mm('Recessed chapter ring',2)[1]
    print('floor contact mm',floor,'scale gap mm',gap)
    metrics.update(floor_mm=floor,scale_gap_mm=gap)

def vents():
    # All these parts are rigid children of the shade. Test the complete
    # vent stack in shade space, both straight through and towards the bulb.
    inv=ev('CTRL • Shade').matrix_world.inverted()
    surfaces=[]
    for ob in groups[3].objects:
        if ob not in parts or ob.type!='MESH' or ob.name in ('A60 clear envelope','Glass stem'):
            continue
        e=ev(ob.name)
        assert e.parent and e.parent.name=='CTRL • Shade'
        rel=inv@e.matrix_world
        surfaces.append(BVHTree.FromPolygons([rel@v.co for v in e.data.vertices],
                                             [p.vertices[:] for p in e.data.polygons]))
    hits=[]
    slant=[]
    for i in range(48):
        a=i*math.tau/48
        x,y=.04*math.cos(a),.04*math.sin(a)
        hits.append(any(t.ray_cast((x,y,-.042),(0,0,-1),.070)[0] is not None for t in surfaces))
        if not i%2:
            src=inv@pos('Lamp • filament_glow')
            direction=Vector((x,y,-.053))-src
            slant.append(any(t.ray_cast(src,direction.normalized(),direction.length+.012)[0]
                             is not None for t in surfaces))
    assert hits==[False,True]*24,hits
    assert not any(slant),slant
    print('crown + reflector hit mask',hits,'clear rays from bulb',slant.count(False))
    metrics.update(vent_hits=hits,clear_rays=slant.count(False))

def spring_clearance():
    # A separating plane perpendicular to the pin axis proves disjointness
    # for entire triangles, including the curved hooks, at each sampled frame.
    space=ev('CTRL • Turntable').matrix_world.inverted()
    moving=['Spring 3','Spring 3 foot','Spring 3 cap']
    rails=['Upper B • near','Upper B web • near','Upper B eye 0 • near','Upper B eye 305 • near']
    outer=max(interval_mm(n,1,space)[1] for n in moving)
    return {n:interval_mm(n,1,space)[0]-outer for n in rails+['Upper spring lug']}

def part(o):
    if o.type not in ('CURVE','MESH') or o.hide_render or o.hide_get() or not o.active_material:
        return False
    e=ev(o.name)
    return min(e.dimensions)>0 and (len(e.data.polygons)>0 if o.type=='MESH' else e.data.bevel_depth>0)
parts=[o for c in groups for o in c.objects if part(o)]
assert len(set(parts))==len(parts)
mats={o.active_material for o in parts}
def drivers():
    owners=list(S.objects)+list(D.lights)+[m.node_tree for m in D.materials if m.use_nodes]
    return [(obj,d) for obj in owners if obj.animation_data for d in obj.animation_data.drivers]
def check_drivers():
    ds=drivers()
    assert len(ds)>=13
    for owner,d in ds:
        assert d.is_valid and d.driver.is_valid and d.driver.is_simple_expression and not d.mute,(owner.name,d.data_path)
        assert all(t.id is not None for v in d.driver.variables for t in v.targets)
        owner.path_resolve(d.data_path)
    return len(ds)
metrics={'Blender':bpy.app.version_string,'Python':sys.version.split()[0],'objects':len(S.objects)}
print('FILE',GT.name,metrics,flush=True)
def active_bsdf(tree):
    out=next((n for n in tree.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output and not n.mute),None)
    assert out is not None,'Missing active unmuted Material Output'
    surf_links=[lk for lk in out.inputs['Surface'].links if lk.is_valid and not lk.is_muted]
    assert len(surf_links)==1 and surf_links[0].from_node.type=='BSDF_PRINCIPLED' and not surf_links[0].from_node.mute
    return surf_links[0].from_node

def active_tungsten_nodes(tree):
    bsdf=active_bsdf(tree)
    em_links=[lk for lk in bsdf.inputs['Emission Color'].links if lk.is_valid and not lk.is_muted]
    assert len(em_links)==1,'Expected single active Emission Color link'
    bb=em_links[0].from_node
    assert bb.type=='BLACKBODY' and not bb.mute,'Emission Color source must be an unmuted Blackbody node'
    assert not bb.inputs[0].is_linked,'Blackbody temperature input must be driven directly, not overridden by a node'
    assert not bsdf.inputs['Emission Strength'].is_linked,'Emission Strength must be driven directly, not overridden'
    return bsdf,bb

def integrity():
    libs=[x.name for x in D.libraries]
    paths=list(bpy.utils.blend_paths(absolute=True,packed=False))
    missing=[Path(p).name for p in paths if not Path(p).is_file()]
    images=[i for i in D.images if i.source not in ('GENERATED','VIEWER')]
    unpacked=[i.name for i in images if not i.packed_file]
    print('missing_files',missing,'external_libraries',libs,'unpacked',unpacked,'paths',len(paths))
    assert not (libs or missing or paths or unpacked or D.texts)
    assert S.render.filepath.replace('\\','/')=='//previews/'
    assert {o.name for o in S.collection.objects}=={'Studio • cyclorama','Studio • camera',
                                                     'Key • silk','Fill • window','Rim • strip'}
    assert not set(parts).intersection(S.collection.objects)
    assert [o for o in S.objects if o.type=='CAMERA']==[S.camera]
    assert (ev('Lamp • spot').data.type,ev('Lamp • filament_glow').data.type)==('SPOT','POINT')
    assert (ev('Lamp • filament_glow').matrix_local.translation-Vector((0,0,-.168))).length<1e-6
    assert S.unit_settings.system=='METRIC' and S.unit_settings.scale_length==1
    assert S.render.engine=='CYCLES' and (S.frame_start,S.frame_end,S.render.fps)==(1,120,24)
    with GT.open('rb') as fh:
        head=fh.read(4)
        fh.seek(0)
        if head==b'\x28\xb5\x2f\xfd':
            import zstandard
            blob=zstandard.ZstdDecompressor().stream_reader(fh).read()
        else:
            blob=fh.read()
    low=blob.lower()
    for pat in (b'c:\\users\\',b'c:/users/',b'/users/',b'/home/'):
        assert pat not in low,f'Local workstation path marker in saved .blend: {pat!r}'
    for mat in mats:
        assert mat.use_nodes
        tree=mat.node_tree
        assert not any(n.type=='UNDEFINED' or n.mute or (n.type=='TEX_IMAGE' and not n.image) for n in tree.nodes)
        active_bsdf(tree)
        assert all(link.is_valid and not link.is_muted for link in tree.links)
    active_tungsten_nodes(D.materials['13  Drawn tungsten'].node_tree)
    metrics.update(missing_files=missing,external_libraries=libs,images=len(images),drivers=check_drivers())
    print('material networks',len(mats),'image dependencies',len(images),'drivers',metrics['drivers'])
def editability():
    tool=S.objects['Vent array tool']
    mods=[m for o in parts+[tool] for m in o.modifiers if m.show_viewport and m.show_render]
    counts=Counter(m.type for m in mods)
    assert set('BEVEL SOLIDIFY ARRAY MIRROR SCREW SUBSURF BOOLEAN'.split())<=counts.keys()
    assert len(parts)>=40 and len(mods)>=24 and counts['SCREW']==3
    for i in range(1,4):
        o=S.objects['Spring %d'%i]
        assert o in parts and o.modifiers[0] in mods and o.modifiers[0].type=='SCREW'
        assert len(ev(o.name).data.vertices)>100*len(o.data.vertices)
        assert any(c.type=='TRACK_TO' and c.target==S.objects['S%d end'%i] and c.is_valid and not c.mute and c.influence==1 for c in o.constraints)
        for suffix in (' foot',' cap'):
            hook=ev(o.name+suffix)
            assert hook.type=='CURVE' and hook.data.bevel_depth>0 and len(hook.data.splines[0].bezier_points)>=6
            pin_gap=np.linalg.norm(vertices(hook)[:,1:],axis=1).min()*1000-3.15
            assert .05<pin_gap<.5,(hook.name,pin_gap)
    for ctrl in controls:
        assert any(c.type=='LIMIT_ROTATION' and c.is_valid and not c.mute and c.influence==1
                   and c.owner_space=='LOCAL' and c.use_transform_limit for c in S.objects[ctrl].constraints)
    for ctrl in ('Lower return','Upper return','Elbow floating plate','Wrist floating plate'):
        assert ev(ctrl).constraints[0].type=='COPY_ROTATION' and ev(ctrl).constraints[0].is_valid
    cord=S.objects['Braided power lead']
    assert cord.type=='CURVE' and cord.data.bevel_depth>0 and len(cord.data.splines[0].bezier_points)>6
    assert tool.modifiers[0] in mods and tool.modifiers[0].count==24
    bell=ev('Spun aluminium bell')
    assert any(m.type=='BOOLEAN' and m.object.name==tool.name and m.operation=='DIFFERENCE' for m in bell.modifiers)
    refl_obj=S.objects['Parabolic reflector']
    assert refl_obj in parts and not refl_obj.hide_render and not refl_obj.hide_get()
    assert any(m.type=='SOLIDIFY' and m.show_viewport and m.show_render for m in refl_obj.modifiers)
    assert any(m.type=='BOOLEAN' and m.object==tool and m.operation=='DIFFERENCE' and m.show_viewport and m.show_render for m in refl_obj.modifiers)
    assert len(ev(tool.name).data.vertices)==24*len(tool.data.vertices)
    # Test openings AND the metal lands between them on the evaluated bell alone.
    bvh=BVHTree.FromPolygons([v.co for v in bell.data.vertices],[p.vertices[:] for p in bell.data.polygons])
    hits=[]
    for i in range(48):
        a=i*math.tau/48
        hits.append(bvh.ray_cast((.04*math.cos(a),.04*math.sin(a),-.042),(0,0,-1),.026)[0] is not None)
    assert hits==[False,True]*24,hits
    vents()
    contact()
    assert len(ev('Base fork').data.vertices)>len(S.objects['Base fork'].data.vertices)*2
    bulb=ev('A60 clear envelope')
    assert all(m.type in ('SOLIDIFY','SUBSURF') for m in bulb.modifiers) and len(bulb.modifiers)==2
    bulb_bsdf=active_bsdf(bulb.active_material.node_tree)
    assert not bulb_bsdf.inputs['Transmission Weight'].is_linked and bulb_bsdf.inputs['Transmission Weight'].default_value>.95
    assert not bulb_bsdf.inputs['IOR'].is_linked and abs(bulb_bsdf.inputs['IOR'].default_value-1.46)<.02
    active_tungsten_nodes(S.objects['Coiled tungsten'].active_material.node_tree)
    assert sum(any(v.targets[0].id==S.objects['CTRL • Dimmer'] for v in d.driver.variables) for _,d in drivers())>=10
    metrics.update(parts=len(parts),modifiers=dict(counts),modifier_total=len(mods),functional_groups=5,
                   constraints=sum(len(o.constraints) for o in S.objects),vents=hits.count(False),drivers=check_drivers())
    print('parts',len(parts),'live modifiers',len(mods),counts,'constraints',metrics['constraints'],'groups 5, clear vents 24, solid lands 24')
def complexity():
    assert len(mats)>=8 and len(parts)>=40
    assert len({m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value[:]
                for m in mats})>=8
    required=[('Cast counterweight','Diamond knurled grip','Toggle stem','Brass identification plate'),
              ('Azimuth sleeve','Lower A • near','Upper B • far','Spring 3'),
              ('Triangular elbow','B1 • wing hub','B1 • cross pin','B1 • thrust washer -1'),
              ('Spun aluminium bell','Parabolic reflector','E27 porcelain','E27 helical contact',
               'A60 clear envelope','Coiled tungsten'),('Braided power lead','Cable clasp','Moulded plug','Electrode 1')]
    totals=[0]*4
    inventory={}
    for c,items in zip(groups,required):
        objs=[o for o in parts if o.name in c.objects]
        inventory[c.name]=[o.name for o in objs]
        assert set(items)<=set(inventory[c.name])
        print(c.name,len(objs),', '.join(inventory[c.name]))
        for o in objs:
            if o.type=='MESH':
                totals[0]+=len(o.data.vertices)
                totals[1]+=len(o.data.polygons)
            ob=ev(o.name)
            try:
                me=ob.to_mesh()
                totals[2]+=len(me.vertices)
                totals[3]+=len(me.polygons)
            finally:
                ob.to_mesh_clear()
    metrics.update(inventory=inventory,materials=sorted(m.name for m in mats),
                   topology=dict(zip(('base_mesh_v','base_mesh_f','evaluated_v','evaluated_f'),totals)))
    print('PBR',len(mats),metrics['materials'])
    print('Product only • base mesh V/F and evaluated V/F incl curves',totals)
def readings(degrees):
    u=min(1,max(0,(degrees+135)/270))
    light,glow=(ev('Lamp • '+n).data for n in ('spot','filament_glow'))
    tree=D.materials['13  Drawn tungsten'].node_tree.evaluated_get(g)
    bsdf,bb=active_tungsten_nodes(tree)
    values=(light.energy,glow.energy,bb.inputs[0].default_value,
            bsdf.inputs['Emission Strength'].default_value,*light.color)
    expect=(36*u*u,6.5*u*u,2700+2300*u,140*u*u,1,.413+.422*u-.045*u*u,.10+.367*u+.158*u*u)
    assert np.allclose(values,expect,rtol=0,atol=.001),(degrees,values,expect)
    assert np.allclose(glow.color,light.color,rtol=0,atol=1e-6)
    return values
def angle(n):
    r=ev(n).matrix_local
    return math.degrees(math.atan2(r[1][0] if n==controls[0] else r[0][2],r[0][0]))
def kinematics():
    records={}
    for n,(lo,hi) in zip(controls,limits):
        ctrl=S.objects[n]
        i=2 if n==controls[0] else 1
        c=ctrl.constraints[0]
        a='z' if i==2 else 'y'
        assert c.type=='LIMIT_ROTATION' and c.is_valid and not c.mute and c.use_transform_limit
        assert getattr(c,'use_limit_'+a)
        assert abs(math.degrees(getattr(c,'min_'+a))-lo)<.001 and abs(math.degrees(getattr(c,'max_'+a))-hi)<.001
        records[n]=[]
        for t in (lo-3,lo,(hi+lo)/2,hi,hi+3):
            ctrl.rotation_euler[i]=math.radians(t)
            bpy.context.view_layer.update()
            deg=angle(n)
            target=t if i==2 else min(hi,max(lo,t))
            assert abs((deg-target+180)%360-180)<.001,(n,t,deg)
            records[n].append([t,round(deg,5)])
        print(n,'wrap' if i==2 else 'clamp',records[n],flush=True)
        S.frame_set(S.frame_current)
    dial=S.objects['CTRL • Dimmer']
    levels=[]
    ticks=S.objects['Engraved dial scale'].data.vertices
    for j,t in enumerate((-135,0,135)):
        dial.rotation_euler.z=math.radians(t)
        bpy.context.view_layer.update()
        data=readings(t)
        needle=pos('Dial needle')-pos('CTRL • Dimmer')
        mark=sum((v.co for v in ticks[j*60:j*60+4]),Vector())
        assert (needle.xy.normalized()-mark.xy.normalized()).length<1e-5,(needle,mark)
        print('dial deg',t,'spot W, glow W, K, emission, RGB',data)
        levels.append(data)
    for j in (0,1,2,3,5,6):
        assert levels[0][j]<levels[1][j]<levels[2][j]
    metrics.update(travel_deg=records,dimmer=levels)
    S.frame_set(S.frame_current)

def animation():
    errors=[0.,0.,0.]
    poses=[]
    clearance={}
    previous=None
    samples={}
    joint_error=0
    for n in controls+['CTRL • Dimmer']:
        action=S.objects[n].animation_data.action
        assert action and any(len(fc.keyframe_points)>=3 for fc in action.fcurves)
    for frame in range(1,121):
        S.frame_set(frame)
        check_drivers()
        assert all(math.isfinite(x) for o in g.objects for row in o.matrix_world for x in row)
        values=readings(math.degrees(ev('CTRL • Dimmer').rotation_euler.z))
        assert previous is None or all(x>=y-1e-5 for x,y in zip(values,previous)),frame
        previous=values
        for k,distance in spring_clearance().items():
            assert distance>0,(frame,k,distance)
            clearance[k]=min(clearance.get(k,math.inf),distance)
        row=[angle(n) for n in controls]+list(values[:4])
        assert all(math.isfinite(x) for x in values)
        for primary,secondary,a,b,d,L in [
            ('CTRL • Lower','Lower return','A1','A2','B2',.335),
            ('CTRL • Elbow','Upper return','B1','B3','C2',.305)]:
            m=ev(primary).matrix_world
            r=ev(secondary).matrix_world
            z=Vector((0,0,L))
            e=m.to_3x3()@z
            f=r.to_3x3()@z
            errors[0]=max(errors[0],math.degrees(e.angle(f)))
            errors[1]=max(errors[1],(r@z-pos(d)).length*1000,(m.translation-pos(a)).length*1000,
                          (r.translation-pos(b)).length*1000,(m@z-pos('B1' if d=='B2' else 'C1')).length*1000)
        for i in range(1,4):
            o=ev('Spring %d'%i)
            a,b=pos('S%d start'%i),pos('S%d end'%i)
            verts=o.data.vertices
            n=len(S.objects[o.name].data.vertices)
            # Measure both coil sections and the real hook junctions. The
            # free length includes the two return bends beyond the turns.
            root=sum((v.co for v in verts[:n]),Vector())/n
            last=sum((v.co for v in verts[-n:]),Vector())/n
            h=last.z+root.z
            for tag,section in [('foot',root),('cap',last)]:
                hook=ev(o.name+' '+tag)
                junction=hook.matrix_world@hook.data.splines[0].bezier_points[0].co
                joint_error=max(joint_error,(o.matrix_world@section-junction).length*1000)
            tip=o.matrix_world@Vector((0,0,h))
            errors[2]=max(errors[2],(tip-b).length*1000,(o.matrix_world.translation-a).length*1000)
            assert math.isfinite(h) and h>.05
            row.append(h*1000)
        poses.append(row)
        if frame%24==0 or frame in (1,18,36,85):
            samples[frame]=row
            print('frame',frame,'angles, spot W, glow W, K, emission, lengths mm',[round(x,4) for x in row],flush=True)
    spans=[max(seq)-min(seq) for seq in zip(*poses)]
    assert min(spans)>.1,spans
    assert max(errors)<.5 and joint_error<.05,(errors,joint_error)
    assert samples[1][4]==0 and abs(samples[18][6]-3200)<.01 and abs(samples[96][4]-36)<.001
    print('spans',spans,'max parallel deg / closure mm / spring mm',errors)
    print('PASS clearance • 120 finite poses, minimum separating gaps mm',clearance,'max hook error mm',joint_error)
    metrics.update(frames=120,spans=spans,max_errors=errors,clearance_mm=clearance,
                   hook_error_mm=joint_error,sample_poses=samples)

initial=S.frame_current
try:
    for k in selected:
        globals()[k]()
        print('PASS',k,flush=True)
finally:
    S.frame_set(initial)
if opts.metrics:
    dest=ROOT/'work'/'evidence'/'metrics.json'
    dest.parent.mkdir(exist_ok=True,parents=True)
    dest.write_text(json.dumps(metrics,indent=2,ensure_ascii=False),encoding='utf-8')
print('PASS',selected)
