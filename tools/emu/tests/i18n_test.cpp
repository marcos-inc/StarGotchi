// Checks the positional STRINGS table. StarGotchi is English only, but the
// table is still positional: a row with too few entries is zero-padded by the
// compiler with no diagnostic, so a StrId appended to i18n.h without its string
// reads NULL. Also enforces the ASCII-only rule -- the bitmap font has no
// glyphs for accents, and an "e" with one draws as garbage on the panel.
#include "Arduino.h"
#include "Preferences.h"
// linked against the same core as every other suite, so it needs the same
// hardware stubs even though it only exercises the string table
uint32_t g_seed = 1;
FakeSerial Serial; FakeESP ESP; FakeWire Wire;
volatile int g_touchX = 0, g_touchY = 0;
volatile bool g_touchDown = false;
bool wasPressed = false;
uint32_t millis() { return 0; }
void FakeESP::restart() { exit(0); }
int FakeSerial::available() { return 0; }
String FakeSerial::readStringUntil(char) { return String(""); }
void sfxPlay(uint8_t) {}
#include "i18n.h"
#include <cstdio>
#include <cstring>

int main() {
  int bad = 0;
  if (LANG_COUNT != 1) { printf("LANG_COUNT is %d: StarGotchi is English only\n", (int)LANG_COUNT); bad++; }
  loadLang();
  for (int s = 0; s < STR_COUNT; s++) {
    const char *v = T((StrId)s);
    if (!v) { printf("NULL  index %d (a StrId with no string)\n", s); bad++; continue; }
    for (const unsigned char *p = (const unsigned char *)v; *p; p++)
      if (*p >= 0x80 || (*p < 0x20 && *p != '\n')) {
        printf("NON-ASCII  index %d: \"%s\"\n", s, v); bad++; break;
      }
  }
  // the last string is the last StrId's: a table one short would read NULL above,
  // and one too LONG does not compile -- so the two ends agree
  printf("%s: %d strings, English only\n", bad ? "FAIL" : "PASS", (int)STR_COUNT);
  return bad ? 1 : 0;
}
