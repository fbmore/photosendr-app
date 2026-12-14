#!/bin/zsh
# webp.sh <folder of drawn cards>: web copies in media/cards/<lang>/, 760 px on the long side.
set -e
cd "$(dirname $0)/../../.."
for f in $1/*-0.jpg; do
  n=$(basename $f -0.jpg); lang=${n%%_*}; name=${n#*_}; mkdir -p media/cards/$lang
  read w h <<< $(sips -g pixelWidth -g pixelHeight $f | awk '/pixel/{printf "%s ",$2}')
  if (( w > h )); then s=(960 0); else s=(0 960); fi
  cwebp -quiet -q 80 -resize $s $f -o media/cards/$lang/${name#*-}.webp
done
