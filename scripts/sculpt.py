import bpy as b,os,sys,numpy as np
from math import *
from mathutils import Vector
root=os.getcwd();tmp=root+'/tmp/';out=root+'/out/';it=sys.argv[-2];scale=int(sys.argv[-1])
b.ops.wm.read_factory_settings(use_empty=True)
b.context.preferences.filepaths.save_version=0
s=b.context.scene;s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=4 if scale==2 else 12
s.view_settings.view_transform='Standard';s.render.resolution_percentage=100
s.render.resolution_x=s.render.resolution_y=331*scale;s.render.film_transparent=True
s.world=b.data.worlds.new('Pearl');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(1,1,1,1)
ink='191c3b';nav='27294c';blue='425493';white='fffaff';gold='efc078';skin='fff1e8';sky='63b4f9'
def rgb(c):return [((int(c[k:k+2],16)/255+.055)/1.055)**2.4 for k in (0,2,4)]+[1]
mats={}
def material(c):
 if c in mats:return list(mats).index(c)
 m=b.data.materials.new(c);mats[c]=m;m.use_nodes=True;m.use_backface_culling=True
 N=m.node_tree.nodes;L=m.node_tree.links.new;N.clear()
 def node(n,x,y):
  o=N.new('ShaderNode'+n);o.location=x,y;return o
 output=node('OutputMaterial',600,0);em=node('Emission',380,0);L(em.outputs[0],output.inputs[0])
 mix=node('MixRGB',150,0);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;L(mix.outputs[0],em.inputs[0])
 if len(c)==6 and c!='shadow':
  mix.inputs[1].default_value=m.diffuse_color=rgb(c)
 else:
  tex=node('TexImage',-400,300);tex.image=b.data.images.load(tmp+c+'.png');tex.image.pack();N.active=tex;L(tex.outputs[0],mix.inputs[1])
 geo=node('NewGeometry',-700,-80);dot=node('VectorMath',-480,-80);dot.operation='DOT_PRODUCT';L(geo.outputs['Normal'],dot.inputs[0]);dot.inputs[1].default_value=(-.38,-.32,.86)
 ramp=node('ValToRGB',-220,-80);r=ramp.color_ramp;r.interpolation='EASE' if c in ('wave','lock') else 'CONSTANT';r.elements[0].color=(.64,.66,.84,1) if c not in ('face',skin,white,'bib','lace') else (.86,.78,.89,1);r.elements[1].position=.065
 if c in ('wave','lock'):r.elements[0].position=-.65;r.elements[1].position=.5
 L(dot.outputs[1],ramp.inputs[0]);L(ramp.outputs[0],mix.inputs[2])
 if c in (ink,'face'):mix.inputs[0].default_value=0
 return len(mats)-1
V=[];F=[];UV=[];M=[];G={};W=[]
def grid(rows,c,w=.75,rev=False):
 n=len(rows[0]);k=len(V);ma=material(c)
 for j,row in enumerate(rows):
  for i,(x,y,d,u,v) in enumerate(row):
   G.setdefault(bone,[]).append(len(V));V.append((x,d,310-y));UV.append((u,1-v));W.append(w*1.58)
   if i*j:
    q=k+j*n+i;face=(q-n-1,q-1,q,q-n);F.append(face[::-1] if rev else face);M.append(ma)
def spline(P,res):
 A=np.array(P,float);B=[]
 for i in range(len(A)-1):
  a,h,k,z=A[max(0,i-1)],A[i],A[i+1],A[min(len(A)-1,i+2)]
  for t in np.arange(res)/res:B.append(h+.5*t*(k-a+t*(2*a-5*h+4*k-z+t*(3*(h-k)+z-a))))
 return np.array(B+[A[-1]])
