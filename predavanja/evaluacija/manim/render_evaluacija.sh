#!/bin/bash
# Pravi animacije i slike za predavanje o evaluaciji na srpskom i engleskom (sufiksi -sr / -en).
# Pokretanje iz ovog foldera: bash render_evaluacija.sh
set -e
mkdir -p ../anim ../slike
anim () {  # scena, ime izlaza, jezik
  AMS_LANG=$3 manim -r 1920,1080 --frame_rate 30 --disable_caching animacije.py "$1" >/dev/null
  ffmpeg -y -loglevel error -i "media/videos/animacije/1080p30/$1.mp4" -c:v libx264 -preset veryfast -crf 23 -an -pix_fmt yuv420p -movflags +faststart "../anim/$2-$3.mp4"
  ffmpeg -y -loglevel error -sseof -0.1 -i "../anim/$2-$3.mp4" -frames:v 1 -q:v 3 "../anim/$2-$3.jpg"
  echo "ok $2-$3"
}
slika () {  # scena, širina, visina, ime izlaza, jezik
  AMS_LANG=$5 manim -s -qh -r "$2,$3" --disable_caching slike.py "$1" >/dev/null
  f=$(ls -t media/images/slike/$1*.png | head -1)
  cp "$f" "../slike/$4-$5.png"
  echo "ok $4-$5"
}
for j in ${JEZICI:-sr en}; do
  anim PragROC prag-roc $j
  anim DiceIoU dice-iou $j
  anim BootstrapInterval bootstrap $j
  anim SkriningPPV skrining-ppv $j
  anim CurenjePodataka curenje-podataka $j
  anim Kalibracija kalibracija $j
  anim PomakDomena pomak-domena $j
  slika VrsteUcenja 1920 760 vrste-ucenja $j
  slika VrsteRegresije 1920 640 vrste-regresije $j
  slika DiskriminativniGenerativni 1920 820 diskriminativni-generativni $j
  slika Pristrasnost 1920 760 pristrasnost $j
  slika PodelaTreningTest 1920 820 podela-trening-test $j
  slika DobarKlasifikator 1920 720 dobar-klasifikator $j
  slika MatricaTacke 1920 900 matrica-tacke $j
  slika Nebalansirane 1920 820 nebalansirane $j
  slika Rastojanja 1920 620 rastojanja $j
  slika PRKriva 1600 1080 pr-kriva $j
  slika TokEvaluacije 1920 560 tok-evaluacije $j
done
