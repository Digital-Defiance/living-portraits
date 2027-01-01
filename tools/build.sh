#!/usr/bin/env bash
# Rebuilds one person from public sources:  tools/build.sh lisa | pearl | vincent | pareja | cecilia | durer
# Needs Python 3.13 (for the bpy wheel) and git.  pip install bpy mediapipe opencv-python-headless scipy numba pillow
set -euo pipefail
WHO="${1:?usage: build.sh lisa|pearl|vincent|pareja|cecilia|durer}"; export WHO; HERE="$(cd "$(dirname "$0")" && pwd)"; cd "$HERE"; mkdir -p ref work/"$WHO"/{build,ref}
U=https://commons.wikimedia.org/wiki/Special:FilePath
case "$WHO" in
  lisa)    SRC="$U/Mona_Lisa,_by_Leonardo_da_Vinci,_from_C2RMF_retouched.jpg?width=1920"; SCALE=1; REG=30;;
  pearl)   SRC="$U/Meisje_met_de_parel.jpg"; SCALE=.42; REG=90; export SKULL=70 SKIP=head-scale-horiz-decr,head-triangular,chin-jaw-drop-decr,cheek-bones-incr,l-cheek-bones-incr;;
  vincent) SRC="$U/Vincent_van_Gogh_-_Self-Portrait_-_Google_Art_Project.jpg?width=1920"; SCALE=1; REG=60; export SKULL=60;;
  pareja)  SRC="https://images.metmuseum.org/CRDImages/ep/original/DP-14286-001.jpg"; SCALE=1.6; REG=60; export SKULL=60;;
  cecilia) SRC="https://mnk.pl/wp-content/uploads/2026/03/45dda2c7ff6223406de33f557fcd4233-scaled.jpg"; SCALE=.8; REG=40; export SKULL=60;;
  durer)   SRC="https://cdn.thenetexperts.info/image/authenticated/s--HH2T-XzK--/q_80/artworks/ALBRECHT-DUERER-1471_SELBSTBILDNIS-IM-PELZROCK-537_1400482_CC-BY-SA_BSTGS.jpg"; SCALE=.8; REG=50; export SKULL=60 SECOND=s1498   # a second self-portrait, two years earlier and turned the other way, for the depth of his face
           SRC2="$U/D%C3%BCrer,_Albrecht_-_Self-Portrait_(Madrid)_-_1498.jpg?width=1280";;   # the outline is traced at this size
  *) echo "unknown person: $WHO" >&2; exit 1;;
esac
[ -d mh ] || git clone --depth 1 https://github.com/makehumancommunity/makehuman mh
[ -f "ref/$WHO.jpg" ] || curl -fsSL --retry 6 --retry-delay 20 -A "living-portraits build script (https://github.com/Digital-Defiance/living-portraits)" -o "ref/$WHO.jpg" "$SRC"
[ -z "${SECOND:-}" ] || [ -f "ref/$WHO-2.jpg" ] || curl -fsSL --retry 6 --retry-delay 20 -A "living-portraits build script (https://github.com/Digital-Defiance/living-portraits)" -o "ref/$WHO-2.jpg" "$SRC2"
if [ "$WHO" = pareja ]; then python3 -c "from PIL import Image; p='ref/pareja.jpg'; i=Image.open(p); big=i.width>1920 or i.height>2400; i.thumbnail((1920,2400), Image.LANCZOS); big and i.convert('RGB').save(p, quality=95)"; fi
[ -f ref/face.task ] || curl -fsSL -o ref/face.task https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task
cd "work/$WHO"; ln -sfn ../../src src; ln -sfn ../../mh mh; ln -sf ../../../ref/face.task ref/face.task
python3 src/prep.py "../../ref/$WHO.jpg" "$SCALE"   # landmarks on the painting
python3 src/fit.py                                  # the same landmarks on the base mesh
if [ -n "${SECOND:-}" ]; then python3 src/prep.py "../../ref/$WHO-2.jpg" 1 "$SECOND"; cp "$HERE/outlines/$WHO-${SECOND#s}.json" "ref/${SECOND}_outline.json"; fi   # the second painting: landmarks, and the traced edge of nose and far cheek
python3 src/fit2.py "$REG"                          # solve camera and face shape
python3 src/bake.py                                 # painting to skin textures
python3 src/build.py                                # hair, clothes, rig, morphs, GLB
cp build/figure.glb "$HERE/../$WHO/figure.glb"
python3 -c "import json,os,sys;p=sys.argv[1];json.dump([{'file':'figure.glb','bytes':os.path.getsize(p+'/figure.glb')}],open(p+'/parts.json','w'))" "$HERE/../$WHO"
