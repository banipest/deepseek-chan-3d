import cairosvg
from PIL import Image
import sys
it=int(sys.argv[1])
from v4params import versions
w,h,c,y,*_=versions[it-1]
def gradient(name,colors,rad=False):
 tag="radialGradient" if rad else "linearGradient"
 attr='' if rad else 'x2="0" y2="1"'
 return f'<{tag} id="{name}" {attr}>'+''.join(f'<stop offset="{t}%" stop-color="#{c}" stop-opacity="{a}"/>' for t,c,a in colors)+f'</{tag}>'
svg='<svg xmlns="http://www.w3.org/2000/svg" width="120" height="90" viewBox="-60 100 120 90"><defs>'
svg+=gradient('blush',[(0,'ff9998',.34),(51,'ffb1ac',.25),(100,'ffc7be',0)],True)
svg+=gradient('iris',[(0,'101330',1),(30,'202d62',1),(55,'2a54aa',1),(78,'539eed',1),(100,'b4f6ff',1)])
svg+=gradient('rim',[(0,'12122d',1),(70,'17244e',1),(100,'466990',1)])
svg+=gradient('lash',[(0,'0b0915',1),(52,'170e1b',1),(100,'6d322e',1)])
svg+=gradient('white',[(0,'c0b2bf',1),(43,'fffdfd',1),(100,'fffaf7',1)])
svg+='''<clipPath id="lens"><path d="M17.8 143 Q16 153 18.5 161 Q20 164.5 26 164.5 Q33 164.5 34 160 Q35.6 152 34 143Z"/></clipPath></defs><rect x="-60" y="100" width="120" height="90" fill="#fff1e8"/>'''
for sign in [-1,1]:
 svg+=f'<g transform="scale({sign},1)">'
 svg+="""
 <ellipse cx="34" cy="168" rx="20" ry="8" fill="url(#blush)"/>
 <path d="M8 120.1 Q23 118.6 36 123 Q24 121.3 9 120.2" fill="#352337"/>
 """+f'<g transform="translate({c},{y}) scale({w},{h}) translate(-26,-152)">'+"""
 <path d="M12 137.6 Q15 134 26 136 Q16 136 12 137.6" fill="#ce8376"/>
 <path d="M12 145 L41 145 Q41 164 31 165 L22 165 Q13 165 12 145" fill="url(#white)"/>
 <path d="M16.1 143 Q14.8 155 17.6 161.8 Q19 165.4 26 165.4 Q34 165.4 35.2 160.5 Q37 151 35 143Z" fill="url(#rim)"/>
 <g clip-path="url(#lens)">
 <rect x="14" y="143" width="24" height="22" fill="url(#iris)"/>
 <path d="M15 159 Q25 149 37 158 V166 H15" fill="#69baff" opacity=".22"/>
 <ellipse cx="25" cy="164" rx="7" ry="6.25" fill="#85d4ff"/>
 <ellipse cx="25" cy="163" rx="3" ry="2.45" fill="#d6faff"/>
 <ellipse cx="25" cy="152.4" rx="1.8" ry="3.25" fill="#0b163d"/>
 </g>
 <circle cx="24.8" cy="147.4" r="1.56" fill="white"/>
 <circle cx="28.7" cy="147.4" r=".83" fill="white"/>
 <circle cx="34.7" cy="159.3" r=".67" fill="white"/>
 <circle cx="17.7" cy="158.7" r=".45" fill="white"/>
 <path d="M11 145.5 Q14 140.5 20 139.5 Q30 139.3 38 140.7 Q41 143.7 45.5 145.1 Q42 147 41 154 L40 152 Q39 147 35 145 Q26 144.25 11 145.5" fill="url(#lash)"/>
 <path d="M13 141.5 Q19 138 31 139.1 Q19 139.9 13 141.5 M35 141 Q39 142 40 139 L39 143 L44 142 L41 145Z" fill="#170e1b"/>
 </g></g>"""
svg+='''<path d="M-2.6 172.6 Q-1 169.8 .6 172.6 Q-1 171.65 -2.6 172.6" fill="#994f50"/></svg>'''
cairosvg.svg2png(bytestring=svg.encode(),write_to='tmp/face.png',output_width=3840,output_height=2880)
Image.open('tmp/face.png').resize((2048,2048),Image.Resampling.LANCZOS).save('tmp/face.png')
