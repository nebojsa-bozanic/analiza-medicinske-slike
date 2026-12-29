#!/bin/bash
# Pravi animacije i slike za predavanje M1-2 „Šta slika nosi sa sobom: šum, obrada i geometrija“, na srpskom i engleskom.
# Pokretanje iz ovog foldera: bash render_geometrija.sh            (sve)
#                             bash render_geometrija.sh SumDoza (samo jedna scena)
set -e
OUT=../../sum-geometrija
mkdir -p $OUT/anim $OUT/slike
SAMO="$1"
video () {  # scena, ime izlaza
  [ -n "$SAMO" ] && [ "$SAMO" != "$1" ] && return
  for J in sr en; do
    AMS_LANG=$J manim -qh --frame_rate 30 --disable_caching geometrija.py "$1" >/dev/null
    src=media/videos/geometrija/1080p30/$1.mp4
    ffmpeg -v error -y -i "$src" -c:v libx264 -preset veryfast -crf 23 -pix_fmt yuv420p -movflags +faststart -an "$OUT/anim/$2-$J.mp4"
    ffmpeg -v error -y -sseof -0.2 -i "$OUT/anim/$2-$J.mp4" -frames:v 1 -q:v 3 "$OUT/anim/$2-$J.jpg"
    echo "ok video $2-$J"
  done
}
slika () {  # scena, širina, visina, ime izlaza
  [ -n "$SAMO" ] && [ "$SAMO" != "$1" ] && return
  for J in sr en; do
    AMS_LANG=$J manim -s -qh -r "$2,$3" --disable_caching geometrija.py "$1" >/dev/null
    f=$(ls -t media/images/geometrija/$1*.png | head -1)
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
slika SumDoza 1920 1080 sum-doza
slika SumModel 1920 1080 sum-model
slika LanacObrade 1920 1080 lanac-obrade
slika SumNaPravomMestu 1920 1080 sum-na-pravom-mestu
slika Anizotropija 1920 1080 anizotropija
slika InterpolacijaMaske 1920 1080 interpolacija-maske
slika KoordinatniSistemi 1920 1080 koordinatni-sistemi
video DozaAnim doza
video AnizotropijaAnim anizotropija