def loft(P,c,w=.75,n=32,res=4,bend=False,flute=0,count=16,sc=0,tilt=0):
 A=spline(P,res);rows=[]
 for j,(x,y,d,r,h) in enumerate(A):
  dx,dy=A[min(j+1,len(A)-1),:2]-A[max(0,j-1),:2]
  a=atan2(-dx,dy) if bend else 0;row=[];v=j/(len(A)-1)
  for i in range(n+1):
   u=i/n;t=(u-.5)*2*pi;f=min(flute,max(0,r*.18))*cos(count*t)*(.24+.76*v);q=max(.025,r+f)*sin(t);z=max(.025,h+f)*cos(t)
   X=x+cos(a)*q;Y=y+sin(a)*q+sc*v*v*cos(count*t)+tilt*cos(t)
   if c=="silk":Y=y+v*(2-4*sin(t)**2)+.65*v*cos(count*t)
   D=d-z
   if c=='lock':D+=19
   if c=='face' and z>0:
    g=exp(-((Y-146)/25)**8)
    D+=(min(1,(abs(X)/21)**1.5)*10*cos(t)+3)*g-1.5*exp(-(X/4)**2-((Y-155)/2.5)**2)
    D+=( -30+.56*(abs(X)-28)-D)*g*exp(-((abs(X)-26)/15)**6)
   if c=="lace"  and bone=="Skirt" and n==240:v1=min(.99,v*1.87)
   elif c=='face':u=.5+X/120;v1=(Y-100)/90
   elif c=='wave':v1=max(.002,min(.998,(Y-50)/214))
   elif c=='silk':v1=(y-217)/63
   else:v1=v
   row.append((X,Y,D,u,v1))
  rows.append(row)
 grid(rows,c,w)
def ball(x,y,d,a,h,r,c,w=.62):
 loft([(x,y-h*cos(t),d,a*sin(t),r*sin(t)) for t in np.linspace(.001,pi-.001,17)],c,w,28,1)
def ribbon(x,y,d,a,c):
 for k in [-1,1]:
  loft([(x+k*a*i,y+a*j,d+abs(i)*1.6,a*r,a*r*.41) for i,j,r in [(.06,0,.12),(.52,-.1,.4),(.88,-.16,.59),(1,-.15,.48),(1.04,-.13,.01)]],c,.56,24,4,True)
  loft([(x+k*a*.1,y,d+1,a*.14,1),(x+k*a*.49,y+a*.59,d+1,a*.24,1.3),(x+k*a*.68,y+a*.93,d+1,a*.25,1)],c,.49,16,3,True)
 if a<8:
  for k in [-1,1]:
   loft([(x+k*a*i,y+a*j,d-1.3, .58,.46) for i,j in [(.12,0),(.86,-.61),(.94,.26),(.13,0)]],gold,0,10,4,True)
 ball(x,y,d-2,a*.2,a*.24,2,gold,.5)
bone='Head'
loft([(0,74,10,1,1),(0,100,8,47,48),(0,132,6,60,57),(0,149,6,59,54),(0,155,6,58,54),(0,163,6,55,59),(0,172,8,45,54),(0,179,10,27,40),(0,181,11,.1,.1)],'face',.9,96,5)
bone='Crown'
loft([(0,43,29,.1,.1),(0,47,29,27,25),(0,63,28,51,51),(0,94,30,68,69),(0,121,32,74,70),(0,162,39,68,56),(0,212,49,67,42),(0,239,53,56,25),(0,250,55,10,8)],'wave',.95,96,6)
for i in range(-3,4):
 t=i/3;x=t*61;d=84-32*t*t+3*sin(i*2);j=[-12,-2,1,2,-4,-6,-10][i+3];k=[-1,-1,1,-1,1,1,1][i+3]
 bone='Cascade'+str(i)
 loft([(x*.6,100,d-28,5,4),(x*.86,146,d-11,17,11),(x-6*k,177,d-4,19,13),(x+5*k,204,d+5,22,14),(x+5*k,222+j,d+7,22,14),(x-5*k,241+j,d+7,19,13),(x-3*k,254+j,d+5,16,11),(x+2*k,261+j,d,10,8),(x+16*k,259+j,d-4,.06,.06)],'wave',.81,44,6,True)
