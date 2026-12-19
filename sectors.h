// The seven sector scenes of the home screen, drawn in code (included by StarGotchi.ino just
// before drawScene(), which paints the sky, the sun or moon and the bare ground first).
//
// Every scene is original pixel art made of rectangles, triangles and scanline ellipses, lit
// from the upper right like the rest of the game, and animated from the clock alone (no state
// between frames apart from the residents). All of them keep the zones CLAUDE.md lists clear:
//   - the poop corner, x < 170 and y > 244
//   - the step-counter plate, x < 110 and y 75..215
//   - the sun (360,84) and moon (360,122) with their halos: nothing above y 176 in x 306..414
//   - below y ~310, which the HUD covers
//
// Not an independent header: it uses gfx, lerp565, volNoise, snowEll, forestBush, drawAurora,
// PmdMon and drawPmdActZ from the sketch.

// ---------- shared ----------

// The mood the scene is drawn in, set by drawScene(): colours written for daylight go through
// sc() and come out in the light of the hour.
static uint8_t gSceneMood = 0;   // 0 day, 1 dawn or dusk, 2 night

static uint16_t sc(uint16_t c) {
  if (gSceneMood == 2) return lerp565(c, C565(0x10, 0x16, 0x2c), 10, 16);
  if (gSceneMood == 1) return lerp565(c, C565(0xe0, 0x70, 0x50), 3, 16);
  return c;
}

// The upper half of an ellipse standing on baseY (a dome, a dune, a hill).
static void halfEll(int cx, int baseY, int rx, int ry, uint16_t c) {
  for (int dy = -ry; dy <= 0; dy++) {
    int w = (int)(rx * sqrtf(1.0f - (float)(dy * dy) / (float)(ry * ry)));
    if (w > 0) gfx->fillRect(cx - w, baseY + dy, 2 * w, 1, c);
  }
}

// A dome lit from the right: the body, a lit right half and a highlight.
static void litDome(int cx, int baseY, int r, int ry, uint16_t body, uint16_t lit) {
  halfEll(cx, baseY, r, ry, body);
  for (int dy = -ry; dy <= 0; dy++) {
    int w = (int)(r * sqrtf(1.0f - (float)(dy * dy) / (float)(ry * ry)));
    if (w > 2) gfx->fillRect(cx + w / 5, baseY + dy, w - w / 5, 1, lit);
  }
}

// Two small sprites live in each scene, one walking and one flying. They share two slots, so
// changing sector swaps the species (and frees the old one) by itself, and sectorResidentsFree()
// gives the PSRAM back whenever the main screen is showing something else. The dex is remembered
// even when the load fails, so a missing pack is tried once, not every frame.
struct Resident { PmdMon m; int16_t dex = 0; };
static Resident gResWalk, gResFly;

static void residentWant(Resident &r, int16_t dex) {
  if (r.dex == dex) return;
  r.m.unload();
  r.dex = dex;
  if (dex > 0) r.m.load(dex, false);
}

void sectorResidentsFree() { residentWant(gResWalk, 0); residentWant(gResFly, 0); }

// Paces left and right between x0 and x0 + span, turning at each end.
static void residentPace(Resident &r, uint32_t now, uint32_t period, int x0, int span, int y, uint16_t zoom) {
  if (!r.m.loaded) return;
  uint32_t u = now % (2 * period);
  bool right = u < period;
  uint32_t tri = right ? u : 2 * period - u;
  int x = x0 + (int)((uint64_t)span * tri / period);
  uint8_t act = right ? PMD_WALKR : PMD_WALKL;
  if (!r.m.has(act)) act = PMD_IDLE;
  drawPmdActZ(r.m, act, x, y, now, true, false, 1, zoom, 220);
}

// Wanders around (cx, cy) in a slow figure of eight, facing the way it goes.
static void residentFly(Resident &r, uint32_t now, int cx, int ax, int cy, int ay, uint16_t zoom) {
  if (!r.m.loaded) return;
  float ph = now / 6400.0f;
  int x = cx + (int)(ax * sinf(ph)), y = cy + (int)(ay * sinf(ph * 2.0f));
  uint8_t act = cosf(ph) > 0 ? PMD_WALKR : PMD_WALKL;
  if (!r.m.has(act)) act = PMD_IDLE;
  drawPmdActZ(r.m, act, x, y, now, true, false, 1, zoom, 220);
}

// Fireflies: blinking warm dots drifting over the ground.
static void sceneFireflies(uint32_t now, int n, int yTop, int yH) {
  for (int i = 0; i < n; i++) {
    int x = 120 + volNoise(i, 71) % 330 + (int)(10.0f * sinf(now / 1700.0f + i));
    int y = yTop + volNoise(i, 72) % yH + (int)(6.0f * cosf(now / 2100.0f + i * 2));
    if (x < 170 && y > 244) continue;
    int b = (int)((now / 90 + i * 13) % 24);
    if (b > 12) continue;
    uint16_t c = b < 6 ? C565(0xf6, 0xff, 0x9a) : C565(0x9a, 0xc0, 0x50);
    gfx->fillRect(x, y, 2, 2, c);
  }
}

// ---------- Tatooine: dunes, mesas, moisture vaporators and a homestead under twin suns ----------

// A flat-topped butte: a cap, sloping talus, and strata lines in the rock.
static void tatButte(int x0, int x1, int topY, int baseY, uint16_t rock, uint16_t shade) {
  int w = x1 - x0, slope = w / 5;
  gfx->fillRect(x0 + slope / 2, topY, w - slope, baseY - topY, rock);
  gfx->fillTriangle(x0 - slope / 2, baseY, x0 + slope / 2, topY + 4, x0 + slope / 2, baseY, shade);
  gfx->fillTriangle(x1 + slope / 2, baseY, x1 - slope / 2, topY + 4, x1 - slope / 2, baseY, rock);
  gfx->fillRect(x0 + slope / 2, topY, w / 4, baseY - topY, shade);           // the shaded left face
  for (int y = topY + 6; y < baseY - 2; y += 7)                              // strata
    gfx->fillRect(x0 + slope / 2 + w / 4, y, w - slope - w / 4, 1, lerp565(rock, shade, 1, 2));
}

