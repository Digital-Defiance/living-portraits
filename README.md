# Mona Lisa, walking

Lisa Gherardini as a living, controllable 3D character in a Renaissance valley, in plain Three.js. No build step.

```sh
python3 -m http.server 8000   # then open http://localhost:8000
```

It also runs as is on GitHub Pages (serve from the repository root). Three.js 0.180.0 loads from jsDelivr.

## Controls

| | Touch | Keyboard and mouse |
|---|---|---|
| Walk | Left thumb stick, push fully to hurry | WASD or arrows, Shift to hurry |
| Look, zoom | Drag, pinch | Drag, scroll |
| Portrait | Portrait button, then the slider | P |
| Smile, curtsy, hour | Buttons | E, C, T |

## What is where

- `lisa.js`: loads the model; skin, hair and eye shading; walk cycle with leg and arm IK; gaze, blinks and breathing; cloth-simulated skirt.
- `world.js`: terrain, river, bridge, village, trees, grass, sky, haze and light, all generated in code.
- `main.js`: camera, input, collisions, portrait comparison, automatic resolution scaling.
- `model/lisa.glb`: 1.60 m tall, skinned, morph targets `blink`, `smile`, `browUp`, `speak`. Opens in Blender or any glTF viewer; there the skirt is skinned to the legs rather than simulated.
- `tools/`: the pipeline that makes the GLB. Run `tools/build.sh`.

## How her face was made

1. MediaPipe finds 478 landmarks on the painting and on a neutral MakeHuman head.
2. A bounded least-squares solve recovers the painting's camera pose and the face-shape weights that reproduce it.
3. The painting is cleaned of cracks, varnish and painted light, then projected onto the mesh. The hidden cheek is mirrored from the visible one.

A single three-quarter view cannot fix depth, so her profile, the back of her head and everything below the frame are informed guesses.

## Sources

- Painting: Leonardo da Vinci, C2RMF scan via Wikimedia Commons, public domain.
- Base body, face targets, skeleton and weights: [MakeHuman](https://github.com/makehumancommunity/makehuman) assets, CC0.
- Ground, stone, plaster and roof textures: [Poly Haven](https://polyhaven.com), CC0.
- Landmark detection (build time only): Google MediaPipe Face Landmarker, Apache 2.0.
