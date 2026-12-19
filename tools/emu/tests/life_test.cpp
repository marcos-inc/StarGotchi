// Thread 9, life and activities: the missions and quests speak for the player's
// SIDE, side-only gear is sold (and handed out) only to its side, May the 4th and
// Life Day land on their dates, and the companion talks like its side and class.
// Asserted against lifetext.h, Pet and talkPick() themselves.
#include "Arduino.h"
#include "Preferences.h"
#include "pet.h"
#include "talk.h"
#include "talk_groups.h"
#include "lifetext.h"
#include "i18n.h"
#include <cstdio>
#include <cstring>
uint32_t g_seed=94; FakeSerial Serial; FakeESP ESP; FakeWire Wire;
volatile int g_touchX=0,g_touchY=0; volatile bool g_touchDown=false; bool wasPressed=false;
uint32_t millis(){return 0;} void FakeESP::restart(){exit(0);}
int FakeSerial::available(){return 0;} String FakeSerial::readStringUntil(char){return String("");}
void sfxPlay(uint8_t){}
static int bad=0;
static void ck(bool ok,const char*w){printf("%s  %s\n",ok?"PASS":"FAIL",w); if(!ok)bad++;}
static uint32_t rnd(uint32_t n){ return n ? (uint32_t)random(n) : 0; }

static int fmtCount(const char *s) { int n = 0; for (; *s; s++) if (*s == '%') { if (s[1] == '%') s++; else n++; } return n; }
static bool sameFormats(StrId a, StrId b) {         // a goal is passed to whichever one is shown
  const char *x = T(a), *y = T(b);
  if (fmtCount(x) != fmtCount(y)) return false;
  const char *p = strchr(x, '%'), *q = strchr(y, '%');
  return !p || (q && p[1] == q[1]);
}

static void fresh(Pet &p, uint32_t day) {
  p.begin();
  p.dbgHatchAs(1, false);
  p.lastSeenEpoch = day * 86400 + 12 * 3600;
  p.hatsOwned = 0; p.hatOn = -1; p.accOwned = 0; p.accOn[0] = p.accOn[1] = p.accOn[2] = -1;
  p.decorOwned = 0; p.giftDay = 0; p.coins = 5000;
}

