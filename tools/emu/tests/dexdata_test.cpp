// The dex TABLE itself, every species of it.
//
// Adding a generation is a data change, and the data is generated -- so the way
// it goes wrong is not a crash but a species that quietly cannot work: an
// evolution pointing past the end of the table, a typing the move list has no
// attack for, a base stat of zero. Each of those is invisible until somebody
// hatches that exact creature.
//
// This is the sweep that makes the next expansion safe rather than hopeful.
#include "Arduino.h"
#include "Preferences.h"
#include "pet.h"
#include "party.h"
#include "moves.h"
#include "types.h"
#include <cstdio>
#include <cstring>
uint32_t g_seed=31; FakeSerial Serial; FakeESP ESP; FakeWire Wire;
volatile int g_touchX=0,g_touchY=0; volatile bool g_touchDown=false; bool wasPressed=false;
uint32_t millis(){return 0;} void FakeESP::restart(){exit(0);}
int FakeSerial::available(){return 0;} String FakeSerial::readStringUntil(char){return String("");}
void sfxPlay(uint8_t){}
static int bad=0;
static void ck(bool ok,const char*w){printf("%s  %s\n",ok?"PASS":"FAIL",w); if(!ok)bad++;}

int main(){
  printf("      sweeping %d species\n", DEX_COUNT);

  // --- every entry is filled in at all
  {
    int noName = 0, badType = 0, zeroStat = 0;
    for (int16_t d = 1; d <= DEX_COUNT; d++) {
      const DexEntry &e = DEX_TBL[d];
      if (!e.name || !e.name[0]) noName++;
      if (e.type1 >= TYPE_COUNT) badType++;
      if (e.type2 != T_NONE && e.type2 >= TYPE_COUNT) badType++;
      if (!e.bAtk || !e.bDef || !e.bSpe || !e.bHp || !e.bSpA || !e.bSpD) zeroStat++;
    }
    ck(noName == 0, "every species has a name");
    ck(badType == 0, "and a typing inside the chart");
    ck(zeroStat == 0, "and six base stats, none of them zero");
  }

  // --- evolutions point somewhere real. evolvesTo was a uint8_t once, and
  //     every target above 255 silently wrapped into Kanto.
  {
    int oob = 0, self = 0, noLevel = 0;
    for (int16_t d = 1; d <= DEX_COUNT; d++) {
      const DexEntry &e = DEX_TBL[d];
      if (!e.evolvesTo) continue;
      if (e.evolvesTo < 1 || e.evolvesTo > DEX_COUNT) { oob++; continue; }
      if (e.evolvesTo == d) self++;
      if (!e.evolveLevel) noLevel++;
    }
    ck(oob == 0, "no evolution points outside the table");
    ck(self == 0, "and nothing evolves into itself");
    ck(noLevel == 0, "and every evolution has a level to reach");
  }

  // --- an evolution chain must terminate
  {
    int loops = 0;
    for (int16_t d = 1; d <= DEX_COUNT; d++) {
      int16_t at = d;
      for (int hops = 0; at && hops < 8; hops++) at = DEX_TBL[at].evolvesTo;
      if (at) loops++;                     // still going after 8 hops
    }
    ck(loops == 0, "every evolution chain ends rather than looping");
  }

  // StarGotchi's roster is authored with its abilities in mind, so EVERY
  // companion has an attack of its own affinity and a learnset. The lists
  // stay (empty) so a genuine exception has to be written down, not tolerated.
  static const int16_t NO_ATTACK[] = { 0 };
  static const int16_t NO_LEARNSET[] = { 0 };
  auto known = [](const int16_t *a, size_t n, int16_t d) {
    for (size_t i = 0; i < n; i++) if (a[i] && a[i] == d) return true;
    return false;
  };

  // --- THE ONE THAT BITES ON A NEW GENERATION: a species with no attack of
  //     its own type. dex_moves.py is 77 hand-picked moves, so a typing that
  //     arrives with a new region can leave creatures with no STAB at all.
  {
    int noStab = 0; int16_t first = 0;
    for (int16_t d = 1; d <= DEX_COUNT; d++) {
      const DexEntry &e = DEX_TBL[d];
      bool found = false;
      for (uint8_t i = 0; i < learnCount(d) && !found; i++) {
        uint8_t mv = learnMove(d, i);
        if (mv >= MOVE_COUNT) continue;
        const MoveEntry &m = MOVE_TBL[mv];
        if (m.cat == MC_STATUS || !m.power) continue;
        if (m.type == e.type1 || m.type == e.type2) found = true;
      }
      if (found) continue;
      if (known(NO_ATTACK, sizeof(NO_ATTACK)/sizeof(*NO_ATTACK), d)) continue;
      noStab++; if (!first) first = d;
    }
    if (noStab) printf("      %d species have no same-type attack, first is %s (%d)\n",
                       noStab, DEX_TBL[first].name, first);
    ck(noStab == 0,
       "every companion can learn an attack of its own affinity");
  }

  // --- and everything it can learn is a real move
  {
    int oob = 0, empty = 0;
    for (int16_t d = 1; d <= DEX_COUNT; d++) {
      if (!learnCount(d)) {
        if (!known(NO_LEARNSET, sizeof(NO_LEARNSET)/sizeof(*NO_LEARNSET), d)) empty++;
        continue;
      }
      for (uint8_t i = 0; i < learnCount(d); i++)
        if (learnMove(d, i) >= MOVE_COUNT) oob++;
    }
    ck(oob == 0, "no learnset entry points past the move table");
    ck(empty == 0, "and no unexpected species has an empty learnset");
  }

  // --- the regions tile the dex with no gaps and no overlaps
  {
    int uncovered = 0;
    for (int16_t d = 1; d <= DEX_COUNT; d++) {
      int in = 0;
      for (uint8_t r = 0; r < REGION_COUNT; r++) {
        if (r == REGION_ALL) continue;
        if (d >= REGIONS[r].lo && d <= REGIONS[r].hi) in++;
      }
      if (in != 1) uncovered++;
    }
    ck(uncovered == 0, "every species belongs to exactly one region");
    ck(REGIONS[REGION_ALL].hi == DEX_COUNT, "and ALL reaches the end of the table");
  }

  // --- the Databank bitmap is big enough for the table it indexes
  {
    Pet p; p.begin(); p.factoryReset();
    Pet q; q.begin();
    q.dbgHatchAs(DEX_COUNT, false);      // hatching is what registers a species
    ck(q.isRegistered(DEX_COUNT), "the last species can be registered at all");
    ck(!q.isRegistered(DEX_COUNT - 1), "without spilling into its neighbour");
  }

  // --- an evolution TARGET must never hatch from an egg, or the same creature
  //     arrives two ways and the chain stops meaning anything. gen_dex.py
  //     derives R_EVO from being somebody's target, so this locks that
  //     derivation rather than restating it.
  {
    bool isTarget[DEX_COUNT + 1] = { false };
    for (int16_t d = 1; d <= DEX_COUNT; d++)
      if (DEX_TBL[d].evolvesTo >= 1 && DEX_TBL[d].evolvesTo <= DEX_COUNT)
        isTarget[DEX_TBL[d].evolvesTo] = true;

    int hatchable = 0;
    for (int16_t d = 1; d <= DEX_COUNT; d++)
      if (isTarget[d] && DEX_TBL[d].rarity != R_EVO) {
        if (hatchable < 3) printf("      %s (%d) is an evolution AND hatches\n",
                                  DEX_TBL[d].name, d);
        hatchable++;
      }
    ck(hatchable == 0, "no evolution target also hatches straight from an egg");

    // and the reverse: R_EVO means "only ever reached by growing", so a
    // species nothing grows into would be unreachable entirely. A fork's
    // other branches are nobody's evolvesTo -- DexEntry holds one -- and are
    // reached through BRANCH_TBL, so ask that table, the one the firmware uses.
    int stranded = 0;
    for (int16_t d = 1; d <= DEX_COUNT; d++) {
      if (DEX_TBL[d].rarity != R_EVO || isTarget[d]) continue;
      bool branch = false;
      for (int b = 0; b < BRANCH_COUNT; b++)
        if (BRANCH_TBL[b].to == d) branch = true;
      if (branch) continue;
      printf("      %s (%d) can be neither hatched nor grown into\n",
             DEX_TBL[d].name, d);
      stranded++;
    }
    ck(stranded == 0, "and every evolution-only species is reachable by evolving");
  }

  // --- StarGotchi's own invariants: class, stage, names and forks
  {
    int badCls = 0, badStage = 0, longName = 0, nonAscii = 0;
    for (int16_t d = 1; d <= DEX_COUNT; d++) {
      const DexEntry &e = DEX_TBL[d];
      if (e.cls >= CLS_COUNT) badCls++;
      if (e.evolvesTo && (DEX_TBL[e.evolvesTo].stage != e.stage + 1 ||
                          DEX_TBL[e.evolvesTo].cls != e.cls)) badStage++;
      if (e.rarity != R_EVO && e.stage != 0) badStage++;
      if (strlen(e.name) > 12) longName++;
      for (const char *c = e.name; *c; c++) if ((uint8_t)*c < 32 || (uint8_t)*c > 126) nonAscii++;
    }
    ck(badCls == 0, "every companion is a creature, a droid or a recruit");
    ck(badStage == 0, "growing goes one stage up and never changes class");
    ck(longName == 0 && nonAscii == 0, "names are at most 12 plain ASCII characters");

    int badFork = 0, firstMismatch = 0;
    for (int b = 0; b < BRANCH_COUNT; b++) {
      const BranchEntry &br = BRANCH_TBL[b];
      if (br.from < 1 || br.from > DEX_COUNT || br.to < 1 || br.to > DEX_COUNT) { badFork++; continue; }
      const DexEntry &f = DEX_TBL[br.from], &t = DEX_TBL[br.to];
      if (t.rarity != R_EVO || t.stage != f.stage + 1 || t.cls != f.cls) badFork++;
      if (br.kind == BR_ALIGN && (f.cls != CLS_RECRUIT || br.tag > BRT_DARK)) badFork++;
      if (br.kind == BR_PART && (f.cls != CLS_DROID || br.tag >= PART_COUNT)) badFork++;
      // the first row of a fork is what DexEntry::evolvesTo names
      bool first = true;
      for (int c = 0; c < b; c++) if (BRANCH_TBL[c].from == br.from) first = false;
      if (first && f.evolvesTo != br.to) firstMismatch++;
    }
    ck(badFork == 0, "every fork joins two stages of one line: recruits by alignment, droids by part");
    ck(firstMismatch == 0, "and evolvesTo names each fork's first branch");

    // every alignment fork offers both sides, or one side could never get there
    int oneSided = 0;
    for (int b = 0; b < BRANCH_COUNT; b++) {
      if (BRANCH_TBL[b].kind != BR_ALIGN) continue;
      bool light = false, dark = false;
      for (int c = 0; c < BRANCH_COUNT; c++)
        if (BRANCH_TBL[c].from == BRANCH_TBL[b].from && BRANCH_TBL[c].kind == BR_ALIGN)
          (BRANCH_TBL[c].tag == BRT_LIGHT ? light : dark) = true;
      if (!light || !dark) oneSided++;
    }
    ck(oneSided == 0, "every alignment fork has a Light and a Dark branch");

    // the affinity chart: each one is strong against something
    int toothless = 0;
    for (uint8_t a = 0; a < TYPE_COUNT; a++) {
      bool strong = false;
      for (uint8_t d = 0; d < TYPE_COUNT; d++) if (typeEffPct(a, d, T_NONE) > 100) strong = true;
      if (!strong) toothless++;
    }
    ck(toothless == 0, "every affinity is strong against at least one other");
  }

  printf("%s\n", bad?"FAILURES":"all good");
  return bad?1:0;
}