bone='Hair'
for k in [-1,1]:
 def strand(P,c='wave',w=.72,bend=True):loft([(k*x,y,d,r,h) for x,y,d,r,h in P],c,w,32,5,bend)
 bone='Outer'+str(k)
 outer=len(V)
 strand([(58,117,26,6,6),(63,159,29,12,15),(68,184,32,13,14),(72,206,48,10,14),(76,229,52,12,13),(73,242,53,12,10),(83,251,55,7,8),(96,245,56,.1,.1)])
 strand([(68,133,38,1,1),(77,161,39,2,2),(90,184,42,2,3),(89,199,47,2,3),(71,216,53,1,1)])
 strand([(49,152,61,2,2),(63,176,91,3,3),(92,201,110,4,4),(99,217,112,4,4),(90,231,104,6,6),(96,241,108,5,5),(105,235,118,.1,.1)])
 strand([(52,152,28,3,3),(62,182,26,9,9),(75,214,31,11,10),(71,237,39,9,8),(58,247,35,.2,.2)])
 for l in range(outer,len(V)):
  x,d,z=V[l];V[l]=(x+min(1,max(0,(165-z)/38))*3.2,d,z)
 bone='Inner'+str(k)
 strand([(54,134,2,8,8),(51,166,0,10,9),(43,189,-12,8,7),(44,201,-19,5,5),(53,202,-14,.1,.1)],"71aff1",.65)

 bone='Side'+str(k)
 ball(65,162,18,8,10,9,skin);ball(72,162,18,1.5,6,5,'ffccbe',.25)
 strand([(24,56,-12,3,3),(48,76,-14,15,15),(56,105,-13,15,16),(56,136,-15,13,14),(56,166,-20,12,12),(38,182,-41,.1,.1)],'lock')
 strand([(7,56,-19,3,3),(33,74,-42,14,12),(51,109,-34,16,17),(55,143,-27,13,14),(48,161,-33,8,10),(32,168,-45,.1,.1)],'lock')
 strand([(3,55,-17,3,3),(18,70,-48,14,10),(31,96,-62,14,12),(35,119,-52,12,12),(45,145,-41,.1,.1)],'lock')
 bone='Hair'
bone='Fringe'
loft([(0,51,-13,2,2),(-3,62,-38,15,9),(-6,81,-62,20,12),(-5,108,-76,21,10),(-4,132,-78,14,9),(0,146,-75,8,6),(9,153,-67,.05,.05)],'lock',.86,44,6)
loft([(-9,95,-79,5,4),(-15,124,-80,6,5),(-12,142,-81,4,4),(-4,152,-74,.01,.01)],'lock',.44)
loft([(-7,83,-72,1,2),(-13,109,-78,4,4),(-14,132,-80,3,4),(-10,145,-79,1.8,2),(-6,150,-76,.01,.01)],'lock',.47)
bone='Sprout'
loft([(0,54,-16,.5,.5),(0,32,-23,2.3,2),(-10,23,-40,2,2),(-26,26,-54,2,2),(-41,39,-63,2,2),(-46,50,-61,.1,.1)],'lock',.82,24,7,True)
bone='Bonnet'
for j in range(11):
 t=(j-5)*.257
 x=76*sin(t);y=123-82*cos(t);d=6+21*sin(t)**2
 start=len(V)
 ball(0,0,0,12,9.6,11,white,.8)
 for i in range(start,len(V)):
  a,h,z=V[i];r=310-z
  V[i]=(x+a*cos(t)-r*sin(t),d+h+10*a*sin(2*t)/30,310-y-a*sin(t)-r*cos(t))
 for sign in (-1,1):
  ball(76*sin(t),123-83*cos(t),d+11*sign,2.6,2.6,1,'d4c8e3',.27)
  for h in [-.07,0,.07]:
   ball(81*sin(t+h),123-88*cos(t+h),d+8*sign,1,1,1,'e7ddec',.16)
for j in range(2):
 loft([((72+4*j)*sin(t),123-(72+4*j)*cos(t),-7+28*sin(t)**2+j*1,3.8-j*1.5,3.6) for t in np.linspace(-1.47,1.47,44)],nav if not j else white,.55,20,2,True)
