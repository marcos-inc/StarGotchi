// Settings > Touch: calibrating the panel from the panel.
//
// What is pinned here:
//   * a run of five taps against a panel with a known error (scale AND offset on
//     both axes) learns a correction that puts later taps back on target -- and the
//     same raw tap DID land off target before, so the fix cannot pass vacuously
//   * the samples are taken raw: a second run over an existing correction still
//     learns the panel, not the panel plus the old fix
//   * during the run a press is a sample, never a swipe or a tap on the page below
//   * uneven taps, and a fit too wild to trust, are refused and change nothing
//   * a run cut short by the settings closing stops swallowing touches
//   * it survives New game and the serial WIPE (it belongs to the panel), and RESET
//     and "TCAL RESET" undo it
#include "Arduino.h"
#include "Arduino_GFX_Library.h"
#include "Preferences.h"
#include "pet.h"
#include "i18n.h"
#include <cstdio>
#include <cmath>
#include <chrono>
#include <thread>
uint32_t g_seed=1234; FakeSerial Serial; FakeESP ESP; FakeWire Wire;
volatile int g_touchX=0,g_touchY=0; volatile bool g_touchDown=false;
void FakeESP::restart(){}
static String serialLine; static bool serialHas=false;
int FakeSerial::available(){return serialHas?1:0;}
String FakeSerial::readStringUntil(char){serialHas=false; return serialLine;}
void setup(); void loop(); void render();
void wipeGame(bool);
void tcalLoad();
extern Pet pet;
extern Arduino_Canvas *gfx;
extern bool clockOpen;
extern uint8_t settingsPage, dimStage, tcalStep, tcalResult;
extern int16_t tcalSx, tcalSy, tcalOx, tcalOy, tcalMarkX, tcalMarkY;

static int bad=0;
static void ck(bool ok,const char*w){printf("%s  %s\n",ok?"PASS":"FAIL",w); if(!ok)bad++;}

#define SET_TOUCH 11
#define CAL_X (233 - 152 + 90)    // the CALIBRATE button's centre
#define RST_X (233 + 36 + 58)     // RESET
#define BTN_Y (246 + 26)
static const int PT[5][2] = { {233,233}, {103,103}, {363,103}, {363,363}, {103,363} };

// the panel under test: reports a true (x, y) stretched and shifted
static double gSx=1.0, gSy=1.0, gOx=0, gOy=0;
static int rawX(int x){ return (int)lround(233 + (x-233)*gSx + gOx); }
static int rawY(int y){ return (int)lround(233 + (y-233)*gSy + gOy); }

static void pump(int n){ for(int i=0;i<n;i++){ std::this_thread::sleep_for(std::chrono::milliseconds(30)); loop(); } }
static void down(int x,int y){ g_touchX=x; g_touchY=y; g_touchDown=true; emuFireInterrupt(); pump(2); }
static void move(int x,int y){ g_touchX=x; g_touchY=y; emuFireInterrupt(); pump(2); }
static void up(){ g_touchDown=false; emuFireInterrupt(); pump(3); }
static void tapRaw(int x,int y){ dimStage=0; down(x,y); up(); }
static void tapTrue(int x,int y){ tapRaw(rawX(x), rawY(y)); }   // a finger exactly on (x, y)
static void openPage(){ dimStage=0; clockOpen=true; settingsPage=SET_TOUCH; pump(2); }
static void serial(const char *l){ serialLine=String(l); serialHas=true; pump(1); }
static bool identity(){ return tcalSx==1024 && tcalSy==1024 && tcalOx==0 && tcalOy==0; }
static void run(int ex=-1, int dx=0, int dy=0, double shift=0){   // a whole run; target ex gets an extra error
  tapTrue(CAL_X, BTN_Y);
  ck(tcalStep==1, "  (the run started)");
  const double ox=gOx; gOx+=shift;
  for(int i=0;i<5;i++) tapTrue(PT[i][0]+(i==ex?dx:0), PT[i][1]+(i==ex?dy:0));
  gOx=ox;
}

