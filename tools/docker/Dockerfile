# StarGotchi build/test toolchain. Everything the repo needs that a bare host
# lacks: g++ and SDL2 for the emulator and its tests, Python + Pillow for the
# asset generators, and arduino-cli with the ESP32 core for the real firmware.
#
#   bash tools/docker.sh tools/emu/tests/run.sh
FROM debian:bookworm-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
      g++ make libsdl2-dev python3 python3-pil python3-serial ca-certificates curl git nodejs \
 && rm -rf /var/lib/apt/lists/*

ARG ARDUINO_CLI_VERSION=1.3.1
RUN curl -fsSL https://raw.githubusercontent.com/arduino/arduino-cli/master/install.sh \
      | BINDIR=/usr/local/bin sh -s ${ARDUINO_CLI_VERSION}

ARG ESP32_CORE=3.3.10
RUN arduino-cli config init \
 && arduino-cli config add board_manager.additional_urls \
      https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json \
 && arduino-cli core update-index \
 && arduino-cli core install esp32:esp32@${ESP32_CORE} \
 && arduino-cli lib install "GFX Library for Arduino" SensorLib XPowersLib

WORKDIR /src