// A moisture vaporator: a tripod, a ringed column, a cap and a beacon that blinks.
static void tatVaporator(int x, int footY, int h, uint32_t now, bool night) {
  uint16_t m = sc(C565(0xc8, 0xc4, 0xbc)), mD = sc(C565(0x84, 0x80, 0x7c)), mL = sc(C565(0xf0, 0xec, 0xe4));
  int w = h / 12 + 3;
  gfx->drawLine(x, footY - h / 5, x - h / 6, footY, mD);                      // tripod legs
  gfx->drawLine(x, footY - h / 5, x + h / 6, footY, mD);
  gfx->fillRect(x - w / 2, footY - h, w, h, m);
  gfx->fillRect(x + w / 4, footY - h, (w + 1) / 3, h, mL);
  for (int k = 1; k <= 3; k++) gfx->fillRect(x - w / 2 - 2, footY - h + k * h / 4, w + 4, 2, mD);   // collar rings
  gfx->fillRect(x - w / 2 - 3, footY - h - 3, w + 6, 3, mD);                  // the condenser cap
  gfx->fillRect(x - 1, footY - h - 9, 2, 6, mD);                              // antenna
  bool on = (now / 700) % 3 == 0;
  if (on) gfx->fillRect(x - 1, footY - h - 11, 3, 3, night ? C565(0xff, 0x40, 0x40) : C565(0xff, 0x90, 0x60));
}

static void drawTatooine(uint32_t now, bool night, uint16_t top, uint16_t bot, uint16_t soil) {
  auto skyAt = [&](int y) { return lerp565(top, bot, y < 0 ? 0 : y, HORIZON); };
  const int B = HORIZON;
  uint16_t haze = skyAt(B - 20);

  // far mesas, hazed toward the sky
  uint16_t rock = lerp565(sc(C565(0xc8, 0x84, 0x54)), haze, 2, 5), rockD = lerp565(sc(C565(0x9a, 0x5c, 0x3c)), haze, 2, 5);
  tatButte(116, 190, B - 34, B + 2, rock, rockD);
  tatButte(150, 168, B - 50, B - 30, rock, rockD);                            // a spire on top of it
  tatButte(414, 470, B - 48, B + 2, rock, rockD);
  tatButte(372, 402, B - 20, B + 2, lerp565(rock, haze, 1, 3), lerp565(rockD, haze, 1, 3));

  // heat shimmer over the horizon by day
  if (gSceneMood == 0)
    for (int y = B - 26; y < B; y += 6)
      for (int x = 120; x < 466; x += 28) {
        int dx = (int)(sinf(now / 260.0f + y * 0.7f + x * 0.05f) * 4.0f);
        gfx->fillRect(x + dx, y, 10, 1, lerp565(skyAt(y), C565(0xff, 0xff, 0xf4), 1, 3));
      }

  // two ranks of dunes: crests lit on the sun side, troughs in shade
  uint16_t duneFar = sc(C565(0xe8, 0xc8, 0x92)), duneLit = sc(C565(0xf6, 0xdc, 0xa8)), duneSh = sc(C565(0xc6, 0x9c, 0x68));
  for (int x = 0; x < 466; x += 2) {
    int y = B - 4 - (int)(7.0f * sinf(x / 47.0f + 1.0f) + 4.0f * sinf(x / 19.0f));
    gfx->fillRect(x, y, 2, B + 10 - y, duneFar);
    gfx->fillRect(x, y, 2, 1, cosf(x / 47.0f + 1.0f) < 0 ? duneLit : duneSh);
  }
  for (int x = 170; x < 466; x += 2) {                                       // a nearer dune, right of the poop corner
    int y = B + 12 - (int)(9.0f * sinf((x - 170) / 60.0f));
    if (y >= B + 12) continue;
    gfx->fillRect(x, y, 2, B + 14 - y, soil);
    gfx->fillRect(x, y, 2, 2, (x - 170) / 60.0f < 1.57f ? duneLit : duneSh);
  }

  // the homestead: a sand-coloured dome with a dark doorway and a smaller dome beside it
  uint16_t adobe = sc(C565(0xe4, 0xd2, 0xb4)), adobeL = sc(C565(0xfa, 0xee, 0xd8)), dark = sc(C565(0x5a, 0x40, 0x30));
  litDome(366, B + 4, 16, 14, adobe, adobeL);
  litDome(330, B + 6, 26, 24, adobe, adobeL);
  gfx->fillRoundRect(318, B - 10, 14, 16, 6, dark);                           // doorway
  gfx->fillRect(348, B - 4, 6, 6, dark);                                      // a vent
  if (night) {
    gfx->fillRoundRect(320, B - 8, 10, 14, 5, C565(0xff, 0xb8, 0x58));        // lamplight in the door
    gfx->fillRect(363, B - 4, 5, 4, C565(0xff, 0xc8, 0x70));
  }

  // the vaporators: one near on the left (clear of the step plate), one far on the right
  tatVaporator(132, B + 8, 64, now, night);
  tatVaporator(440, B + 2, 34, now + 350, night);

  // ripples in the sand, away from the poop corner
  uint16_t rip = lerp565(soil, duneSh, 1, 2);
  for (int i = 0; i < 9; i++) {
    int x = 190 + volNoise(i, 31) % 250, y = B + 22 + volNoise(i, 32) % 50;
    for (int k = 0; k < 4; k++) gfx->fillRect(x + k * 6, y + (k & 1), 6, 1, rip);
  }

  // residents: a dewback lumbering past by day, a womp rat at night
  residentWant(gResFly, 0);
  residentWant(gResWalk, night ? DEX_WOMP_RAT : DEX_DEWBACK);
  residentPace(gResWalk, now, 34000, 232, 110, B + 26, night ? 70 : 85);

  // sand blowing low along the ground
  uint16_t grain = sc(C565(0xfa, 0xe8, 0xc4));
  for (int i = 0; i < 26; i++) {
    int x = (int)((i * 97 + now / (7 + i % 4)) % 500) - 20;
    int y = B + 4 + (i * 37) % 64 + (int)(3.0f * sinf(now / 300.0f + i));
    if (x < 170 && y > 244) continue;
    gfx->fillRect(x, y, 3, 1, grain);
  }
}

// ---------- Naboo: rolling plains, a lake, and a domed palace above a waterfall ----------

