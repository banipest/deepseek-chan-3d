import * as T from 'three';
import { GLTFLoader } from './vendor/loaders/GLTFLoader.js';
import { DRACOLoader } from './vendor/loaders/DRACOLoader.js';

const smooth = T.MathUtils.smoothstep;
const clamp = T.MathUtils.clamp;

let dx = 0, dy = 0, vectorRadius = 1;
const JOY_RADIUS = 68;
const joyEl = document.getElementById('joy');
const joyRay = document.getElementById('joy-ray');
const joyKnob = document.getElementById('joy-knob');
let touchOriginX = 0, touchOriginY = 0, joyActive = false;

function showJoy(ox, oy) {
  joyActive = true;
  touchOriginX = ox;
  touchOriginY = oy;
  joyEl.style.transform = `translate3d(${ox}px, ${oy}px, 0)`;
  joyRay.setAttribute('x2', '0');
  joyRay.setAttribute('y2', '0');
  joyKnob.setAttribute('cx', '0');
  joyKnob.setAttribute('cy', '0');
  joyEl.classList.add('active');
}
function updateJoy(vx, vy) {
  const len = Math.hypot(vx, vy);
  const k = len > JOY_RADIUS ? JOY_RADIUS / len : 1;
  const kx = vx * k, ky = vy * k;
  joyRay.setAttribute('x2', kx.toFixed(1));
  joyRay.setAttribute('y2', ky.toFixed(1));
  joyKnob.setAttribute('cx', kx.toFixed(1));
  joyKnob.setAttribute('cy', ky.toFixed(1));
}
function hideJoy() {
  joyActive = false;
  joyEl.classList.remove('active');
}

const DEFAULT_AZIMUTH = 0;
const DEFAULT_ELEVATION = 0.14;
const DEFAULT_ZOOM = 1.0;
const CAM_DIST = 1020;
const TARGET_Y = 145;

let targetAzimuth = DEFAULT_AZIMUTH, azimuth = DEFAULT_AZIMUTH;
let targetElevation = DEFAULT_ELEVATION, elevation = DEFAULT_ELEVATION;
let targetZoom = DEFAULT_ZOOM, zoom = DEFAULT_ZOOM;

const pointers = new Map();
let mouseDragging = false;
let lastMouseX = 0, lastMouseY = 0;
let lastPinchDist = 0, lastPinchMidX = 0, lastPinchMidY = 0;
let lastTapTime = 0;

function resetVector() { dx = dy = 0; hideJoy(); }
function resetCamera() {
  targetAzimuth = DEFAULT_AZIMUTH;
  targetElevation = DEFAULT_ELEVATION;
  targetZoom = DEFAULT_ZOOM;
}

window.addEventListener('pointerdown', e => {
  pointers.set(e.pointerId, { x: e.clientX, y: e.clientY, type: e.pointerType });

  if (e.pointerType === 'mouse') {
    mouseDragging = true;
    lastMouseX = e.clientX;
    lastMouseY = e.clientY;
    return;
  }

  if (pointers.size === 1) {
    const now = performance.now();
    if (now - lastTapTime < 280) {
      resetCamera();
      lastTapTime = 0;
    } else {
      lastTapTime = now;
    }
    // Floating virtual joystick anchored at the initial touch point
    showJoy(e.clientX, e.clientY);
    dx = 0;
    dy = 0;
    vectorRadius = JOY_RADIUS;
  } else if (pointers.size === 2) {
    resetVector();
    const [a, b] = [...pointers.values()];
    lastPinchDist = Math.hypot(b.x - a.x, b.y - a.y);
    lastPinchMidX = (a.x + b.x) * 0.5;
    lastPinchMidY = (a.y + b.y) * 0.5;
  }
});

