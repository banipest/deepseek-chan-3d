"""blender -b -P scripts/build_locomotion.py -- ../work-eyes/out/model-v3-eyes.blend"""
import bpy as b, sys, json, struct, shutil
from pathlib import Path
from math import pi, sin, cos, atan2, acos, hypot
from mathutils import Vector, Euler
import numpy as np

root=Path(__file__).resolve().parents[1]
out=root/'out'
source=Path(sys.argv[sys.argv.index('--')+1]).resolve()
b.ops.wm.open_mainfile(filepath=str(source))
b.context.preferences.filepaths.save_version=0
s=b.context.scene
s.render.engine='BLENDER_EEVEE'
s.render.fps=24
s.render.fps_base=1
meshes=[o for o in s.objects if o.type=='MESH']
world={o:o.matrix_world.copy() for o in meshes}
arm=b.data.armatures.new('Locomotion')
rig=b.data.objects.new('Deepseek',arm)
s.collection.objects.link(rig)
b.context.view_layer.objects.active=rig
b.ops.object.mode_set(mode='EDIT')
def bone(name,p,parent=None,length=12):
    q=arm.edit_bones.new(name)
    q.head=p
    q.tail=q.head+Vector((0,0,length))
    if parent:q.parent=arm.edit_bones[parent]
bone('Root',(0,0,0))
bone('Body',(0,0,90),'Root',39)
bone('Head',(0,0,129),'Body',70)
bone('Blink',(0,-45,165),'Head')
bone('Hair',(0,45,150),'Head',-95)
bone('Sprout',(-12,-12,257),'Head')
bone('Tail',(0,12,65),'Root')
bone('Skirt',(0,0,94),'Root',-50)
for j in (-1,1):
    a=str(j)
    bone('Arm'+a,(30*j,0,117),'Body',-43)
    bone('Thigh'+a,(17*j,0,59),'Root',-34)
    bone('Shin'+a,(17*j,0,25),'Thigh'+a,-16)
    bone('Shoe'+a,(17*j,0,9),'Shin'+a)
b.ops.object.mode_set(mode='OBJECT')
rig.show_in_front=True
arm.display_type='STICK'
# Use the same vertex indices for the hull and its source surface.
for o in meshes:
    name=o.name.removesuffix('.Ink')
    base=b.data.objects[name]
    o.hide_select=False
    o.parent=rig
    o.matrix_parent_inverse.identity()
    o.matrix_basis.identity()
    o.data.transform(world[o])
    o.vertex_groups.clear()
    key=name.replace('Hand','Arm')
    if key in ('Petticoat','Apron'):key='Skirt'
    if key=='Collar':key='Body'
    if key not in arm.bones:key='Head'
    group=o.vertex_groups.new(name=key)
    group.add(list(range(len(o.data.vertices))),1,'REPLACE')
    if name.startswith(('Crown','Cascade','Outer','Inner')):
        hair=o.vertex_groups.new(name='Hair')
        bins={}
        for v in base.data.vertices:
            w=max(0,min(1,(161-v.co.z)/67))
            bins.setdefault(round(65536*w*w*(3-2*w)),[]).append(v.index)
        for w,ids in bins.items():
            group.add(ids,1-w/65536,'REPLACE')
            hair.add(ids,w/65536,'REPLACE')
    o.modifiers.new('Locomotion','ARMATURE').object=rig