static void drawNaboo(uint32_t now, bool night, uint16_t top, uint16_t bot, uint16_t soil) {
  auto skyAt = [&](int y) { return lerp565(top, bot, y < 0 ? 0 : y, HORIZON); };
  const int B = HORIZON + 2;
  uint16_t haze = skyAt(B - 24);
  float gust = 1.0f + 0.6f * sinf(now / 3300.0f);

  // far hills
  uint16_t farH = lerp565(sc(C565(0x6c, 0xaa, 0x8c)), haze, 1, 3);
  snowEll(300, B, 190, 18, farH);
  snowEll(455, B, 90, 26, farH);

  // the lake on the right, with the far shore's reflection and glints
  uint16_t water = lerp565(skyAt(60), sc(C565(0x3a, 0x7c, 0xb8)), 2, 3), waterL = lerp565(water, C565(0xff, 0xff, 0xff), 1, 3);
  snowEll(372, B + 4, 116, 10, water);
  gfx->fillRect(256, B + 2, 210, 6, water);
  for (int i = 0; i < 10; i++) {
    int x = 270 + volNoise(i, 51) % 190, y = B + volNoise(i, 52) % 10;
    if ((now / 300 + i * 5) % 9 < 4) gfx->fillRect(x, y, 6 + i % 3 * 2, 1, waterL);
  }
  {                                                                          // a slow boat with a curled prow
    int bx = 290 + (int)((now / 90) % 160);
    uint16_t hull = sc(C565(0x8a, 0x5a, 0x34));
    gfx->fillRect(bx - 10, B + 2, 20, 3, hull);
    gfx->fillTriangle(bx + 10, B + 4, bx + 14, B - 3, bx + 10, B + 1, hull);
    gfx->fillRect(bx - 2, B - 9, 1, 10, sc(C565(0x5a, 0x3c, 0x26)));
    gfx->fillTriangle(bx - 1, B - 9, bx - 1, B - 1, bx + 7, B - 2, sc(C565(0xf2, 0xe8, 0xd0)));
  }

  // the cliff, the palace on it, and the waterfall off its right edge
  uint16_t cliff = sc(C565(0x7c, 0x84, 0x7a)), cliffD = sc(C565(0x58, 0x60, 0x58)), moss = sc(C565(0x58, 0x9c, 0x58));
  gfx->fillRect(116, B - 40, 86, 42, cliff);
  gfx->fillRect(116, B - 40, 24, 42, cliffD);
  gfx->fillRect(114, B - 44, 92, 5, moss);
  for (int i = 0; i < 6; i++) gfx->fillRect(140 + i * 10, B - 34 + (i * 7) % 20, 6, 2, cliffD);
  uint16_t stone = sc(C565(0xec, 0xdc, 0xb4)), stoneD = sc(C565(0xc4, 0xae, 0x86)), patina = sc(C565(0x5a, 0xa8, 0x94)), patinaL = sc(C565(0x96, 0xd6, 0xc0));
  gfx->fillRect(124, B - 66, 74, 22, stone);                                 // colonnade
  for (int x = 128; x < 196; x += 7) gfx->fillRect(x, B - 62, 3, 16, stoneD);
  gfx->fillRect(122, B - 68, 78, 3, stoneD);
  litDome(160, B - 68, 19, 18, patina, patinaL);                              // the great dome
  gfx->fillRect(159, B - 92, 2, 7, stoneD);
  litDome(132, B - 68, 8, 8, patina, patinaL);
  litDome(190, B - 68, 8, 8, patina, patinaL);
  if (night)                                                                 // lit windows
    for (int x = 131; x < 194; x += 7) gfx->fillRect(x, B - 58, 2, 6, C565(0xff, 0xd0, 0x78));
  uint16_t fallC = sc(C565(0xd8, 0xee, 0xff)), fallD = sc(C565(0x96, 0xc4, 0xe8));
  gfx->fillRect(202, B - 42, 10, 44, fallD);
  for (int i = 0; i < 5; i++) {
    int y = B - 42 + (int)((now / 18 + i * 9) % 44);
    gfx->fillRect(203 + (i % 3) * 3, y, 2, 6, fallC);
  }
  snowEll(207, B + 2, 14, 3, fallC);                                         // spray where it lands

  // grass in five rows, short and bare in the poop corner
  uint16_t gT[4] = { sc(C565(0x34, 0x7c, 0x3c)), sc(C565(0x4c, 0x9c, 0x46)), sc(C565(0x70, 0xbc, 0x54)), sc(C565(0xdc, 0xf2, 0x8c)) };
  static const uint16_t FL[3] = { C565(0xff, 0xff, 0xff), C565(0xf0, 0xd0, 0x40), C565(0xb0, 0x80, 0xe8) };
  for (int r = 0; r < 5; r++) {
    int y0 = B + 8 + r * 12, len = 8 + r * 3, sp = 9 + r / 2;
    for (int i = -1; i * sp < 480; i++) {
      int x = i * sp + volNoise(i + r * 17, 45) % sp;
      if (x < 170 && y0 > 244) continue;
      if (r == 0 && x > 250) continue;                                       // the lake shore stays open
      float wv = sinf(now / 560.0f + x / 48.0f + r * 0.5f);
      int off = (int)(wv * (2.0f + r) * gust);
      int bl = len - volNoise(i + r * 11, 47) % (len / 3 + 1);
      uint16_t c = gT[volNoise(i + r * 5, 48) % 3];
      gfx->drawLine(x, y0 + 3, x + off, y0 - bl, wv * gust > 0.8f ? gT[3] : c);
      gfx->drawLine(x + 1, y0 + 3, x + off + 1, y0 - bl, c);
      if (volNoise(i + r * 3, 49) % 11 == 0) gfx->fillRect(x + off - 1, y0 - bl - 2, 3, 3, sc(FL[i % 3]));
    }
  }

  // residents: a kaadu chick strutting by day
  residentWant(gResFly, 0);
  residentWant(gResWalk, night ? 0 : DEX_KAADU_CHICK);
  residentPace(gResWalk, now, 24000, 240, 90, B + 28, 70);
  if (night) sceneFireflies(now, 16, B - 6, 60);
}

// ---------- Hoth: ice plains, snow ridges and Echo Base ----------

// A snowy peak: a shaded left face, a lit right face, and a few dark rock ribs.
static void hothPeak(int cx, int baseY, int w, int h, uint16_t lit, uint16_t shade, uint16_t rib) {
  gfx->fillTriangle(cx - w / 2, baseY, cx, baseY - h, cx, baseY, shade);
  gfx->fillTriangle(cx, baseY - h, cx + w / 2, baseY, cx, baseY, lit);
  gfx->drawLine(cx - 2, baseY - h + 8, cx - w / 6, baseY - h / 3, rib);
  gfx->drawLine(cx + 3, baseY - h + 12, cx + w / 8, baseY - h / 2, rib);
}