loft([((81+5*sin(t)**2)*sin(t),123-(81+5*sin(t)**2)*cos(t),1+21*sin(t)**2,2.35,2.9) for t in np.linspace(-1.47,1.47,44)],nav,.55,24,2,True)
for k in [-1,1]:
 bone='Ear'+str(k)
 for lower in [0,1]:
  rows=[]
  for u in np.linspace(0,1,101):
   row=[]
   for t in np.linspace(-pi,pi,65):
    f=(.46+.54*sin(pi*u**.72))*(1-u**6)**.6
    q=sin(t)*17*f
    ridge=.5+.5*cos(2*pi*(u*4.3-.32*sin(t)))
    height=(7+2.6*ridge if lower else 10)*f
    y=129+18*(1-(1-u)**1.65)+(5*f if lower else -3*f)-height*cos(t)
    x=65+46*u-.69*q;d=27+44*u+.72*q
    row.append((x*k,y,d,u,t/(2*pi)+.5))
   rows.append(row)
  grid(rows,white if lower else '343d73',.87,k<0)
 for j in range(1,5):
  rows=[]
  for t in np.linspace(1.73,4.55,37):
   row=[]
   for v in [-.009,.009]:
    u=(j-.5+.32*sin(t))/4.3+v
    f=(.46+.54*sin(pi*u**.72))*(1-u**6)**.6
    q=sin(t)*(17*f+.43)
    y=129+18*(1-(1-u)**1.65)+5*f-(7.3*f+.25)*cos(t)
    row.append((k*(65+46*u-.69*q),y,27+44*u+.72*q,u,0))
   rows.append(row)
  grid(rows,'b4abc9',0,k>0)
 bone='Bow'+str(k)
 start=len(V)
 ribbon(79*k,121,21,16,sky)
 for j in range(start,len(V)):
  x,d,z=V[j];u=x-79*k;v=d-21
  V[j]=(80*k+.65*u-.77*k*v,23+.77*k*u+.65*v-5*(1-(u/18)**2),190+(z-190)*.83)
bone='Body'
ball(0,184,0,14,14,14,skin)
loft([(0,181,0,17,14),(0,191,0,28,21),(0,215,0,23,18),(0,228,0,26,21)],nav)
loft([(0,182,-14,13,4),(0,202,-19,11,4),(0,216,-17,10,4)],white,.5)
loft([(0,206,-22,20,3),(0,215,-22,22,3)],nav,.45)
for x in [-10,0,10]:
 for y in [208,213]:ball(x,y,-26,1,1,1,gold,.28)
for i in range(2):ball(0,198+i*5,-24,1.2,1.2,1,gold,.35)
for k in [-1,1]:
 loft([(k*25,182,-9,3,5),(k*23,189,-18,5,4),(k*20,202,-17,4,4),(k*17,219,-15,2,3)],white,.48,56,6,False,1.45,7,1)
 for j in range(5):
  ball(k*(26-j*1.45),187+j*5,-19,4,4.2,4,white,.48)
  ball(k*(27-j*1.45),187+j*5,-23,1,1,.5,'dfd5e4',0)
 loft([(k*22,183,-19,2,2),(k*20,194,-23,2,2),(k*17,216,-24,2,2)],white,.52)
bone="Collar"
ribbon(0,191,-26,16,nav);ball(0,191,-29,3.6,4,2,gold);ball(0,191,-31,2.5,3,1,'358dda',.28)
bone='Skirt'
loft([(0,215,0,26,23),(0,220,0,29,26)],white,.6)
bone='Petticoat'
loft([(0,250,0,40,33),(0,266,0,46,36),(0,281,0,53,42),(0,291,0,49,39),(0,277,0,15,15)],'lace',.58,240,4,False,1,20,1,1)
for t in np.linspace(0,2*pi,20,endpoint=False):
 start=len(V)
 loft([(0,269,0,6,3),(0,278,-2,10,3),(0,285,-12,11,4),(0,290,-15,10,3),(0,292,-15,.1,.1)],'lace',.71,40,4,False,.6,6,.55)
 for l in range(start,len(V)):
  x,d,z=V[l];V[l]=((49-d)*sin(t)+x*cos(t),(d-36)*cos(t)+x*sin(t),z+6*sin(t)**2)
