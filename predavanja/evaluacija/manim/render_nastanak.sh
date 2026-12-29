#!/bin/bash
# Pravi animacije i slike za predavanje M1-1 „Kako nastaje medicinska slika“, na srpskom i engleskom.
# Pokretanje iz ovog foldera: bash render_nastanak.sh            (sve)
#                             bash render_nastanak.sh Prozorovanje (samo jedna scena)
set -e
OUT=../../nastanak-slike
mkdir -p $OUT/anim $OUT/slike
SAMO="$1"
video () {  # scena, ime izlaza
  [ -n "$SAMO" ] && [ "$SAMO" != "$1" ] && return
  for J in sr en; do
    AMS_LANG=$J manim -qh --frame_rate 30 --disable_caching nastanak.py "$1" >/dev/null
    src=media/videos/nastanak/1080p30/$1.mp4
    ffmpeg -v error -y -i "$src" -c:v libx264 -preset veryfast -crf 23 -pix_fmt yuv420p -movflags +faststart -an "$OUT/anim/$2-$J.mp4"
    ffmpeg -v error -y -sseof -0.2 -i "$OUT/anim/$2-$J.mp4" -frames:v 1 -q:v 3 "$OUT/anim/$2-$J.jpg"
    echo "ok video $2-$J"
  done
}
slika () {  # scena, širina, visina, ime izlaza
  [ -n "$SAMO" ] && [ "$SAMO" != "$1" ] && return
  for J in sr en; do
    AMS_LANG=$J manim -s -qh -r "$2,$3" --disable_caching nastanak.py "$1" >/dev/null
    f=$(ls -t media/images/nastanak/$1*.png | head -1)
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
slika RadniProces 1920 1080 radni-proces
slika LanacNastanka 1920 1080 lanac-nastanka
slika RendgenProjekcija 1920 1080 rendgen-projekcija
slika AtenuacijaEnergija 1920 1080 atenuacija-energija
slika CTRekonstrukcija 1920 1080 ct-rekonstrukcija
slika HUSkala 1920 1080 hu-skala
slika Prozorovanje 1920 1080 prozorovanje
slika WSIPiramida 1920 1080 wsi-piramida
video CTPovratnaProjekcija ct-povratna-projekcija
video ProzorovanjeAnim prozorovanje
