#!/bin/bash
# render.sh page.html page.png : 1540x950 CSS px at scale 2
case "$2" in *.png) ;; *) echo "usage: render.sh page.html page.png"; exit 2;; esac
[ -f "$1" ] && [ -d "$(dirname "$2")" ] || { echo "no such page, or no folder for the picture"; exit 2; }
[ "$1" -ef "$2" ] && { echo "the page and the picture are the same file"; exit 2; }
P=$(cd "$(dirname "$1")" && pwd)/$(basename "$1"); O=$(cd "$(dirname "$2")" && pwd)/$(basename "$2"); D=$(mktemp -d)
rm -f "$O"  # a failed run must not leave an old picture that looks new
perl -e 'alarm shift; exec @ARGV' 90 "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars --no-first-run --user-data-dir="$D" --force-device-scale-factor=2 --window-size=1540,950 --virtual-time-budget=4000 --screenshot="$O" "file://$P" >/dev/null 2>&1
[ -s "$O" ] && sips -g pixelWidth -g pixelHeight "$O" | tail -2 || { echo "render failed"; exit 1; }