static void drawHoth(uint32_t now, bool night, uint16_t top, uint16_t bot, uint16_t soil) {
  auto skyAt = [&](int y) { return lerp565(top, bot, y < 0 ? 0 : y, HORIZON); };
  const int B = HORIZON + 2;
  uint16_t haze = skyAt(B - 30);
  if (night) drawAurora(now, top, bot, 360, 122);

  // far ridges, then the nearer ridge that hides the base
  uint16_t pL = lerp565(sc(C565(0xf2, 0xf8, 0xff)), haze, 1, 3), pS = lerp565(sc(C565(0xa8, 0xc0, 0xdc)), haze, 1, 3), pR = lerp565(sc(C565(0x8a, 0x9c, 0xb8)), haze, 1, 3);
  hothPeak(272, B, 110, 30, lerp565(pL, haze, 1, 2), lerp565(pS, haze, 1, 2), pS);
  hothPeak(158, B, 120, 52, pL, pS, pR);
  hothPeak(222, B, 90, 36, pL, pS, pR);
  uint16_t snowL = sc(C565(0xfa, 0xfd, 0xff)), snowS = sc(C565(0xb8, 0xcc, 0xe4));
  gfx->fillTriangle(370, B, 414, B - 40, 414, B, snowS);
  gfx->fillRect(414, B - 52, 60, 54, snowL);
  gfx->fillTriangle(414, B - 52, 440, B - 64, 470, B - 52, snowL);
  gfx->fillTriangle(414, B - 40, 414, B - 52, 404, B - 40, snowS);
  gfx->fillRect(300, B - 2, 166, 4, lerp565(soil, haze, 1, 3));

  // Echo Base: the hangar mouth cut into the ridge, its blast door half open, lights inside
  uint16_t door = sc(C565(0x5c, 0x66, 0x78)), doorD = sc(C565(0x30, 0x38, 0x48));
  gfx->fillTriangle(408, B, 418, B - 30, 418, B, doorD);
  gfx->fillRect(418, B - 30, 40, 30, doorD);
  gfx->fillTriangle(458, B - 30, 468, B, 458, B, doorD);
  gfx->fillRect(418, B - 30, 40, 9, door);                                   // the raised door
  for (int x = 420; x < 458; x += 6) gfx->fillRect(x, B - 28, 3, 5, doorD);
  bool blink = (now / 500) % 2;
  uint16_t lamp = night ? C565(0xff, 0xe4, 0x90) : C565(0xd0, 0xd8, 0xa0);
  for (int k = 0; k < 4; k++) gfx->fillRect(422 + k * 10, B - 8, 4, 2, (k + blink) % 2 ? lamp : doorD);
  if (night) gfx->fillRect(420, B - 20, 36, 10, C565(0x60, 0x7c, 0x9c));
  // a shield generator far off on the left: a dish on a mast
  uint16_t mast = lerp565(sc(C565(0x70, 0x78, 0x88)), haze, 1, 3);
  gfx->fillRect(150, B - 30, 3, 30, mast);
  halfEll(151, B, 10, 6, mast);
  gfx->fillTriangle(140, B - 40, 166, B - 34, 150, B - 26, mast);
  if (blink) gfx->fillRect(150, B - 44, 3, 3, C565(0xff, 0x50, 0x40));

  // the ice sheet: pressure ridges, cracks, sparkles
  uint16_t shade = sc(C565(0xc0, 0xd4, 0xea)), lite = sc(C565(0xff, 0xff, 0xff));
  snowEll(260, B + 22, 84, 4, shade);
  snowEll(264, B + 20, 80, 3, lite);
  snowEll(390, B + 40, 60, 3, shade);
  snowEll(393, B + 39, 56, 2, lite);
  uint16_t crack = sc(C565(0x88, 0xa8, 0xd0));
  gfx->drawLine(300, B + 12, 318, B + 26, crack);
  gfx->drawLine(318, B + 26, 310, B + 38, crack);
  gfx->drawLine(310, B + 38, 336, B + 52, crack);
  for (int i = 0; i < 8; i++) {
    int x = 180 + volNoise(i, 23) % 270, y = B + 10 + volNoise(i, 24) % 54;
    if ((now / 260 + i * 3) % 8 != 0) continue;
    gfx->fillRect(x, y, 2, 2, lite);
    gfx->fillRect(x - 2, y, 6, 1, lerp565(soil, lite, 1, 2));
  }

  // a tauntaun calf trudging behind the pet
  residentWant(gResFly, 0);
  residentWant(gResWalk, DEX_TAUN_CALF);
  residentPace(gResWalk, now, 30000, 250, 90, B + 28, 75);

  // it is always snowing a little on Hoth: two depths of flakes on the wind
  for (int d = 0; d < 2; d++) {
    int n = 30 - d * 10, sz = 2 + d;
    for (int i = 0; i < n; i++) {
      int x = (i * 71 + d * 37 + 466 + (int)(now / (24 - d * 6)) + (int)(sinf(now / 700.0f + i) * 5.0f)) % 466;
      int y = (i * 53 + d * 29 + (int)(now / (40 - d * 10))) % (HORIZON + 70) - 10;
      if (night) { gfx->fillRect(x, y, sz, sz, lerp565(skyAt(y), C565(0xe0, 0xe8, 0xff), 2, 3)); continue; }
      gfx->fillRect(x + 1, y + 1, sz, sz, C565(0xa8, 0xc4, 0xe4));
      gfx->fillRect(x, y, sz, sz, C565(0xff, 0xff, 0xff));
    }
  }
}

// ---------- Endor: giant trees, ferns, and a village up in the branches ----------

// A giant redwood trunk from the top of the screen to its roots at footY, bark grooved, lit right.
static void endorTrunk(int x0, int w, int footY, uint16_t bark, uint16_t barkD, uint16_t barkL) {
  gfx->fillRect(x0, 0, w, footY, bark);
  gfx->fillRect(x0, 0, w / 4, footY, barkD);
  gfx->fillRect(x0 + w * 3 / 4, 0, w / 6 + 1, footY, barkL);
  for (int i = 0; i < w / 6; i++) {                                          // grooves
    int gx = x0 + 3 + i * 6 + (i & 1);
    for (int y = (i * 23) % 30; y < footY; y += 34) gfx->fillRect(gx, y, 1, 22, barkD);
  }
  gfx->fillTriangle(x0 - w / 3, footY + 6, x0, footY - w / 2, x0, footY + 6, barkD);   // root flare
  gfx->fillTriangle(x0 + w + w / 3, footY + 6, x0 + w, footY - w / 2, x0 + w, footY + 6, bark);
}