window.addEventListener('pointermove', e => {
  if (pointers.has(e.pointerId)) {
    pointers.set(e.pointerId, { x: e.clientX, y: e.clientY, type: e.pointerType });
  }

  if (e.pointerType === 'mouse') {
    if (mouseDragging) {
      const mx = e.clientX - lastMouseX;
      const my = e.clientY - lastMouseY;
      lastMouseX = e.clientX;
      lastMouseY = e.clientY;
      targetAzimuth -= mx * 0.0075;
      targetElevation = clamp(targetElevation + my * 0.006, 0.04, 1.32);
    } else {
      dx = e.clientX - innerWidth / 2;
      dy = e.clientY - innerHeight / 2;
      vectorRadius = Math.min(innerWidth, innerHeight) * 0.47;
    }
    return;
  }

  if (pointers.size === 1 && joyActive) {
    dx = e.clientX - touchOriginX;
    dy = e.clientY - touchOriginY;
    vectorRadius = JOY_RADIUS;
    updateJoy(dx, dy);
  } else if (pointers.size >= 2) {
    const [a, b] = [...pointers.values()];
    const dist = Math.hypot(b.x - a.x, b.y - a.y);
    const midX = (a.x + b.x) * 0.5;
    const midY = (a.y + b.y) * 0.5;
    if (lastPinchDist > 10) {
      targetZoom = clamp(targetZoom * (dist / lastPinchDist), 0.5, 3.0);
    }
    targetAzimuth -= (midX - lastPinchMidX) * 0.008;
    targetElevation = clamp(targetElevation + (midY - lastPinchMidY) * 0.006, 0.04, 1.32);
    lastPinchDist = dist;
    lastPinchMidX = midX;
    lastPinchMidY = midY;
  }
});

function releasePointer(e) {
  pointers.delete(e.pointerId);
  if (e.pointerType === 'mouse') {
    mouseDragging = false;
  } else if (pointers.size === 0) {
    resetVector();
  } else if (pointers.size === 1) {
    lastPinchDist = 0;
  }
}

window.addEventListener('pointerup', releasePointer);
window.addEventListener('pointercancel', releasePointer);
window.addEventListener('blur', () => { pointers.clear(); mouseDragging = false; resetVector(); });
document.documentElement.addEventListener('pointerleave', e => {
  if (e.pointerType === 'mouse' && !mouseDragging) resetVector();
});
document.addEventListener('visibilitychange', () => { pointers.clear(); mouseDragging = false; resetVector(); });

window.addEventListener('wheel', e => {
  e.preventDefault();
  const factor = Math.exp(-e.deltaY * 0.0012);
  targetZoom = clamp(targetZoom * factor, 0.5, 3.0);
}, { passive: false });

window.addEventListener('dblclick', resetCamera);
window.addEventListener('contextmenu', e => e.preventDefault());

function makeCircleLine(radius, segments, color, opacity, dashed = false) {
  const pts = [];
  for (let i = 0; i <= segments; i++) {
    const a = (i / segments) * Math.PI * 2;
    pts.push(new T.Vector3(Math.cos(a) * radius, 0, Math.sin(a) * radius));
  }
  const geo = new T.BufferGeometry().setFromPoints(pts);
  const mat = dashed
    ? new T.LineDashedMaterial({ color, transparent: true, opacity, dashSize: 7, gapSize: 6, depthWrite: false })
    : new T.LineBasicMaterial({ color, transparent: true, opacity, depthWrite: false });
  const line = new T.Line(geo, mat);
  if (dashed) line.computeLineDistances();
  return line;
}

