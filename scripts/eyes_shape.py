import numpy as np
im=b.data.images['face.png']
im.unpack(method='REMOVE')
im.filepath_raw=os.path.abspath('tmp/face.png')
im.reload();im.pack()
assert im.size[0]==2048
def smooth(t):
 t=min(1,max(0,t))
 return t*t*(3-2*t)
for name in ['Head','Crown','Fringe','Side1','Side-1']:
 obj=O[name];ink=O[name+'.Ink']
 for i,v in enumerate(obj.data.vertices):
  x,d,z=obj.matrix_world@v.co
  y=310-z;a=abs(x);k=1 if x>=0 else -1
  dx=dy=dd=0
  if name=='Head' and d<0:
   # Gentle Nendoroid-style chibi face profile: soft tiny nose & plump cheeks, no 45-deg beak
   ys=[113,126,140,149,153,156,159,162,165,168,170,172,174,176,178,179,180.3,181]
   ds=[-47.5,-48.2,-48.0,-46.8,-46.4,-46.9,-47.8,-48.0,-47.4,-46.4,-45.2,-43.5,-41.2,-38.2,-33.5,-28.5,-13,11]
   nose=np.interp(y,ys,ds)+.016*a*a
   # Keep eye plane close to nose plane (only ~2-3 units behind) so 45-deg 3/4 view stays smoothly rounded
   eye=-42.8+.32*(a-26)-1.2*smooth((a-35)/9)+1.5*smooth((y-158)/10)*smooth((a-34)/6)
   f=smooth((a-2)/22)
   dd=(nose*(1-f)+eye*f-d)*smooth((y-110)/13)*smooth((48-a)/10)*smooth((-d)/8)*(1-f*smooth((y-161)/11))*smooth((180-y)/4)
   dd+=7*smooth((a-42)/7)*smooth((y-101)/20)*smooth((175-y)/14)*smooth(-d/16)
   dd+=smooth(-d/12)*(4*smooth((a-34)/8)*smooth((147-y)/8)*smooth((y-100)/14)+3.5*smooth((a-35)/6)*smooth((y-153)/10)*smooth((175-y)/7))
   dy=-.45*smooth((y-175)/5)
  if name=="Crown" and d<0:
   dd=8*exp(-((y-122)/14)**2-(a/47)**6)
  if name=="Fringe":
   dx=2.7*exp(-((y-125)/20)**2)*smooth((-x-2)/14)
   if i>=2094:dd=0
   if i<1665:dx+=1.0*smooth((y-143)/10)
   if i>=1665:
    dd=np.interp(y,[95,116,130,138,145,152],[0,-2,-2,-1,-2,-5.5] if i<2094 else [0,-2,-3,-4,-6,-6])
   else:dd=np.interp(y,[110,130,140,146,153],[0,1,2,2.5,3.3])
   dy=(-3 if i>=1665 else -1.6)*smooth((y-138)/15)
  if name.startswith('Side') and i>=1844:
   dx=k*(3 if i>=2702 else 1)*exp(-((y-120)/15)**2)*smooth((55-a)/20)
   if i>=2702:
    dd=10*exp(-((y-120)/17)**2)+2*smooth((y-124)/19)
    dy=-3.9*smooth((y-125)/20)
    dx-=k*2*smooth((y-126)/19)
   else:
    dd=11*exp(-((y-143)/18)**4)-.5*smooth((y-157)/11)
    dx+=k*1.2*smooth((y-157)/10)
    dd-=.7*exp(-((y-165)/5)**2)
  for p in (v,ink.data.vertices[i]):
   p.co.x+=dx;p.co.y+=dd;p.co.z-=dy
 obj.data.update();ink.data.update()
 if name!='Crown':
  mesh=obj.data
  pts=np.array([p.co[:] for p in mesh.vertices])
  dist=np.linalg.norm(np.array([p.co[:] for p in ink.data.vertices])-pts,axis=1)
  idx=np.array([p.vertices[:] for p in mesh.polygons])
  corners=pts[idx]
  normals=np.cross(corners[:,2]-corners[:,0],corners[:,3]-corners[:,1])
  ns=np.zeros_like(pts)
  for j in idx.T: np.add.at(ns,j,normals/np.maximum(1e-8,np.linalg.norm(normals,axis=1)[:,None]))
  rings={"Fringe":[(0,45,37),(1665,33,13),(2094,33,17)],"Head":[(0,97,41)]}.get(name,[(1844,33,26),(2702,33,21)])
  for start,width,count in rings:
   left=start+np.arange(count)*width;right=left+width-1
   ns[left]=ns[right]=ns[left]+ns[right]
   if name!="Head":
    for j,mul in enumerate([.4,.85,.94,1]):
     end=start+(count-j)*width
     dist[end-width:end]*=mul
  ns/=np.maximum(1e-8,np.linalg.norm(ns,axis=1)[:,None])
  if name!="Head":
   for start,width,count in rings:
    for j in range(6):
     end=start+(count-j)*width
     section=slice(end-width,end)
     q=pts[section]
     center=q[:-1].mean(0)
     radial=q-center
     radial/=np.maximum(.6,np.linalg.norm(radial,axis=1)[:,None])
     off=radial*.88
     off[:,2]-=.72 if not name.startswith("Side") or start==2702 else .15
     if start==1844:off[:,1]-=.45
     t=smooth((6-j)/4)
     ns[section]=ns[section]*(1-t)+off*t
  ink.data.vertices.foreach_set('co',(pts+dist[:,None]*ns).astype('f').ravel())
  ink.data.update()
