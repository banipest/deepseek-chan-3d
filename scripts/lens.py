import bpy as b,sys,os,numpy as np
from math import *
sys.path.insert(0,os.path.abspath('scripts'))
from v4params import versions
it=int(sys.argv[-1])
w,h,c,y0,d0,slope,k,lift=versions[it-1]
O=b.data.objects
s=b.context.scene
im=b.data.images['face.png']
im.unpack(method='REMOVE')
im.filepath_raw=os.path.abspath('tmp/face.png')
im.reload();im.pack()
head=O['Head'];m=head.data;ink=O['Head.Ink'].data
p=np.array([v.co[:] for v in m.vertices])
orig=p.copy()
def smooth(t):
 t=min(1,max(0,t));return t*t*(3-2*t)
for i,(x,d,z) in enumerate(p):
 y=181-z;a=abs(x)
 if d>0:continue
 weight=smooth((a-3)/11)*smooth((53-a)/12)*smooth((y-119)/18)*smooth((175-y)/10)
 target=d0+slope*(a-c)+k*(a-c)**2+.001*(y-153)**2
 if it>=4 and a<18:
  base=-49.12-1.17*exp(-(a/7.8)**2-((y-155.9)/3.5)**2)
  edge=d0+slope*(18-c)+k*(18-c)**2+.001*(y-153)**2
  q=a/18
  target=base+(edge-base)*smooth(q)+(slope+2*k*(18-c))*18*q*q*(q-1)
  weight=smooth((a-2)/9)*smooth((y-119)/18)*smooth((175-y)/10)
 p[i,1]+=weight*(target-d)
m.vertices.foreach_set('co',p.astype('f').ravel());m.update()
for i in np.where(p[:,1]!=orig[:,1])[0]:
 v=ink.vertices[int(i)]
 v.co=m.vertices[int(i)].co+m.vertices[int(i)].normal*np.linalg.norm(np.array(v.co[:])-orig[i])
ink.update()
mat=b.data.materials['face']
from mathutils.bvhtree import BVHTree
tree=BVHTree.FromPolygons(p,[tuple(f.vertices) for f in m.polygons])
for sign,name in [(1,'EyelashL'),(-1,'EyelashR')]:
 verts=[];faces=[]
 # loft a tapered elliptical section, anchored into skin
 for j in range(97):
  t=j/96;u=11+34.5*t
  x=sign*(c+(u-26)*w)
  top=np.interp(u,[11,14,17,20,26,32,38,41,45.5],[145.45,142,140.45,139.38,139.35,139.68,140.55,143,145.1])
  bot=np.interp(u,[11,20,26,32,35,39,41,45.5],[145.55,144.85,144.65,144.85,145.1,147,148,145.2])
  for r in range(16):
   ang=2*pi*r/16
   z=181-y0-h*((top+bot)/2-152)+h*(bot-top)/2*cos(ang)
   D=tree.ray_cast((x,-80,z),(0,1,0))[0].y
   verts.append((x,D-(.35+.65*sin(ang))*lift*sin(pi*t)**.45,z))
   if j:
    a=j*16+r;b1=j*16+(r+1)%16
    faces.append((a-16,a,b1,b1-16))
 faces.extend([tuple(reversed(range(16))),tuple(range(1536,1552))])
 me=b.data.meshes.new(name);me.from_pydata(verts,[],faces)
 import bmesh
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
 me.update();me.materials.append(mat)
 uv=me.uv_layers.new(name=m.uv_layers.active.name)
 for loop in uv.data:loop.uv=(.5+sign*c/120,(190-y0+10.25*h)/90)
 for f in me.polygons:f.use_smooth=True
 o=b.data.objects.new(name,me);s.collection.objects.link(o);o.parent=head
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/lens.blend'),relative_remap=False)
cam=s.camera=O['Front']
cam.data.ortho_scale=370
s.render.engine='BLENDER_EEVEE'
s.eevee.taa_render_samples=8 if it>=5 else 3
for angle in (0,35,45,55,70,90,135,180):
 a=radians(angle)
 cam.location=(900*sin(a),-900*cos(a),144.5);cam.rotation_euler=(pi/2,0,a)
 s.render.resolution_x=s.render.resolution_y=370*(5 if it>=5 else 4)
 s.render.filepath=os.path.abspath(f'tmp/m{angle}.png');b.ops.render.render(write_still=True)