async function main() {
  const canvas = document.getElementById('view');
  const renderer = new T.WebGLRenderer({ canvas, alpha: false, antialias: true });
  renderer.setClearColor(0xf3f4f7, 1);

  const scene = new T.Scene();
  const camera = new T.OrthographicCamera(-1, 1, 1, -1, 1, 4000);

  const offset = new T.Vector2();
  const floor = new T.Mesh(
    new T.PlaneGeometry(3600, 3600),
    new T.ShaderMaterial({
      transparent: true,
      depthWrite: false,
      side: T.DoubleSide,
      uniforms: { offset: { value: offset } },
      vertexShader: `
        varying vec3 wp;
        void main() {
          vec4 w = modelMatrix * vec4(position, 1.);
          wp = w.xyz;
          gl_Position = projectionMatrix * viewMatrix * w;
        }`,
      fragmentShader: `
        varying vec3 wp;
        uniform vec2 offset;
        void main() {
          vec2 uv = wp.xz / 72. + offset;
          vec2 fw = max(fwidth(uv), vec2(.00001));
          vec2 g = abs(fract(uv - .5) - .5) / fw;
          float minor = 1. - smoothstep(.35, 1.35, min(g.x, g.y));
          vec2 uvM = uv * .25;
          vec2 gM = abs(fract(uvM - .5) - .5) / max(fwidth(uvM), vec2(.00001));
          float major = 1. - smoothstep(.35, 1.35, min(gM.x, gM.y));
          float dist = length(wp.xz);
          float fade = 1. - smoothstep(420., 1350., dist);
          float a = max(minor * .11, major * .22) * fade;
          if (a < .002) discard;
          gl_FragColor = vec4(.10, .12, .22, a);
        }`
    })
  );
  floor.rotation.x = -Math.PI / 2;
  floor.position.y = -0.2;
  floor.renderOrder = -10;
  scene.add(floor);

  const shadow = new T.Mesh(
    new T.CircleGeometry(84, 64),
    new T.ShaderMaterial({
      transparent: true,
      depthWrite: false,
      vertexShader: 'varying vec2 v; void main(){ v = position.xy / 84.; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
      fragmentShader: 'varying vec2 v; void main(){ gl_FragColor = vec4(.10, .12, .22, .12 * (1. - smoothstep(.35, 1., length(v)))); }'
    })
  );
  shadow.rotation.x = -Math.PI / 2;
  shadow.position.y = 0.1;
  scene.add(shadow);

  const reticle = new T.Group();
  reticle.position.y = 0.6;
  reticle.add(makeCircleLine(34, 48, 0x191c3b, 0.16, true));
  reticle.add(makeCircleLine(105, 72, 0x191c3b, 0.18, false));
  reticle.add(makeCircleLine(178, 96, 0x191c3b, 0.14, true));

  const tickPts = [];
  for (let i = 0; i < 4; i++) {
    const a = (i * Math.PI) / 2;
    const c = Math.cos(a), s = Math.sin(a);
    tickPts.push(new T.Vector3(c * 170, 0, s * 170), new T.Vector3(c * 190, 0, s * 190));
  }
  reticle.add(new T.LineSegments(
    new T.BufferGeometry().setFromPoints(tickPts),
    new T.LineBasicMaterial({ color: 0x191c3b, transparent: true, opacity: 0.28, depthWrite: false })
  ));
  scene.add(reticle);

  const vecGroup = new T.Group();
  vecGroup.position.y = 1.2;
  const rayGeo = new T.BufferGeometry().setFromPoints([new T.Vector3(0, 0, 0), new T.Vector3(0, 0, 1)]);
  const rayMat = new T.LineBasicMaterial({ color: 0x2658d4, transparent: true, opacity: 0.0, depthWrite: false });
  const rayLine = new T.Line(rayGeo, rayMat);
  vecGroup.add(rayLine);

  const arrowGeo = new T.BufferGeometry().setFromPoints([
    new T.Vector3(-9, 0, -14),
    new T.Vector3(0, 0, 0),
    new T.Vector3(9, 0, -14)
  ]);
  const arrowMat = new T.LineBasicMaterial({ color: 0x2658d4, transparent: true, opacity: 0.0, depthWrite: false });
  const arrowHead = new T.Line(arrowGeo, arrowMat);
  vecGroup.add(arrowHead);

  const tipRing = makeCircleLine(8, 24, 0x2658d4, 0.0, false);
  vecGroup.add(tipRing);
  scene.add(vecGroup);

  const loaderWire = new T.LineSegments(
    new T.WireframeGeometry(new T.IcosahedronGeometry(62, 1)),
    new T.LineBasicMaterial({ color: 0x191c3b, transparent: true, opacity: 0.25 })
  );
  loaderWire.position.set(0, TARGET_Y, 0);
  scene.add(loaderWire);

  function updateCamera() {
    const h = Math.max(460, innerHeight < 620 ? 490 : 0, (innerHeight / innerWidth) * 280);
    const w = (h * innerWidth) / innerHeight;
    Object.assign(camera, { left: -w / 2, right: w / 2, top: h / 2, bottom: -h / 2, zoom });
    camera.updateProjectionMatrix();

    const horiz = CAM_DIST * Math.cos(elevation);
    camera.position.set(
      Math.sin(azimuth) * horiz,
      TARGET_Y + Math.sin(elevation) * CAM_DIST,
      Math.cos(azimuth) * horiz
    );
    camera.lookAt(0, TARGET_Y, 0);
  }

  function resize() {
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    renderer.setSize(innerWidth, innerHeight, false);
    updateCamera();
  }
  window.addEventListener('resize', resize);
  resize();

  let loading = true;
  renderer.setAnimationLoop(now => {
    if (!loading) return;
    loaderWire.rotation.y = now * 0.0012;
    loaderWire.rotation.x = now * 0.0007;
    renderer.render(scene, camera);
  });

  const loader = new GLTFLoader();
  const draco = new DRACOLoader();
  draco.setDecoderPath('./vendor/draco/');
  loader.setDRACOLoader(draco);
  const gltf = await loader.loadAsync('./deepseek-locomotion.glb?v=clean');
  draco.dispose();

  loading = false;
  scene.remove(loaderWire);
  loaderWire.geometry.dispose();
  loaderWire.material.dispose();

  const model = gltf.scene;
  scene.add(model);

  const lids = await gltf.parser.loadImageSource(gltf.parser.json.extras.lids, gltf.parser.textureLoader);
  lids.colorSpace = T.SRGBColorSpace;
  lids.flipY = false;

  const blink = model.getObjectByName('Blink');
  let headBone = null;
  model.traverse(o => { if (o.isBone && o.name === 'Head') headBone = o; });
  const amount = { value: 0 };
  const gaze = { value: new T.Vector2(0, 0) };

  model.traverse(o => {
    if (!o.isMesh) return;
    const m = o.material, name = m.name;
    m.side = T.FrontSide;
    if (name === '191c3b') return;
    m.customProgramCacheKey = () => name;
    m.onBeforeCompile = shader => {
      if (name === 'face') {
        Object.assign(shader.uniforms, { lids: { value: lids }, blink: amount, gaze });
        shader.fragmentShader = 'uniform sampler2D lids; uniform float blink; uniform vec2 gaze;\n' + shader.fragmentShader.replace(
          '#include <map_fragment>',
          `vec2 fuv = vMapUv;
          vec4 baseCol = texture2D(map, fuv);
          float ax = abs(fuv.x - 0.5);
          float inEyeX = step(0.103, ax) * step(ax, 0.345);
          float inEyeY = step(0.478, fuv.y) * step(fuv.y, 0.719);
          float inEye = inEyeX * inEyeY;
          if (inEye > 0.5 && blink < 0.99) {
            float topMask = smoothstep(0.476, 0.502, fuv.y);
            float sideMask = smoothstep(0.350, 0.328, ax) * smoothstep(0.098, 0.120, ax);
            float botMask = smoothstep(0.724, 0.704, fuv.y);
            float mask = topMask * sideMask * botMask;
            vec2 off = gaze * vec2(0.025, 0.018) * mask;
            vec2 suv = fuv - off;
            float sx = clamp(abs(suv.x - 0.5), 0.110, 0.338);
            suv.x = 0.5 + sign(suv.x - 0.5) * sx;
            suv.y = clamp(suv.y, 0.484, 0.714);
            vec4 eyeCol = texture2D(map, suv);
            baseCol = mix(baseCol, eyeCol, mask);
          }
          diffuseColor *= mix(baseCol, texture2D(lids, fuv), blink);`
        );
        return;
      }
      const hair = ['wave', 'lock'].includes(name);
      const tint = ['fff1e8', 'fffaff', 'bib', 'lace'].includes(name) ? 'vec3(.86,.78,.89)' : 'vec3(.64,.66,.84)';
      shader.vertexShader = 'varying vec3 toonNormal;\n' + shader.vertexShader.replace(
        '#include <defaultnormal_vertex>',
        '#include <defaultnormal_vertex>\n toonNormal=transformedNormal;'
      );
      shader.fragmentShader = 'varying vec3 toonNormal;\n' + shader.fragmentShader.replace(
        '#include <map_fragment>',
        `#include <map_fragment>
        float lightAmount=dot(normalize(toonNormal),vec3(-.38,.81,.44));
        diffuseColor.rgb*=mix(${tint},vec3(1.),${hair ? 'smoothstep(-.65,.5,lightAmount)' : 'step(.065,lightAmount)'});`
      );
    };
  });

  const mixer = new T.AnimationMixer(model);
  const [idle, walk, run] = ['Idle', 'Walk', 'Run'].map(name =>
    mixer.clipAction(T.AnimationClip.findByName(gltf.animations, name)).play()
  );

  let previous = performance.now(), strength = 0, phase = 0, yaw = 0, target = 0;
  let gazeX = 0, gazeY = 0, headYaw = 0, headPitch = 0;

  function frame(now) {
    const dt = Math.min(0.25, (now - previous) / 1000);
    previous = now;

    const camEase = 1 - Math.exp(-12 * dt);
    azimuth += (targetAzimuth - azimuth) * camEase;
    elevation += (targetElevation - elevation) * camEase;
    zoom += (targetZoom - zoom) * camEase;
    updateCamera();

    const r = Math.hypot(dx, dy);
    const radius = joyActive ? JOY_RADIUS : Math.min(innerWidth, innerHeight) * 0.47;
    const dead = joyActive ? 0.16 : 0.10;
    const input = clamp((r / radius - dead) / (1 - dead), 0, 1);
    if (input > 0) target = azimuth + Math.atan2(dx, dy);

    strength += (input - strength) * (1 - Math.exp(-10 * dt));
    if (strength < 0.002) target = azimuth;

    const gap = target - yaw;
    const turnDelta = Math.atan2(Math.sin(gap), Math.cos(gap));
    yaw += turnDelta * (1 - Math.exp(-9 * dt));
    model.rotation.y = yaw;

    const moving = smooth(strength, 0, 0.19);
    const running = smooth(strength, 0.51, 0.77);
    const rate = 0.58 + 0.83 * strength;
    const cycles = rate * T.MathUtils.lerp(1 / walk.getClip().duration, 1 / run.getClip().duration, running);
    phase = (phase + dt * cycles) % 1;

    idle.setEffectiveWeight(1 - moving);
    walk.setEffectiveWeight(moving * (1 - running));
    run.setEffectiveWeight(moving * running);
    for (const action of [walk, run]) {
      action.paused = true;
      action.time = phase * action.getClip().duration;
    }

    mixer.update(dt);

    const gazeScaleX = joyActive ? JOY_RADIUS : Math.max(1, innerWidth * 0.42);
    const gazeScaleY = joyActive ? JOY_RADIUS : Math.max(1, innerHeight * 0.42);
    const nx = clamp(dx / gazeScaleX, -1, 1);
    const ny = clamp(dy / gazeScaleY, -1, 1);
    const hasPointer = (dx !== 0 || dy !== 0);
    const idleLookX = hasPointer ? nx : 0;
    const idleLookY = hasPointer ? ny : 0;
    const moveLeadX = clamp(turnDelta * 0.9, -0.75, 0.75);
    const moveLeadY = clamp(ny * 0.35, -0.4, 0.4);

    const tgtGazeX = T.MathUtils.lerp(idleLookX, moveLeadX, moving);
    const tgtGazeY = T.MathUtils.lerp(idleLookY, moveLeadY, moving);
    const gazeEase = 1 - Math.exp(-14 * dt);
    gazeX += (tgtGazeX - gazeX) * gazeEase;
    gazeY += (tgtGazeY - gazeY) * gazeEase;
    gaze.value.set(gazeX, gazeY);

    const tgtHeadYaw = T.MathUtils.lerp(idleLookX * 0.34, moveLeadX * 0.28, moving);
    const tgtHeadPitch = T.MathUtils.lerp(idleLookY * 0.18, moveLeadY * 0.12, moving);
    const headEase = 1 - Math.exp(-8 * dt);
    headYaw += (tgtHeadYaw - headYaw) * headEase;
    headPitch += (tgtHeadPitch - headPitch) * headEase;
    if (headBone) {
      headBone.rotation.y += headYaw;
      headBone.rotation.x += headPitch;
    }

    amount.value = clamp(blink.position.x, 0, 1);

    const distance = (dt * cycles * moving * (68 + 72 * running)) / 72;
    offset.x += distance * Math.sin(yaw);
    offset.y += distance * Math.cos(yaw);

    const len = 34 + strength * 144;
    const vis = smooth(strength, 0.01, 0.12);
    vecGroup.rotation.y = yaw;
    rayLine.scale.set(1, 1, len);
    arrowHead.position.set(0, 0, len);
    tipRing.position.set(0, 0, len);
    tipRing.scale.setScalar(0.85 + 0.45 * running);
    rayMat.opacity = 0.55 * vis;
    arrowMat.opacity = 0.75 * vis;
    tipRing.material.opacity = 0.45 * vis;

    renderer.render(scene, camera);
  }

  renderer.setAnimationLoop(frame);
}

main().catch(console.error);