# Closed lids in face UV space. Preserve the brows, mouth and original skin.
face=b.data.materials['face']
nodes=face.node_tree.nodes
tex=next(n for n in nodes if n.type=='TEX_IMAGE')
src=tex.image
w,h=src.size
pixels=np.empty(w*h*4,'f')
src.pixels.foreach_get(pixels)
p=pixels.reshape(h,w,4)
y,x=np.ogrid[0:1:complex(h),0:1:complex(w)]
d=(abs(x-.5)-.215)/.13
area=(abs(x-.5)>.069)&(abs(x-.5)<.44)&(y>.205)&(y<.635)
p[area]=p[int(h*.83),int(w*.5)]
p[(abs(d)<1)&(abs(y-.418-.039*d*d)<.014)]=[.19,.12,.2,1]
closed=b.data.images.new('Lids.png',w,h,alpha=False)
closed.pixels.foreach_set(pixels)
closed.pack()
lidbytes=bytes(closed.packed_file.data)
lid=nodes.new('ShaderNodeTexImage')
lid.image=closed
mix=nodes.new('ShaderNodeMixRGB')
link=face.node_tree.links.new
dest=tex.outputs[0].links[0].to_socket
link(tex.outputs[0],mix.inputs[1])
link(lid.outputs[0],mix.inputs[2])
link(mix.outputs[0],dest)
driver=mix.inputs[0].driver_add('default_value').driver
v=driver.variables.new()
v.name='blink'
v.type='SINGLE_PROP'
v.targets[0].id=rig
v.targets[0].data_path='pose.bones["Blink"].location[0]'
driver.expression='blink'

def pose(name,x=0,y=0,z=0,loc=(0,0,0),scale=1):
    q=rig.pose.bones[name]
    r=q.bone.matrix_local.to_quaternion()
    q.rotation_quaternion=r.inverted()@Euler((x,y,z)).to_quaternion()@r
    q.location=r.inverted()@Vector(loc)
    q.scale=(1,scale,1)
    for prop in ('rotation_quaternion','location','scale'):
        q.keyframe_insert(prop,frame=f,group=name)