int main(){
  setup();
  for(int i=0;i<4;i++) render();
  if (pet.awaitingStarter()) pet.chooseStarter(4);
  if (pet.isEgg()) pet.dbgHatchAs(7,false);
  pet.saveNow();
  setLang(LANG_EN);

  openPage();
  gfx->frameReady=false; render();
  ck(gfx->frameReady, "the Touch page flushes");
  ck(identity(), "a fresh device has no correction");

  // a perfect panel: the cross lands where the finger did
  tapTrue(233, 188);
  ck(tcalMarkX==233 && tcalMarkY==188, "with no correction a tap is marked where it landed");

  // a panel that is off: 5% wide, 3% short, 10 px right, 14 px up
  gSx=1.05; gSy=0.97; gOx=10; gOy=-14;
  tapTrue(300, 150);
  ck(abs(tcalMarkX-300) > 10 && abs(tcalMarkY-150) > 10, "before calibrating, that panel's taps land off target");

  tapTrue(CAL_X, BTN_Y);
  ck(tcalStep==1, "CALIBRATE starts the run");
  gfx->frameReady=false; render();
  ck(gfx->frameReady, "the run's screen flushes");
  // a swipe in the middle of the run is a sample, not a page turn
  dimStage=0; down(rawX(PT[0][0]), rawY(PT[0][1])); move(rawX(PT[0][0])-150, rawY(PT[0][1])); up();
  ck(settingsPage==SET_TOUCH && tcalStep==2, "a press during the run is a sample, never a swipe");
  for(int i=1;i<5;i++) tapTrue(PT[i][0], PT[i][1]);
  ck(tcalStep==0 && tcalResult==1, "five taps finish the run and it is accepted");
  printf("      learned sx=%d sy=%d ox=%d oy=%d\n", tcalSx, tcalSy, tcalOx, tcalOy);
  ck(clockOpen && settingsPage==SET_TOUCH, "and it lands back on the Touch page");
  bool allOn=true;
  const int CHK[][2] = { {300,150}, {150,320}, {233,233}, {80,233}, {390,233} };
  for (auto &c : CHK) {
    tapTrue(c[0], c[1]);
    if (abs(tcalMarkX-c[0]) > 2 || abs(tcalMarkY-c[1]) > 2) { allOn=false; printf("      (%d,%d) marked at (%d,%d)\n", c[0], c[1], tcalMarkX, tcalMarkY); }
  }
  ck(allOn, "after calibrating, taps across the panel land within 2 px");

  // a second run over the correction: samples are raw, so it learns the same panel
  const int16_t s0=tcalSx, o0=tcalOx, s1=tcalSy, o1=tcalOy;
  run();
  ck(tcalResult==1 && abs(tcalSx-s0)<=4 && abs(tcalOx-o0)<=1 && abs(tcalSy-s1)<=4 && abs(tcalOy-o1)<=1,
     "a second run learns the panel again, not the panel plus the old correction");

  // uneven taps: refused, nothing changes -- and the correction really was not identity
  run(3, 50, -45);
  ck(tcalResult==2 && tcalSx==s0 && tcalOx==o0 && tcalSy==s1 && tcalOy==o1 && !identity(),
     "one tap far off the others is refused and the correction is kept");
  // a fit too wild to trust (a 70 px shift): refused too
  run(-1, 0, 0, 70);
  ck(tcalResult==2 && tcalOx==o0, "a fit wilder than the bounds is refused, never clamped");

  // survives New game and the factory WIPE: it belongs to the panel
  wipeGame(true); tcalSx=tcalSy=1024; tcalOx=tcalOy=0; tcalLoad();
  ck(tcalSx==s0 && tcalOx==o0 && tcalSy==s1 && tcalOy==o1, "the correction survives New game");
  serial("WIPE"); tcalSx=1024; tcalOx=0; tcalLoad();
  ck(tcalSx==s0 && tcalOx==o0, "and the serial WIPE");
  if (pet.awaitingStarter()) pet.chooseStarter(4);
  if (pet.isEgg()) pet.dbgHatchAs(7,false);

  // a run cut short: closing the settings frees the touch
  openPage();
  tapTrue(CAL_X, BTN_Y);
  ck(tcalStep==1, "a run starts");
  clockOpen=false;
  tapTrue(233, 200);
  ck(tcalStep==0, "with the settings closed under it, the run ends instead of eating every touch");

  // RESET, on the page and on the console
  openPage();
  tapTrue(RST_X, BTN_Y);
  ck(identity(), "RESET removes the correction");
  tcalLoad();
  ck(identity(), "and saves that");
  run();
  ck(!identity(), "(calibrated again)");
  serial("TCAL RESET");
  tcalSx=1; tcalLoad();
  ck(identity(), "TCAL RESET on the console removes it too");

  printf("\n%s (%d failed)\n", bad?"FAILED":"ALL PASSED", bad);
  return bad?1:0;
}
