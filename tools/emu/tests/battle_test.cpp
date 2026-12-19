// Exercises the real battle engine: damage, type chart, STAB, stat stages,
// ailments, turn order, and a full fight to a KO.
#include "Arduino.h"
#include "Preferences.h"
#include "pet.h"
#include "party.h"
#include "battle.h"
#include "dex.h"
#include "types.h"
#include <cstdio>

uint32_t g_seed = 12345;
FakeSerial Serial;
FakeESP ESP;
FakeWire Wire;
volatile int g_touchX = 0, g_touchY = 0;
volatile bool g_touchDown = false;
bool wasPressed = false;
uint32_t millis() { return 0; }
void FakeESP::restart() { exit(0); }
int FakeSerial::available() { return 0; }
String FakeSerial::readStringUntil(char) { return String(""); }
void sfxPlay(uint8_t) {}

static int bad = 0;
static void ck(bool ok, const char *what) {
  printf("%s  %s\n", ok ? "PASS" : "FAIL", what);
  if (!ok) bad++;
}

static void mk(Combatant &c, int16_t dex, uint8_t lvl) {
  Pet p;
  p.dbgHatchAs(dex, false);
  p.ivAtk = p.ivDef = p.ivSpe = p.ivHp = 31;
  p.ageMinutes = (uint32_t)(lvl - 1) * MINUTES_PER_LEVEL;
  p.relearnFromLevel();
  combatantFromPet(c, p);
}

static uint8_t findMove(const char *name) {
  for (uint8_t i = 1; i < MOVE_COUNT; i++)
    if (!strcmp(MOVE_TBL[i].name, name)) return i;
  return 0;
}

