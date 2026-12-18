// Asserts against the real Pet, per CLAUDE.md: restating the formulas here
// would only prove the transcription. Covers the level cap (which is what stops
// the uint8_t wrap) and the species-level special split.
#include "Arduino.h"
#include "Preferences.h"
#include "pet.h"
#include "dex.h"
#include <cstdio>

uint32_t g_seed = 0xC0FFEE;
FakeSerial Serial;
FakeESP ESP;
FakeWire Wire;
volatile int g_touchX = 0, g_touchY = 0;
volatile bool g_touchDown = false;
volatile bool g_dummyTouch = false;
bool wasPressed = false;
uint32_t millis() { return 0; }
void FakeESP::restart() { exit(0); }
void sfxPlay(uint8_t) {}   // lives in the sketch; audio is not under test
int FakeSerial::available() { return 0; }
String FakeSerial::readStringUntil(char) { return String(""); }

static int bad = 0;
static void ck(bool ok, const char *what) {
  printf("%s  %s\n", ok ? "PASS" : "FAIL", what);
  if (!ok) bad++;
}

// the roster's most special and most physical companions, read from the data
// so a renumbering cannot quietly swap them
static int16_t mostSpecial() {
  int16_t best = 1;
  for (int16_t d = 1; d <= DEX_COUNT; d++)
    if ((int)DEX_TBL[d].bSpA - DEX_TBL[d].bAtk > (int)DEX_TBL[best].bSpA - DEX_TBL[best].bAtk) best = d;
  return best;
}
static int16_t mostPhysical() {
  int16_t best = 1;
  for (int16_t d = 1; d <= DEX_COUNT; d++)
    if ((int)DEX_TBL[d].bAtk - DEX_TBL[d].bSpA > (int)DEX_TBL[best].bAtk - DEX_TBL[best].bSpA) best = d;
  return best;
}

int main() {
  Pet p;
  const int16_t SP = mostSpecial(), PH = mostPhysical();
  ck(DEX_TBL[SP].bSpA > DEX_TBL[SP].bAtk && DEX_TBL[PH].bAtk > DEX_TBL[PH].bSpA, "the roster has a clearly special and a clearly physical companion");
  p.dbgHatchAs(SP, false);
  p.ivAtk = p.ivDef = p.ivSpe = p.ivHp = 31;
  p.trAtk = p.trDef = p.trSpe = 0;

  // --- level cap. 3 days = 73 (first farewell offer), 4d3h = 100, and the
  // RTC's two-week catch-up used to compute 337 and wrap to 81.
  p.ageMinutes = 3UL * 24 * 60;
  ck(p.level() == 73, "3 days -> level 73");
  p.ageMinutes = 5940;                       // 4d 3h
  ck(p.level() == 100, "4d3h -> level 100");
  p.ageMinutes = 14UL * 24 * 60;             // max RTC offline catch-up
  printf("     two-week catch-up: level=%u (unclamped would be 337 -> wraps to 81)\n", p.level());
  ck(p.level() == 100, "two-week catch-up clamps instead of wrapping");
  p.ageMinutes = 60UL * 24 * 60;             // absurd, far past any wrap point
  ck(p.level() == 100, "60 days still clamps");

  // --- special split: the special one must hit far harder specially than physically.
  p.ageMinutes = 5940;
  uint16_t atk = p.atkStat(), spa = p.spaStat();
  printf("     %s L%u: atk=%u spa=%u (base %u vs %u)\n", DEX_TBL[SP].name, p.level(), atk, spa, DEX_TBL[SP].bAtk, DEX_TBL[SP].bSpA);
  ck(spa > atk, "the special one's spaStat beats its atkStat");

  Pet m;
  m.dbgHatchAs(PH, false);
  m.ivAtk = m.ivDef = m.ivSpe = m.ivHp = 31;
  m.trAtk = m.trDef = m.trSpe = 0;
  m.ageMinutes = 5940;
  printf("     %s L%u: atk=%u spa=%u (base %u vs %u)\n", DEX_TBL[PH].name,
         m.level(), m.atkStat(), m.spaStat(), DEX_TBL[PH].bAtk, DEX_TBL[PH].bSpA);
  ck(m.atkStat() > m.spaStat(), "the physical one's atkStat beats its spaStat");
  ck(m.atkStat() > atk && spa > m.spaStat(), "the two species are not interchangeable");

  printf("%s\n", bad ? "FAILURES" : "all good");
  return bad ? 1 : 0;
}