bone='Skirt'
loft([(0,220,0,28,24),(0,227,0,37,32),(0,242,0,47,42),(0,260,0,59,49),(0,273,0,62,51),(0,275,0,61,50)],'silk',.88,240,6,False,2.6,14,1,5)
for k in [-1,1]:
 ribbon(k*35,262,-49,7.4,nav)
 for j in [-1,1]:
  loft([(35*k,262,-53,1,1),(35*k+j*3,268,-53,2,1),(35*k+j*5,275,-53,2.5,1)],nav,.53)
bone='Apron'
def apron(x,y):return -26-23*(1-exp(-max(0,y-220)/15))+.008*x*x
for t in np.linspace(0,pi,14):
 x=-28*cos(t);y=220+39*sin(t)
 ball(x,y,apron(x,y)-.6,5,5,3.3,white,.52)
 ball(x,y,apron(x,y)-4,1.3,1,.5,'d9cedf',.1)
rows=[]
for v in np.linspace(.001,1,48):
 row=[]
 for t in np.linspace(0,pi,141):
  x=-v*26*cos(t);y=220+v*37*sin(t)
  row.append((x,y,apron(x,y)-4.5,.5+x/53,(y-220)/38))
 rows.append(row)
grid(rows,'bib',.45)
grid(rows[-2:],'b8a6bb',0)
loft([(0,216,-24,26,4),(0,218,-26,28,5),(0,221,-29,27,5)],white,.59)
for k in [-1,1]:
 a=str(k);bone='Arm'+a
 armstart=len(V)
 strand([(22,188,0,4,5),(28,195,0,10,11),(33,207,0,10,11),(39,216,-4,10,11),(48,227,-9,11,11)],nav)
 strand([(45,223,-8,10.5,10.5),(46,224,-8,10.6,10.6)],gold,.28)
 loft([(47*k,226,-9,10,10),(51*k,232,-12,11,11)],white,.53,72,6,True,1.2,10,1)
 for j in range(5):
  ball(k*(44+3.6*j),235-2.1*j,-20,2.8,2.6,2.4,white,.38)
 bone='Hand'+a
 ball(k*53,237,-14,6.2,6,6,skin)
 for j in range(3):ball(k*(51+j*3),241-j,-17,2.4,3,2.8,skin,.36)
 ball(k*49,237,-19,2.7,3.4,3,skin,.44)
 for l in range(armstart,len(V)):
  x,d,z=V[l];f=max(0,(310-z-193)/45);V[l]=(x+2*k*f,d+f*10,z-f*2)
 x=17*k;bone='Thigh'+a
 ball(x,269,0,12,23,12,skin)
 bone='Shin'+a
 loft([(x,278,0,10,10),(x,282,0,11,11),(x,295,0,10,10),(x,303,0,9,9)],white)
 loft([(x,287,0,11,11),(x,293,0,12,12)],'lace',.46,72,6,False,1.1,12,1)
 bone='Shoe'+a
 loft([(x,298,-3,9,10),(x,301,-5,11,14),(x,306,-5,11,15),(x,309,-4,9,13),(x,309,-6,.01,.01)],nav,.87)
 ball(x,300,-12,8,3,7,white,.4)
 loft([(x+10*sin(t),302-5*cos(t),-10,1.6,2) for t in np.linspace(-1.6,1.6,14)],nav,.4,16,2,True)
 ball(x+k*10,300,-10,1.6,1.6,1.6,gold,.3);ball(x-4,304,-21,1.6,.82,.7,white,0)
