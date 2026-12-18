// Forks, and the alignment that decides them.
//
// DexEntry::evolvesTo is one field, so a stage that can become one of several
// lives in BRANCH_TBL (dex.h, generated from tools/sw_data.py). Two kinds:
//   - a RECRUIT's promotion follows the player's Light/Dark alignment;
//   - a DROID's upgrade follows the part fitted to it.
// Pet::branchPick() is the one rule, and Pet::branchOptions() the one filter:
// a branch whose sector pack is not on the card is never offered, or a player
// could own a companion that only ever draws as a number. Growing is one-way.
//
// Every check here comes in a pair that pulls the other way, so none can pass
// by the mechanism being switched off.
#include "Arduino.h"
#include "Preferences.h"
#include "pet.h"
#include "dex.h"
#include <cstdio>
#include <cstring>
uint32_t g_seed = 99;
FakeSerial Serial; FakeESP ESP; FakeWire Wire;
volatile int g_touchX=0, g_touchY=0; volatile bool g_touchDown=false;
bool wasPressed=false;
uint32_t millis(){ return 0; }
void FakeESP::restart(){ exit(0); }
int FakeSerial::available(){ return 0; }
String FakeSerial::readStringUntil(char){ return String(""); }
void sfxPlay(uint8_t){}

static int bad=0;
static void ck(bool ok,const char*w){ printf("%s  %s\n",ok?"PASS":"FAIL",w); if(!ok)bad++; }

// Grow `from` once, with the given alignment and part, in a fresh Pet.
static int16_t growFrom(int16_t from, int align, uint8_t part) {
  Pet q; q.begin();
  q.setAlignment(align);
  q.dbgHatchAs(from, false);
  q.fittedPart = part;
  q.ageMinutes = (uint32_t)(DEX_TBL[from].evolveLevel + 1) * MINUTES_PER_LEVEL;
  q.fullness = q.joy = q.energy = q.hygiene = 100;
  if (!q.canEvolveNow()) return -1;
  q.evolve();
  return q.speciesId;
}

static uint8_t partFor(int16_t from, int16_t to) {
  for (int i = 0; i < BRANCH_COUNT; i++)
    if (BRANCH_TBL[i].from == from && BRANCH_TBL[i].to == to) return BRANCH_TBL[i].tag;
  return PART_NONE;
}

