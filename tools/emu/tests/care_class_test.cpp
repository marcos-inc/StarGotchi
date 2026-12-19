// Care by class: the WORDS follow the companion, the NUMBERS do not.
//
// classtext.h maps each creature word to its droid and recruit variant. This checks the
// table is whole (every row has three distinct words for the classes that differ, and
// nothing points past the string table), that Pet::companionClass() is what the screens
// ask, and that feeding, washing and resting a droid or a recruit moves the four stats by
// exactly what it does for a creature: care is re-themed, not re-balanced.
#include "Arduino.h"
#include "Preferences.h"
#include "pet.h"
#include "dex.h"
#include "i18n.h"
#include "classtext.h"
#include <cstdio>
#include <cstring>
uint32_t g_seed = 7;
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

struct After { int full, joy, ene, hyg; };
static After careAs(int16_t dex, int what) {
  Pet p; p.begin();
  p.dbgHatchAs(dex, false);
  p.fullness = 40; p.joy = 40; p.energy = 40; p.hygiene = 40;
  p.sleeping = false;
  if (what == 0) {                          // a berry it does NOT love: favourites are per species, not class
    uint8_t c = 0;
    while (c < 2 && p.lovesBerry(c)) c++;
    p.feedBerry(c);
  }
  else if (what == 1) p.clean(WASH_SHOWER);
  else p.toggleLight();
  return { p.fullness, p.joy, p.energy, p.hygiene };
}

