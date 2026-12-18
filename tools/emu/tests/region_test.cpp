// Choosing which generation your egg comes from.
//
// The species is rolled when the egg APPEARS, not when it cracks, so changing
// region has to move the waiting egg or the setting would look broken -- you
// would pick Johto and still hatch a Rattata. That makes the interesting
// question not "does it work" but "can it be farmed", and these are the two
// rules that stop it:
//
//   1. The rarity tier the egg was granted is kept; only which species of that
//      tier changes. So flipping region cannot fish for a legendary.
//   2. Each region's answer is REMEMBERED for the current egg, so switching
//      back shows the same creature. There is nothing to gain by flipping.
#include "Arduino.h"
#include "Preferences.h"
#include "pet.h"
#include "sdmon.h"
#include "party.h"
#include "noart.h"   // speciesHasArt / NO_ART_COUNT
#include <cstdio>
#include <set>
uint32_t g_seed=23; FakeSerial Serial; FakeESP ESP; FakeWire Wire;
volatile int g_touchX=0,g_touchY=0; volatile bool g_touchDown=false; bool wasPressed=false;
uint32_t millis(){return 0;} void FakeESP::restart(){exit(0);}
int FakeSerial::available(){return 0;} String FakeSerial::readStringUntil(char){return String("");}
void sfxPlay(uint8_t){}
static int bad=0;
static void ck(bool ok,const char*w){printf("%s  %s\n",ok?"PASS":"FAIL",w); if(!ok)bad++;}

// a pet with enough of the dex seen that the lottery is past the starter case
static void seed(Pet &p, int upto=60){
  p.begin();
  for (int d=1; d<=upto; d++) p.dbgHatchAs(d,false);
}

