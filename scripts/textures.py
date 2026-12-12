from PIL import Image,ImageDraw,ImageFilter,ImageOps
import numpy as np,math as m
S=2048
ref=Image.open('refs/sd-front.png').convert('RGB')
def canvas(c):
 global im,p
 im=Image.new('RGB',(S,S),c);p=ImageDraw.Draw(im)
def save(n):im.resize((1536,1536),Image.LANCZOS).save('tmp/'+n+'.png')
def line(points,c,w):p.line([(int(x*S),int(y*S)) for x,y in points],c,int(w*S),joint='curve')
def dot(x,y,a,b,c):p.ellipse(((x-a)*S,(y-b)*S,(x+a)*S,(y+b)*S),c)
def patch(box,dest,mask):
 a=ref.crop(box);alpha=Image.new('L',a.size);ImageDraw.Draw(alpha).polygon(mask,255);alpha=alpha.filter(ImageFilter.GaussianBlur(1))
 x,y,w,h=[int(t*S) for t in dest];im.paste(a.resize((w,h)),(x,y),alpha.resize((w,h)))
for blink in [0,1]:
 canvas('#fff1e8')
 # x -60..60 and y 100..190
 for i in [-1,1]:
  x=.5+i*.23
  for j in range(100,0,-1):dot(x+i*.05,.725,j*.00135,j*.00078,(255,180+int(.61*j),177+int(.55*j)))
  for j in range(3):line([(x+i*.057+j*.018,.715),(x+i*.048+j*.018,.739)],'#f8a79b',.004)
  line([(x+i*t*.111,.235+.032*t*t) for t in np.linspace(-1,1,50)],'#573842',.012)
  if blink:line([(x+i*t*.118,.611-.027*t*t) for t in np.linspace(-1,1,50)],'#321f30',.032)
 if not blink:
  patch((134,236,216,311),(.106,.388,.314,.37),[(7,34),(18,24),(42,2),(60,6),(73,32),(81,43),(68,71),(25,71),(12,42)])
  patch((257,236,339,311),(.58,.388,.314,.37),[(0,33),(11,3),(40,6),(60,24),(73,31),(70,43),(54,72),(9,72)])
 for i in [-1,1]:
  line([(.5+i*.105,.53),(.5+i*.146,.472),(.5+i*.217,.464),(.5+i*.289,.484),(.5+i*.352,.534),(.5+i*.393,.496),(.5+i*.337,.577)],'#301f32',.024)
  line([(.5+i*.335,.54),(.5+i*.351,.6)],'#3a202a',.013)
 line([(.481,.801),(.5,.793),(.519,.801)],'#a55755',.009)
 save('blink' if blink else 'face')
canvas('#fffafe')
patch((211,452,274,508),(.205,.25,.59,.62),[(0,0),(62,0),(62,55),(0,55)])
for k in range(2):
 line([(.5+(.48-k*.028)*m.cos(t),.38+(.598-k*.035)*m.sin(t)) for t in np.linspace(0,m.pi,200)],'#c9bada',.008)
for i in [-1,1]:
 for j in range(2):line([(.5+i*(.31-j*.073),0),(.5+i*(.418-j*.12),.32-j*.108),(.5+i*(.37-j*.14),0)],'#dfd7e8',.018)
save('bib')
gold='#f5cb80'
canvas('#27294e')
for y in [.758,.926]:line([(0,y),(1,y)],gold,.009)
for i in range(26):
 x=i/26
 line([(x+t/26,.841+.038*m.cos(t*2*m.pi)) for t in np.linspace(0,1,90)],gold,.003)
 dot(x,.878,.003,.022,gold)
 for a in [-1,1]:
  line([(x,.857),(x+a*.004,.79),(x+a*.009,.808),(x+a*.006,.829)],gold,.003)
save('silk')
canvas('#fffbff')
for j in range(22):
 x=(j+.5)/22
 for k in [-1,1]:line([(x+k*.003,.09),(x+k*.009,.74),(x+k*.001,.44)],'#dfd6ea',.002)
for i in range(32):
 x=i/32;dot(x,.85,.003,.034,'#d4c4ed');dot(x+.014,.86,.002,.026,gold)
line([(0,.93),(1,.93)],gold,.015);save('lace')
for n,colors in [('wave',['#5264a1','#5164a4','#526ab0','#88baef']),('lock',['#485996','#5264a0','#5265a3','#7687c2']),('fin',['#394477','#506cb5','#76b6ee','#455899'])]:
 canvas('white')
 for y in range(S):
  t=y/S;a=min(2,int(t*3));f=t*3-a
  p.line((0,y,S,y),tuple(int(int(colors[a][i:i+2],16)*(1-f)+int(colors[a+1][i:i+2],16)*f) for i in [1,3,5]))
 for i in range(16):
  x=i/16
  line([(x+.017*m.sin(6*t),t) for t in np.linspace(.23+.1*m.sin(i),.98,90)],'#435892' if n!='fin' else '#364c84',.0016 if n!='fin' else .006)
 if n=='lock':
  for x,y,w,h in [(.44,.37,.025,.054),(.475,.363,.018,.036),(.52,.369,.012,.028),(.557,.361,.008,.018)]:dot(x,y,w,h,'#8295d4')
 if n=='wave':
  for x in [.137,.36,.64,.86]:
   for j in range(80):
    t=j/80;dot(x+.035*m.sin(t*6),.56+t*.425,.004*m.sin(t*m.pi),.004,'#344676')
  for x in [.09,.91]:
   dot(x,.16,.015,.029,'#7a8fcb');dot(x+.024,.177,.006,.013,'#7a8fcb')
 save(n)
