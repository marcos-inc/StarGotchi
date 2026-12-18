// First boot: pick a side, then a class, then one of three starters.
//
// The screens read their species from dex.h's FIRST_BOOT_STARTERS, generated
// from tools/sw_data.py, never from a copy -- this test pins the table AND
// drives the real taps, so a reorder of the data or a drifted hit area fails
// here instead of changing the first screen anyone sees.
#include "Arduino.h"
#include "Arduino_GFX_Library.h"
#include "Preferences.h"
#include "pet.h"
#include "party.h"
#include "uienums.h"
#include <cstdio>
#include <cstring>
uint32_t g_seed=29; FakeSerial Serial; FakeESP ESP; FakeWire Wire;
volatile int g_touchX=0,g_touchY=0; volatile bool g_touchDown=false;
int FakeSerial::available(){return 0;} String FakeSerial::readStringUntil(char){return String("");}
void FakeESP::restart(){exit(0);}

void setup(); void render(); void onTap(int16_t x, int16_t y);
int16_t starterOf(uint8_t side, uint8_t cls, uint8_t i);
uint8_t starterCountShown();
uint8_t uiCurrentScreen();
extern Pet pet;
extern uint8_t gBootStep;
void wipeGame(bool keepSettings);

static int bad=0;
static void ck(bool ok,const char*w){printf("%s  %s\n",ok?"PASS":"FAIL",w); if(!ok)bad++;}

// where bootRow() draws row i on all three screens
static int rowY(int i){ return 110 + i*(70+8) + 35; }

