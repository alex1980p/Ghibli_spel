#!/bin/bash
# Bygger om byns bilder. En rendering i taget (tre samtidigt tar slut på grafikminnet).
#   blender/byn/bygg_byn.sh              allt (ca 5 min)
#   blender/byn/bygg_byn.sh hus affar    bara vissa
cd "$(dirname "$0")" || exit 1
B=/Applications/Blender.app/Contents/MacOS/Blender; UT=../../assets/sprites/byn; T=${TMPDIR:-/tmp}/byn; mkdir -p "$T" "$UT" "${K1:=../../assets/sprites/kap1}"
# Kapitel 1 (sommardag) hamnar i assets/sprites/kap1, byn i assets/sprites/byn.
SOMMAR="himmel_dag berg skogsrand risfalt risnara landsvag busskur skola gungor automat trad lonn rodlonn buske_a buske_b buske_c buske_d tegelstapel tegelugn flakbil brunn stockar vagstand klippa torii helgedom"
[ $# -eq 0 ] && set -- $SOMMAR himmel grand tradgard bytak hus hus_b hus_tva affar kura mur hack tunnor kaki port port_hog tehus badhus bondgard staket karra vedtrave tall blombuske blomhylla stenlykta
for n in "$@"; do
  case $n in
    himmel_dag) python3 himmel_dag.py "$K1" himmel;;
    himmel) python3 himmel.py "$UT";;
    grand|tradgard|bytak|berg|skogsrand|risfalt|risnara|landsvag) case " $SOMMAR " in *" $n "*) U=$K1;; *) U=$UT;; esac
      $B -b --factory-startup -P lager.py -- "$T" "$n" 2>&1 | grep -E "KLAR|Error" | cut -c1-160; python3 akvarell.py --lager "$T" "$U" "$n";;
    *) case " $SOMMAR " in *" $n "*) U=$K1;; *) U=$UT;; esac
      $B -b --factory-startup -P bygg.py -- "$T" "$n" 2>&1 | grep -E "KLAR|Error" | cut -c1-160; python3 akvarell.py "$T" "$U" "$n";;
  esac
done
