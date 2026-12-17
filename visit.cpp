#include "visit.h"
#include <string.h>
#include <stdio.h>
#include <math.h>

// See visit.h for the rules. Everything here is plain C++ so visit_test can run
// two of these against each other over a fake, lossy radio.

static void put16(uint8_t *p, int16_t v) { p[0] = (uint8_t)(v & 0xFF); p[1] = (uint8_t)((uint16_t)v >> 8); }
static int16_t get16(const uint8_t *p) { return (int16_t)(p[0] | (p[1] << 8)); }
static int16_t clampI(int v, int lo, int hi) { return (int16_t)(v < lo ? lo : v > hi ? hi : v); }
static float absF(float v) { return v < 0 ? -v : v; }

void visitCleanName(char *dst, const uint8_t *src, uint8_t n) {
  // The panel's font is 5x7 ASCII: anything else would draw as garbage, and a
  // name that arrived without its NUL must still end.
  uint8_t i = 0;
  for (; i < n && i < VISIT_NAME_LEN - 1 && src[i]; i++)
    dst[i] = (src[i] >= 32 && src[i] < 127) ? (char)src[i] : '?';
  dst[i] = 0;
}

void Visit::begin(int16_t dex, bool shiny, const char *name, int16_t dexMaximum) {
  state = VISIT_LOOKING;
  peerId = 0;
  protoTheirs = 0;
  dexMax = dexMaximum;
  me = VisitMon();
  friendMon = VisitMon();
  me.dex = dex;
  me.flags = shiny ? VF_SHINY : 0;
  snprintf(me.name, sizeof(me.name), "%s", name ? name : "");
  me.x = VISIT_SCREEN_W / 2;
  me.drawX = me.x;
  layoutGen = 0;
  lowIsLeft = true;
  mode = 0;
  targetX = me.x;
  modeUntil = 0;
  lastMeet = 0;
  together = 0;
  meets = 0;
  rewardDue = false;
  rewardGiven = false;
  ballX = ballDrawX = VISIT_SCREEN_W;
  ballV = 0;
  kickSeq = kickSeen = 0;
  kickV = 0;
  kickSynced = false;
  lastKick = 0;
  seq = 0;
  lastTx = lastRx = lastTick = 0;
  sawRx = false;
  lastView = 0;
}

uint8_t Visit::mySide() const {
  // Before a friend is known there is nothing to be left or right OF; the left
  // view keeps our creature on its own screen.
  if (!peerId || state == VISIT_LOOKING || state == VISIT_REFUSED) return VSIDE_LEFT;
  bool lowIsMe = id < peerId;
  return (lowIsMe == lowIsLeft) ? VSIDE_LEFT : VSIDE_RIGHT;
}

uint8_t Visit::pack(uint8_t *o) const {
  memset(o, 0, VISIT_MSG_LEN);
  o[0] = VISIT_MAGIC;
  o[1] = VM_STATE;
  o[2] = VISIT_PROTO;
  put16(o + 3, (int16_t)id);
  o[5] = seq;
  put16(o + 6, me.dex);
  o[8] = me.flags;
  o[9] = me.act;
  put16(o + 10, me.x);
  o[12] = layoutGen;
  o[13] = lowIsLeft ? 1 : 0;
  put16(o + 14, (int16_t)ballX);
  put16(o + 16, (int16_t)ballV);
  o[18] = kickSeq;
  put16(o + 19, kickV);
  memcpy(o + 23, me.name, VISIT_NAME_LEN);
  return VISIT_MSG_LEN;
}

void Visit::sendBye() {
  if (!send || state == VISIT_OFF) return;
  uint8_t o[5] = { VISIT_MAGIC, VM_BYE, VISIT_PROTO, (uint8_t)(id & 0xFF), (uint8_t)(id >> 8) };
  send(ctx, o, sizeof(o));
}

void Visit::swapSides() {
  layoutGen++;
  lowIsLeft = !lowIsLeft;
  lastTx = 0;          // say so at once rather than at the next tick
}

void Visit::kick(int16_t v) {
  if (ballOwner()) { ballV = v; return; }
  kickSeq++;           // the owner applies it when it hears the new number
  kickV = v;
  lastTx = 0;
}

