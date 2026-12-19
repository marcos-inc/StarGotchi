// Patrol: the scanner contacts that replaced the tall grass, on the real sketch.
//
// - a contact comes from the patrol sector (the one picked, else the companion's own)
//   and within WILD_LEVEL_SPREAD levels;
// - one free a day plus one per WILD_STEPS steps, at most WILD_CHARGES_MAX banked;
// - the scanner sweep holds the battle for PATROL_SCAN_MS, then it can be touched;
// - the Light side hears a distress call, the Dark side a target;
// - LET GO (through the real menu), recruiting and knocking it out each move the
//   meter by their delta -- and RUN out of a boss fight moves nothing (negative check);
// - the recruit odds are the old ball odds, pinned at their limits.
#include "Arduino.h"
#include "Arduino_GFX_Library.h"
#include "Preferences.h"
#include "pet.h"
#include "audio.h"
#include "party.h"
#include "moves.h"
#include "battle.h"
#include "wild.h"
#include <chrono>
#include <cstring>
#include <thread>

uint32_t g_seed = 0x5CA9;
FakeSerial Serial;
FakeESP ESP;
FakeWire Wire;
volatile int g_touchX = 0, g_touchY = 0;
volatile bool g_touchDown = false;
void FakeESP::restart() { exit(0); }
int FakeSerial::available() { return 0; }
String FakeSerial::readStringUntil(char) { return String(""); }

void setup(); void loop();
extern Pet pet;
extern Party party;
extern bool battleOpen, btlOver, btlWon, btlWild;
extern int8_t btlTrainer;
extern uint8_t btlMenu, btlMsgCount, btlMsgPage, gymRegion;
extern Combatant btlFoe, btlYou;
extern char btlMsg[12][40];
extern uint32_t btlScanUntil, fpToastUntil;
bool startWildBattle();
int16_t patrolPick(uint8_t tier, uint32_t roll);
void btlThrowWith(uint8_t kind, uint8_t roll);
void battleTap(int16_t x, int16_t y);
void startTrainerBattle(uint8_t idx, bool hard);
bool wildSpeciesOk(int16_t d);

static int bad = 0;
static void ck(bool ok, const char *what) {
  printf("%s  %s\n", ok ? "PASS" : "FAIL", what);
  if (!ok) bad++;
}
static void pumpMs(int ms) {
  for (int i = 0; i < ms / 30; i++) {
    std::this_thread::sleep_for(std::chrono::milliseconds(30));
    loop();
  }
}
static void click(int x, int y) {
  g_touchX = x; g_touchY = y; g_touchDown = true;
  emuFireInterrupt();
  pumpMs(150);
  g_touchDown = false;
  emuFireInterrupt();
  pumpMs(90);
}

static void ready(int16_t dex = DEX_DEWLET) {
  pet.dbgHatchAs(dex, false);
  pet.ceremony = CER_NONE;
  pet.sleeping = false;
  pet.fullness = pet.joy = pet.energy = pet.hygiene = 80;
  pet.sickness = SICK_NONE;
  pet.poops = 0;
  pet.hpPct = 100;
  while (pet.hasLearnOffer()) pet.declineLearn();
  pet.wildBalls[0] = 10; pet.wildBalls[1] = 2; pet.wildBalls[2] = 1;
  pet.wildFreeDay = 0; pet.wildCharges = 0;
  battleOpen = false; btlOver = false; btlMenu = 0; btlMsgCount = 0;
  fpToastUntil = 0;
}
static void closeBattle() { battleOpen = false; btlOver = false; btlMenu = 0; btlMsgCount = 0; btlScanUntil = 0; }

