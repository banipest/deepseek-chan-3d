"""Draw in reference pixels, relative to each portrait's centre line."""
from io import BytesIO
from pathlib import Path
import cairosvg
from PIL import Image

TMP = Path(__file__).resolve().parents[1] / 'tmp'
TMP.mkdir(exist_ok=True)


def gradient(name, stops, radial=False):
    tag = 'radialGradient' if radial else 'linearGradient'
    axis = '' if radial else ' x2="0" y2="1"'
    body = ''.join(f'<stop offset="{t}%" stop-color="#{c}" stop-opacity="{a}"/>' for t,c,a in stops)
    return f'<{tag} id="{name}"{axis}>{body}</{tag}>'


defs = ''.join([
    gradient('lash', [(0,'0a080e',1),(43,'10080c',1),(77,'370c11',1),(100,'541413',1)]),
    gradient('sclera', [(0,'a798af',1),(37,'dfd9e7',1),(58,'ffffff',1),(100,'fffefe',1)]),
    gradient('iris', [(0,'060e32',1),(31,'152865',1),(62,'294ba3',1),(87,'509cea',1),(100,'b6f5ff',1)]),
    gradient('rim', [(0,'04071a',1),(67,'101434',1),(100,'3476ac',1)]),
    gradient('glow', [(0,'c2efff',1),(52,'84d1ff',.92),(100,'70baff',.2)], True),
    gradient('blush', [(0,'ff8684',.47),(45,'ff9c96',.34),(100,'ffb3a5',0)], True),
    gradient('water', [(0,'ffffff',.94),(30,'78baff',.52),(74,'d3eeff',.9),(100,'f5fcff',1)]),
    gradient('lip', [(0,'da7679',1),(48,'ff9fa0',1),(100,'ffd6c7',1)]),
])

# Right eye contours. Each pair of contours shares its upper edge with the lash.
brows = {
    'shock':'M37 349 C47 325 71 326 84 354 Q60 321 37 349',
    'cry':'M37 344 C47 362 68 368 91 371 Q45 372 37 344',
    'pout':'M22 390 Q53 382 85 362 Q43 394 22 390',
    'happy':'M30 354 C43 337 70 341 90 363 Q58 341 30 354',
    'shy':'M37 331 Q43 344 86 359 Q40 350 37 331',
}
lashes = {
    'shock':'M33 404 C40 373 72 371 95 392 Q107 405 118 405 L109 412 L91 435 C110 399 56 370 33 404',
    'cry':'M28 406 Q33 400 34 394 C53 383 75 388 96 398 L116 406 L105 413 L94 430 Q94 390 28 406',
    'pout':'M28 419 L35 408 Q68 401 117 401 L107 411 L95 431 L99 410 Q68 413 28 419',
    'happy':'M32 434 C42 405 72 406 94 425 L109 434 L98 442 Q69 410 32 434',
    'shy':'M28 406 L34 394 Q60 382 95 397 L115 405 L106 412 L94 431 Q96 390 28 406',
}
whites = {
    'shock':'M33 404 Q59 369 98 402 C102 436 84 449 58 447 Q25 447 32 402Z',
    'cry':'M34 402 Q67 382 98 407 Q95 445 68 446 C45 446 30 443 32 402Z',
    'pout':'M32 412 L101 406 Q98 448 60 446 Q32 446 30 411Z',
    'shy':'M34 403 Q66 382 98 407 Q94 446 64 445 Q33 446 31 403Z',
}
folds = {
    'shock':'M34 387 Q41 369 64 374 Q47 375 34 387',
    'cry':'M34 388 Q41 376 65 383 Q47 381 34 388',
    'pout':'M30 406 Q33 395 65 400 Q38 400 30 406',
    'happy':'M34 417 Q38 403 65 406 Q44 406 34 417',
    'shy':'M34 388 Q41 376 64 383 Q45 382 34 388',
}
mouths = {
    'shock':'M-7.4 472 C-7.4 460 6 459 7.4 471 C8 480 -8 480 -7.4 472Z',
    'cry':'M-16 471 Q-11 465 -8 468 T-2 469 Q0 466 3 469 T9 469 Q11 465 16 471',
    'pout':'M-9 462 Q-4 468 -8 475 M9 461 Q4 468 8 475 M-6.6 469 Q-3 466 0 468 T6.6 469',
    'happy':'M-13.5 461 Q-13 459 -11 460 Q0 463 12 460 Q14 459 13.5 463 C13 480 -14 479 -13.5 461Z',
    'shy':'M-16 471 Q-13 465 -9 469 T-2 469 Q0 466 3 469 T10 469 Q12 465 16 470',
}


