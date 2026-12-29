#!/bin/bash
# Pravi statične slike za predavanje. Pokretanje iz ovog foldera: bash render_slike.sh
set -e
render () {  # scena, širina, visina, ime izlaza
  manim -s -qh -r "$2,$3" --disable_caching slike.py "$1" >/dev/null
  f=$(ls -t media/images/slike/$1*.png | head -1)
  cp "$f" "../slike/$4.png"
  echo "ok $4"
}
mkdir -p ../slike
render VrsteUcenja 1920 760 vrste-ucenja
render VrsteRegresije 1920 640 vrste-regresije
render DiskriminativniGenerativni 1920 820 diskriminativni-generativni
render Pristrasnost 1920 760 pristrasnost
render PodelaTreningTest 1920 820 podela-trening-test
render DobarKlasifikator 1920 720 dobar-klasifikator
render MatricaTacke 1920 900 matrica-tacke
render Nebalansirane 1920 820 nebalansirane
render Rastojanja 1920 620 rastojanja
render PRKriva 1600 1080 pr-kriva
render TokEvaluacije 1920 560 tok-evaluacije