static void sectorTests() {
  for (uint8_t r = 0; r < REGION_COUNT; r++) {
    if (r == REGION_ALL) continue;
    pet.region = r;
    bool inSector = true, any = false;
    for (uint32_t roll = 0; roll < 300; roll += 7) {
      for (uint8_t tier : { (uint8_t)R_COMUN, (uint8_t)R_EVO, (uint8_t)R_RARO, (uint8_t)R_LEGENDARIO }) {
        int16_t d = patrolPick(tier, roll);
        if (!d) continue;
        any = true;
        if (d < (int16_t)REGIONS[r].lo || d > (int16_t)REGIONS[r].hi) inSector = false;
      }
    }
    char m[80];
    snprintf(m, sizeof(m), "%s: every contact comes from that sector", REGIONS[r].name);
    ck(any && inSector, m);
  }
  // "all" picked: the companion's own sector
  pet.region = REGION_ALL;
  ready(DEX_TAUNTAUN);
  uint8_t own = regionOfDex(DEX_TAUNTAUN);
  ck(pet.patrolSector() == own, "with every sector picked, the patrol sector is the companion's own");
  bool home = true;
  for (uint32_t roll = 0; roll < 200; roll += 3) {
    int16_t d = patrolPick(R_COMUN, roll);
    if (regionOfDex(d) != own) home = false;
  }
  ck(home, "and contacts come from there");
  // a sector switched off on the card: the fallback finds someone elsewhere rather than nothing
  uint16_t keep = gRegionArt;
  pet.region = 0;
  gRegionArt = (uint16_t)(0xFFFF & ~(1u << 0));
  int16_t d = patrolPick(R_COMUN, 5);
  ck(d > 0 && regionOfDex(d) != 0 && wildSpeciesOk(d), "a sector with no pack falls back to one on the card");
  gRegionArt = keep;
  pet.region = 0;
}

static void chargeTests() {
  ready();
  const uint32_t DAY = 86400, D0 = 20000 * DAY + 12 * 3600;
  pet.lastSeenEpoch = D0;
  pet.wildStepBank = 0; pet.stepDay = 0; pet.stepCount = 0;
  ck(pet.wildCount() == 1, "one free contact a day");
  pet.addSteps(WILD_STEPS - 1);
  ck(pet.wildCount() == 1, "499 steps add nothing yet");
  pet.addSteps(1);
  ck(pet.wildCount() == 2, "500 steps add one");
  pet.addSteps(WILD_STEPS * 10);
  ck(pet.wildCharges == WILD_CHARGES_MAX && pet.wildCount() == WILD_CHARGES_MAX + 1, "walking banks at most 3, the free one on top");
  ck(pet.wildSpend() && pet.wildCharges == WILD_CHARGES_MAX, "the free one goes first");
  ck(!pet.wildFreeLeft(), "and it is gone for the day");
  pet.lastSeenEpoch = D0 + DAY;
  ck(pet.wildFreeLeft(), "tomorrow there is a new one");
}

