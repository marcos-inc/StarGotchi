// Which sprite file actually gets opened, and whether every companion can be
// drawn doing everything the firmware asks of it.
//
// Upstream, PmdMon::load() took a uint8_t while the dex passed 255, so a
// species opened somebody else's file and stood there as them -- reported from
// a board, because nothing looked. So this checks EVERY companion comes back as
// itself, by comparing PIXELS (m.dex only records what was asked for).
//
// StarGotchi draws its own art (tools/sprites_sw), so it also checks the
// pipeline's promise: every companion has all PMD_NACTS actions, in its normal
// paint and its rare paint, and the rare paint really is different.
#include "Arduino.h"
#include "Arduino_GFX_Library.h"
#include "Preferences.h"
#include "pet.h"
#include "party.h"
#include "sdmon.h"
#include <cstdio>
#include <cstring>
uint32_t g_seed=7; FakeSerial Serial; FakeESP ESP; FakeWire Wire;
volatile int g_touchX=0,g_touchY=0; volatile bool g_touchDown=false;
uint32_t millis(){return 0;}
void FakeESP::restart(){exit(0);}
int FakeSerial::available(){return 0;} String FakeSerial::readStringUntil(char){return String("");}
// sfxPlay comes from host_impl.cpp here -- this test links the host, not the sketch
void emuSetSpriteDir(const char *);
static int bad=0;
static void ck(bool ok,const char*w){printf("%s  %s\n",ok?"PASS":"FAIL",w); if(!ok)bad++;}

static bool samePixels(const PmdMon &a, const PmdMon &b) {
  const PmdAct &x = a.acts[PMD_IDLE], &y = b.acts[PMD_IDLE];
  if (a.palCount != b.palCount || memcmp(a.pal, b.pal, a.palCount * sizeof(uint16_t))) return false;
  if (x.w != y.w || x.h != y.h || x.frames != y.frames) return false;
  return !memcmp(x.data, y.data, (size_t)x.w * x.h * x.frames);
}

int main(){
  emuSetSpriteDir(SPRITE_DIR);

  // EVERY companion: loads, is itself, has every action in both paints
  {
    int loaded = 0, wrong = 0, missing = 0, noAct = 0, noRare = 0, rareSame = 0, empty = 0;
    for (int16_t d = 1; d <= DEX_COUNT; d++) {
      PmdMon m, r;
      if (!m.load(d, false)) { missing++; printf("      %d %s: no sprite\n", d, DEX_TBL[d].name); continue; }
      loaded++;
      if (m.dex != d) { wrong++; if (wrong < 4) printf("      asked %d, got %d\n", d, m.dex); }
      for (uint8_t a = 0; a < PMD_NACTS; a++) {
        if (!m.has(a)) { noAct++; if (noAct < 4) printf("      %s lacks action %u\n", DEX_TBL[d].name, a); continue; }
        // a frame that is all transparent would draw nothing at all
        const PmdAct &ac = m.acts[a];
        bool any = false;
        for (uint32_t i = 0; i < (uint32_t)ac.w * ac.h && !any; i++) if (ac.data[i] != 0xFF) any = true;
        if (!any) empty++;
      }
      if (!r.load(d, true)) noRare++;
      else {
        for (uint8_t a = 0; a < PMD_NACTS; a++) if (!r.has(a)) noAct++;
        if (r.palCount == m.palCount && !memcmp(r.pal, m.pal, m.palCount * sizeof(uint16_t))) rareSame++;
      }
      m.unload(); r.unload();
    }
    printf("      %d sprites loaded, %d missing\n", loaded, missing);
    ck(missing == 0 && loaded == DEX_COUNT, "every companion has a sprite");
    ck(wrong == 0, "and each that loads is the one that was asked for");
    ck(noAct == 0, "with every action the firmware plays");
    ck(empty == 0, "none of which is an empty frame");
    ck(noRare == 0, "and a rare-paint sprite too");
    ck(rareSame == 0, "whose colours really differ from the normal paint");
  }

  // THE assertion that bites: neighbours do not share pixels. A file opened
  // under the wrong number would draw the same picture twice.
  {
    int collided = 0, checked = 0;
    for (int16_t d = 2; d <= DEX_COUNT; d++) {
      PmdMon a, b;
      if (!a.load(d, false) || !b.load((int16_t)(d - 1), false)) continue;
      checked++;
      if (samePixels(a, b)) { if (collided < 3) printf("      dex %d draws the same pixels as %d\n", d, d - 1); collided++; }
      a.unload(); b.unload();
    }
    ck(checked == DEX_COUNT - 1 && collided == 0, "no companion draws the same pixels as its neighbour");
    PmdMon a, b;
    a.load(DEX_LOTH_KIT, false); b.load(DEX_LOTH_KIT, false);
    ck(samePixels(a, b), "(and the same one twice does, so that check can fail)");
  }

  // and nonsense is refused rather than opening some other creature's file
  {
    PmdMon m;
    ck(!m.load(0, false), "dex 0 loads nothing");
    ck(!m.load(-1, false), "nor a negative dex");
    ck(!m.load(DEX_COUNT + 1, false), "nor one past the table");
    ck(!m.load(9999, false), "nor one far past it");
  }

  printf("%s\n", bad?"FAILURES":"all good");
  return bad?1:0;
}