int main(){
  loadLang();

  // --- missions: a Light and a Dark wording for every one, same task, same number
  {
    int missing = 0, same = 0, fmt = 0;
    for (uint8_t m = 0; m < MIS_COUNT; m++) {
      StrId l = missionTextFor(m, SIDE_LIGHT), d = missionTextFor(m, SIDE_DARK);
      if (l == (StrId)0 || d == (StrId)0 || !*T(l) || !*T(d)) { missing++; printf("      mission %u has no text\n", m); }
      if (l == d || !strcmp(T(l), T(d))) { same++; printf("      mission %u says the same on both sides: %s\n", m, T(l)); }
      if (!sameFormats(l, d)) { fmt++; printf("      mission %u: '%s' vs '%s'\n", m, T(l), T(d)); }
    }
    ck(missing == 0, "every mission has words on both sides (none zero-filled)");
    ck(same == 0, "and the Dark side's words are its own");
    ck(fmt == 0, "both carry the same number placeholder, so the goal prints either way");
    ck(missionTextFor(MIS_CENTER, SIDE_LIGHT) == S_MIS_CENTER && missionTextFor(MIS_CENTER, SIDE_DARK) == S_MISD_CENTER,
       "the table lines up with the MissionId order (MIS_CENTER)");
    ck(missionTextFor(MIS_DECOR, SIDE_DARK) == S_MISD_DECOR, "down to the last one");
  }

  // --- weekly quests: a story per side, a real giver, and both sides' step words
  {
    int bad_q = 0;
    for (uint8_t q = 0; q < QUEST_COUNT; q++) {
      const QuestStory &l = questStory(q, SIDE_LIGHT), &d = questStory(q, SIDE_DARK);
      bool ok = l.title != d.title && strcmp(T(l.title), T(d.title)) && *T(l.title) && *T(d.title)
             && l.giver >= 1 && l.giver <= DEX_COUNT && d.giver >= 1 && d.giver <= DEX_COUNT;
      if (!ok) { bad_q++; printf("      quest %u: '%s' / '%s'\n", q, T(l.title), T(d.title)); }
    }
    ck(bad_q == 0, "12 Light stories and 12 Dark ones, each with a companion giving it");
    ck(questStory(0, SIDE_LIGHT).title == S_QUEST_1 && questStory(0, SIDE_DARK).title == S_QD_1, "week 0: the plans or the spy");
    int steps = 0, stepSame = 0;
    for (uint8_t k = 0; k < QK_COUNT; k++) {
      StrId l = questStepTextFor(k, SIDE_LIGHT), d = questStepTextFor(k, SIDE_DARK);
      if (l == (StrId)0 || d == (StrId)0) steps++;
      if (!strcmp(T(l), T(d))) { stepSame++; printf("      step kind %u says the same: %s\n", k, T(l)); }
    }
    ck(steps == 0 && stepSame == 0, "every quest step has its own words on each side");
    // the steps the quests really use, both sides
    int used = 0;
    for (uint8_t q = 0; q < QUEST_COUNT; q++)
      for (uint8_t s = 0; s < QUEST_STEPS; s++) if (*T(questStepTextFor(Pet::questStepKind(q, s), SIDE_DARK))) used++;
    ck(used == QUEST_COUNT * QUEST_STEPS, "every step of every story reads on the Dark side");
    ck(schoolName(SIDE_LIGHT) != schoolName(SIDE_DARK) && birthdayToast(SIDE_LIGHT) != birthdayToast(SIDE_DARK),
       "the school and the anniversary are the side's own");
  }

  // --- side-only gear
  {
    int light = 0, dark = 0;
    for (uint8_t h = 0; h < HAT_COUNT; h++) { light += hatSide(h) == SIDE_LIGHT; dark += hatSide(h) == SIDE_DARK; }
    for (uint8_t a = 0; a < ACC_COUNT; a++) { light += accSide(a) == SIDE_LIGHT; dark += accSide(a) == SIDE_DARK; }
    ck(light == 4 && dark == 4, "four Light-only pieces and four Dark-only");
    ck(hatSide(HAT_ARCADE) == GEAR_ANY && hatSide(HAT_VISOR) == GEAR_ANY, "the arcade prizes are for anybody");

    Pet p; fresh(p, 20000);
    p.setAlignment(-30);                                   // leaning Dark
    ck(!p.buyHat(HAT_WREATH) && !p.ownsHat(HAT_WREATH) && p.coins == 5000, "a Dark player cannot buy the Jedi hood, and pays nothing");
    ck(!p.buyAcc(ACC_CAPE) && !p.ownsAcc(ACC_CAPE), "nor the Jedi robe");
    ck(p.buyHat(HAT_WITCH) && p.ownsHat(HAT_WITCH), "but the Sith hood is theirs to buy");
    ck(p.buyAcc(ACC_WINGS) && p.wearingAcc(ACC_WINGS), "and the Sith cloak");
    ck(p.buyHat(HAT_CAP), "gear for anybody stays on sale");
    p.setAlignment(40);                                    // drifted Light since
    ck(!p.buyHat(HAT_GRAD), "now the Imperial cap is closed to them");
    p.wearHat(HAT_WITCH);
    ck(p.hatOn == HAT_WITCH, "what they already own stays wearable after the meter flips");
    ck(p.buyHat(HAT_WREATH), "and the Jedi hood opens (the gate engages both ways)");

    // the grab bag and the quest reward never hand over the other side's gear
    Pet q; fresh(q, 20000);
    q.setAlignment(-60);
    int got = 0;
    for (int i = 0; i < 4000; i++) {
      q.capDay = 0; q.capSpins = 0; q.coins = 5000;
      if (q.spinCapsule(true) == CAP_HAT) got++;
    }
    ck(got > 0, "the grab bag did hand out gear (the check below is not vacuous)");
    ck(!q.ownsHat(HAT_WREATH), "but never the Light side's hood to a Dark player");
    ck(q.ownsHat(HAT_WITCH) || q.ownsHat(HAT_GRAD), "while the Dark side's own can come out of it");
  }

  // --- the events by the date
  {
    int y, m, d;
    Pet::civilDate(20577, y, m, d);
    ck(y == 2026 && m == 5 && d == 4, "day 20577 is 2026-05-04");
    Pet p; fresh(p, 20577);
    ck(p.eventToday() == EVENT_MAY4 && p.holidayToday() == GIFT_MAY4, "4 May is May the 4th");
    ck(p.claimHolidayGift() == GIFT_MAY4 && p.ownsDecor(DEC_SABER), "its gift is the saber hilt");
    ck(p.claimHolidayGift() == GIFT_NONE, "once");
    fresh(p, 20578);
    ck(p.eventToday() != EVENT_MAY4 && p.holidayToday() == GIFT_NONE, "5 May is an ordinary day");
    fresh(p, 20812);
    Pet::civilDate(20812, y, m, d);
    ck(m == 12 && d == 25 && p.eventToday() == EVENT_WINTER && p.holidayToday() == GIFT_CHRISTMAS, "25 December is Life Day");
    ck(p.claimHolidayGift() == GIFT_CHRISTMAS && p.ownsHat(HAT_SANTA), "and gives the Life Day hood");
    ck(hatSide(HAT_SANTA) == GEAR_ANY, "which either side may wear");
    ck(DEC_SABER >= DEC_SHOP_COUNT, "the saber hilt is a gift, never sold");
  }

  // --- talk: the side it fights for, May the 4th, and a droid's own needs
  {
    TalkCtx c; c.hour = 12; c.side = SIDE_DARK;
    int dark = 0, light = 0;
    for (int i = 0; i < 600; i++) { uint8_t g = talkGroupOf(talkPick(c, rnd)); dark += g == TG_DARK; light += g == TG_LIGHT; }
    ck(dark > 0 && light == 0, "a Dark companion talks Dark, never Light");
    c.side = SIDE_LIGHT; dark = light = 0; talkForget();
    for (int i = 0; i < 600; i++) { uint8_t g = talkGroupOf(talkPick(c, rnd)); dark += g == TG_DARK; light += g == TG_LIGHT; }
    ck(light > 0 && dark == 0, "and a Light one the other way round");
    c.event = EVENT_MAY4; int may = 0; talkForget();
    for (int i = 0; i < 300; i++) may += talkGroupOf(talkPick(c, rnd)) == TG_MAY4;
    ck(may > 0, "on May the 4th it says so");
    TalkCtx h; h.hungry = true; h.droid = true; int droid = 0, plain = 0; talkForget();
    for (int i = 0; i < 200; i++) { uint8_t g = talkGroupOf(talkPick(h, rnd)); droid += g == TG_DROID_HUNGRY; plain += g == TG_HUNGRY; }
    ck(droid > 0 && plain > 0, "a hungry droid asks for power, and sometimes plainly");
    h.droid = false; droid = 0; talkForget();
    for (int i = 0; i < 200; i++) droid += talkGroupOf(talkPick(h, rnd)) == TG_DROID_HUNGRY;
    ck(droid == 0, "a creature never asks for a recharge");
  }

  printf("\n%s (%d failed)\n", bad ? "FAILED" : "all passed", bad);
  return bad ? 1 : 0;
}