rig.animation_data_create()
actions={}
for name,N in [('Idle',120),('Walk',28),('Run',18)]:
    action=actions[name]=b.data.actions.new(name)
    action.use_fake_user=True
    rig.animation_data.action=action
    run=name=='Run'
    move=name in ('Walk','Run')
    for k in range(N+1):
        f=k+1
        t=2*pi*(k%N)/N
        c=cos(2*t)
        if name in ('Fall','GetUp','Poke','Headpat'):
            def ease(*keys):
                for (a,v),(b,w) in zip(keys,keys[1:]):
                    if k<=b:
                        u=(k-a)/(b-a)
                        return v+(w-v)*u*u*(3-2*u)
                return keys[-1][1]
            pat=name=='Headpat'
            poke=name=='Poke'
            fall=name=='Fall'
            sit=kick=jump=flinch=shake=nod=wag=turn=0
            if fall:
                sit=ease((0,0),(6,0),(16,1),(20,.86),(25,1))
                jump=ease((0,0),(5,9),(10,0))
                flinch=ease((0,0),(4,1),(12,.5),(17,-.48),(23,.18),(31,0))
                kick=ease((0,0),(8,.42),(15,.16),(19,.28),(26,0))
            elif name=='GetUp':
                sit=ease((0,1),(17,1),(34,0))
                shake=sin(k*1.7)*ease((0,0),(4,1),(14,0))
                flinch=ease((0,0),(6,-.21),(12,0),(21,-.64),(33,.15),(43,0))
            elif poke:
                jump=ease((0,0),(5,15),(11,0))
                flinch=ease((0,0),(3,.78),(10,-.27),(17,0))
                turn=ease((0,0),(5,.6),(10,.44),(17,0))
            else:
                nod=.15*sin(t)+.055
                wag=sin(2*t)
            pose('Root',loc=(shake,32*sit,.68-42.5*sit+jump+10*sit*(1-sit)))
            pose('Body',-.16*flinch,.04*shake+.18*nod,.009,loc=(0,0,-9*sit+0.55*shake+1.1*wag))
            pose('Head',-.014*sin(.6)-.13*flinch+.07*shake+.06*wag,.033*sin(.5)+nod,turn+.06*shake)
            pose('Hair',.19*flinch,-.18*.094*sin(1)-nod*.28,0,scale=1-.32*sit)
            pose('Sprout',-.18*.18*sin(1)+.35*flinch,.6*nod,0)
            pose('Tail',-.18*.16*sin(.7)+.22*sit+.14*wag+.18*flinch,0,-.18*.23*sin(.8)+.43*wag-.28*sit,loc=(0,0,18*sit))
            pose('Skirt',-.032*.18-.032*flinch,-.045*.18*sin(.6),-.09*.18*cos(.3),loc=(0,0,.594+2*abs(flinch)),scale=1-.4*sit)
            for j in (-1,1):
                a=str(j)
                pose('Arm'+a,.025*j+.78*flinch+.12*sit,-j*(.12+.48*abs(flinch)+.07*sit),0,scale=1+.31*sit)
                angle=-acos(1-.99*sit)-kick
                pose('Thigh'+a,angle,-j*.14*sit)
                pose('Shin'+a,.06*sit)
                pose('Shoe'+a,-angle-.96*sit)
            continue
        dz=(-1.4+3.2*c if run else -1.6-1.45*c) if move else 0
        pose('Root',loc=((2.1 if move else .45)*sin(t),0,(1.22 if run else .68)+dz))
        lean=.174 if run else .046 if move else .009*sin(t)
        pose('Body',lean+.014*sin(2*t),.021*sin(t),(.115 if run else .065 if move else .009)*cos(t),loc=(0,0,0 if move else 1.1*sin(t)))
        pose('Head',-.74*lean+.014*sin(2*t-.6),-.033*sin(t-.5),-.054*cos(t-.35) if move else .024*sin(t))
        pose('Blink',loc=(max(0,min(1,(3-abs(k-75))*.55)) if not move else 0,0,0))
        amp=1 if run else .55 if move else .18
        pose('Hair',amp*(.105+.085*sin(2*t-.9)) if move else .018*sin(t),amp*.094*sin(t-1),amp*.055*sin(t))
        pose('Sprout',amp*.18*sin(2*t-1),.09*sin(t),0)
        pose('Tail',amp*.16*sin(2*t-.7),amp*.09*sin(t),amp*.23*sin(t-.8))
        pose('Skirt',-.032*amp*c,.045*amp*sin(t-.6),-.09*amp*cos(t-.3),loc=(0,0,amp*(5-1.7*c)))
        for j in (-1,1):
            a=str(j)
            u=t+(pi if j<0 else 0)
            pose('Arm'+a,amp*.85*cos(u-.16)-lean-.05 if move else .025*cos(u),-j*(.12+amp*.08*sin(2*t)),0)
            reach=(-28 if run else -17)*cos(u) if move else 0
            lift=(22 if run else 10)*max(0,-sin(u))**1.5 if move else 0
            depth=50+dz-lift
            length=min(50,hypot(depth,reach))
            # Two segment IK, with a free flight interval at running takeoff.
            thigh=atan2(reach,depth)-acos(min(1,(length**2+34**2-16**2)/(68*length)))
            knee=acos(max(-1,min(1,(length**2-34**2-16**2)/(2*34*16))))
            pose('Thigh'+a,thigh)
            pose('Shin'+a,knee)
            pose('Shoe'+a,-thigh-knee+.014*lift)
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for point in curve.keyframe_points:point.interpolation='LINEAR'
                    if name in ('Idle','Walk','Run','Headpat'):curve.modifiers.new('CYCLES')
    print(name,action.frame_range[:],flush=True)

# Sample evaluated meshes, including outlines, on every frame.
def coordinates(o):
    ev=o.evaluated_get(b.context.evaluated_depsgraph_get())
    a=np.empty(len(ev.data.vertices)*3,'f')
    ev.data.vertices.foreach_get('co',a)
    return a.reshape(-1,3)