static void flowTests() {
  // the scanner, and the framing by side
  ready();
  pet.chooseSide(SIDE_LIGHT);
  ck(startWildBattle() && battleOpen && btlWild, "the Patrol tile starts a contact");
  ck(btlScanUntil > millis(), "the scanner sweeps first");
  uint8_t lv = pet.level();
  ck(btlFoe.level >= wildLevelMin(lv) && btlFoe.level <= wildLevelMax(lv, MAX_LEVEL), "the contact is within 5 levels");
  ck(regionOfDex(btlFoe.dex) == pet.patrolSector(), "and from the patrol sector");
  ck(btlMsgCount >= 1 && !strncmp(btlMsg[0], "Distress call", 13), "the Light side answers a distress call");
  btlMsgCount = 0; btlMenu = 0;
  battleTap(240 + 60, 274 + 20);
  ck(btlMenu == 0, "a tap during the sweep does nothing");
  pumpMs(1800);
  battleTap(240 + 60, 274 + 20);
  ck(btlMenu == 4, "after it, RECRUIT opens the items");
  closeBattle();

  ready();
  pet.chooseSide(SIDE_DARK);
  startWildBattle();
  ck(btlMsgCount >= 1 && !strncmp(btlMsg[0], "Target acquired", 15), "the Dark side hunts a target");
  closeBattle();
  pet.chooseSide(SIDE_LIGHT);

  // LET GO through the real menu: +3, the fight ends
  ready();
  startWildBattle();
  btlScanUntil = 0; btlMsgCount = 0; btlMenu = 0;
  pet.setAlignment(0);
  battleTap(69 + 168 + 60, 326 + 20);                 // the bottom-right cell: LET GO
  ck(btlMenu == 3, "LET GO asks first");
  battleTap(69 + 60, 326 + 20);                       // YES sits bottom-left
  ck(!battleOpen && pet.alignment() == ALIGN_D_LET_GO, "letting it go ends the Patrol and pulls Light");
  closeBattle();

  // recruit: -1, and told by side
  ready();
  startWildBattle();
  btlScanUntil = 0; btlMsgCount = 0;
  pet.setAlignment(0);
  btlYou.hp = btlYou.maxHp;
  btlThrowWith(0, 0);
  ck(btlOver && btlWon && pet.alignment() == ALIGN_D_RECRUIT, "a recruit pulls a little Dark");
  bool safe = false, shift = false;
  for (int i = 0; i < btlMsgCount; i++) {
    if (strstr(btlMsg[i], "is safe with you")) safe = true;
    if (strstr(btlMsg[i], "Alignment -1")) shift = true;
  }
  ck(safe && shift, "a Light recruit is a rescue, and the shift is shown");
  closeBattle();

  // a miss moves nothing
  ready();
  startWildBattle();
  btlScanUntil = 0; btlMsgCount = 0;
  pet.setAlignment(0);
  btlThrowWith(0, 99);
  ck(pet.alignment() == 0, "an item that misses moves nothing");
  closeBattle();

  // knocked out: -2
  ready();
  startWildBattle();
  btlScanUntil = 0;
  pet.setAlignment(0);
  uint8_t mv = 0;
  for (int i = 0; i < MOVE_SLOTS; i++) if (btlYou.moves[i]) { mv = (uint8_t)i; break; }
  for (int tries = 0; tries < 30 && !btlOver; tries++) {
    btlYou.hp = btlYou.maxHp; btlFoe.hp = 1; btlMsgCount = 0; btlMenu = 1;
    battleTap(69 + 60 + (mv % 2) * 168, 274 + 20 + (mv / 2) * 52);
  }
  ck(btlOver && btlWon && pet.alignment() == ALIGN_D_KO, "knocking a contact out pulls Dark");
  closeBattle();

  // negative check: running from a boss fight is not letting anyone go
  ready();
  gymRegion = 0;
  pet.setAlignment(0);
  startTrainerBattle(0, false);
  ck(!btlWild, "a boss fight is no Patrol");
  btlMsgCount = 0; btlMenu = 0;
  battleTap(69 + 168 + 60, 326 + 20);
  battleTap(69 + 60, 326 + 20);
  ck(!battleOpen && pet.alignment() == 0, "and RUN out of it moves nothing");
  closeBattle();
}

static void oddsTests() {
  ck(wildCaptureChance(R_COMUN, 100, 100, WILD_BALL_PCT[0], 0) == 30, "tier 1 on a common contact: 30%");
  ck(wildCaptureChance(R_COMUN, 100, 100, WILD_BALL_PCT[1], 0) == 45, "tier 2: 1.5 times");
  ck(wildCaptureChance(R_COMUN, 100, 100, WILD_BALL_PCT[2], 0) == 60, "tier 3: twice");
  ck(wildCaptureChance(R_COMUN, 1, 100, WILD_BALL_PCT[2], 0) == WILD_CATCH_MAX, "never above 95%");
  ck(wildCaptureChance(R_LEGENDARIO, 100, 100, WILD_BALL_PCT[0], 0) == 5, "a legendary stays hard");
}

int main() {
  oddsTests();
  setup();
  pumpMs(120);
  if (pet.awaitingStarter()) pet.chooseStarter(DEX_DEWLET);
  pumpMs(120);
  chargeTests();
  sectorTests();
  flowTests();
  if (bad) { printf("FAILURES: %d\n", bad); return 1; }
  printf("patrol test passed\n");
  return 0;
}
