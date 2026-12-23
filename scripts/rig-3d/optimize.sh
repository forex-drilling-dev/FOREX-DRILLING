#!/bin/sh
# Compresse le GLB brut de build.py pour le web : un seul fichier, textures WebP, géométrie
# Draco. Draco garde les nœuds intacts (la quantification seule déplacerait les pivots) et
# son décodeur JavaScript passe la CSP du site, contrairement à meshopt (WebAssembly).
# usage : ./optimize.sh brut.glb ../../public/models/lx6.glb
set -e
G="pnpm dlx @gltf-transform/cli@4.5.1"
T=$(mktemp -d)
$G resize "$1" "$T/a.glb" --pattern "sol_{normal,orm}" --width 1024 --height 1024
$G optimize "$T/a.glb" "$T/b.glb" --compress false --texture-compress webp --texture-size 2048 \
  --flatten false --join false --instance false --palette false --simplify false --prune-attributes false
$G draco "$T/b.glb" "$2" --quantize-position 14 --quantize-normal 10 --quantize-texcoord 14 --quantize-color 8
rm -r "$T"
python3 "$(dirname "$0")/check.py" "$2"
