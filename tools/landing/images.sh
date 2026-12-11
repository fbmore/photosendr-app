#!/bin/zsh
# Web copies of the December 2026 App Store custom page screenshots, one set
# per site language: media/lp/<lang>/<name>.webp, 560 px wide.
# Source: PhotoSendrv2/AppStoreScreenshots/CPP-dec-2026 (iPhone 6.9").
set -e
SRC=${1:-/Users/fbmore/Developer/PhotoSendrv2/AppStoreScreenshots/CPP-dec-2026}
OUT=$(cd "$(dirname $0)/../.." && pwd)/media/lp
typeset -A DIR; DIR=(en "" it it/ fr fr-FR/ de de-DE/ es es-ES/ pt-BR pt-BR/)
typeset -A MAP; MAP=(
  cards-1 digital-cards/01-mycard cards-2 digital-cards/02-card cards-3 digital-cards/03-mycard-front
  cards-4 digital-cards/04-send-people cards-5 digital-cards/05-mycard-back
  cards-print print-at-home/03-home-print cards-people print-at-home/04-people
  frame-1 frame/01-frame frame-2 frame/02-grid frame-3 frame/03-frame-mode frame-4 frame/04-frame-link frame-5 frame/05-share
  sharing-1 sharing/01-grid sharing-2 sharing/02-share sharing-3 sharing/03-grid-construction sharing-4 sharing/04-gallery-live sharing-5 sharing/05-links
  gallery-1 gallery/01-grid-family gallery-2 gallery/02-gallery-live gallery-3 gallery/03-sets gallery-4 gallery/04-frame gallery-5 gallery/05-people)
for lang in ${(k)DIR}; do
  mkdir -p $OUT/$lang
  for name in ${(k)MAP}; do
    page=${MAP[$name]%%/*}; file=${MAP[$name]#*/}
    cwebp -quiet -q 80 -resize 560 0 "$SRC/${DIR[$lang]}$page/6.9/$file.png" -o "$OUT/$lang/$name.webp"
  done
done
du -sh $OUT; ls $OUT/* | head -3