// A round hut on a deck: plank walls, a cone of thatch, a doorway that glows at night.
static void endorHut(int cx, int deckY, int r, bool night, uint32_t now) {
  uint16_t wall = sc(C565(0x9a, 0x6c, 0x40)), wallD = sc(C565(0x6c, 0x48, 0x2a)), thatch = sc(C565(0xb8, 0x96, 0x58)), thatchD = sc(C565(0x88, 0x6a, 0x3a));
  gfx->fillRect(cx - r, deckY - r, 2 * r, r, wall);
  for (int x = cx - r + 3; x < cx + r; x += 5) gfx->fillRect(x, deckY - r, 1, r, wallD);
  gfx->fillTriangle(cx - r - 4, deckY - r + 1, cx + r + 4, deckY - r + 1, cx, deckY - r * 2 - 6, thatch);
  gfx->fillTriangle(cx - r - 4, deckY - r + 1, cx, deckY - r * 2 - 6, cx - r / 3, deckY - r + 1, thatchD);
  uint16_t doorC = night ? lerp565(C565(0xff, 0xa8, 0x40), C565(0xff, 0xd8, 0x80), (int)((now / 150) % 4), 4) : sc(C565(0x3a, 0x26, 0x16));
  gfx->fillRoundRect(cx - 3, deckY - r + 3, 7, r - 3, 3, doorC);
}

static void drawEndor(uint32_t now, bool night, uint16_t top, uint16_t bot, uint16_t soil) {
  auto skyAt = [&](int y) { return lerp565(top, bot, y < 0 ? 0 : y, HORIZON); };
  const int B = HORIZON + 2;

  // the far forest: hazy trunks fading into the green mist, and an undergrowth line
  uint16_t farT = lerp565(sc(C565(0x6a, 0x48, 0x38)), skyAt(150), 3, 5);
  static const int16_t FT[6][2] = { { 168, 10 }, { 214, 14 }, { 262, 9 }, { 292, 12 }, { 430, 11 }, { 454, 8 } };
  for (int i = 0; i < 6; i++) {
    int x = FT[i][0], top0 = (x > 300 && x < 420) ? 176 : 0;
    gfx->fillRect(x, top0, FT[i][1], B - top0, farT);
  }
  uint16_t under = lerp565(sc(C565(0x2c, 0x5a, 0x34)), skyAt(B), 1, 3);
  for (int x = 0; x < 466; x += 12) halfEll(x + 6, B + 2, 10, 8 + volNoise(x, 81) % 8, under);

  // the giant trees at both edges
  uint16_t bark = sc(C565(0x8a, 0x4c, 0x34)), barkD = sc(C565(0x5c, 0x30, 0x22)), barkL = sc(C565(0xae, 0x6c, 0x4a));
  endorTrunk(114, 38, B + 4, bark, barkD, barkL);
  endorTrunk(420, 46, B + 4, bark, barkD, barkL);

  // the village: decks around both trunks, huts on them, a rope bridge to a far trunk
  uint16_t plank = sc(C565(0xa8, 0x7a, 0x4c)), plankD = sc(C565(0x6c, 0x4a, 0x2c));
  gfx->fillRect(112, 130, 70, 6, plank);
  gfx->fillRect(112, 136, 70, 2, plankD);
  for (int x = 114; x < 182; x += 8) gfx->drawLine(x, 138, x + 4, 150, plankD);   // struts
  endorHut(164, 130, 12, night, now);
  gfx->fillRect(404, 166, 62, 6, plank);
  gfx->fillRect(404, 172, 62, 2, plankD);
  endorHut(446, 166, 13, night, now + 400);
  uint16_t rope = sc(C565(0x7a, 0x5a, 0x36));
  for (int x = 182; x < 262; x += 2) {                                       // the bridge sags between its ends
    float t = (x - 182) / 80.0f;
    int y = 132 + (int)(t * 4) + (int)(12.0f * sinf(t * 3.1416f));
    gfx->fillRect(x, y, 2, 2, (x / 2) % 3 ? plank : plankD);
    gfx->fillRect(x, y - 7, 2, 1, rope);
    if (x % 10 == 0) gfx->drawLine(x, y - 7, x, y, rope);
  }
  if (night) {                                                               // lanterns along it
    for (int k = 0; k < 3; k++) {
      int x = 200 + k * 22;
      float t = (x - 182) / 80.0f;
      int y = 132 + (int)(t * 4) + (int)(12.0f * sinf(t * 3.1416f)) - 9;
      bool fl = (now / 120 + k) % 7 != 0;
      gfx->fillRect(x, y, 3, 3, fl ? C565(0xff, 0xc8, 0x60) : C565(0xc8, 0x80, 0x30));
    }
  }

  // the forest floor: ferns and a mossy fallen log
  forestBush(250, B + 6, 9, night);
  forestBush(392, B + 8, 11, night);
  uint16_t log = sc(C565(0x6a, 0x46, 0x2c)), logL = sc(C565(0x8e, 0x64, 0x40)), moss = sc(C565(0x5c, 0x9a, 0x46));
  gfx->fillRoundRect(300, B + 14, 74, 12, 6, log);
  gfx->fillRect(306, B + 15, 62, 3, logL);
  gfx->fillRect(312, B + 13, 30, 3, moss);
  snowEll(374, B + 20, 5, 6, sc(C565(0xc8, 0xa0, 0x70)));                     // the cut end

  // residents: a porg flutters by day; a blurrg grazes by day, a boarwolf pup prowls at night
  residentWant(gResFly, night ? 0 : DEX_PORG);
  residentWant(gResWalk, night ? DEX_BOARWOLF_PUP : DEX_BLURRGLING);
  residentFly(gResFly, now, 280, 60, 190, 10, 60);
  residentPace(gResWalk, now, 28000, 230, 100, B + 30, 70);

  // leaves drifting down, fireflies at night
  uint16_t leaf[2] = { sc(C565(0x7c, 0xb0, 0x48)), sc(C565(0xc0, 0x9c, 0x40)) };
  for (int i = 0; i < 10; i++) {
    int x = 180 + volNoise(i, 91) % 240 + (int)(14.0f * sinf(now / 900.0f + i));
    int y = (int)((now / (30 + i % 4 * 6) + i * 41) % (B + 30));
    if (x > 306 && x < 414 && y < 176) continue;
    gfx->fillRect(x, y, 3, 2, leaf[i & 1]);
  }
  if (night) sceneFireflies(now, 14, 180, 80);
}