void Visit::onPacket(const uint8_t *b, uint8_t len) {
  if (len < 5 || b[0] != VISIT_MAGIC) return;      // not ours: a battle, or noise
  if (state == VISIT_OFF || state == VISIT_REFUSED) return;
  protoTheirs = b[2];
  if (b[2] != VISIT_PROTO) { state = VISIT_REFUSED; return; }   // loudly, never half-working
  uint16_t pid = (uint16_t)(b[3] | (b[4] << 8));
  if (pid == id) { state = VISIT_REFUSED; return; }  // no way to tell left from right
  if (b[1] == VM_BYE) {
    if (pid == peerId && state == VISIT_PAIRED) state = VISIT_LOST;
    return;
  }
  if (b[1] != VM_STATE || len < VISIT_MSG_LEN) return;

  peerId = pid;
  sawRx = true;
  bool first = state != VISIT_PAIRED;
  state = VISIT_PAIRED;

  // the newest layout wins; a simultaneous swap goes to the lower id's choice
  uint8_t gen = b[12];
  bool low = b[13] != 0;
  int8_t ahead = (int8_t)(gen - layoutGen);
  if (ahead > 0 || (ahead == 0 && low != lowIsLeft && peerId < id)) {
    layoutGen = gen;
    lowIsLeft = low;
  }

  int16_t d = get16(b + 6);
  friendMon.dex = (d >= 1 && d <= dexMax) ? d : 0;  // nothing off the air indexes a table unchecked
  friendMon.flags = b[8];
  friendMon.act = b[9] <= VA_SIT ? b[9] : (uint8_t)VA_IDLE;
  friendMon.x = clampI(get16(b + 10), 0, VISIT_STAGE_W);
  visitCleanName(friendMon.name, b + 23, VISIT_NAME_LEN);
  if (first) friendMon.drawX = friendMon.x;

  if (ballOwner()) {
    // A kick asked for by the other ball. The first number we hear is only a
    // starting point: applying it would replay a kick from a previous visit.
    uint8_t ks = b[18];
    if (!kickSynced) { kickSeen = ks; kickSynced = true; }
    else if (ks != kickSeen) {
      kickSeen = ks;
      ballV = get16(b + 19);
    }
  } else {
    ballX = clampI(get16(b + 14), VISIT_BALL_R, VISIT_STAGE_W - VISIT_BALL_R);
    ballV = get16(b + 16);
    if (first) ballDrawX = ballX;
  }
}

