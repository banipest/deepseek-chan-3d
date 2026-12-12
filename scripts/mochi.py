import bpy as b,sys,os,numpy as np
from math import *
it=int(sys.argv[-1])
O=b.data.objects
s=b.context.scene
def smooth(t):
 t=max(0,min(1,t));return t*t*(3-2*t)
def bell(t):return exp(-t*t)
for name in ['Head','Fringe','Side1','Side-1']:
 o=O[name];m=o.data;ink=O[name+'.Ink'].data
 p=np.array([v.co[:] for v in m.vertices])
 dist=np.linalg.norm(np.array([v.co[:] for v in ink.vertices])-p,axis=1)
 world=p+np.array(o.matrix_world.translation)
 if name=='Head':
  rows=world.reshape(-1,97,3)
  for j,row in enumerate(rows):
   y=310-row[0,2];rx=row[:,0].max();center=row[row[:,0].argmax(),1]
   if j<6 or j>37:continue
   depth=[40,45,48,49,49.5,49.5,49.3,49,48.8,48.7,48.7,48.75,48.85,49,49.2,49.5,50,50.5,50.9,51,50.8,50.2,49.3,48,46.4,44.5,42.2,39.3,36,32.4,28,22,14][j-5]
   for i,(x,d,z) in enumerate(row):
    if d>=center:continue
    u=abs(x)/rx
    nose=1.25*bell(x/7)*bell((y-155.7)/3.1)
    if it>=2:u=u*(1-.13*(1-u*u)*smooth((178-y)/16))
    if it>=3:depth_extra=1.45*bell((y-162)/7)
    else:depth_extra=0
    if it>=4:depth_extra+=.85*bell((y-164)/6)-.55*bell((y-152)/5)
    if it>=5:depth_extra-=1.65*bell((y-158)/5.5)*smooth(abs(x)/16)
    if it>=6:
     # Vertical profile stays nearly constant until the full cheek below the iris.
     cap=[49.5,49.45,49.35,49.22,49.1,49.02,48.98,48.98,49,49.05,49.12,49.24,49.44,49.78,50.32,51.15,52,52.42,52.18,51.32,49.90,48.18,46.4]
     if 9<=j<=31:depth_extra=cap[j-9]-depth
     nose=1.17*bell(x/7.8)*bell((y-155.9)/3.5)
    if it>=7 and 20<=j<=35:
     depth_extra=[49.22,49.42,49.83,50.58,51.55,52.34,52.67,52.27,51.14,49.29,46.76,43.63,40,36.05,32.06,27.65][j-20]-depth
    target=center-(depth+depth_extra+center)*sqrt(max(0,1-u*u))-nose
    p[j*97+i,1]+=(target-d)*smooth((y-100)/19)*smooth((181-y)/2.5)
 else:
  for i,(x,d,z) in enumerate(world):
   y=310-z;k=1 if x>0 else -1
   if name=='Fringe':
    p[i,1]-=6*smooth((y-132)/19) if i<1665 else -5*smooth((y-123)/26)
   elif i>=1844:
    p[i,1]-=(11 if i<2702 else 14)*bell((y-143)/28)
   if it>=2:
    if name=='Fringe':
     t=smooth((y-115)/35)
     p[i,2]+=t*(3 if i<1665 else 1)
     p[i,1]+=t*(2 if i<1665 else 1)
     p[i,0]+=t*1.6
    elif i>=1844:
     p[i,1]-=(8 if i<2702 else 3)*bell((y-145)/25)
     p[i,0]+=k*(2 if i<2702 else 1)*bell((y-145)/20)
   if it>=3:
    if name=='Fringe':
     t=smooth((y-116)/34)
     if i>=1665:
      p[i,1]-=t*(6 if i>=2094 else 3)
      p[i,2]-=t*(.8 if i>=2094 else 2.4)
     else:
      p[i,1]-=t*1.9
      p[i,2]+=t*(x/7-.7)
    elif i>=2702:
     p[i,0]-=k*4*smooth((y-112)/28)
     p[i,1]-=4*smooth((y-112)/28)
     p[i,2]+=2*smooth((y-120)/22)
    elif i>=1844:
     p[i,1]+=3.5*bell((y-142)/18)
     p[i,1]-=4*smooth((y-157)/11)
    elif i>=986:
     p[i,1]+=6*smooth((y-150)/28)
   if it>=4:
    if name=='Fringe':
     if i<1665:
      p[i,1]-=2.1*bell((y-141)/9)
      p[i,2]-=1.3*smooth((y-132)/19)
     elif i>=2094:
      p[i,1]-=2.8*smooth((y-118)/26)
    elif i>=2702:
     p[i,0]+=k*5*smooth((y-117)/23)
     p[i,1]+=3*smooth((y-117)/24)
     p[i,2]-=3.6*smooth((y-118)/23)
    elif i>=1844:
     p[i,1]+=7.5*smooth((y-149)/19)
     p[i,0]-=k*2.2*smooth((y-150)/17)
    elif i>=986:
     p[i,1]-=10*smooth((y-150)/30)
     p[i,0]+=k*3*smooth((y-150)/30)
   if it>=5:
    if name=='Fringe':
     t=smooth((y-123)/27)
     if i<1665:
      p[i,1]+=t*1.2
      p[i,0]+=t*1.6
      p[i,2]+=t*.5
     else:
      p[i,1]-=t*1.6
      p[i,0]+=t*1.7
    elif i>=2702:
     p[i,2]+=2.7*smooth((y-122)/19)
     p[i,0]+=k*2.3*smooth((y-120)/21)
     p[i,1]-=1.7*smooth((y-120)/21)
    elif i>=1844:
     p[i,1]-=2.8*smooth((y-150)/18)
     p[i,0]+=k*.8*smooth((y-150)/18)
    elif i>=986:
     t=smooth((y-155)/26)
     p[i,1]+=4*t
     p[i,2]+=4*t
     p[i,0]+=k*2.6*bell((y-174)/6)
   if it>=6:
    if name=='Fringe':
     if i<1665:
      p[i,1]-=1.7*smooth((y-130)/21)
      p[i,0]-=1.1*smooth((y-130)/21)
    elif i>=2702:
     p[i,0]+=k*1.7*smooth((y-115)/28)
     p[i,2]-=1.8*smooth((y-115)/28)
    elif i>=1844:
     p[i,1]+=1.7*smooth((y-145)/22)
    elif i>=986:
     p[i,2]-=1.6*smooth((y-155)/26)
     p[i,0]-=k*2.4*smooth((y-157)/24)
 m.vertices.foreach_set('co',p.astype('f').ravel());m.update()
 ns=np.array([v.normal[:] for v in m.vertices])
 rings={'Head':[(0,97,41)],'Fringe':[(0,45,37),(1665,33,13),(2094,33,17)]}.get(name,[(986,33,26),(1844,33,26),(2702,33,21)])
 for st,w,c in rings:
  a=st+np.arange(c)*w
  ns[a]=ns[a+w-1]=ns[a]+ns[a+w-1]
 ns/=np.maximum(1e-8,np.linalg.norm(ns,axis=1)[:,None])
 off=ns*dist[:,None]
 if name.startswith('Side'):off[:986]=np.array([v.co[:] for v in ink.vertices[:986]])-p[:986]
 ink.vertices.foreach_set('co',(p+off).astype('f').ravel());ink.update()
if it>=6:s.unit_settings.scale_length=.001
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/mochi.blend'),relative_remap=False)
cam=s.camera=O['Front']
cam.data.ortho_scale=370
s.render.engine='BLENDER_EEVEE'
s.eevee.taa_render_samples=8 if it>=5 else 3
for angle in (0,35,45,55,70,90,135,180):
 a=radians(angle)
 cam.location=(900*sin(a),-900*cos(a),144.5);cam.rotation_euler=(pi/2,0,a)
 s.render.resolution_x=s.render.resolution_y=370*(5 if it>=5 else 3)
 s.render.filepath=os.path.abspath(f'tmp/m{angle}.png');b.ops.render.render(write_still=True)
