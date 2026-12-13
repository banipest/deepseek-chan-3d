# Making-of: Sculpting DeepSeek-chan 100% in Blender Python (`bpy`)

This note summarizes the iterative workflow used to build `deepseek-locomotion.glb` purely via code (GPT-6.3 Astra writing Blender `bpy` scripts, with Gemini reviewing renders each round — zero manual vertex editing).

Full illustrated write-up with intermediate failure renders, A/B sheets, and commentary:
- **English:** https://banipest.com/posts/deepseek-chan-3d/en/
- **한국어:** https://banipest.com/posts/deepseek-chan-3d/
- **简体中文:** https://banipest.com/posts/deepseek-chan-3d/zh/
- **日本語:** https://banipest.com/posts/deepseek-chan-3d/ja/

## Iterative Modeling Loop

1. **v1 (Baseline from 3-view sheet)**: Generated the initial procedural rig and mesh directly from a 3-view character sheet. Resulted in clay-like shading, bead-like frills, and overly round doll eyes.
2. **v2 (NPR Cel Shading + Outlines)**: Replaced default shaders with 2-step cel shading, dark-navy inverted-hull outlines, and 2D UV textures (apron whale logo, eyes). Side-by-side comparison still exposed a helmet-like back head, floating temple ribbons, and a stiff conical skirt.
3. **v3 (Silhouette IoU-Driven Refinement, ~10 iterations)**: Temporarily stripped out animation to focus exclusively on matching the 3-view turnaround. Every iteration produced a 1:1 coordinate-aligned semi-transparent overlay against the reference sheet plus per-view silhouette IoU scores, pushing match rates to **Front 91.08% / Side 93.77% / Back 87.92%**.
4. **5-View Expansion & Eye Overlay Pass**: Orbiting the head from 0° to 90° revealed missing intermediate curvature (wide cheek gap in front, pointy nose in 45°–90° profiles). Expanded the 3-view reference into 5-view turnarounds (A/B tested GPT Image Gen vs. Nano Banana; adopted GPT Image Gen for its cleaner 45° turn), then aligned iris scale, lash placement, and cheek silhouette using 3-row semi-transparent eye overlays across 0°/45°/90°.
5. **5 Expressions & Web Viewer**: Generated a 5-expression 2D reference sheet (`happy`, `shy`, `pout`, `cry`, `shock`) and implemented them as texture + procedural bone/sparkle poses triggered via a double-click/double-tap wireframe emote wheel in Three.js. Stripped decorative UI down to a wireframe prototype viewport with a mobile floating virtual joystick, Draco compression (~3 MB GLB), a wireframe loading progress ring, and multi-CDN fallback (`JSDMirror` / GitHub Pages / `jsDelivr`).
