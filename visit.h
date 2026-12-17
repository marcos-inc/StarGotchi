#pragma once
#include <stdint.h>

// Playdate: two balls side by side, one shared walking space.
//
// The two screens are treated as ONE stage twice as wide as a screen. The ball
// on the left shows x 0..VISIT_SCREEN_W-1 of it, the ball on the right shows
// the rest, so a Pokemon that walks off the inner edge of one screen walks on
// at the edge of the other.
//
// EACH BALL IS IN CHARGE OF ITS OWN POKEMON. It moves its creature around the
// whole stage and broadcasts where it is (VISIT_TX_MS). The other ball only
// draws what it is told. Nothing is computed on both sides, so nothing can
// drift apart -- the lesson of the battle link (link.h), where one random()
// call too many on one side desyncs a whole fight.
//
// The one shared object, the ball the two play with, has ONE owner: the ball on
// the left. The right-hand ball can only ask for a kick (a counter plus a
// strength); the owner applies it and reports where the ball is.
//
// THE RADIO DROPS FRAMES, so every message is a full snapshot rather than a
// change: losing one costs a tenth of a second of smoothness, never the state.
// A peer that goes quiet for VISIT_LOST_MS is LOST, and keeps being listened
// for, so walking out of range and back re-joins by itself.
//
// Hardware-free on purpose. The transport is a function pointer, exactly like
// Link, so visit_test can wire two Visits together with a lossy fake radio.

#define VISIT_PROTO 1          // bump on ANY wire change; a mismatch is refused
#define VISIT_MAGIC 0xB7       // first byte; LinkMsg values are all below 16
#define VISIT_NAME_LEN 12
#define VISIT_SCREEN_W 466
#define VISIT_STAGE_W (2 * VISIT_SCREEN_W)
#define VISIT_EDGE 50          // a creature's centre stays this far from the stage ends
#define VISIT_TX_MS 100        // a snapshot ten times a second
#define VISIT_LOST_MS 4000     // radio silence before the friend counts as gone
#define VISIT_SPEED 70         // walking speed, px per second
#define VISIT_MEET_PX 110      // this close and the two stop to play
#define VISIT_PLAY_MS 2600     // how long one greeting lasts
#define VISIT_MEET_GAP_MS 7000 // and the least time between two of them
#define VISIT_REWARD_MS 60000  // time together that earns the day's reward
#define VISIT_BALL_R 14
#define VISIT_MSG_LEN (23 + VISIT_NAME_LEN)

enum VisitState : uint8_t {
  VISIT_OFF = 0,
  VISIT_LOOKING,   // broadcasting, nobody heard yet
  VISIT_PAIRED,    // a friend is here
  VISIT_LOST,      // they went quiet; still listening for them
  VISIT_REFUSED,   // a different version, or a clash nobody can settle
};

enum VisitMsg : uint8_t { VM_STATE = 1, VM_BYE };

enum VisitAct : uint8_t { VA_IDLE = 0, VA_WALK, VA_PLAY, VA_SIT };

enum VisitSide : uint8_t { VSIDE_LEFT = 0, VSIDE_RIGHT };

enum VisitFlag : uint8_t {
  VF_SHINY = 1 << 0,
  VF_HEART = 1 << 1,     // greeting right now: draw a heart over it
  VF_RIGHT = 1 << 2,     // facing right
};

// What one side knows about a creature. For our own it is the truth; for the
// friend's it is the last snapshot, with drawX smoothing the 10 Hz updates.
struct VisitMon {
  int16_t dex = 0;
  uint8_t flags = 0;
  uint8_t act = VA_IDLE;
  int16_t x = 0;          // stage x, authoritative
  float drawX = 0;        // what to draw this frame
  char name[VISIT_NAME_LEN] = "";
};

struct Visit {
  uint8_t state = VISIT_OFF;
  uint16_t id = 0, peerId = 0;
  uint8_t protoTheirs = 0;
  int16_t dexMax = 151;   // the firmware's DEX_COUNT, so a strange dex is never indexed

  VisitMon me, friendMon;

  // Who is on which side. `lowIsLeft` says whether the ball with the lower id
  // is the left one; `layoutGen` counts swaps so the newest choice wins on both
  // balls even when a frame of it was lost. A tie (both swapped at once) goes
  // to the lower id's value.
  uint8_t layoutGen = 0;
  bool lowIsLeft = true;

  // our own creature's behaviour
  uint8_t mode = 0;         // 0 idle, 1 walk, 2 play
  int16_t targetX = 0;
  uint32_t modeUntil = 0;
  uint32_t lastMeet = 0;
  uint32_t together = 0;    // ms spent paired, towards the reward
  uint16_t meets = 0;       // greetings so far this visit
  bool rewardDue = false;   // set once; the sketch pays it and clears it
  bool rewardGiven = false;
  float walkFrac = 0;       // sub-pixel walking, so a slow frame rate still moves
  int16_t lastView = 0;     // the view last tick: a side change moves the creature with it

  // the shared ball: true position on the owner, last report elsewhere
  float ballX = VISIT_SCREEN_W;
  float ballV = 0;          // px per second
  float ballDrawX = VISIT_SCREEN_W;
  uint8_t kickSeq = 0;      // right-hand ball: kicks asked for
  int16_t kickV = 0;
  uint8_t kickSeen = 0;     // owner: the last kick applied
  bool kickSynced = false;  // owner: kickSeen holds the friend's real counter
  uint32_t lastKick = 0;    // owner: the last automatic pass

  uint8_t seq = 0;
  uint32_t lastTx = 0, lastRx = 0, lastTick = 0;
  bool sawRx = false;

  void (*send)(void *ctx, const uint8_t *buf, uint8_t len) = nullptr;
  void *ctx = nullptr;
  // random(n), injectable so a test can make the walk deterministic
  long (*rnd)(long n) = nullptr;

  void begin(int16_t dex, bool shiny, const char *name, int16_t dexMaximum);
  void onPacket(const uint8_t *buf, uint8_t len);
  void tick(uint32_t now);  // behaviour, ball, smoothing, resend, timeout
  void sendBye();
  void swapSides();         // the player says the friend is on the other side
  void kick(int16_t v);     // a tap on the ball: px per second, sign = direction

  bool paired() const { return state == VISIT_PAIRED; }
  uint8_t mySide() const;   // VSIDE_LEFT until a friend is known
  int16_t viewLeft() const { return mySide() == VSIDE_LEFT ? 0 : VISIT_SCREEN_W; }
  bool ballOwner() const { return mySide() == VSIDE_LEFT; }

  // exposed for the test: build/parse one snapshot
  uint8_t pack(uint8_t *out) const;
};

// A name off the wire, made safe to draw with the ASCII bitmap font.
void visitCleanName(char *dst, const uint8_t *src, uint8_t n);
