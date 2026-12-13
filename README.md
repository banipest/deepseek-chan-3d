# DeepSeek-chan 3D Motion Playground

[English](README.md) | [한국어](README.ko.md) | [日本語](README.ja.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md)

**Live Demo:** https://banipest.github.io/deepseek-chan-3d/  
**Making-of Write-up:** [MAKING_OF.md](MAKING_OF.md) · [Blog (EN)](https://banipest.com/posts/deepseek-chan-3d/en/)

<p align="center">
  <a href="https://banipest.github.io/deepseek-chan-3d/">
    <img src="assets/hero.webp" alt="DeepSeek-chan 3D Motion Demo" width="520" />
  </a>
</p>

A 100% code-generated 3D anime chibi character (**DeepSeek-chan**) built procedurally with Blender Python (`bpy`) and Three.js as a **3D modeling capability test for the newly released GPT-6.3 Astra**, featuring an interactive vector-driven in-place locomotion prototype.

## Highlights

- **100% Procedural 3D Modeling (`bpy`)**: Sculpted and iteratively refined from a 3-view character turnaround using Blender Python — cel-shaded toon materials, dark-navy inverted-hull 2D outlines, multi-layered tapered hair, ruffled maid headdress, whale ears & tail, and cool half-lidded *jitome* eyes.
- **Seamless In-Place Locomotion (`Idle` / `Walk` / `Run`)**: 16-bone rig with smooth phase-synchronized gait blending, secondary follow-through on hair, skirt, and tail, plus periodic eye blinking.
- **Minimal Wireframe Prototype Viewer (Three.js)**:
  - Character stays centered in place while rotating toward the screen-center-to-pointer vector.
  - Vector magnitude smoothly transitions between **Idle → Walk → Run** and scales playback speed.
  - **Automatic Gaze & Head Look-At**: Eyes (via shader UV shift) and head bone naturally follow the cursor/touch while idle and subtly lead turns while moving.
  - **True 3D Orbit & Zoom**: World-space scrolling wireframe grid, concentric ground reticle, live 3D vector arrow, and smooth camera orbit/zoom.
- **Self-Contained & Lightweight**: Draco-compressed GLB with vendored Three.js & Draco WASM decoder (zero external CDN dependencies).

## Controls

| Platform | Action | Control |
|---|---|---|
| **Desktop** | Walk / Run & Gaze | Move mouse cursor (distance from center = speed) |
| **Desktop** | Orbit Camera | Left or right mouse drag |
| **Desktop** | Zoom In / Out | Mouse wheel |
| **Desktop** | Reset Camera | Double-click |
| **Mobile** | Walk / Run & Gaze | 1-finger floating virtual joystick (touch & slide anywhere) |
| **Mobile** | Zoom & Orbit | 2-finger pinch & drag |
| **Mobile** | Reset Camera | Double-tap |

## Run Locally

```bash
python3 -m http.server 8000 --directory docs
```

Then open `http://127.0.0.1:8000/` in your browser.

## Repository Structure

```text
├── docs/                        # Static GitHub Pages web app
│   ├── index.html
│   ├── style.css
│   ├── app.js
│   ├── deepseek-locomotion.glb  # Draco-compressed 3D model + Idle/Walk/Run
│   └── vendor/                  # Vendored Three.js + GLTFLoader + DRACOLoader
├── scripts/                     # Blender Python (bpy) modeling & rigging scripts
├── README.md                    # English
├── README.ko.md                 # 한국어
├── README.ja.md                 # 日本語
├── README.zh-CN.md              # 简体中文
├── README.zh-TW.md              # 繁體中文
└── LICENSE
```

## License

Code and 3D assets generated in this repository are released under the [MIT License](LICENSE). Third-party libraries under `docs/vendor/` retain their respective licenses (Three.js MIT, Draco Apache-2.0).
