#!/bin/bash
# Pravi animacije i slike za predavanje o multimodalnim i generativnim modelima, na srpskom i engleskom.
# Pokretanje iz ovog foldera: bash render_pouzdanost.sh
set -e
OUT=../../multimodalni
mkdir -p $OUT/anim $OUT/slike
video () {  # fajl, scena, ime izlaza
  for J in sr en; do
    AMS_LANG=$J manim -qh --frame_rate 30 --disable_caching "$1" "$2" >/dev/null
    src=media/videos/${1%.py}/1080p30/$2.mp4
    ffmpeg -v error -y -i "$src" -c:v libx264 -preset veryfast -crf 23 -pix_fmt yuv420p -movflags +faststart -an "$OUT/anim/$3-$J.mp4"
    ffmpeg -v error -y -sseof -0.2 -i "$OUT/anim/$3-$J.mp4" -frames:v 1 -q:v 3 "$OUT/anim/$3-$J.jpg"
    echo "ok video $3-$J"
  done
}
slika () {  # scena, širina, visina, ime izlaza
  for J in sr en; do
    AMS_LANG=$J manim -s -qh -r "$2,$3" --disable_caching multimodalni.py "$1" >/dev/null
    f=$(ls -t media/images/multimodalni/$1*.png | head -1)
    python3 - "$f" "$OUT/slike/$4-$J.png" <<'PY'
import sys
from PIL import Image, ImageChops
im = Image.open(sys.argv[1]).convert("RGB")
bg = Image.new("RGB", im.size, (0x40, 0x40, 0x40))
b = ImageChops.difference(im, bg).point(lambda v: 255 if v > 12 else 0).getbbox()
p = 40
im.crop((max(0, b[0]-p), max(0, b[1]-p), min(im.width, b[2]+p), min(im.height, b[3]+p))).save(sys.argv[2])
PY
    echo "ok slika $4-$J"
  done
}
video multimodalni.py Difuzija difuzija
video multimodalni.py ZeroShotUpiti zero-shot-upiti
video multimodalni.py Memorizacija memorizacija
slika IzvestajOznake 1920 900 izvestaj-oznake
slika VLMArhitektura 1920 1000 vlm-arhitektura
slika LatentnaDifuzija 1920 1000 latentna-difuzija
slika Halucinacija 1920 1000 halucinacija
slika CurenjeSinteza 1920 1000 curenje-sinteza