def iris(name, sign):
    # Catchlights stay on the same side of both pupils.
    x, y, w, h = {'shock':(53,400,13.3,38.5), 'cry':(58,394,25.5,51),
                  'pout':(56,398,22.5,48), 'shy':(58,394,21.5,51)}[name]
    gleam = {'shock':(409,3.4), 'cry':(407,5.4), 'pout':(415,3.1), 'shy':(407,3.9)}[name]
    gy, r = gleam
    doc = f'''<g transform="translate({x} {y}) scale({w/22} {h/50})">
    <path d="M-22 22 C-22 -10 22 -10 22 22 C22 44 15 50 0 50 C-15 50 -22 43 -22 22" fill="url(#rim)"/>
    <path d="M-19.5 22 C-19.5 -6 19.5 -6 19.5 22 C19.5 43 13 48 0 48 C-13 48 -19.5 42 -19.5 22" fill="url(#iris)"/>
    <path d="M-18 36 Q-2 20 18 36 Q15 48 0 48 Q-15 48 -18 36" fill="#5293ee" opacity=".48"/>
    <path d="M-18 37 Q0 25 18 37 Q14 48 0 48 Q-14 48 -18 37" fill="#6dbbff" opacity=".34"/>
    <ellipse cy="41" rx="14" ry="8.8" fill="url(#glow)"/>
    <ellipse cy="43" rx="8" ry="5.6" fill="#a1dfff" opacity=".55"/>
    <ellipse cy="26" rx="4.25" ry="6.3" fill="#071338"/>
    </g>'''
    if name == 'cry':
        doc += f'''<ellipse cx="{x-5*sign}" cy="407" rx="8.4" ry="5.1" fill="white" transform="rotate(-20 {x-5*sign} 407)"/>
        <circle cx="{x+5*sign}" cy="414" r="3.2" fill="#efffff"/>
        <circle cx="{x+10*sign}" cy="406" r="1.9" fill="white"/>'''
    else:
        doc += f'<circle cx="{x-1.5*sign}" cy="{gy}" r="{r}" fill="#fafaff"/>'
        if name != 'pout':
            doc += f'<circle cx="{x+7*sign}" cy="{gy+1}" r="1.45" fill="white"/>'
    return doc


tears = '''
<path d="M36 439 C45 441 55 447 65 440 C74 432 90 433 89 443 C88 453 70 453 65 446 Q44 446 36 439" fill="url(#water)" stroke="#75a9e3" stroke-width="1.1"/>
<path d="M43 440 Q54 445 66 440 C73 434 84 434 87 440 Q81 436 71 441 Q60 448 43 440" fill="white"/>
<ellipse cx="71" cy="439" rx="6.4" ry="3.5" fill="white" transform="rotate(-24 71 439)"/>
<circle cx="78" cy="431" r="3.5" fill="white"/><circle cx="85" cy="436" r="1.8" fill="white"/>
<path d="M68 446 Q76 451 86 446" fill="none" stroke="#fff" stroke-width="1.8"/>
'''


def cheek(name, sign):
    shy = name == 'shy'
    opacity = dict(shock=.22, cry=.64, pout=.57, happy=.77, shy=.98)[name]
    doc = f'<ellipse cx="70" cy="460" rx="{42 if shy else 30}" ry="{27 if shy else 21}" fill="url(#blush)" opacity="{opacity}"/>'
    for x in (range(5,90,10) if shy else (55,62,69)):
        y = 440 + x*.11 if shy else 456
        length = 19 + x*.04 if shy else 10
        doc += f'<path d="M{x+sign*length*.29} {y} l{-sign*length*.58} {length} q{sign*length*.42} {-length*.49} {sign*length*.58} {-length}Z" fill="#ff7772" opacity=".32"/>'
    return doc


def face(name):
    doc = ''
    if name == 'shy':
        doc += '<ellipse cy="454" rx="104" ry="23" fill="url(#blush)" opacity=".28"/>'
    for sign in (-1,1):
        doc += f'<g transform="scale({sign} 1)">' + cheek(name, sign)
        doc += f'<path transform="translate({5 if sign<0 else 0} 0)" d="{brows[name]}" fill="#233171" stroke="#090e2b" stroke-width="1.3" stroke-linejoin="round"/>'
        # The screen-left fringe is broader. Give its inner lash and iris more room.
        shift = 3 if sign < 0 and name in ('cry','shy','happy') else 0
        doc += f'<g transform="translate({shift} 0)">'
        doc += f'<path d="{folds[name]}" fill="#d37e80"/>'
        if name in whites:
            key = 'lens' + str(sign)
            doc += f'''<clipPath id="{key}"><path d="{whites[name]}"/></clipPath>
            <g clip-path="url(#{key})"><path d="{whites[name]}" fill="url(#sclera)"/>'''
            doc += iris(name,sign) + '</g>'
            doc += '<path d="M47 445 Q60 447 67 446 Q55 450 47 445" fill="#df8984"/>'
        doc += f'<path d="{lashes[name]}" fill="url(#lash)"/>'
        if name != 'pout':
            y = dict(shock=392, cry=397, happy=426, shy=397)[name]
            doc += f'<path transform="translate(0 {y})" d="M82 1 Q90 0 97 -6 L94 0 L103 -2 L98 3 L106 7 L87 8Z" fill="#12080c"/>'
        if name == 'cry':
            doc += tears
        doc += '</g></g>'
    fill = 'url(#lip)' if name in ('shock','happy') else 'none'
    doc += f'<path d="{mouths[name]}" fill="{fill}" stroke="#641018" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
    return doc


def draw(name):
    scale = 2.16
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="-60 100 120 90" preserveAspectRatio="none">
    <defs>{defs}</defs><rect x="-60" y="100" width="120" height="90" fill="#fff1e8"/>
    <g transform="translate(0 184) scale({1/scale}) translate(0 -504)">{face(name)}</g></svg>'''
    png = cairosvg.svg2png(bytestring=svg.encode(),output_width=4096,output_height=4096)
    im = Image.open(BytesIO(png)).convert('RGB').resize((2048,2048),Image.Resampling.BOX)
    path = TMP/(name+'.webp')
    im.save(path,lossless=True,method=4)
    print(name,path.stat().st_size,flush=True)


if __name__ == '__main__':
    for key in brows:
        draw(key)