for name,action in actions.items():
    rig.animation_data.action=action
    ground=[]
    worst=0
    edges={}
    for o in meshes:
        e=np.empty(len(o.data.edges)*2,'i')
        o.data.edges.foreach_get('vertices',e)
        edges[o]=e.reshape(-1,2).T
    for step in range(2,int(action.frame_range[1])*2+1):
        frame=step/2
        s.frame_set(step//2,subframe=(step%2)*.5)
        coords={o:coordinates(o) for o in meshes}
        if frame==1:first=coords
        ground.append(min(a[:,2].min() for a in coords.values()))
        for o,a in coords.items():
            if 'Hair' not in o.vertex_groups:continue
            i,j=edges[o]
            lengths=np.linalg.norm(a[i]-a[j],axis=1)
            rest=np.linalg.norm(first[o][i]-first[o][j],axis=1)
            worst=max(worst,float((lengths/np.maximum(.1,rest)).max()))
    delta=max(abs(coords[o]-first[o]).max() for o in meshes)
    print('CHECK',name,'ground min/max',min(ground),max(ground),'loop',delta,'hair stretch',worst,flush=True)
    if name in ('Idle','Walk','Run','Headpat'):assert delta<.001
    assert min(ground)>=0, (name,min(ground))
    if name=='Idle':neutral=first
    if name=='Fall':seated=coords
    if name=='GetUp':
        for a,bx in [(first,seated),(coords,neutral)]:
            assert max(abs(a[o]-bx[o]).max() for o in meshes)<.001
rig.animation_data.action=actions['Idle']
s.frame_start=1
s.frame_end=120
s.frame_set(1)
for o in s.objects:o.select_set(o in meshes or o==rig)
b.ops.wm.save_as_mainfile(filepath=str(out/'deepseek-rigged.blend'))
# Export a merged skin, keeping the editable Blender parts and shader graphs intact on disk.
for m in b.data.materials:
    tree=m.node_tree
    if not tree:continue
    ns=tree.nodes
    nt=next((n for n in ns if n.type=='TEX_IMAGE' and n.image!=closed),None)
    bs=ns.new('ShaderNodeBsdfPrincipled')
    if nt:tree.links.new(nt.outputs[0],bs.inputs[0])
    else:bs.inputs[0].default_value=m.diffuse_color
    tree.links.new(bs.outputs[0],next(n for n in ns if n.type=='OUTPUT_MATERIAL').inputs[0])
rig.select_set(False)
b.context.view_layer.objects.active=b.data.objects['Head']
b.ops.object.join()
rig.select_set(True)
b.context.view_layer.objects.active=rig
path=out/'deepseek-locomotion.glb'
b.ops.export_scene.gltf(filepath=str(path),use_selection=True,export_animation_mode='ACTIONS',
    export_frame_range=False,export_force_sampling=True,export_anim_slide_to_zero=True,
    export_image_format='WEBP',export_image_quality=92,
    export_draco_mesh_compression_enable=True,export_draco_mesh_compression_level=6,
    export_extras=False)
raw=path.read_bytes()
n=struct.unpack_from('<I',raw,12)[0]
g=json.loads(raw[20:20+n])
binary=raw[28+n:]
assert {a['name'] for a in g['animations']}==set(actions)
for m in g['materials']:
    m['doubleSided']=False
    m['extensions']={'KHR_materials_unlit':{}}
g.setdefault('extensionsUsed',[]).append('KHR_materials_unlit')
g['extras']={'lids':len(g['images'])}
g['images'].append(dict(name='Lids',mimeType='image/png',bufferView=len(g['bufferViews'])))
g['bufferViews'].append(dict(buffer=0,byteOffset=len(binary),byteLength=len(lidbytes)))
binary+=lidbytes+b'\0'*(-len(lidbytes)%4)
g['buffers'][0]['byteLength']=len(binary)
data=json.dumps(g,separators=(',',':')).encode()
data+=b' '*(-len(data)%4)
path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(data)+len(binary),len(data),b'JSON')+data+struct.pack('<I4s',len(binary),b'BIN\0')+binary)
shutil.copyfile(path,root/'web'/path.name)
print('GLB',len(g['images']),len(g['skins']),[(a['name'],len(a['channels'])) for a in g['animations']])