// ---------- Mustafar: black rock, lava falls, a river of fire and a mining facility ----------

static void drawMustafar(uint32_t now, bool night, uint16_t top, uint16_t bot, uint16_t soil) {
  auto skyAt = [&](int y) { return lerp565(top, bot, y < 0 ? 0 : y, HORIZON); };
  const int B = HORIZON + 2;
  float pulse = (sinf(now / 520.0f) + 1.0f) * 0.5f;
  uint16_t lava = C565(0xff, 0x70, 0x18), lavaH = C565(0xff, 0xd8, 0x50), lavaD = C565(0xc0, 0x30, 0x10);
  uint16_t glow = lerp565(lava, lavaH, (int)(pulse * 6), 8);

  // a jagged far range of black spires, rim-lit red at the base
  uint16_t far = lerp565(sc(C565(0x3a, 0x26, 0x28)), skyAt(B - 20), 1, 3);
  for (int x = -10; x < 466; x += 14) {
    int hgt = 12 + volNoise(x / 14 + 20, 11) % 20;
    int w = 14;
    if (volNoise(x / 14 + 20, 12) % 6 == 0) { hgt += 30; w = 10; }          // a spire
    if (x > 290 && x < 420) hgt = min(hgt, B - 180);
    gfx->fillTriangle(x - w / 2, B, x + 7 + (volNoise(x, 13) % 5) - 2, B - hgt, x + 14 + w / 2, B, far);
  }
  gfx->fillRect(0, B - 4, 466, 4, lerp565(far, lava, 1, 3));

  // the cliff on the left with a lava fall pouring off it into a glowing pool
  uint16_t basalt = sc(C565(0x2e, 0x22, 0x26)), basaltL = sc(C565(0x4a, 0x36, 0x38));
  gfx->fillRect(114, B - 66, 62, 68, basalt);
  gfx->fillTriangle(176, B - 66, 196, B, 176, B, basalt);
  gfx->fillRect(150, B - 66, 26, 68, basaltL);
  gfx->fillTriangle(114, B - 66, 130, B - 80, 150, B - 66, basalt);
  gfx->fillRect(176, B - 58, 10, 60, lavaD);
  for (int i = 0; i < 6; i++) {
    int y = B - 58 + (int)((now / 22 + i * 10) % 60);
    gfx->fillRect(177 + (i % 3) * 3, y, 3, 8, i & 1 ? lavaH : lava);
  }
  snowEll(184, B + 2, 18, 4, glow);

  // the mining facility on stilts over the lava, its collector arm reaching over the pool
  uint16_t metal = sc(C565(0x5a, 0x58, 0x60)), metalD = sc(C565(0x34, 0x32, 0x3a)), metalL = sc(C565(0x84, 0x80, 0x88));
  for (int x = 372; x < 452; x += 16) gfx->fillRect(x, B - 36, 3, 38, metalD);   // stilts
  gfx->fillRect(362, B - 56, 96, 22, metal);
  gfx->fillRect(362, B - 56, 96, 4, metalL);
  gfx->fillRect(380, B - 70, 40, 16, metal);                                 // control tower
  gfx->fillRect(380, B - 70, 40, 3, metalL);
  for (int k = 0; k < 4; k++) gfx->fillRect(384 + k * 9, B - 64, 5, 3, lerp565(glow, C565(0xff, 0xf0, 0xb0), 1, 2));
  for (int k = 0; k < 7; k++) gfx->fillRect(368 + k * 12, B - 46, 6, 3, glow);
  gfx->drawLine(362, B - 50, 300, B - 22, metalD);                           // the arm and its scoop
  gfx->drawLine(362, B - 49, 300, B - 21, metal);
  gfx->fillRect(294, B - 22, 12, 8, metalD);

  // the lava river winding from the right across the back of the ground
  for (int x = 196; x < 466; x += 2) {
    float t = (x - 196) / 270.0f;
    int y = B + 4 + (int)(t * 18.0f + 5.0f * sinf(x / 30.0f));
    int w = 6 + (int)(t * 10.0f);
    gfx->fillRect(x, y, 2, w, lavaD);
    gfx->fillRect(x, y + 1, 2, w - 2, lava);
    gfx->fillRect(x, y + w / 2 - 1, 2, 2, glow);
    if ((x / 2 + now / 60) % 23 == 0) gfx->fillRect(x, y + 2, 4, 2, lavaH);   // flowing bright crust
  }

  // rocks, and glowing cracks in the ground away from the poop corner
  volBoulder(244, B + 40, 10, 3, night, lava);
  volBoulder(430, B + 50, 13, 5, night, lava);
  for (int i = 0; i < 5; i++) {
    int x = 190 + volNoise(i, 13) % 240, y = B + 34 + volNoise(i, 14) % 40;
    gfx->drawLine(x, y, x + 8, y + 3, lerp565(soil, glow, 2, 3));
    gfx->drawLine(x + 8, y + 3, x + 14, y + 1, lerp565(soil, glow, 1, 2));
  }

  // an emberling crawling between the rocks
  residentWant(gResFly, 0);
  residentWant(gResWalk, DEX_EMBERLING);
  residentPace(gResWalk, now, 26000, 256, 120, B + 44, 70);

  // embers rising and ash falling
  for (int i = 0; i < 16; i++) {
    int x = 180 + volNoise(i, 15) % 270 + (int)(8.0f * sinf(now / 500.0f + i));
    int y = B + 20 - (int)((now / (18 + i % 5 * 4) + i * 29) % 200);
    if (x > 306 && x < 414 && y < 176) continue;
    gfx->fillRect(x, y, 2, 2, (i & 1) ? lavaH : lava);
  }
  uint16_t ash = sc(C565(0x6a, 0x60, 0x64));
  for (int i = 0; i < 18; i++) {
    int x = (i * 83 + (int)(now / 45)) % 466;
    int y = (i * 61 + (int)(now / 30)) % (B + 40);
    gfx->fillRect(x, y, 2, 2, ash);
  }
}

// ---------- Coruscant: a city to the horizon and streams of speeder traffic ----------

