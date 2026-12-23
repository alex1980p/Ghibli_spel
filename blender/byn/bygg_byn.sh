#!/bin/bash
# Bygger om byns bilder. En rendering i taget (tre samtidigt tar slut på grafikminnet).
#   blender/byn/bygg_byn.sh              allt (ca 5 min)
#   blender/byn/bygg_byn.sh hus affar    bara vissa
cd "$(dirname "$0")" || exit 1
B=/Applications/Blender.app/Contents/MacOS/Blender; UT=../../assets/sprites/byn; T=${TMPDIR:-/tmp}/byn; mkdir -p "$T" "$UT"
[ $# -eq 0 ] && set -- himmel grand tradgard bytak hus hus_b hus_tva affar kura mur hack tunnor kaki port port_hog tehus badhus bondgard staket karra vedtrave tall blombuske blomhylla stenlykta
for n in "$@"; do
  case $n in
    himmel) python3 himmel.py "$UT";;
    grand|tradgard|bytak) $B -b --factory-startup -P lager.py -- "$T" "$n" 2>&1 | grep -E "KLAR|Error" | cut -c1-160; python3 akvarell.py --lager "$T" "$UT" "$n";;
    *) $B -b --factory-startup -P bygg.py -- "$T" "$n" 2>&1 | grep -E "KLAR|Error" | cut -c1-160; python3 akvarell.py "$T" "$UT" "$n";;
  esac
done
