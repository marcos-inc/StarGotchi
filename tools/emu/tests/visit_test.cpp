// Playdate: two balls side by side sharing one walking space (visit.h).
//
// Two Visits are wired to each other through a fake radio that can drop,
// duplicate and go deaf, and run on one simulated clock. Only the real radio
// and the drawing need a board; everything that decides who is where is here.
#include "visit.h"
#include <cstdio>
#include <cstring>
#include <cstdlib>

static int bad = 0;
static void ck(bool ok, const char *w) { printf("%s  %s\n", ok ? "PASS" : "FAIL", w); if (!ok) bad++; }

static uint32_t sa = 12345, sb = 777;
static long rndA(long n) { sa = sa * 1103515245u + 12345u; return n > 0 ? (long)((sa >> 16) % (uint32_t)n) : 0; }
static long rndB(long n) { sb = sb * 1103515245u + 12345u; return n > 0 ? (long)((sb >> 16) % (uint32_t)n) : 0; }

static Visit A, B;
static int dropEvery = 0, dupEvery = 0, seen = 0;
static bool deaf = false;
static void wire(Visit &to, const uint8_t *b, uint8_t n) {
  seen++;
  if (deaf) return;
  if (dropEvery && seen % dropEvery == 0) return;
  uint8_t tmp[64];
  if (n > sizeof(tmp)) return;
  memcpy(tmp, b, n);
  to.onPacket(tmp, n);
  if (dupEvery && seen % dupEvery == 0) to.onPacket(tmp, n);
}
static void toB(void *, const uint8_t *b, uint8_t n) { wire(B, b, n); }
static void toA(void *, const uint8_t *b, uint8_t n) { wire(A, b, n); }

static uint32_t T = 1000;
// what every step of every run must hold, checked as it goes rather than at the end
static bool inStage = true;
static void checkStep(const Visit &v) {
  if (v.me.x < VISIT_EDGE || v.me.x > VISIT_STAGE_W - VISIT_EDGE) inStage = false;
}
static void run(uint32_t ms, uint32_t step = 33) {
  for (uint32_t t = 0; t < ms; t += step) {
    T += step;
    A.tick(T);
    B.tick(T);
    checkStep(A);
    checkStep(B);
  }
}

static void fresh() {
  sa = 12345; sb = 777;
  dropEvery = dupEvery = 0; deaf = false; seen = 0;
  A = Visit(); B = Visit();
  A.id = 0x1111; B.id = 0x2222;
  A.send = toB; B.send = toA;
  A.rnd = rndA; B.rnd = rndB;
  A.begin(25, false, "PIKA", 809);
  B.begin(7, true, "SQUIRT", 809);
}

static bool onScreen(const Visit &viewer, float x) {
  return x >= viewer.viewLeft() && x < viewer.viewLeft() + VISIT_SCREEN_W;
}