int main() {
  // --- stat stages: the series' own fractions
  ck(stagedStat(100, 0) == 100, "stage 0 is 1x");
  ck(stagedStat(100, 2) == 200, "stage +2 is 2x (FORCE RAGE)");
  ck(stagedStat(100, 6) == 400, "stage +6 is 4x");
  ck(stagedStat(100, -1) == 66, "stage -1 is 2/3 (ROAR)");
  ck(stagedStat(100, -6) == 25, "stage -6 is 1/4");

  // --- the affinity chart drives damage: THERMAL is 2x on BEAST, 1/2x on THERMAL
  Combatant wyrm, shaak, ember;
  mk(wyrm, DEX_MAGMA_WYRM, 50); mk(shaak, DEX_SHAAK, 50); mk(ember, DEX_EMBERLING, 50);
  uint8_t flame = findMove("FLAMETHROWER");
  ck(flame != 0, "FLAMETHROWER exists");
  uint16_t vsBeast = battleDamage(wyrm, shaak, flame, false, 255);
  uint16_t vsThermal = battleDamage(wyrm, ember, flame, false, 255);
  printf("     FLAMETHROWER: vs SHAAK %u, vs EMBERLING %u\n", vsBeast, vsThermal);
  ck(vsBeast > vsThermal * 2, "thermal hits beast far harder than thermal");

  // --- FORCE RAGE really doubles physical output
  Combatant m1, m2;
  mk(m1, DEX_SITH_LORD, 50); mk(m2, DEX_SITH_LORD, 50);
  uint8_t slash = findMove("SABER SLASH");
  uint16_t before = battleDamage(m1, m2, slash, false, 255);
  TurnLog lg;
  battleAct(m1, m2, findMove("FORCE RAGE"), lg);
  uint16_t after = battleDamage(m1, m2, slash, false, 255);
  printf("     SABER SLASH before %u, after FORCE RAGE %u (stage %d)\n",
         before, after, m1.stage[SI_ATK]);
  ck(m1.stage[SI_ATK] == 2, "FORCE RAGE sets +2 ATK");
  ck(after > before * 18 / 10, "and roughly doubles damage");

  // --- ROAR lowers the FOE, not the user
  Combatant g1, g2;
  mk(g1, DEX_KRAYT_DRAGON, 50); mk(g2, DEX_SEA_KILLER, 50);
  battleAct(g1, g2, findMove("ROAR"), lg);
  ck(g2.stage[SI_ATK] == -1 && g1.stage[SI_ATK] == 0, "ROAR lowers the target's ATK only");

  // --- OVERCHARGE moves two stats at once
  Combatant d1, d2;
  mk(d1, DEX_DROIDEKA, 50); mk(d2, DEX_SEA_KILLER, 50);
  battleAct(d1, d2, findMove("OVERCHARGE"), lg);
  ck(d1.stage[SI_ATK] == 1 && d1.stage[SI_SPE] == 1, "OVERCHARGE raises ATK and SPE");

  // --- turn order follows speed, and priority beats it
  Combatant fast, slow;
  mk(fast, DEX_BIKER_SCOUT, 50);   // the fastest profile
  mk(slow, DEX_GORAX, 50);         // a tank
  ck(battleMovesFirst(fast, flame, slow, flame), "the faster creature acts first");
  uint8_t quick = findMove("QUICK JAB");
  ck(battleMovesFirst(slow, quick, fast, flame), "QUICK JAB beats raw speed");

  // --- paralysis halves speed
  Combatant p1, p2;
  mk(p1, DEX_BIKER_SCOUT, 50); mk(p2, DEX_BIKER_SCOUT, 50);
  p1.ailment = AIL_PARA;
  ck(!battleMovesFirst(p1, flame, p2, flame), "paralysis loses the speed tie");

  // --- a thermal companion cannot be burned -- and a beast can, or the
  // first check would pass with burns broken altogether
  uint8_t spit = findMove("LAVA SPIT");
  auto burns = [&](int16_t target) {
    Combatant a, t;
    mk(a, DEX_MAGMA_WYRM, 50); mk(t, target, 50);
    for (int i = 0; i < 400; i++) {
      t.ailment = AIL_NONE; t.hp = t.maxHp;
      battleAct(a, t, spit, lg);
      if (t.ailment == AIL_BURN) return true;
    }
    return false;
  };
  ck(!burns(DEX_EMBERLING), "a THERMAL companion never catches a burn");
  ck(burns(DEX_GORAX), "and a non-thermal one does");

  // --- burn chips and halves physical attack
  Combatant b1, b2;
  mk(b1, DEX_SITH_LORD, 50); mk(b2, DEX_SITH_LORD, 50);
  uint16_t clean = battleDamage(b1, b2, slash, false, 255);
  b1.ailment = AIL_BURN;
  uint16_t burnt = battleDamage(b1, b2, slash, false, 255);
  ck(burnt < clean * 6 / 10, "burn roughly halves physical damage");
  uint16_t hpWas = b1.hp;
  battleEndTurn(b1, lg);
  ck(b1.hp < hpWas, "burn chips at end of turn");

  // --- immunity: no damage at all, not chip. Droids don't breathe.
  Combatant droid, nuna;
  mk(droid, DEX_ASTRO_MK_I, 50);   // pure TECH
  mk(nuna, DEX_NUNA, 50);
  uint8_t acid = findMove("ACID SPRAY");
  ck(battleDamage(nuna, droid, acid, false, 255) == 0, "TOXIC does nothing to a TECH");
  ck(battleDamage(nuna, shaak, acid, false, 255) > 0, "but does hurt a BEAST");

  // --- a full fight terminates and someone wins
  Combatant A, B;
  mk(A, DEX_KRAYT_DRAGON, 50); mk(B, DEX_SEA_KILLER, 50);
  int turn = 0;
  while (!A.fainted() && !B.fainted() && turn < 200) {
    turn++;
    uint8_t ma = A.moves[random(MOVE_SLOTS)], mb = B.moves[random(MOVE_SLOTS)];
    Combatant *first = &A, *second = &B;
    uint8_t mf = ma, ms = mb;
    if (!battleMovesFirst(A, ma, B, mb)) { first = &B; second = &A; mf = mb; ms = ma; }
    battleAct(*first, *second, mf, lg);
    if (!second->fainted()) battleAct(*second, *first, ms, lg);
    battleEndTurn(A, lg);
    battleEndTurn(B, lg);
  }
  printf("     fight ended on turn %d: KRAYT DRAGON %u/%u, SEA KILLER %u/%u\n",
         turn, A.hp, A.maxHp, B.hp, B.maxHp);
  ck(turn < 200, "a fight reaches a conclusion");
  ck(A.fainted() || B.fainted(), "and somebody actually faints");

  // --- how long does a fight actually last? 6 matchups x 8 fights.
  {
    const int16_t roster[] = { DEX_KRAYT_DRAGON, DEX_SEA_KILLER, DEX_MAGMA_WYRM,
                               DEX_SITH_LORD, DEX_JEDI_MASTER, DEX_GORAX };
    int total = 0, fights = 0, shortest = 999, longest = 0;
    for (int i = 0; i < 6; i++)
      for (int j = 0; j < 6; j++) {
        if (i == j) continue;
        for (int rep = 0; rep < 8; rep++) {
          Combatant X, Y;
          mk(X, roster[i], 50); mk(Y, roster[j], 50);
          int t = 0;
          while (!X.fainted() && !Y.fainted() && t < 200) {
            t++;
            uint8_t mx = X.moves[random(MOVE_SLOTS)], my = Y.moves[random(MOVE_SLOTS)];
            Combatant *f = &X, *sd = &Y; uint8_t mf = mx, ms = my;
            if (!battleMovesFirst(X, mx, Y, my)) { f = &Y; sd = &X; mf = my; ms = mx; }
            battleAct(*f, *sd, mf, lg);
            if (!sd->fainted()) battleAct(*sd, *f, ms, lg);
            battleEndTurn(X, lg); battleEndTurn(Y, lg);
          }
          total += t; fights++;
          if (t < shortest) shortest = t;
          if (t > longest) longest = t;
        }
      }
    printf("     %d fights at L50: average %.1f turns (shortest %d, longest %d)\n",
           fights, (double)total / fights, shortest, longest);
    ck(total > fights * 2, "a fight lasts more than two turns on average");
  }

  printf("%s\n", bad ? "FAILURES" : "all good");
  return bad ? 1 : 0;
}
