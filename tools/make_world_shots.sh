#!/bin/bash
# Screenshots of every world: each sector's home scene at day, dusk and night (with and
# without the scenery pack), each sector's battle backdrop by day and night, the weather
# over the sectors that change it, and every place picture. PNGs land in build/worldshots/.
#
#   bash tools/make_world_shots.sh            # everything
#   ONLY=home bash tools/make_world_shots.sh  # home | land | battle | weather | places
#
# Needs the emulator's toolchain (bash tools/docker.sh runs it in the image) and Pillow.
set -e
cd "$(dirname "$0")/.."
OUT=build/worldshots
mkdir -p "$OUT"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

[ -f tools/sdcard/mons/p001.bin ] || python3 tools/sprites_sw/build.py >/dev/null
[ -n "$NO_BUILD" ] || bash tools/emu/build.sh >/dev/null
EMU=tools/emu/stargotchi-emu
SECTORS="tatooine naboo hoth endor mustafar coruscant korriban"
# a companion from each sector (THEME.md), so the scene is its own home
DEXES="1 15 32 45 58 72 84"
HOURS="12:day 19:dusk 23:night"
LVL="--settle"   # let toasts and speech bubbles clear, so nothing covers the scene

shot() {   # name, emulator args...
  local name=$1; shift
  rm -f stargotchi.nvs
  if "$EMU" "$@" --epoch 1781049600 $LVL --out "$TMP/$name.ppm" >/dev/null 2>&1; then
    python3 -c "import sys; from PIL import Image; Image.open(sys.argv[1]).save(sys.argv[2])" "$TMP/$name.ppm" "$OUT/$name.png"
    echo "  $name"
  else
    echo "  $name: FAILED"
  fi
}

want() { [ -z "$ONLY" ] || [ "$ONLY" = "$1" ]; }

set -- $DEXES
i=0
for s in $SECTORS; do
  d=$(echo $DEXES | cut -d' ' -f$((i + 1)))
  for hm in $HOURS; do
    h=${hm%%:*}; m=${hm##*:}
    want home && shot "home_${i}_${s}_${m}" --shot main --dex "$d" --hour "$h" --serial "BIOME $i"
    want land && shot "land_${i}_${s}_${m}" --shot main --dex "$d" --hour "$h"
  done
  if want battle; then
    shot "battle_${i}_${s}_day" --shot main --hour 12 --serial "BATTLE $d"
    shot "battle_${i}_${s}_night" --shot main --hour 23 --serial "BATTLE $d"
  fi
  i=$((i + 1))
done

if want weather; then
  for w in "0 tatooine RAIN" "2 hoth RAIN" "4 mustafar RAIN" "5 coruscant RAIN" "1 naboo SNOW"; do
    set -- $w
    d=$(echo $DEXES | cut -d" " -f$(($1 + 1)))
    shot "weather_${1}_${2}_${3,,}" --shot main --dex "$d" --hour 12 --serial "BIOME $1;WX $3"
  done
fi

if want places; then
  for p in 1:park 2:store 3:center 4:garden 5:school 6:teeth 7:lake 9:kitchen 10:beach 11:library \
           12:music 13:contest 15:jobs 16:nursery 20:mine; do
    shot "place_${p#*:}" --shot main --hour 12 --open "place ${p%%:*}"
  done
  shot "place_school_dark" --shot main --hour 12 --open "place 5" --serial "SIDE 1"
fi
echo "-> $OUT"