int main(){
  setup();
  render();
  ck(pet.awaitingStarter(), "a brand new save asks for a starter");

  // --- the trios, pinned by name
  const int16_t want[2][CLS_COUNT][3] = {
    { { DEX_KAADU_CHICK, DEX_TAUN_CALF, DEX_LOTH_KIT },
      { DEX_ASTRO_MK_I, DEX_PROBE_MK_I, DEX_MED_MK_I },
      { DEX_YOUNGLING, DEX_CADET, DEX_FOUNDLING } },
    { { DEX_EMBERLING, DEX_TUK_ATA_PUP, DEX_BOARWOLF_PUP },
      { DEX_BATTLE_MK_I, DEX_PROBE_MK_I, DEX_HUNTER_MK_I },
      { DEX_SITH_HOPEFUL, DEX_CADET, DEX_FOUNDLING } },
  };
  bool pinned = starterCountShown() == 3, fits = true;
  for (uint8_t sd = 0; sd < 2; sd++)
    for (uint8_t c = 0; c < CLS_COUNT; c++)
      for (uint8_t i = 0; i < 3; i++) {
        int16_t d = starterOf(sd, c, i);
        if (d != want[sd][c][i]) pinned = false;
        // a starter is the first form of its line, of the class it is listed under
        if (d < 1 || d > DEX_COUNT || DEX_TBL[d].cls != c || DEX_TBL[d].stage != 0 ||
            DEX_TBL[d].rarity == R_EVO) fits = false;
      }
  ck(pinned, "each side offers its three per class, in order");
  ck(fits, "and every one is a first form, of the class it is offered as");

  // --- drive the real three-step flow through onTap: Dark, Droid, the third one
  ck(uiCurrentScreen() == SCR_SIDE, "first boot opens on the side");
  onTap(233, 30);                               // above every row
  ck(gBootStep == 0 && pet.awaitingStarter(), "a tap that misses every row does nothing");
  onTap(233, rowY(1));                          // DARK
  ck(pet.side() == SIDE_DARK && pet.alignment() == -ALIGN_START, "tapping Dark picks the side and starts the meter Dark");
  render();
  ck(uiCurrentScreen() == SCR_CLASS, "then it asks for a class");
  ck(pet.awaitingStarter(), "and has not chosen a companion by itself");
  onTap(233, rowY(CLS_DROID));                  // DROID
  render();
  ck(uiCurrentScreen() == SCR_STARTER, "then the three starters");
  onTap(233, rowY(2));                          // HUNTER MK I
  ck(!pet.awaitingStarter(), "tapping a starter finishes the first boot");
  ck(pet.eggPeek() == DEX_HUNTER_MK_I, "and it is the one that was tapped, for that side and class");
  ck(pet.region == regionOfDex(DEX_HUNTER_MK_I), "the egg region follows the starter's sector");

  // --- and it survives a reload: the choice is saved, the flow is not repeated
  {
    Pet again; again.begin();
    ck(again.side() == SIDE_DARK && again.alignment() == -ALIGN_START, "the side and alignment are saved");
    ck(!again.awaitingStarter(), "and the first boot does not run a second time");
  }

  // --- the Light side's flow lands on a Light starter
  {
    pet.factoryReset();
    Pet fresh; fresh.begin();
    ck(fresh.awaitingStarter(), "a wiped save asks again");
  }

  // --- a wipe in the middle of first boot starts it over at the SIDE, never at the
  // class or starter step with a side nobody picked
  {
    wipeGame(false);
    pet.begin();
    render();
    ck(pet.awaitingStarter() && uiCurrentScreen() == SCR_SIDE, "a fresh first boot opens on the side");
    onTap(233, rowY(1));                        // DARK
    onTap(233, rowY(CLS_RECRUIT));              // RECRUIT
    render();
    ck(uiCurrentScreen() == SCR_STARTER, "(on the starter step now)");
    wipeGame(false);                            // WIPE, or RESTART from settings, right here
    pet.begin();
    render();
    ck(uiCurrentScreen() == SCR_SIDE, "a wipe on the starter step goes back to the side");
    ck(pet.alignment() == 0, "with no side standing until one is picked");
  }

  // --- only one sector's pack on the card: no starter from another sector can be picked
  // (it would draw as "?" and leave the egg sector on a locked one). Tatooine holds
  // the Light droid ASTRO MK I and the recruit FOUNDLING, and none of the creatures.
  {
    wipeGame(false);
    pet.begin();
    const uint16_t allArt = gRegionArt;
    gRegionArt = (uint16_t)(1u << regionOfDex(DEX_ASTRO_MK_I));
    render();
    onTap(233, rowY(0));                        // LIGHT
    render();
    ck(uiCurrentScreen() == SCR_CLASS, "with one pack, the side still opens");
    onTap(233, rowY(CLS_CREATURE));             // no Light creature lives on Tatooine
    render();
    ck(uiCurrentScreen() == SCR_CLASS, "a class with no starter in an installed sector cannot be tapped");
    onTap(233, rowY(CLS_RECRUIT));              // YOUNGLING, CADET, FOUNDLING
    render();
    ck(uiCurrentScreen() == SCR_STARTER, "a class with one does open");
    onTap(233, rowY(0));                        // YOUNGLING: Coruscant, not installed
    ck(pet.awaitingStarter(), "a starter from a sector without its pack cannot be picked");
    pet.chooseStarter(DEX_YOUNGLING);           // nor by any other path to the same rule
    ck(pet.awaitingStarter(), "and chooseStarter() itself refuses it");
    onTap(233, rowY(2));                        // FOUNDLING: Tatooine
    ck(!pet.awaitingStarter() && pet.eggPeek() == DEX_FOUNDLING, "one from the installed sector can");
    ck(pet.region == regionOfDex(DEX_FOUNDLING) && regionAvailable(pet.region), "and the egg sector is a playable one");
    // and with no pack at all nothing is locked: nothing could be drawn either way
    wipeGame(false);
    pet.begin();
    gRegionArt = 0;
    ck(starterPickable(DEX_YOUNGLING) && starterPickable(DEX_KAADU_CHICK), "with no pack at all, first boot is not a dead end");
    gRegionArt = allArt;
  }

  printf("%s\n", bad?"FAILURES":"all good");
  return bad?1:0;
}
