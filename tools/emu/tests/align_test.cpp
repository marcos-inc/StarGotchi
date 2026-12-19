// What moves the alignment meter, and what the meter then decides.
//
// Pet::alignDelta() is the table and Pet::alignEvent() the one door; this asserts the
// callers that matter (neglect inside tick(), the quest's last choice) actually go
// through it. Then the growth it drives: a recruit at +1 and at -1 forks differently,
// and the same pair with the meter FLIPPED forks the other way, so the check fails if
// branchPick() ever stops reading the alignment. And the droid's half: a part fitted
// from the bag decides the model, a part that does not belong is refused.
// Plus the kyber crystal: the colour rule and its one-off boost.
#include "Arduino.h"
#include "Preferences.h"
#include "pet.h"
#include "dex.h"
#include "classtext.h"
#include <cstdio>
#include <cstring>
uint32_t g_seed = 61;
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

  // --- the table: every event has a direction, and only the boss win depends on the side
  {
    ck(Pet::alignDelta(AE_LET_GO, SIDE_LIGHT) == ALIGN_D_LET_GO && ALIGN_D_LET_GO > 0, "letting a contact go pulls Light");
    ck(Pet::alignDelta(AE_RECRUIT, SIDE_LIGHT) < 0 && Pet::alignDelta(AE_KO, SIDE_LIGHT) < Pet::alignDelta(AE_RECRUIT, SIDE_LIGHT),
       "recruiting pulls a little Dark, knocking it out more");
    ck(Pet::alignDelta(AE_NEGLECT, SIDE_LIGHT) == ALIGN_D_NEGLECT && ALIGN_D_NEGLECT < 0, "neglect pulls Dark");
    ck(Pet::alignDelta(AE_SPARE, SIDE_DARK) == ALIGN_D_QUEST && Pet::alignDelta(AE_STRIKE, SIDE_LIGHT) == -ALIGN_D_QUEST,
       "SPARE is Light and STRIKE is Dark, whatever the side");
    ck(Pet::alignDelta(AE_BOSS_WIN, SIDE_LIGHT) > 0 && Pet::alignDelta(AE_BOSS_WIN, SIDE_DARK) < 0,
       "a boss win pulls towards the side you chose");
    ck(Pet::alignDelta(AE_KINDS, SIDE_LIGHT) == 0, "an unknown event moves nothing");
    for (uint8_t e = 0; e < AE_KINDS; e++)
      if (!Pet::alignDelta(e, SIDE_LIGHT)) { ck(false, "every event moves the meter"); break; }
  }

  // --- the door: alignEvent clamps at both ends
  {
    Pet p; p.begin();
    p.setAlignment(ALIGN_MAX - 1);
    p.alignEvent(AE_LET_GO);
    ck(p.alignment() == ALIGN_MAX, "a let-go at +99 stops at +100");
    p.setAlignment(-ALIGN_MAX + 1);
    p.alignEvent(AE_NEGLECT);
    ck(p.alignment() == -ALIGN_MAX, "neglect at -99 stops at -100");
    p.setAlignment(0);
    p.alignEvent(AE_RECRUIT);
    ck(p.alignment() == ALIGN_D_RECRUIT, "a recruit from 0 lands on its delta");
  }

  // --- neglect really goes through it: a care mistake in tick() pulls Dark
  {
    Pet p; p.begin();
    p.dbgHatchAs(DEX_YOUNGLING, false);
    p.setAlignment(20);
    uint8_t m = p.careMistakes;
    p.fullness = 5; p.joy = p.energy = p.hygiene = 80; p.sleeping = false;
    p.dbgTick();
    ck(p.careMistakes == m + 1, "a need left at 5 is a care mistake");
    ck(p.alignment() == 20 + ALIGN_D_NEGLECT, "and the mistake pulls the meter Dark");
    Pet q; q.begin();
    q.dbgHatchAs(DEX_YOUNGLING, false);
    q.setAlignment(20);
    q.fullness = q.joy = q.energy = q.hygiene = 80; q.sleeping = false;
    q.dbgTick();
    ck(q.alignment() == 20, "a cared-for companion leaves the meter alone (negative check)");
  }

  // --- the quest's last choice: once per finished quest
  {
    Pet p; p.begin();
    p.questWeek = 2900; p.questStep = 0;          // a quest in progress (no clock here, so set the week)
    p.setAlignment(0);
    ck(!p.questChoicePending() && !p.questChoice(true), "no choice before the story ends");
    p.questStep = QUEST_STEPS;
    ck(p.questChoicePending(), "the finished quest asks SPARE or STRIKE");
    ck(p.questChoice(true) && p.alignment() == ALIGN_D_QUEST, "SPARE pulls Light");
    ck(!p.questChoicePending() && !p.questChoice(false) && p.alignment() == ALIGN_D_QUEST, "and it is asked only once");
    Pet q; q.begin();
    ck(!q.questChoicePending(), "the answer survives a reload");
    q.questWeek++; q.questStep = QUEST_STEPS;
    ck(q.questChoice(false) && q.alignment() == 0, "next week's STRIKE pulls Dark");
  }

  // --- recruit growth at the edge of the meter: +1 vs -1, then flipped
  {
    ck(growFrom(DEX_PADAWAN, 1, PART_NONE) == DEX_JEDI_KNIGHT, "a PADAWAN at +1 becomes a JEDI KNIGHT");
    ck(growFrom(DEX_PADAWAN, -1, PART_NONE) == DEX_FALLEN_JEDI, "a PADAWAN at -1 becomes a FALLEN JEDI");
    // negative check: a PADAWAN raised Light, then pushed Dark by neglect and strikes, falls
    Pet p; p.begin();
    p.setAlignment(1);
    p.dbgHatchAs(DEX_PADAWAN, false);
    p.alignEvent(AE_NEGLECT);
    ck(p.branchPick(DEX_PADAWAN) == DEX_FALLEN_JEDI, "the same PADAWAN, neglected once, picks FALLEN JEDI instead");
    p.alignEvent(AE_SPARE);
    p.alignEvent(AE_SPARE);
    ck(p.branchPick(DEX_PADAWAN) == DEX_JEDI_KNIGHT, "and sparing brings it back to the Light");
    ck(growFrom(DEX_ACOLYTE, 30, PART_NONE) == DEX_REDEEMED && growFrom(DEX_ACOLYTE, -30, PART_NONE) == DEX_SITH_WARRIOR,
       "a Sith ACOLYTE can be REDEEMED by a Light player");
  }

  // --- the droid's part: from the bag, the right one only
  {
    uint8_t jet = partFor(DEX_ASTRO_MK_II, DEX_ASTRO_JET), weld = partFor(DEX_ASTRO_MK_II, DEX_ASTRO_WELDER);
    uint8_t cloak = partFor(DEX_PROTO_MK_II, DEX_INFILTRATOR);
    Pet p; p.begin();
    memset(p.partBag, 0, sizeof(p.partBag));
    p.dbgHatchAs(DEX_ASTRO_MK_I, false);
    ck(Pet::partFits(DEX_ASTRO_MK_I, jet) && Pet::partFits(DEX_ASTRO_MK_II, weld), "a thruster or a welder fits an ASTRO line, even at Mk I");
    ck(!Pet::partFits(DEX_ASTRO_MK_I, cloak), "a cloak module does not");
    ck(!Pet::partFits(DEX_ASTRO_JET, jet), "nor anything once the fork is behind it");
    ck(!Pet::partFits(DEX_PADAWAN, jet), "and no part fits a recruit");
    ck(p.fitPart(jet) == FIT_NONE_LEFT, "an empty bag fits nothing");
    p.addPart(jet); p.addPart(cloak); p.addPart(weld);
    ck(p.fitPart(cloak) == FIT_WRONG_PART && p.partBag[cloak] == 1 && p.fittedPart == PART_NONE, "the wrong part is refused and kept");
    ck(p.fitPart(jet) == FIT_OK && p.fittedPart == jet && p.partBag[jet] == 0, "the thruster goes in, out of the bag");
    ck(p.fitPart(weld) == FIT_OK && p.fittedPart == weld && p.partBag[jet] == 1 && p.partBag[weld] == 0,
       "swapping to the welder puts the thruster back in the bag");
    Pet q; q.begin();
    ck(q.fittedPart == weld && q.partBag[jet] == 1 && q.partBag[cloak] == 1, "the bag and the fitted part survive a reload");
    q.dbgHatchAs(DEX_ASTRO_MK_II, false);
    q.fittedPart = weld;
    q.ageMinutes = (uint32_t)(DEX_TBL[DEX_ASTRO_MK_II].evolveLevel + 1) * MINUTES_PER_LEVEL;
    q.fullness = q.joy = q.energy = q.hygiene = 100;
    q.evolve();
    ck(q.speciesId == DEX_ASTRO_WELDER, "the fitted welder makes an ASTRO WELDER");
    Pet r; r.begin();
    r.dbgHatchAs(DEX_PADAWAN, false);
    ck(r.fitPart(jet) == FIT_NOT_DROID, "a recruit cannot take a part");
    // a part fitted on a Mk I rides through the plain Mk I -> Mk II upgrade to the fork
    {
      Pet m; m.begin();
      memset(m.partBag, 0, sizeof(m.partBag));
      m.dbgHatchAs(DEX_ASTRO_MK_I, false);
      m.addPart(jet);
      ck(m.fitPart(jet) == FIT_OK, "a thruster fitted on an ASTRO MK I");
      m.ageMinutes = (uint32_t)(DEX_TBL[DEX_ASTRO_MK_I].evolveLevel + 1) * MINUTES_PER_LEVEL;
      m.fullness = m.joy = m.energy = m.hygiene = 100;
      m.evolve();
      ck(m.speciesId == DEX_ASTRO_MK_II && m.fittedPart == jet, "is still fitted after the Mk II upgrade");
      bool allJet = true;
      for (int t = 0; t < 10; t++) {
        Pet n; n.begin();
        n.dbgHatchAs(DEX_ASTRO_MK_II, false);
        n.fittedPart = jet;
        if (n.branchPick(DEX_ASTRO_MK_II) != DEX_ASTRO_JET) allJet = false;
      }
      m.ageMinutes = (uint32_t)(DEX_TBL[DEX_ASTRO_MK_II].evolveLevel + 1) * MINUTES_PER_LEVEL;
      m.fullness = m.joy = m.energy = m.hygiene = 100;
      m.evolve();
      ck(allJet && m.speciesId == DEX_ASTRO_JET && m.fittedPart == PART_NONE, "and the second upgrade makes the ASTRO JET it was fitted for");
    }
    // the gear belongs to the companion: whoever comes in from the bank starts without it
    {
      Pet g; g.begin();
      memset(g.partBag, 0, sizeof(g.partBag));
      g.dbgHatchAs(DEX_ASTRO_MK_II, false);
      g.addPart(jet); g.fitPart(jet);
      g.saberColour = SABER_RED; g.kyberBoost = true;
      PartyMon in = PartyMon(); in.dex = DEX_PROBE_MK_II; in.level = 30;
      g.reviveFrom(in);
      ck(g.fittedPart == PART_NONE && g.partBag[jet] == 1, "a probe brought back holds no astro part; the thruster is back in the bag");
      ck(g.saberColour == SABER_NONE && !g.kyberBoost, "nor anyone else's saber or kyber boost");
    }
    {   // an ending (farewell, runaway, release) starts a new egg: the unused part comes back too
      Pet g; g.begin();
      memset(g.partBag, 0, sizeof(g.partBag));
      g.dbgHatchAs(DEX_ASTRO_MK_I, false);
      g.addPart(jet); g.fitPart(jet);
      ck(g.partBag[jet] == 0 && g.fittedPart == jet, "fitting takes the part out of the bag");
      g.newEgg();
      ck(g.fittedPart == PART_NONE && g.partBag[jet] == 1, "a new egg puts an unused fitted part back in the bag");
    }
    // the finds: half the time one the line can use
    p.dbgHatchAs(DEX_ASTRO_MK_I, false);
    bool mine = true, any = false;
    for (int pick = 0; pick < 40; pick++) {
      uint8_t a = p.partForRoll(10, (uint8_t)pick);
      if (a != jet && a != weld) mine = false;
      uint8_t b = p.partForRoll(80, (uint8_t)pick);
      if (b != jet && b != weld) any = true;
      if (b >= PART_COUNT) mine = false;
    }
    ck(mine, "a low roll finds a part this droid can use");
    ck(any, "a high roll can find any part");
    for (int i = 0; i < PART_STACK_MAX + 3; i++) p.addPart(0);
    ck(p.partBag[0] == PART_STACK_MAX, "a stack stops at PART_STACK_MAX");
  }

  // --- kyber: the colour follows the alignment; the boost comes once
  {
    ck(Pet::saberAllowed(SABER_BLUE, 0) && Pet::saberAllowed(SABER_GREEN, 80) && !Pet::saberAllowed(SABER_RED, 0),
       "Light players pick blue, green or yellow, not red");
    ck(Pet::saberAllowed(SABER_RED, -1) && !Pet::saberAllowed(SABER_BLUE, -1), "Dark players pick red, not blue");
    ck(Pet::saberAllowed(SABER_PURPLE, ALIGN_GRAY - 1) && Pet::saberAllowed(SABER_PURPLE, -ALIGN_GRAY + 1) &&
       !Pet::saberAllowed(SABER_PURPLE, ALIGN_GRAY) && Pet::saberAllowed(SABER_PURPLE, -ALIGN_GRAY) &&
       !Pet::saberAllowed(SABER_PURPLE, -ALIGN_GRAY - 1),
       "purple only while the meter is gray (-25..24)");
    {
      bool agree = true;
      for (int a = -100; a <= 100; a++)
        if ((alignBand((int8_t)a) == S_ALIGN_GRAY) != Pet::saberAllowed(SABER_PURPLE, (int8_t)a)) {
          agree = false; printf("  disagree at %d\n", a);
        }
      ck(agree, "the card's GRAY band and the purple crystal agree at every alignment");
    }
    ck(!Pet::saberAllowed(SABER_NONE, 0) && !Pet::saberAllowed(SABER_COUNT, 0), "no crystal and out of range are never allowed");

    Pet p; p.begin();
    p.setAlignment(40);
    p.dbgHatchAs(DEX_YOUNGLING, false);
    p.crystals = 0;
    ck(p.useKyber(SABER_BLUE) == KY_NONE_LEFT, "no crystal, no colour");
    p.crystals = 2;
    uint16_t atk0 = p.atkStat();
    ck(p.useKyber(SABER_RED) == KY_COLOUR_LOCKED && p.crystals == 2, "a locked colour keeps the crystal");
    ck(p.useKyber(SABER_GREEN) == KY_OK && p.saberColour == SABER_GREEN && p.crystals == 1, "a green crystal");
    ck(p.atkStat() == atk0 + KYBER_ATK, "and the first crystal adds KYBER_ATK");
    ck(p.useKyber(SABER_BLUE) == KY_OK && p.saberColour == SABER_BLUE && p.atkStat() == atk0 + KYBER_ATK, "a second only changes the colour");
    Pet q; q.begin();
    ck(q.saberColour == SABER_BLUE && q.kyberBoost && q.atkStat() == atk0 + KYBER_ATK, "colour and boost survive a reload");
    q.newEgg();
    ck(q.saberColour == SABER_NONE && !q.kyberBoost, "a new arrival starts without one");
    Pet d; d.begin();
    d.dbgHatchAs(DEX_ASTRO_MK_I, false);
    d.crystals = 1;
    ck(d.useKyber(SABER_BLUE) == KY_NOT_RECRUIT && d.crystals == 1, "a droid has no use for a crystal");
  }

  printf("\n%s (%d failed)\n", bad ? "FAILED" : "ALL PASS", bad);
  return bad ? 1 : 0;
}