// A rank of towers: heights and widths from noise, capped below the sun and moon,
// with a grid of windows that light up at night.
static void corTowers(int seed, int baseY, int hMin, int hMax, int wMin, int wMax, uint16_t col, uint16_t colD, uint16_t win, bool night, uint32_t now, int gap, int skip0 = 0, int skip1 = 0) {
  int x = -(volNoise(seed, 3) % 20);
  for (int i = 0; x < 466; i++) {
    int w = wMin + volNoise(i, seed) % (wMax - wMin + 1);
    int h = hMin + volNoise(i, seed + 1) % (hMax - hMin + 1);
    if (x + w > 300 && x < 420) h = min(h, baseY - 178);
    if (x < 112 && x + w > 0) h = min(h, baseY - 216);                        // low under the step plate
    if (x + w > skip0 && x < skip1) { x += w + gap; continue; }               // leave a landmark in view
    int y = baseY - h;
    gfx->fillRect(x, y, w, h, col);
    gfx->fillRect(x, y, w / 3, h, colD);
    if (volNoise(i, seed + 2) % 3 == 0 && h > 40) {                           // a needle on top, with a beacon
      gfx->fillRect(x + w / 2 - 1, y - 14, 2, 14, colD);
      if (night && (now / 600 + i) % 2) gfx->fillRect(x + w / 2 - 1, y - 16, 3, 3, C565(0xff, 0x40, 0x40));
    }
    if (win)
      for (int wy = y + 4; wy < baseY - 3; wy += 6)
        for (int wx = x + 2; wx < x + w - 2; wx += 4)
          if (volNoise(wx * 7 + wy, seed + 4) % (night ? 3 : 7) == 0) gfx->fillRect(wx, wy, 2, 2, win);
    x += w + gap;
  }
}

// One lane of traffic: speeders of a few colours flowing one way, lights on at night.
static void corLane(uint32_t now, int y, int dir, int speedDiv, int n, int len, bool night, uint16_t haze, int hazeK) {
  static const uint16_t CAR[5] = { C565(0xe8, 0x50, 0x40), C565(0xf0, 0xd0, 0x50), C565(0xe8, 0xe8, 0xf0), C565(0x50, 0x90, 0xe0), C565(0x60, 0xc0, 0x80) };
  for (int i = 0; i < n; i++) {
    int span = 520, x = (int)((now / speedDiv + i * span / n + volNoise(i, y) % 30) % span) - 30;
    if (dir < 0) x = 466 - x;
    int yy = y + (volNoise(i, y + 1) % 5) - 2;
    uint16_t body = lerp565(sc(CAR[(i + y) % 5]), haze, hazeK, 8);
    gfx->fillRoundRect(x, yy, len, 3 + len / 8, 2, body);
    if (night) {
      gfx->fillRect(dir > 0 ? x + len : x - 2, yy + 1, 2, 1, C565(0xff, 0xff, 0xd0));
      gfx->fillRect(dir > 0 ? x - 6 : x + len, yy + 1, 6, 1, C565(0xc0, 0x30, 0x30));   // a tail-light streak
    }
  }
}

static void drawCoruscant(uint32_t now, bool night, uint16_t top, uint16_t bot, uint16_t soil) {
  auto skyAt = [&](int y) { return lerp565(top, bot, y < 0 ? 0 : y, HORIZON); };
  const int B = HORIZON + 2;
  uint16_t haze = skyAt(B - 30);

  // far towers, faint in the haze; the first lane of traffic weaves between them and the mid rank
  corTowers(21, B, 30, 96, 12, 26, lerp565(sc(C565(0x8c, 0x96, 0xb0)), haze, 3, 5), lerp565(sc(C565(0x74, 0x7c, 0x98)), haze, 3, 5),
            night ? lerp565(C565(0xff, 0xd8, 0x90), haze, 1, 2) : 0, night, now, 3);
  corLane(now, 180, 1, 26, 7, 6, night, haze, 4);

  // the Senate dome on its plinth, on the left
  uint16_t dome = sc(C565(0xb8, 0xbc, 0xc8)), domeL = sc(C565(0xe0, 0xe4, 0xec)), domeD = sc(C565(0x80, 0x84, 0x94));
  gfx->fillRect(132, B - 22, 64, 22, domeD);
  litDome(164, B - 22, 40, 18, dome, domeL);
  gfx->fillRect(124, B - 24, 80, 3, domeD);

  // the mid rank, taller and nearer, then two more lanes in front of it
  corTowers(37, B, 50, 150, 18, 34, sc(C565(0x5c, 0x64, 0x7c)), sc(C565(0x44, 0x4a, 0x5e)),
            night ? C565(0xff, 0xe0, 0x98) : sc(C565(0x9c, 0xc4, 0xe4)), night, now, 22, 118, 212);
  corLane(now, 200, -1, 16, 6, 9, night, haze, 1);
  corLane(now, 220, 1, 11, 5, 12, night, haze, 0);

  // the landing deck: panel seams, a hazard edge with posts, a landing ring
  uint16_t seam = lerp565(soil, C565(0x30, 0x34, 0x40), 1, 3);
  gfx->fillRect(0, B, 466, 3, sc(C565(0xf0, 0xc0, 0x30)));
  for (int x = 4; x < 466; x += 30) gfx->fillRect(x, B - 10, 3, 10, sc(C565(0x50, 0x54, 0x60)));
  gfx->fillRect(0, B - 10, 466, 2, sc(C565(0x50, 0x54, 0x60)));
  for (int y = B + 18; y < 330; y += 22) gfx->fillRect(0, y, 466, 1, seam);
  for (int x = 40; x < 466; x += 64) gfx->fillRect(x, B + 3, 1, 100, seam);
  uint16_t ring = sc(C565(0xe0, 0xb0, 0x30));
  for (int a = 0; a < 64; a++) {                                             // a dashed ellipse, right of the poop corner
    if (a % 4 == 3) continue;
    float t = a * 6.2832f / 64.0f;
    int x = 350 + (int)(70.0f * cosf(t)), y = B + 40 + (int)(14.0f * sinf(t));
    gfx->fillRect(x, y, 3, 2, ring);
  }

  // residents: a loth-kit on the deck by day, a mynock flapping about at night
  residentWant(gResFly, night ? DEX_MYNOCK : 0);
  residentWant(gResWalk, night ? 0 : DEX_LOTH_KIT);
  residentPace(gResWalk, now, 24000, 260, 100, B + 30, 70);
  residentFly(gResFly, now, 270, 70, 196, 12, 60);
}

// ---------- Korriban: the Valley of the Dark Lords ----------