void Visit::tick(uint32_t now) {
  if (state == VISIT_OFF) return;
  uint32_t dtMs = lastTick ? now - lastTick : 0;
  if (dtMs > 250) dtMs = 250;        // a stalled frame must not teleport anyone
  lastTick = now;
  float dt = dtMs / 1000.0f;
  long (*r)(long) = rnd;

  if (sawRx) { lastRx = now; sawRx = false; }
  if (state == VISIT_PAIRED && now - lastRx > VISIT_LOST_MS) state = VISIT_LOST;

  // Changing sides moves our view by a whole screen; move the creature with it
  // so it stays on its own ball instead of jumping onto the friend's.
  int16_t view = viewLeft();
  if (view != lastView) {
    me.x = clampI(me.x + view - lastView, VISIT_EDGE, VISIT_STAGE_W - VISIT_EDGE);
    me.drawX = me.x;
    targetX = me.x;
    mode = 0;
    modeUntil = now + 600;
    lastView = view;
  }

  // Alone it keeps to its own screen; with a friend the whole stage is open.
  int lo = paired() ? VISIT_EDGE : view + VISIT_EDGE;
  int hi = paired() ? VISIT_STAGE_W - VISIT_EDGE : view + VISIT_SCREEN_W - VISIT_EDGE;
  if (me.x < lo || me.x > hi) {      // the friend left while it was over there
    targetX = clampI(me.x, lo, hi);
    mode = 1;
  }

  bool near = paired() && friendMon.dex &&
              absF((float)me.x - (float)friendMon.x) < VISIT_MEET_PX;
  if (mode != 2 && near && (!lastMeet || now - lastMeet >= VISIT_MEET_GAP_MS)) {
    mode = 2;
    modeUntil = now + VISIT_PLAY_MS;
    lastMeet = now;
    meets++;
  }

  me.flags &= (uint8_t)~VF_HEART;
  if (mode == 2) {
    me.act = VA_PLAY;
    me.flags |= VF_HEART;
    if (friendMon.x > me.x) me.flags |= VF_RIGHT; else me.flags &= (uint8_t)~VF_RIGHT;
    if ((int32_t)(now - modeUntil) >= 0) {
      mode = 0;
      modeUntil = now + 900 + (r ? r(1500) : 700);
    }
  } else if (mode == 1) {
    float step = VISIT_SPEED * dt;
    int dx = targetX - me.x;
    if (dx > 0) me.flags |= VF_RIGHT; else if (dx < 0) me.flags &= (uint8_t)~VF_RIGHT;
    if (absF((float)dx) <= step || dx == 0) {
      me.x = targetX;
      mode = 0;
      modeUntil = now + 800 + (r ? r(2200) : 1000);
    } else {
      // whole pixels, with the remainder kept so a slow frame rate still walks
      walkFrac += dx > 0 ? step : -step;
      int whole = (int)walkFrac;
      walkFrac -= whole;
      me.x = clampI(me.x + whole, lo, hi);
    }
    me.act = VA_WALK;
  } else {
    me.act = VA_IDLE;
    if ((int32_t)(now - modeUntil) >= 0) {
      int roll = r ? (int)r(100) : 50;
      int t;
      if (paired() && friendMon.dex && roll < 40) {
        t = friendMon.x + (me.x < friendMon.x ? -70 : 70);        // go and see the friend
      } else if (paired() && roll < 60) {
        t = (int)ballX + (me.x < ballX ? -24 : 24);                // go after the ball
      } else {
        t = lo + (r ? (int)r(hi - lo) : (hi - lo) / 2);             // anywhere, crossing over too
      }
      targetX = clampI(t, lo, hi);
      mode = 1;
    }
  }
  me.drawX = me.x;

  // the friend, eased between snapshots
  if (friendMon.dex) {
    float k = dtMs / 120.0f;
    if (k > 1) k = 1;
    friendMon.drawX += (friendMon.x - friendMon.drawX) * k;
  }

  // the ball
  if (ballOwner()) {
    if (paired()) {
      ballX += ballV * dt;
      ballV -= ballV * (dt * 0.9f);                       // grass slows it
      if (absF(ballV) < 8) ballV = 0;
      if (ballX < VISIT_BALL_R) { ballX = VISIT_BALL_R; ballV = -ballV * 0.7f; }
      if (ballX > VISIT_STAGE_W - VISIT_BALL_R) { ballX = VISIT_STAGE_W - VISIT_BALL_R; ballV = -ballV * 0.7f; }
      // A creature that reaches a slow ball passes it to the other one: the two
      // play catch across both screens without anyone touching anything.
      const VisitMon *pm[2] = { &me, &friendMon };
      for (int i = 0; i < 2; i++) {
        const VisitMon &p = *pm[i];
        const VisitMon &o = *pm[1 - i];
        if (!p.dex || absF(ballV) > 60 || (lastKick && now - lastKick < 700)) continue;
        if (absF((float)p.x - ballX) > 34) continue;
        int dir = o.dex ? (o.x > p.x ? 1 : -1) : (ballX > p.x ? 1 : -1);
        ballV = (float)(dir * (240 + (r ? (int)r(160) : 80)));
        lastKick = now;
      }
    }
    ballDrawX = ballX;
  } else {
    float k = dtMs / 120.0f;
    if (k > 1) k = 1;
    ballX += ballV * dt;                                  // dead-reckon between reports
    ballDrawX += (ballX - ballDrawX) * k;
  }

  // the reward: a whole minute together, and at least one hello
  if (paired()) {
    together += dtMs;
    if (!rewardGiven && together >= VISIT_REWARD_MS && meets > 0) {
      rewardDue = true;
      rewardGiven = true;
    }
  }

  // snapshot
  if (send && state != VISIT_REFUSED && (!lastTx || now - lastTx >= VISIT_TX_MS)) {
    uint8_t o[VISIT_MSG_LEN];
    seq++;
    send(ctx, o, pack(o));
    lastTx = now ? now : 1;
  }
}