bone='Tail'
loft([(0,231,18,10,10),(9,248,48,11,11),(24,267,70,10,12),(51,264,86,9,10),(68,254,91,6,7)],'fin',1,36,7,True)
for P in [[(55,258,108,4,4),(61,246,112,10,6),(61,235,114,7,4),(67,224,115,.1,.1)],[(55,256,109,4,4),(71,255,113,10,7),(84,255,114,7,5),(95,249,115,.1,.1)]]:
 loft([(x+9,y+max(0,x-65)*.10,d-20+max(0,x-60)*.2,r,h*1.3) for x,y,d,r,h in P],'fin',.95,36,6,True)
ma=material(ink)
P=np.array(V);T=np.array(UV,'f');F=np.array(F,'i');M=np.array(M,'i')
weights=np.array(W)
index=np.empty(len(V),'i');owner=np.empty(len(V),'i')
for i,g in enumerate(G.values()):
 index[g]=np.arange(len(g));owner[g]=i
part=owner[F[:,0]]
objects={}
def mesh(name,points,faces,materials,uv):
 me=b.data.meshes.new(name);me.from_pydata(points.tolist(),[],faces.tolist());me.update()
 slots,ids=np.unique(materials,return_inverse=True)
 for slot in slots:me.materials.append(list(mats.values())[slot])
 me.polygons.foreach_set('material_index',ids.astype('i'));me.polygons.foreach_set('use_smooth',np.ones(len(faces),bool))
 me.uv_layers.new().data.foreach_set('uv',uv[faces].ravel())
 obj=b.data.objects.new(name,me);s.collection.objects.link(obj)
 return obj
for i,(name,g) in enumerate(G.items()):
 use=part==i;faces=index[F[use]];xyz=P[g];uv=T[g]
 pivot=xyz.mean(axis=0);pivot[2]=xyz[:,2].max()
 if name=='Head':pivot=np.array([0.,0.,129.])
 if name=='Body':pivot=np.array([0.,0.,90.])
 obj=objects[name]=mesh(name,xyz-pivot,faces,M[use],uv)
 obj.location=pivot
 normals=np.empty(len(g)*3,'f');obj.data.vertices.foreach_get('normal',normals)
 line=mesh(name+'.Ink',xyz-pivot+normals.reshape(-1,3)*weights[g,None],faces[:,::-1],np.full(len(faces),ma),uv)
 line.parent=obj;line.hide_select=True
 for item in [obj,line]:item.vertex_groups.new(name=name).add(list(range(len(g))),1,'REPLACE')
b.context.view_layer.update()
for name,obj in objects.items():
 if name=='Body':continue
 parent='Head'
 if name.startswith(('Arm','Thigh','Head','Skirt','Tail','Collar')):parent='Body'
 elif name in ['Petticoat','Apron']:parent='Skirt'
 for key,base in [('Hand','Arm'),('Shin','Thigh'),('Shoe','Shin'),('Bow','Ear')]:
  if name.startswith(key):parent=base+name[len(key):]
 obj.parent=objects[parent];obj.matrix_parent_inverse=obj.parent.matrix_world.inverted()
b.context.view_layer.update()

b.ops.object.camera_add();cam=s.camera=b.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=331;cam.data.clip_end=3000
def view(a):
 cam.location=(900*sin(a),-900*cos(a),144.5);cam.rotation_euler=(pi/2,0,a)
i=0;view(0)
cam.name='Front'
for angle,name in [(pi/2,'Profile'),(pi,'Back')]:
 other=cam.copy();other.name=name;s.collection.objects.link(other)
 other.location=(900*sin(angle),-900*cos(angle),144.5);other.rotation_euler=(pi/2,0,angle)
for screen in b.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.clip_end=5000;sp.shading.show_backface_culling=True
   sp.shading.color_type='TEXTURE';sp.shading.light='FLAT';sp.overlay.show_overlays=False
   sp.region_3d.view_location=(0,0,145);sp.region_3d.view_distance=460
   sp.region_3d.view_perspective='CAMERA'

if scale>2:b.ops.wm.save_as_mainfile(filepath=out+'model-v3.blend')
for i in range(3):
 view(i*pi/2 if i<3 else .55);s.render.filepath=tmp+'v3-'+str(i)+'.png';b.ops.render.render(write_still=True)
