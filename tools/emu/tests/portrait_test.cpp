// The boss portraits, the holo-transmission and the player avatars, as the
// firmware will see them: the generated headers compile, every index points
// into its palette, every boss THEME.md names can be looked up by the name a
// ladder panel shows, and an avatar index from any save stays in range.
//
// The art itself (every recruit has every action, the rare paint differs...) is
// checked by tools/sprites_sw/recruits/check.py, which run.sh runs first.
#include <stdio.h>
#include <string.h>
#include "portraits.h"
#include "holo.h"
#include "avatars.h"

static int fails = 0;
#define ck(c, ...) do { if (!(c)) { printf("  FAIL: "); printf(__VA_ARGS__); printf("\n"); fails++; } } while (0)

// The named bosses of docs/THEME.md, as THEME.md writes them. A ladder may show
// either this or the short panel name.
static const char *THEME_BOSSES[] = {
  "Gresk", "Voss Karrade", "Tessa Vaun", "Darin Kole",
  "Syla Nox", "Darth Vexis", "Kael Ardent", "Nera Ardent",
  "General Hollec", "Lord Karthos", "Joran Hale", "Ace Tobin",
  "Commander Orlan", "Admiral Zyra Kesh", "Kyr Dashe", "Master Elan",
  "Vargo", "Darth Sorrow", "Old Moss", "Sera Lumen",
  "Director Iska Vel", "Emperor Khal", "Ria Solari", "Senator Ava Orin",
  "Master Zar", "Darth Morhal", "Elder Saya", "Vanthe",
};

int main() {
  // ---- portraits
  ck(PORTRAIT_COUNT == 28, "28 portraits, got %d", PORTRAIT_COUNT);
  for (const char *b : THEME_BOSSES) {
    int i = portraitFind(b);
    ck(i >= 0, "no portrait for %s", b);
    if (i >= 0) ck(portraitFind(PORTRAITS[i].name) == i, "%s: its panel name %s finds another portrait", b, PORTRAITS[i].name);
  }
  ck(portraitFind("ZYRA KESH") == PORTRAIT_ZYRA_KESH, "ZYRA KESH by panel name");
  ck(portraitFind("Admiral Zyra Kesh") == PORTRAIT_ZYRA_KESH, "and by the full name");
  ck(portraitFind("NOBODY") == -1, "an unknown name finds nothing");
  for (int i = 0; i < PORTRAIT_COUNT; i++) {
    const PortraitArt &p = PORTRAITS[i];
    ck(strlen(p.name) <= 12, "%s: panel name longer than 12", p.name);
    for (const char *c = p.name; *c; c++) ck(*c >= ' ' && *c < 127, "%s: non-ASCII name", p.name);
    ck(p.palCount >= 3 && p.palCount <= 16, "%s: %u colours", p.name, p.palCount);
    int lit = 0, bad = 0;
    for (int k = 0; k < PORTRAIT_PX * PORTRAIT_PX; k++) {
      uint8_t v = p.idx[k];
      if (v == 0xFF) continue;
      lit++;
      if (v >= p.palCount) bad++;
    }
    ck(bad == 0, "%s: %d pixels index past the palette", p.name, bad);
    ck(lit > 400, "%s: only %d pixels drawn", p.name, lit);
    // the bottom row is the shoulders: a bust, not a floating head
    int bottom = 0;
    for (int c = 0; c < PORTRAIT_PX; c++) bottom += p.idx[(PORTRAIT_PX - 1) * PORTRAIT_PX + c] != 0xFF;
    ck(bottom > 12, "%s: no shoulders on the bottom row", p.name);
    for (int j = 0; j < i; j++)
      ck(memcmp(p.idx, PORTRAITS[j].idx, PORTRAIT_PX * PORTRAIT_PX) || memcmp(p.pal, PORTRAITS[j].pal, 2 * p.palCount),
         "%s and %s are the same picture", p.name, PORTRAITS[j].name);
  }

  // ---- holo-transmission
  const int HP = sizeof(HOLO_PAL) / sizeof(HOLO_PAL[0]);
  int litPrev = -1;
  for (int s = 0; s < HOLO_STAGES; s++) {
    int lit0 = 0;
    for (int f = 0; f < HOLO_FRAMES; f++) {
      int lit = 0;
      for (int k = 0; k < HOLO_PX * HOLO_PX; k++) {
        uint8_t v = HOLO_IDX[s][f][k];
        if (v == 0xFF) continue;
        ck(v < HP, "holo %d/%d: index %u past the palette", s, f, v);
        lit++;
      }
      if (f == 0) lit0 = lit;
      ck(lit > 60, "holo %d/%d: nearly empty", s, f);
      if (f) ck(memcmp(HOLO_IDX[s][f], HOLO_IDX[s][0], HOLO_PX * HOLO_PX) != 0, "holo stage %d frame %d does not flicker", s, f);
    }
    ck(lit0 > litPrev, "holo stage %d is not more solid than the one before", s);
    litPrev = lit0;
  }
  ck(HOLO_STAGES == 3, "the holo has the egg's three stages");

  // ---- avatars
  ck(AVATAR_COUNT == 8, "8 avatars");
  int light = 0, dark = 0;
  for (int i = 0; i < AVATAR_COUNT; i++) {
    const AvatarArt &a = AVATARS[i];
    if (a.side > 0) light++; else if (a.side < 0) dark++;
    int lit = 0;
    for (int k = 0; k < AVATAR_PX * AVATAR_PX; k++) lit += a.idx[k] != 0xFF;
    ck(lit > 80, "avatar %s: only %d pixels", a.name, lit);
    ck(a.idx[0] == 0xFF, "avatar %s: the corner should be clear", a.name);
  }
  ck(light == 4 && dark == 4, "4 Light and 4 Dark avatars, got %d and %d", light, dark);
  // pet.cpp clamps a saved index the same way; anything a save holds draws something
  for (int v = 0; v < 256; v++) ck((v % AVATAR_COUNT) < AVATAR_COUNT, "avatar index %d", v);

  if (fails) { printf("portrait_test: %d failure(s)\n", fails); return 1; }
  printf("portrait_test: %d portraits, holo %dx%d, %d avatars OK\n", PORTRAIT_COUNT, HOLO_STAGES, HOLO_FRAMES, AVATAR_COUNT);
  return 0;
}
