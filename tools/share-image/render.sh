#!/bin/sh
# Renders share-image.html into /media/share/<lang>.jpg (1200x630, the size link
# previews expect), one per site language. The pages point og:image at them.
set -e
cd "$(dirname "$0")"
out=../../media/share; mkdir -p $out
tmp=$(mktemp -d)
for l in en it fr de es pt-br; do
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars \
    --allow-file-access-from-files --force-device-scale-factor=2 --window-size=1200,630 \
    --virtual-time-budget=3000 --screenshot="$tmp/shot.png" "file://$PWD/share-image.html#$l" >/dev/null 2>&1
  sips -z 630 1200 "$tmp/shot.png" --out "$tmp/small.png" >/dev/null
  sips -s format jpeg -s formatOptions 88 "$tmp/small.png" --out $out/$l.jpg >/dev/null
done
rm -rf "$tmp"
ls -l $out