int main(){
  { Pet w; w.begin(); w.factoryReset(); }
  gRegionArt = 0xFFFF;

  // --- alignment: the accessors and their clamp
  {
    Pet p; p.begin();
    p.chooseSide(SIDE_LIGHT);
    ck(p.side() == SIDE_LIGHT && p.alignment() == ALIGN_START, "choosing Light starts the meter a little Light");
    p.chooseSide(SIDE_DARK);
    ck(p.side() == SIDE_DARK && p.alignment() == -ALIGN_START, "choosing Dark starts it a little Dark");
    p.setAlignment(250);
    ck(p.alignment() == ALIGN_MAX, "it never goes past +100");
    p.setAlignment(-250);
    ck(p.alignment() == -ALIGN_MAX, "or below -100");
    p.setAlignment(95); p.addAlignment(20);
    ck(p.alignment() == ALIGN_MAX, "adding clamps too");
    p.addAlignment(-150);
    ck(p.alignment() == -50, "and it moves both ways");
    ck(!p.alignedLight(), "below zero is Dark");
    p.setAlignment(0);
    ck(p.alignedLight(), "and zero counts as Light");
  }

  // --- it is PLAYER-wide: it survives a reload and a new egg
  {
    Pet p; p.begin();
    p.chooseSide(SIDE_DARK);
    p.setAlignment(-42);
    p.dbgHatchAs(DEX_PADAWAN, false);     // hatching saves
    Pet q; q.begin();
    ck(q.side() == SIDE_DARK && q.alignment() == -42, "the side and the meter survive a reload");
    q.newEgg();
    Pet r; r.begin();
    ck(r.side() == SIDE_DARK && r.alignment() == -42, "and a new egg (they belong to the player)");
  }

  // --- a recruit's promotion follows the alignment, both ways
  {
    bool allLight = true, allDark = true;
    for (int t = 0; t < 20; t++) {
      if (growFrom(DEX_PADAWAN, 60, PART_NONE) != DEX_JEDI_KNIGHT) allLight = false;
      if (growFrom(DEX_PADAWAN, -60, PART_NONE) != DEX_FALLEN_JEDI) allDark = false;
    }
    ck(allLight, "a Light player's PADAWAN becomes a JEDI KNIGHT");
    ck(allDark, "and a Dark player's a FALLEN JEDI");
    ck(growFrom(DEX_TROOPER, 10, PART_NONE) == DEX_REBEL_MAJOR &&
       growFrom(DEX_TROOPER, -10, PART_NONE) == DEX_IMP_OFFICER,
       "military lines fork the same way (TROOPER: REBEL MAJOR or IMP OFFICER)");
  }

  // --- a droid's upgrade follows the part fitted
  {
    uint8_t jet = partFor(DEX_ASTRO_MK_II, DEX_ASTRO_JET), weld = partFor(DEX_ASTRO_MK_II, DEX_ASTRO_WELDER);
    ck(jet != PART_NONE && weld != PART_NONE && jet != weld, "ASTRO MK II has two parts that lead somewhere");
    bool ok = true;
    for (int t = 0; t < 10; t++) {
      if (growFrom(DEX_ASTRO_MK_II, 0, jet) != DEX_ASTRO_JET) ok = false;
      if (growFrom(DEX_ASTRO_MK_II, 0, weld) != DEX_ASTRO_WELDER) ok = false;
    }
    ck(ok, "a thruster makes an ASTRO JET, an arc welder an ASTRO WELDER");
    ck(growFrom(DEX_ASTRO_MK_II, -100, jet) == DEX_ASTRO_JET, "and alignment has no say over a droid");

    Pet q; q.begin(); q.dbgHatchAs(DEX_ASTRO_MK_II, false);
    q.fittedPart = jet;
    q.ageMinutes = (uint32_t)(DEX_TBL[DEX_ASTRO_MK_II].evolveLevel + 1) * MINUTES_PER_LEVEL;
    q.fullness = q.joy = q.energy = q.hygiene = 100;
    q.evolve();
    ck(q.fittedPart == PART_NONE, "the part is used up by the upgrade");
  }

  // --- no part fitted: one of the branches, and one the Databank lacks first
  {
    bool inFork = true;
    for (int t = 0; t < 20; t++) {
      int16_t to = growFrom(DEX_ASTRO_MK_II, 0, PART_NONE);
      if (to != DEX_ASTRO_JET && to != DEX_ASTRO_WELDER) inFork = false;
    }
    ck(inFork, "with no part it still lands on one of its own branches");

    Pet p; p.begin(); p.factoryReset();
    Pet q; q.begin();
    q.dbgHatchAs(DEX_ASTRO_JET, false);          // registers the JET
    q.dbgHatchAs(DEX_ASTRO_MK_II, false);
    ck(q.branchPick(DEX_ASTRO_MK_II) == DEX_ASTRO_WELDER, "and prefers the one not yet in the Databank");
  }

  // --- THE FILTER: no sector pack, no branch offered -- and with it, both
  {
    Pet p; p.begin();
    int16_t opts[BRANCH_MAX];
    gRegionArt = 0xFFFF;
    ck(p.branchOptions(DEX_PADAWAN, opts) == 2, "with every pack, both of PADAWAN's branches are offered");
    gRegionArt = 0xFFFF & ~(1u << regionOfDex(DEX_JEDI_KNIGHT));
    ck(p.branchOptions(DEX_PADAWAN, opts) == 0, "without its sector's pack, none is");
    gRegionArt = 0xFFFF;
  }

  // --- every fork in the table is reachable by the rule, for some player
  {
    int unreached = 0;
    for (int i = 0; i < BRANCH_COUNT; i++) {
      const BranchEntry &b = BRANCH_TBL[i];
      int16_t got = b.kind == BR_ALIGN
        ? growFrom(b.from, b.tag == BRT_LIGHT ? 50 : -50, PART_NONE)
        : growFrom(b.from, 0, b.tag);
      if (got != b.to) {
        printf("      %s -> %s not reached (got %d)\n", DEX_TBL[b.from].name, DEX_TBL[b.to].name, got);
        unreached++;
      }
    }
    ck(unreached == 0, "every branch in BRANCH_TBL is reached by the player it is meant for");
  }

  // --- a fork never hatches
  {
    int hatchable = 0;
    for (int i = 0; i < BRANCH_COUNT; i++)
      if (DEX_TBL[BRANCH_TBL[i].to].rarity != R_EVO) hatchable++;
    ck(hatchable == 0, "no branch can arrive in an egg, a crate or a transmission");
  }

  printf("%s\n", bad?"FAILURES":"all good");
  return bad?1:0;
}