int main(){
  // --- every sector has all three classes, and a starter of each: a droid or recruit
  // player's first eggs in that sector come from these, not from the creatures
  {
    int missing = 0, classesWithLines = 0;
    for (uint8_t r=0; r<REGION_COUNT; r++){
      if (r == REGION_ALL) continue;
      const RegionInfo &ri = REGIONS[r];
      for (uint8_t c=0; c<CLS_COUNT; c++){
        bool hasLine=false, hasStarter=false;
        for (int16_t d=ri.lo; d<=ri.hi; d++)
          if (DEX_TBL[d].cls==c && DEX_TBL[d].stage==0 && DEX_TBL[d].rarity!=R_LEGENDARIO) hasLine=true;
        for (int i=0;i<ri.starterCount;i++) if (DEX_TBL[ri.starters[i]].cls==c) hasStarter=true;
        if (hasLine) classesWithLines++;
        if (!hasLine){ printf("      %s has no line of class %u\n", ri.name, c); missing++; }
        else if (!hasStarter){ printf("      %s has no class %u starter\n", ri.name, c); missing++; }
      }
    }
    ck(classesWithLines == (REGION_COUNT - 1) * CLS_COUNT && missing==0, "every sector has a line and a starter of every class");
  }

  // --- eggs no longer stay inside the chosen region: every pack on the card is in the pool
  {
    Pet p; seed(p);
    for (uint8_t r=0; r<REGION_COUNT-1; r++){
      p.setRegion(r);
      const RegionInfo &ri = REGIONS[r];
      int out=0, bad=0;
      for (int i=0;i<400;i++){
        int16_t d = p.pickEggSpecies();
        if (d < ri.lo || d > ri.hi) out++;
        if (d < 1 || d > DEX_COUNT) bad++;
      }
      char msg[80];
      snprintf(msg,sizeof(msg),"with %s chosen, eggs also come from other regions", ri.name);
      ck(out>0 && bad==0, msg);
    }
  }

  // --- ALL really does span everything. Seeded lightly: eggs prefer what the
  // Databank lacks, and with 60 of 92 registered whole sectors are complete.
  {
    { Preferences w; w.begin("stargotchi", false); w.clear(); w.end(); }   // the blocks above saved 60
    Pet p; seed(p, 10);
    ck(p.registeredCount() <= 12, "the light seed really is light");
    p.setRegion(REGION_ALL);
    bool seen[REGION_COUNT]={false};
    for (int i=0;i<900;i++) seen[regionOfDex(p.pickEggSpecies())] = true;
    int sectors = 0;
    for (uint8_t r=0;r<REGION_COUNT;r++) if (r != REGION_ALL && seen[r]) sectors++;
    for (uint8_t r=0;r<REGION_COUNT;r++) if (r != REGION_ALL && !seen[r]) printf("      never drawn: %s\n", REGIONS[r].name);
    ck(sectors == REGION_COUNT - 1, "ALL draws from every sector");
  }

  // --- a first egg gives a starter from the chosen region
  {
    for (uint8_t r=0; r<REGION_COUNT; r++){
      Pet p; p.begin(); p.factoryReset(); p.begin();
      p.setRegion(r);
      const RegionInfo &ri = REGIONS[r];
      bool ok=true;
      for (int i=0;i<60;i++){
        int16_t d = p.pickEggSpecies();
        bool found=false;
        for (uint8_t k=0;k<ri.starterCount;k++) if (ri.starters[k]==d) found=true;
        if (!found) ok=false;
      }
      char msg[72];
      snprintf(msg,sizeof(msg),"a first egg in %s is one of its starters", ri.name);
      ck(ok, msg);
    }
  }

  // --- switching region moves the WAITING egg
  {
    Pet p; seed(p);
    p.setRegion(0);
    p.newEgg();
    ck(p.isEgg(), "an egg is waiting");
    int16_t k = p.eggPeek();
    ck(k>=1 && k<=DEX_COUNT, "and it is a creature of the pool");
    p.setRegion(1);
    ck(p.isEgg() && p.eggPeek()>=1 && p.eggPeek()<=DEX_COUNT, "switching the starter region leaves a valid egg");
    p.setRegion(2);
    ck(p.isEgg() && p.eggPeek()>=1 && p.eggPeek()<=DEX_COUNT, "and on to Hoenn");
  }

  // --- RULE 1: the rarity it was granted is kept
  {
    int checked=0, kept=0;
    for (int trial=0; trial<40; trial++){
      Pet p; seed(p);
      p.setRegion(0);
      p.newEgg();
      uint8_t tier = p.eggRarity();
      for (uint8_t r=1; r<REGION_COUNT; r++){
        p.setRegion(r);
        checked++;
        if (p.eggRarity()==tier) kept++;
      }
    }
    ck(checked==kept, "a region change never changes the rarity tier");
    printf("      (%d switches, %d kept their tier)\n", checked, kept);
  }

  // --- RULE 2: each region is remembered, so flipping is not a re-roll
  {
    Pet p; seed(p);
    p.setRegion(0);
    p.newEgg();
    int16_t first[REGION_COUNT];
    for (uint8_t r=0;r<REGION_COUNT;r++){ p.setRegion(r); first[r]=p.eggPeek(); }
    bool stable=true;
    std::set<int16_t> everSeen[REGION_COUNT];
    for (int lap=0; lap<25; lap++)
      for (uint8_t r=0;r<REGION_COUNT;r++){
        p.setRegion(r);
        everSeen[r].insert(p.eggPeek());
        if (p.eggPeek() != first[r]) stable=false;
      }
    ck(stable, "flipping between regions always returns the same creature");
    size_t worst=0;
    for (uint8_t r=0;r<REGION_COUNT;r++) worst = worst > everSeen[r].size() ? worst : everSeen[r].size();
    ck(worst==1, "so 100 switches yield at most one candidate per region");
  }

  // --- a hatched creature is never touched
  {
    Pet p; seed(p);
    p.dbgHatchAs(6,false);
    int16_t was = p.speciesId;
    p.setRegion(1);
    p.setRegion(2);
    ck(p.speciesId==was, "changing region does not transform a living creature");
  }

  // --- a new egg forgets the old one's candidates
  {
    Pet p; seed(p);
    p.setRegion(0);
    p.newEgg();
    p.setRegion(1);
    int16_t before = p.eggPeek();
    p.newEgg();
    p.setRegion(0);
    p.setRegion(1);
    // it may coincide by chance, but the memo must have been cleared: check the
    // stored table rather than the outcome
    ck(p.eggByRegion[2]==0 && p.eggByRegion[REGION_ALL]==0,
       "a new egg clears what the old one would have been");
    (void)before;
  }

  // --- it survives a reload, like every other player-wide setting
  {
    Pet p; seed(p);
    p.setRegion(2);
    p.newEgg();
    int16_t t = p.eggPeek();
    Pet q; q.begin();
    ck(q.region==2, "the region persists");
    ck(q.eggPeek()==t, "and so does the egg it chose");
    q.setRegion(0);
    Pet r2; r2.begin();
    ck(r2.region==0, "and a change persists too");
  }

  // --- an out-of-range region in a save cannot index the table
  {
    Pet p; seed(p);
    p.setRegion(1);
    p.region = 99;               // as a corrupt or newer save might have it
    p.setRegion(99);             // must normalise rather than read off the end
    ck(p.region < REGION_COUNT, "an impossible region is brought back in range");
  }

  // A species with no art must never hatch. It keeps its dex number --
  // removing one renumbers every species after it, and dex numbers are
  // positional in saved data -- but an egg containing it would give a
  // creature that can only ever draw as a number. StarGotchi draws every
  // companion (a placeholder until its real art lands), so the list is empty
  // and the rule is kept for the day one is added without art.
  {
    Pet p; seed(p, 60);
    gRegionArt = 0xFFFF;                       // every pack present
    int artless = 0, rolls = 0;
    for (uint8_t r = 0; r < REGION_COUNT; r++) {
      for (int i = 0; i < 400; i++) {
        int16_t d = p.rollInRegion(r, R_COMUN);
        rolls++;
        if (!speciesHasArt(d)) artless++;
      }
    }
    printf("      %d rolls across %d regions\n", rolls, (int)REGION_COUNT);
    ck(artless == 0, "no egg ever contains a species with no art");
    ck(NO_ART_COUNT == 0, "and every companion has art (tools/sprites_sw draws them all)");
  }

  // ---- the probes that decide whether a region's pack is installed
  //
  // sdScanRegionArt() declares a region present by finding three specific
  // sprite files. If a probe lands on a species with no art, that file exists
  // in NO pack and the region can never be detected however completely it was
  // installed. That shipped once upstream: a fully installed region reported
  // NEEDS PACK on a board. So the probes are checked against the FILES the
  // sprite pipeline wrote, not against a list.
  {
    int badProbe = 0;
    for (uint8_t r = 0; r < REGION_COUNT; r++) {
      if (r == REGION_ALL) continue;
      for (uint8_t i = 0; i < 3; i++) {
        int16_t d = sdRegionProbe(r, i);
        if (d < REGIONS[r].lo || d > REGIONS[r].hi) {
          printf("      %s probe %u = %d, outside the region\n", REGIONS[r].name, i, d);
          badProbe++;
        } else if (!speciesHasArt(d)) {
          printf("      %s probe %u = %d %s has NO ART -- unreachable\n",
                 REGIONS[r].name, i, d, DEX_TBL[d].name);
          badProbe++;
        }
      }
    }
    ck(badProbe == 0, "every region's install probes land on species that are packed");
    // and it must be able to fail: a dex number with no file is caught
    int missing = 0;
    for (uint8_t r = 0; r < REGION_COUNT; r++) {
      if (r == REGION_ALL) continue;
      for (uint8_t i = 0; i < 3; i++) {
        char path[512];
        snprintf(path, sizeof(path), "%s/p%03u.bin", SPRITE_DIR, (unsigned)sdRegionProbe(r, i));
        FILE *f = fopen(path, "rb");
        if (!f) { printf("      no sprite file at %s\n", path); missing++; } else fclose(f);
      }
    }
    ck(missing == 0, "and each probe's sprite file really exists");
    char path[512];
    snprintf(path, sizeof(path), "%s/p%03u.bin", SPRITE_DIR, (unsigned)(DEX_COUNT + 1));
    FILE *f = fopen(path, "rb");
    ck(f == nullptr, "(while one past the dex has none, so that check bites)");
    if (f) fclose(f);
  }

  printf("%s\n", bad?"FAILURES":"all good");
  return bad?1:0;
}
