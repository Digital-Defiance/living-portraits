#!/usr/bin/env bash
# Rebuilds model/lisa.glb and tex/ from public sources. Needs Python 3.13 (for the bpy wheel) and git.
#   pip install bpy mediapipe opencv-python-headless scipy numba pillow
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p build ref ../model ../tex
[ -d mh ] || git clone --depth 1 https://github.com/makehumancommunity/makehuman mh
[ -f ref/mona_full.jpg ] || curl -fsSL --retry 6 --retry-delay 10 -A "mona-lisa build script" -o ref/mona_full.jpg "https://commons.wikimedia.org/wiki/Special:FilePath/Mona_Lisa,_by_Leonardo_da_Vinci,_from_C2RMF_retouched.jpg?width=1920"
[ -f ref/face.task ] || curl -fsSL -o ref/face.task https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task
python3 src/lm.py        # 478 landmarks on the painting
python3 src/fit.py       # the same landmarks on the base mesh
python3 src/fit2.py 30   # solve camera and face shape
python3 src/bake.py      # painting to skin textures
python3 src/build.py     # hair, clothes, rig, morphs, GLB
cp build/lisa.glb ../model/lisa.glb
python3 -c "import json,os;json.dump([{'file':'model/lisa.glb','bytes':os.path.getsize('../model/lisa.glb')}],open('../model/parts.json','w'))"
[ "${1:-}" = "--textures" ] && python3 src/tex.py || true