// A hooded statue on its plinth, robe falling to the base, its face a dark hollow.
static void korStatue(int cx, int footY, int h, uint16_t stone, uint16_t stoneD, uint16_t stoneL) {
  int w = h * 2 / 5;
  gfx->fillRect(cx - w / 2 - 4, footY - 8, w + 8, 8, stoneD);                // plinth
  gfx->fillTriangle(cx - w / 2, footY - 8, cx + w / 2, footY - 8, cx, footY - h + h / 5, stone);   // robe
  gfx->fillTriangle(cx, footY - h + h / 5, cx + w / 2, footY - 8, cx + w / 5, footY - 8, stoneL);
  gfx->fillRect(cx - w / 4, footY - h * 3 / 5, w / 2, h * 2 / 5, stone);
  gfx->fillRoundRect(cx - w / 4, footY - h, w / 2, h / 4, w / 4, stone);      // hood
  gfx->fillRect(cx - w / 10, footY - h + h / 10, w / 5 + 1, h / 8, stoneD);  // the face in shadow
  gfx->fillRect(cx - w / 4 - 3, footY - h * 3 / 5, 3, h / 3, stoneD);         // folded arms / blade
}

// A brazier: a stone bowl on a post and a flickering flame.
static void korBrazier(int x, int footY, uint32_t now, int seed) {
  uint16_t st = sc(C565(0x6a, 0x4a, 0x44));
  gfx->fillRect(x - 2, footY - 16, 5, 16, st);
  gfx->fillRect(x - 6, footY - 20, 13, 4, st);
  int f = (int)((now / 110 + seed) % 5);
  gfx->fillTriangle(x - 5, footY - 20, x + 6, footY - 20, x + (f % 3) - 1, footY - 34 - f, C565(0xff, 0x6a, 0x20));
  gfx->fillTriangle(x - 2, footY - 20, x + 3, footY - 20, x + (f % 2), footY - 28 - f / 2, C565(0xff, 0xe0, 0x70));
}

static void drawKorriban(uint32_t now, bool night, uint16_t top, uint16_t bot, uint16_t soil) {
  auto skyAt = [&](int y) { return lerp565(top, bot, y < 0 ? 0 : y, HORIZON); };
  const int B = HORIZON + 2;
  uint16_t haze = skyAt(B - 20);

  // the canyon walls stepping down toward the valley in the middle
  uint16_t wall = lerp565(sc(C565(0xa0, 0x4a, 0x34)), haze, 1, 4), wallD = lerp565(sc(C565(0x70, 0x30, 0x24)), haze, 1, 4);
  uint16_t farW = lerp565(wall, haze, 1, 2);
  for (int x = 112; x < 466; x += 4) {                                       // the far rim
    int h = 14 + volNoise(x / 4, 41) % 8;
    if (x > 230 && x < 300) h += 10;
    gfx->fillRect(x, B - h, 4, h, farW);
  }
  for (int x = 112; x < 216; x += 4) {                                       // the left wall
    int h = 96 - (x - 112) * 60 / 104 + volNoise(x / 4, 42) % 6;
    gfx->fillRect(x, B - h, 4, h, (x < 140) ? wallD : wall);
    if (volNoise(x / 4, 43) % 4 == 0) gfx->fillRect(x, B - h, 4, 2, sc(C565(0xc8, 0x6c, 0x4c)));
  }
  for (int x = 414; x < 466; x += 4) {                                       // the right wall
    int h = 60 + (x - 414) + volNoise(x / 4, 44) % 6;
    gfx->fillRect(x, B - h, 4, h, x < 426 ? wallD : wall);
  }
  for (int y = B - 80; y < B; y += 9) gfx->fillRect(118, y, 60, 1, wallD);   // strata

  // the great tomb cut into the left wall: a stepped frame, a door with a red glow behind it
  uint16_t carve = sc(C565(0xc4, 0x8c, 0x6c)), carveD = sc(C565(0x7c, 0x48, 0x38));
  gfx->fillRect(130, B - 66, 56, 66, carveD);
  gfx->fillRect(134, B - 62, 48, 62, carve);
  gfx->fillRect(140, B - 56, 36, 56, carveD);
  gfx->fillTriangle(130, B - 66, 186, B - 66, 158, B - 80, carve);
  float pulse = (sinf(now / 900.0f) + 1.0f) * 0.5f;
  uint16_t door = lerp565(C565(0x30, 0x08, 0x10), C565(0xd0, 0x20, 0x30), (int)(pulse * (night ? 6 : 3)), 10);
  gfx->fillRect(146, B - 48, 24, 48, door);
  gfx->fillRect(156, B - 76, 4, 6, sc(C565(0x40, 0x10, 0x14)));              // the sigil above it
  // a smaller tomb door in the right wall
  gfx->fillRect(428, B - 46, 26, 46, carveD);
  gfx->fillRect(434, B - 38, 14, 38, door);

  // the statues watching the valley, and braziers at their feet
  uint16_t st = sc(C565(0x8c, 0x6c, 0x64)), stD = sc(C565(0x54, 0x3c, 0x3a)), stL = sc(C565(0xb0, 0x90, 0x80));
  korStatue(206, B + 2, 54, st, stD, stL);
  korStatue(340, B + 2, 52, st, stD, stL);
  korBrazier(188, B + 6, now, 0);
  korBrazier(372, B + 6, now, 3);

  // rocks and scattered bones of old battles, clear of the poop corner
  volBoulder(270, B + 50, 9, 6, night, C565(0xc0, 0x40, 0x30));
  volBoulder(420, B + 38, 12, 8, night, C565(0xc0, 0x40, 0x30));
  uint16_t bone = sc(C565(0xe4, 0xd8, 0xc4));
  gfx->fillRect(380, B + 60, 12, 2, bone);
  gfx->fillRect(379, B + 59, 3, 4, bone);
  gfx->fillRect(390, B + 59, 3, 4, bone);

  // residents: a tuk'ata pup by day, a grown tuk'ata on the prowl at night
  residentWant(gResFly, 0);
  residentWant(gResWalk, night ? DEX_TUK_ATA : DEX_TUK_ATA_PUP);
  residentPace(gResWalk, now, 30000, 236, 110, B + 30, 70);

  // two dust devils wandering across the valley floor
  uint16_t dust = lerp565(soil, sc(C565(0xe8, 0xb0, 0x88)), 1, 2);
  for (int d = 0; d < 2; d++) {
    int cx = 200 + (int)((now / (70 + d * 30) + d * 140) % 260);
    int baseY = B + 20 + d * 26;
    for (int k = 0; k < 8; k++) {
      int r = 2 + k, y = baseY - k * 5;
      int ox = (int)(r * sinf(now / 120.0f + k * 0.9f));
      gfx->fillRect(cx + ox - r / 2, y, r, 2, dust);
    }
  }
}