int main(){
  loadLang();
  { Pet w; w.begin(); w.factoryReset(); }
  gRegionArt = 0xFFFF;

  // --- the table
  {
    bool inRange = true, droidDiffers = true, creatureSelf = true;
    for (unsigned i = 0; i < CLASS_TEXT_COUNT; i++) {
      const ClassText &c = CLASS_TEXT[i];
      if (c.creature >= STR_COUNT || c.droid >= STR_COUNT || c.recruit >= STR_COUNT) inRange = false;
      if (c.droid == c.creature) droidDiffers = false;
      if (classStr(c.creature, CLS_CREATURE) != c.creature) creatureSelf = false;
    }
    ck(inRange, "every class word is a real string");
    ck(droidDiffers, "a droid never says the creature's word");
    ck(creatureSelf, "a creature keeps its own words");
    ck(classStr(S_COINS, CLS_DROID) == S_COINS, "a word with no variants passes through");
  }

  // --- the three verbs, by class: food, bath, sleep
  {
    ck(classStr(S_FOOD_TITLE, CLS_DROID) == S_CHARGE_TITLE && classStr(S_FOOD_TITLE, CLS_RECRUIT) == S_RATIONS_TITLE,
       "food: a droid CHARGES, a recruit eats RATIONS");
    ck(classStr(S_BATH_TITLE, CLS_DROID) == S_OIL_BATH && classStr(S_BATH_TITLE, CLS_RECRUIT) == S_SHOWER_TITLE,
       "bath: a droid gets an OIL BATH, a recruit a SHOWER");
    ck(classStr(S_SLEEP_TITLE, CLS_DROID) == S_REPAIR_TITLE && classStr(S_SLEEP_TITLE, CLS_RECRUIT) == S_MEDITATE_TITLE,
       "sleep: a droid runs a REPAIR cycle, a recruit MEDITATES");
    ck(classStr(S_EATING, CLS_DROID) == S_CHARGING && classStr(S_EATING, CLS_RECRUIT) == S_RATIONS_DOWN,
       "and what it says while doing it");
    ck(classStr(S_PLACE_CENTER, CLS_DROID) == S_REPAIR_BAY && classStr(S_PLACE_CENTER, CLS_CREATURE) == S_PLACE_CENTER,
       "the Medbay is the repair bay for a droid");
    ck(!strcmp(T(classStr(S_FOOD_TITLE, CLS_DROID)), "CHARGE") && !strcmp(T(classStr(S_BATH_TITLE, CLS_DROID)), "OIL BATH"),
       "the droid's words read CHARGE and OIL BATH");
    ck(!strcmp(T(classStr(S_SLEEP_TITLE, CLS_RECRUIT)), "MEDITATE") && !strcmp(T(classStr(S_FOOD_TITLE, CLS_RECRUIT)), "RATIONS"),
       "the recruit's read RATIONS and MEDITATE");
  }

  // --- the screens ask the live companion
  {
    Pet p; p.begin();
    p.dbgHatchAs(DEX_ASTRO_MK_I, false);
    ck(p.companionClass() == CLS_DROID, "an ASTRO MK I is a droid");
    p.dbgHatchAs(DEX_YOUNGLING, false);
    ck(p.companionClass() == CLS_RECRUIT, "a YOUNGLING is a recruit");
    p.dbgHatchAs(DEX_DEWLET, false);
    ck(p.companionClass() == CLS_CREATURE, "a DEWLET is a creature");
    p.dbgSetEgg(DEX_ASTRO_MK_I, false);
    ck(p.isEgg() && p.companionClass() == CLS_DROID, "a parts crate is already a droid");
  }

  // --- the pens are named by the pair being bred, not by who you raise
  {
    Pet p; p.begin();
    p.dbgHatchAs(DEX_YOUNGLING, false);
    memset(&p.nursery, 0, sizeof(p.nursery));
    ck(!p.nurseryIsPens(), "nobody in the pens and a recruit at home: the droid workshop");
    p.dbgHatchAs(DEX_DEWLET, false);
    ck(p.nurseryIsPens(), "nobody there and a creature at home: the creature pens");
    p.nursery.aDex = DEX_ASTRO_MK_I; p.nursery.bDex = DEX_PROBE_MK_I;
    ck(!p.nurseryIsPens(), "two droids left by a creature player: the droid workshop");
    p.nursery.aDex = DEX_KAADU; p.nursery.bDex = DEX_SHAAK;
    p.dbgHatchAs(DEX_ASTRO_MK_I, false);
    ck(p.nurseryIsPens(), "two creatures left by a droid player: the creature pens");
    p.nursery.bDex = DEX_CADET;
    ck(!p.nurseryIsPens(), "a creature with a recruit: the workshop (pens are for a creature pair)");
  }

  // --- the numbers are the same for all three
  {
    const int16_t WHO[3] = { DEX_DEWLET, DEX_ASTRO_MK_I, DEX_YOUNGLING };
    for (int what = 0; what < 3; what++) {
      After c = careAs(WHO[0], what);
      bool same = true;
      for (int k = 1; k < 3; k++) {
        After o = careAs(WHO[k], what);
        if (o.full != c.full || o.joy != c.joy || o.ene != c.ene || o.hyg != c.hyg) same = false;
      }
      static const char *const W[3] = { "food", "bath", "sleep" };
      char m[80];
      snprintf(m, sizeof(m), "%s moves the stats the same for a creature, a droid and a recruit", W[what]);
      ck(same, m);
    }
    After f = careAs(DEX_ASTRO_MK_I, 0), b = careAs(DEX_ASTRO_MK_I, 1);
    ck(f.full > 40 && b.hyg > 40, "and a droid's charge and oil bath really do something");
  }

  // --- recruit items take the contact's class
  {
    ck(recruitItemName(CLS_CREATURE, 0) == S_RI_JERKY && recruitItemName(CLS_DROID, 1) == S_RI_BOLT &&
       recruitItemName(CLS_RECRUIT, 2) == S_RI_HOLOCRON, "jerky for a creature, a bolt for a droid, an invite for a recruit");
    ck(!strcmp(T(recruitItemName(CLS_CREATURE, 2)), "Krayt Pearl") && !strcmp(T(recruitItemName(CLS_DROID, 0)), "Scrap Bolt") &&
       !strcmp(T(recruitItemName(CLS_RECRUIT, 0)), "Credit Chit"), "named as the theme bible says");
    bool distinct = true;
    for (int a = 0; a < 9; a++) for (int b = a + 1; b < 9; b++)
      if (recruitItemName(a / 3, a % 3) == recruitItemName(b / 3, b % 3)) distinct = false;
    ck(distinct, "nine different names");
    ck(recruitItemName(9, 9) == S_RI_JERKY, "out of range falls back safely");
  }

  printf("\n%s (%d failed)\n", bad ? "FAILED" : "ALL PASS", bad);
  return bad ? 1 : 0;
}
