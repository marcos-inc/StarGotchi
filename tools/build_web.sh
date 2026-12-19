#!/bin/bash
# Rebuilds web/firmware/ (the four parts + stargotchi.bin, merged) for the web installer.
# Usage: bash tools/build_web.sh
set -e
cd "$(dirname "$0")/.."
FQBN="esp32:esp32:esp32s3:CDCOnBoot=cdc,FlashSize=16M,PSRAM=opi,PartitionScheme=app3M_fat9M_16MB"

echo "Compiling..."
# arduino-cli requires sketch dir name == .ino file name. The repo may be
# cloned under another name. Create a temp dir named StarGotchi with
# symlinks to every source file, compile directly into repo build/ via
# --output-dir so the cp lines below still work unchanged.
SKETCH_TMP="$(mktemp -d)/StarGotchi"
mkdir "$SKETCH_TMP"
for f in *.ino *.cpp *.c *.h; do [ -f "$f" ] && ln -s "$(pwd)/$f" "$SKETCH_TMP/$f"; done
trap 'rm -rf "$(dirname "$SKETCH_TMP")"' EXIT
mkdir -p build/esp32.esp32.esp32s3
arduino-cli compile --fqbn "$FQBN" --output-dir "$(pwd)/build/esp32.esp32.esp32s3" "$SKETCH_TMP"

B=build/esp32.esp32.esp32s3
echo "Merging binaries..."
# esptool is not on PATH; the Arduino core ships one and that is the version
# that matches the build we just made.
# The core lives in ~/Library/Arduino15 on macOS and ~/.arduino15 on Linux.
ARDUINO_DATA=""
for d in ~/Library/Arduino15 ~/.arduino15; do
  [ -d "$d/packages/esp32" ] && { ARDUINO_DATA="$d"; break; }
done
ESPTOOL=""
[ -n "$ARDUINO_DATA" ] && ESPTOOL="$(ls "$ARDUINO_DATA"/packages/esp32/tools/esptool_py/*/esptool 2>/dev/null | head -1)"
[ -z "$ESPTOOL" ] && ESPTOOL="$(command -v esptool.py || command -v esptool)"
[ -z "$ESPTOOL" ] && { echo "no esptool found"; exit 1; }

# THE FOUR PARTS ARE WHAT THE INSTALLER SHIPS, and that is not a detail.
# A single merged image starts at offset 0 and merge-bin PADS THE GAPS with
# 0xFF, so it writes blank flash straight over the NVS partition at 0x9000 --
# which is the player's save. Every web update destroyed the pet, silently, and
# new_install_prompt_erase:false does not prevent it (that flag only governs the
# extra full-chip erase prompt). Shipping the parts at their own offsets leaves
# 0x9000..0xE000 alone, exactly as arduino-cli's USB upload always has.
cp "$B/StarGotchi.ino.bootloader.bin" web/firmware/bootloader.bin
cp "$B/StarGotchi.ino.partitions.bin" web/firmware/partitions.bin
# Newer arduino-cli does not copy boot_app0.bin into --output-dir; take the
# core's own copy then.
BOOT_APP0="$B/boot_app0.bin"
[ -f "$BOOT_APP0" ] || BOOT_APP0="$(ls "$ARDUINO_DATA"/packages/esp32/hardware/esp32/*/tools/partitions/boot_app0.bin | tail -1)"
cp "$BOOT_APP0"                     web/firmware/boot_app0.bin
cp "$B/StarGotchi.ino.bin"            web/firmware/app.bin

# Still merged for anyone flashing a BLANK board from the command line in one
# shot. It is deliberately NOT in the manifest: it would erase the save.
"$ESPTOOL" --chip esp32s3 merge-bin -o web/firmware/stargotchi.bin \
  0x0     "$B/StarGotchi.ino.bootloader.bin" \
  0x8000  "$B/StarGotchi.ino.partitions.bin" \
  0xe000  "$BOOT_APP0" \
  0x10000 "$B/StarGotchi.ino.bin"

echo "OK -> web/firmware/ (4 parts + stargotchi.bin for a blank board)"

# The manifest version is what the installer shows people; keeping it in step
# with FW_VERSION by hand is exactly the sort of thing that silently rots.
# Read the define itself: a pattern like '"[0-9.]*"' cannot match a version such
# as 3.14-funpack.89 and settles on the first "" in the file instead.
FW="$(sed -n 's/^#define FW_VERSION "\(.*\)".*/\1/p' StarGotchi.ino | head -1)"
[ -z "$FW" ] && { echo "no FW_VERSION in StarGotchi.ino"; exit 1; }
python3 - "$FW" <<'PYEOF'
import json, sys
m = json.load(open('web/manifest.json'))
m['version'] = sys.argv[1]
# The roster size the page shows, read from the generated dex.h so it cannot drift.
import re
m['dex_count'] = int(re.search(r'#define DEX_COUNT (\d+)', open('dex.h').read()).group(1))
# Four parts at their own offsets, never one image at 0 -- see the comment above
# the copies. The gap between 0x8000+partitions and 0xe000 is where NVS lives
# and nothing may be written there.
m['builds'] = [{
    'chipFamily': 'ESP32-S3',
    'parts': [
        {'path': 'firmware/bootloader.bin', 'offset': 0},
        {'path': 'firmware/partitions.bin', 'offset': 0x8000},
        {'path': 'firmware/boot_app0.bin',  'offset': 0xe000},
        {'path': 'firmware/app.bin',        'offset': 0x10000},
    ],
}]
# ALWAYS true, and the name is the exact opposite of what it does. In
# esp-web-tools' no-Improv path -- ours, since this firmware speaks no Improv --
# the Install button reads:
#
#   new_install_prompt_erase ? state = "ASK_ERASE" : _startInstall(true)
#
# So FALSE means "do not ask, just erase", and it calls eraseFlash(), a WHOLE
# CHIP erase that takes NVS with it no matter which parts the manifest lists.
# TRUE shows a screen with an "Erase device" checkbox that starts UNCHECKED, and
# leaving it unchecked installs without erasing -- which, with the four parts
# above, leaves the save untouched.
#
# This was set to False on purpose once, on the belief that the name meant what
# it says. It destroyed two real saves. Do not "fix" it back.
m['new_install_prompt_erase'] = True
with open('web/manifest.json', 'w') as f:
    json.dump(m, f, indent=2)
    f.write('\n')
print('manifest version -> ' + sys.argv[1])
PYEOF

# Fails the build if anything the manifest writes would land on the save.
echo "Checking the installer cannot erase a save..."
python3 tools/check_installer.py || { echo "installer would wipe saves -- refusing"; exit 1; }

if ls tools/sdcard/mons/*.bin >/dev/null 2>&1; then
  echo "Packing sprites..."
  python3 tools/pack_bundle.py
else
  echo "No local sprites in tools/sdcard/mons; keeping the committed web/sprites-*.pak"
fi
