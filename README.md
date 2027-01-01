# Living Portraits

Famous portraits as living, controllable 3D people, each in a world of their own time. Plain Three.js, no build step. Live at https://gallery.digitaldefiance.org

```sh
python3 -m http.server 8000   # then open http://localhost:8000
```

GitHub Pages serves it as is from the repository root. Three.js 0.180.0 loads from jsDelivr.

## Controls

| | Touch | Keyboard and mouse |
|---|---|---|
| Walk | Left thumb stick, push fully to hurry | WASD or arrows, Shift to hurry |
| Look, zoom | Drag, pinch | Drag, scroll |
| Portrait | Portrait button, then the slider | P |
| Smile, curtsy, hour | Buttons | E, C, T |

## What is where

- `index.html`: the gallery.
- `engine/main.js`: camera, input, collisions, portrait comparison, automatic resolution scaling. A page calls `run({ World, start, port, lines })`.
- `engine/figure.js`: loads a figure; skin, hair, eye and cloth shading; walk cycle with leg and arm IK; gaze, blinks and breathing; simulated skirt.
- `engine/world.js`: sky, light, haze, materials, houses and planting, plus Lisa's valley.
- `lisa/`, `pearl/`, `vincent/`, `pareja/`, `cecilia/`, `durer/`: one folder per portrait with its page, model, painting and world.
- `tex/`: shared ground and building textures.
- `tools/`: the pipeline that makes the models. Run `tools/build.sh pearl` (or `lisa`, `vincent`, `pareja`, `cecilia`, `durer`).

## Adding someone

1. Add the painting, scale and fit settings to `tools/build.sh`.
2. Add a recipe to `tools/src/build.py`. It lists parts from `tools/src/parts/` and reuses the rig, skin, hands and eyes; clothes and hair are usually new.
3. Make a folder with a page and a world (extend `World`), and hang the painting in `index.html`.

## How a face is made

1. MediaPipe finds 478 landmarks on the painting and on a neutral MakeHuman head.
2. A bounded least-squares solve recovers the painting's camera pose and the face-shape weights that reproduce it.
3. The painting is cleaned of cracks, varnish and painted light, then projected onto the mesh. The hidden cheek is mirrored from the visible one.

Dürer painted himself twice within two years, from two sides, so his head is solved against both paintings at once. For the others, a single three-quarter view cannot fix depth, so the profile, the back of the head and everything outside the frame are informed guesses.

## Sources

- Paintings, public domain, scans via Wikimedia Commons: Leonardo da Vinci, *Mona Lisa* (C2RMF); Johannes Vermeer, *Girl with a Pearl Earring* (Mauritshuis); Vincent van Gogh, *Self-Portrait*, 1889 (Musée d’Orsay).
- Diego Velázquez, *Juan de Pareja*, 1650: The Metropolitan Museum of Art, Open Access (CC0).
- Leonardo da Vinci, *Lady with an Ermine*, about 1490: Czartoryski Collection, National Museum in Kraków.
- Albrecht Dürer, *Self-Portrait in a Fur-Collared Robe*, 1500: [Bavarian State Painting Collections, Alte Pinakothek Munich](https://www.sammlung.pinakothek.de/en/artwork/Qlx2QpQ4Xq), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). `durer/painting.jpg` (resized) and the face texture inside `durer/figure.glb` (cropped, retouched and remapped from it) are adaptations shared under the same licence.
- Albrecht Dürer, *Self-Portrait*, 1498: Museo del Prado, Madrid, public domain, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:D%C3%BCrer,_Albrecht_-_Self-Portrait_(Madrid)_-_1498.jpg). Used only for the shape of his head.
- Base body, face targets, skeleton and weights: [MakeHuman](https://github.com/makehumancommunity/makehuman) assets, CC0.
- Ground, brick, stone, plaster, wood and roof textures: [Poly Haven](https://polyhaven.com), CC0.
- Landmark detection (build time only): Google MediaPipe Face Landmarker, Apache 2.0.