int main() {
  // --- alone: a ball with no friend keeps its creature on its own screen
  {
    fresh();
    deaf = true;
    bool stayed = true;
    for (int i = 0; i < 600; i++) {
      T += 50; A.tick(T);
      if (A.me.x < VISIT_EDGE || A.me.x > VISIT_SCREEN_W - VISIT_EDGE) stayed = false;
    }
    ck(A.state == VISIT_LOOKING, "alone, it is still looking");
    ck(stayed, "alone, the creature never walks off its own screen");
    ck(A.me.act == VA_WALK || A.me.act == VA_IDLE, "and it wanders by itself");
  }

  // --- pairing
  fresh();
  run(500);
  ck(A.paired() && B.paired(), "two balls hear each other and pair");
  ck(A.mySide() != B.mySide(), "one is the left ball, the other the right");
  ck(A.viewLeft() != B.viewLeft(), "so they show different halves of the stage");
  ck(A.friendMon.dex == 7 && B.friendMon.dex == 25, "each knows which companion the other has");
  ck(!strcmp(A.friendMon.name, "SQUIRT") && (A.friendMon.flags & VF_SHINY), "with its name and shine");
  {
    const Visit &L = A.mySide() == VSIDE_LEFT ? A : B;
    const Visit &R = A.mySide() == VSIDE_LEFT ? B : A;
    ck(onScreen(L, L.me.x) && onScreen(R, R.me.x), "on pairing each creature is still on its own ball");
    ck(L.ballOwner() && !R.ballOwner(), "exactly one ball owns the shared toy");
  }

  // --- a few minutes together
  {
    bool aVisited = false, bVisited = false, tracked = true, ballCrossed[2] = { false, false };
    uint32_t worst = 0;
    for (int i = 0; i < 6000; i++) {     // 200 s at 30 fps
      T += 33; A.tick(T); B.tick(T); checkStep(A); checkStep(B);
      if (onScreen(B, A.me.x)) aVisited = true;
      if (onScreen(A, B.me.x)) bVisited = true;
      uint32_t lag = (uint32_t)abs(A.friendMon.x - B.me.x);
      if (lag > worst) worst = lag;
      if (lag > 20) tracked = false;     // 10 Hz snapshots, 70 px/s: never more than a few px
      const Visit &own = A.ballOwner() ? A : B;
      ballCrossed[own.ballX < VISIT_SCREEN_W ? 0 : 1] = true;
    }
    ck(aVisited && bVisited, "each companion walks over onto the friend's screen");
    printf("      worst position lag: %u px\n", (unsigned)worst);
    ck(tracked, "what one ball draws follows where the other says its creature is");
    ck(A.meets > 0 && B.meets > 0, "they meet and stop to play");
    ck(ballCrossed[0] && ballCrossed[1], "the ball travels across both screens");
    ck(A.rewardDue && B.rewardDue, "a minute together earns each one its reward");
    A.rewardDue = false;
    run(70000);
    ck(!A.rewardDue, "and only once per visit");
    const Visit &R = A.ballOwner() ? B : A;
    const Visit &L = A.ballOwner() ? A : B;
    ck(abs((int)R.ballDrawX - (int)L.ballX) < 60, "the other ball draws the toy where the owner has it");
  }
  ck(inStage, "no creature ever leaves the stage");

  // --- swapping sides
  {
    fresh();
    run(500);
    uint8_t before = A.mySide();
    int16_t ax = A.me.x, av = A.viewLeft();
    B.swapSides();
    T += 1; B.tick(T);                    // B says so at once...
    T += 1; A.tick(T);                    // ...and A turns round on its next frame
    ck(A.mySide() != before && B.mySide() != A.mySide(), "a swap on one ball moves both, and they still disagree");
    ck(abs((A.me.x - ax) - (A.viewLeft() - av)) <= 2 && A.viewLeft() != av,
       "the creature moves with the view instead of landing on the friend's ball");
    run(400);
    A.swapSides(); B.swapSides();         // both tap at the same moment
    run(600);
    ck(A.mySide() != B.mySide(), "a simultaneous swap still settles on one layout");
  }

  // --- a bad radio
  {
    fresh();
    dropEvery = 3; dupEvery = 5;
    bool stayed = true, tracked = true;
    run(500);
    for (int i = 0; i < 3000; i++) {
      T += 33; A.tick(T); B.tick(T);
      if (!A.paired() || !B.paired()) stayed = false;
      if (abs(A.friendMon.x - B.me.x) > 30) tracked = false;
    }
    ck(stayed, "a third of the frames lost and some doubled: still together");
    ck(tracked, "and still drawn in the right place");
  }

  // --- out of range, and back
  {
    fresh();
    run(500);
    deaf = true;
    run(VISIT_LOST_MS + 500);
    ck(A.state == VISIT_LOST && B.state == VISIT_LOST, "silence: both say the friend has gone");
    run(15000);
    ck(onScreen(A, A.me.x) && onScreen(B, B.me.x), "and each creature goes home to its own screen");
    deaf = false;
    run(500);
    ck(A.paired() && B.paired(), "back in range, they find each other again by themselves");
  }

  // --- leaving on purpose
  {
    fresh();
    run(500);
    A.sendBye();
    ck(B.state == VISIT_LOST, "a goodbye is reported at once, not after a timeout");
  }

  // --- things that must be refused, and things that must be survived
  {
    fresh();
    uint8_t p[VISIT_MSG_LEN];
    B.pack(p);
    p[2] = VISIT_PROTO + 1;
    A.onPacket(p, sizeof(p));
    ck(A.state == VISIT_REFUSED, "a different version is refused, never half-working");

    fresh();
    B.id = A.id;
    B.pack(p);
    A.onPacket(p, sizeof(p));
    ck(A.state == VISIT_REFUSED, "two balls with the same id cannot tell left from right: refused");

    fresh();
    uint8_t battle[8] = { 1, 3, 0, 0, 0, 0, 0, 0 };   // a LAN battle hello
    A.onPacket(battle, sizeof(battle));
    ck(A.state == VISIT_LOOKING, "a battle packet is not a friend");
    B.pack(p);
    A.onPacket(p, 10);
    ck(A.state == VISIT_LOOKING, "a cut-short snapshot is ignored");

    B.pack(p);
    p[6] = 0x0F; p[7] = 0x27;                          // dex 9999
    p[10] = 0xFF; p[11] = 0x7F;                         // x far off the stage
    p[9] = 200;                                         // no such action
    memset(p + 23, 0xE9, VISIT_NAME_LEN);               // non-ASCII and no NUL
    A.onPacket(p, sizeof(p));
    ck(A.paired(), "a strange snapshot still pairs");
    ck(A.friendMon.dex == 0, "but a dex past the table is never used");
    ck(A.friendMon.x <= VISIT_STAGE_W, "a position off the stage is pulled back onto it");
    ck(A.friendMon.act == VA_IDLE, "an unknown action draws as standing still");
    bool clean = strlen(A.friendMon.name) < VISIT_NAME_LEN;
    for (const char *c = A.friendMon.name; *c; c++) if (*c < 32 || *c > 126) clean = false;
    ck(clean, "a name with no end and foreign bytes is cut and made drawable");
  }

  // --- kicking the ball from the ball that does not own it
  {
    fresh();
    run(500);
    Visit &own = A.ballOwner() ? A : B;
    Visit &other = A.ballOwner() ? B : A;
    own.ballV = 0;
    run(2000);
    float v0 = own.ballV;
    other.kick(-300);
    T += 1; other.tick(T);                  // sends at once
    (void)v0;
    ck(own.ballV == -300, "a tap on the other ball kicks the owner's toy");
    // a fresh visit must not replay a kick counter left over from an earlier one
    fresh();
    Visit &o2 = A;                         // the lower id with the default layout: the left ball, the owner
    Visit &x2 = B;
    x2.kickSeq = 9;
    x2.kickV = 500;
    T += 1; x2.tick(T);                    // its first snapshot reaches the owner
    ck(o2.paired() && o2.ballOwner() && o2.ballV == 0, "the first kick number heard is only a starting point");
  }

  printf(bad ? "FAILURES\n" : "all good\n");
  return bad ? 1 : 0;
}
