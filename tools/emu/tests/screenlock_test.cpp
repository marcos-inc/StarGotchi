// What may light a dark screen, by WHY it went dark.
//
//   * turned off with PWR it is LOCKED: a touch does nothing, only PWR brings it back
//   * turned off by the screen timeout, a touch wakes it while "Tap wake" is on
//   * ...and does nothing with "Tap wake" off
//
// Each "a touch does nothing" check is paired with one proving the same touch, or the
// same button, really does wake the screen in the other case, so none of them can pass
// because touches simply never arrive. A fresh harness, as CLAUDE.md asks: the state
// a long suite leaves behind is how guards end up refused for the wrong reason.
#include "Arduino.h"
#include "Arduino_GFX_Library.h"
#include "Preferences.h"
#include "pet.h"
#include "powersave.h"
#include <cstdio>
#include <cstring>
#include <chrono>
#include <thread>
uint32_t g_seed=1234; FakeSerial Serial; FakeESP ESP; FakeWire Wire;
volatile int g_touchX=0,g_touchY=0; volatile bool g_touchDown=false;
void FakeESP::restart(){exit(0);}
int FakeSerial::available(){return 0;}
String FakeSerial::readStringUntil(char){return String("");}
void setup(); void loop(); void render();
uint8_t uiCurrentScreen();
extern Pet pet;
extern const char *const SCREEN_NAME[];
extern bool screenOff;
extern uint8_t gScreenOffWhy, gTapWake, gScreenTimeout;
extern uint32_t lastInteract;
extern bool g_emuPwr, g_emuUsb;

static int bad=0;
static void ck(bool ok,const char*w){printf("%s  %s\n",ok?"PASS":"FAIL",w); if(!ok)bad++;}

// handleTouch() self-gates to 50 Hz and PWR is polled every 250 ms, both off millis()
static void pump(int n){ for(int i=0;i<n;i++){ std::this_thread::sleep_for(std::chrono::milliseconds(30)); loop(); } }
static void tap(int x,int y){
  g_touchX=x; g_touchY=y; g_touchDown=true; emuFireInterrupt();
  pump(5);
  g_touchDown=false; emuFireInterrupt(); pump(3);
}
static void pressPwr(){ g_emuPwr=true; pump(12); }
// an empty bit of sky: a tap that is not on any button
static void tapSky(){ tap(233, 150); }

int main(){
  setup();
  for(int i=0;i<4;i++) render();
  if (pet.awaitingStarter()) pet.chooseStarter(4);
  if (pet.isEgg()) pet.dbgHatchAs(6,false);
  pet.ageMinutes = 60UL*40;
  while (pet.hasLearnOffer()) pet.declineLearn();
  g_emuUsb = false;          // on battery, where the timeout lives
  gTapWake = 1;
  gScreenTimeout = 0;
  pump(5);
  ck(!screenOff && !strcmp(SCREEN_NAME[uiCurrentScreen()],"main"), "starts awake on the main screen");

  // ---- the pure rule
  ck(touchWakesScreen(SOFF_NONE, false), "an awake screen takes touches");
  ck(!touchWakesScreen(SOFF_BUTTON, true), "locked with PWR: a touch never wakes it, Tap wake or not");
  ck(touchWakesScreen(SOFF_TIMEOUT, true), "timed out with Tap wake on: a touch wakes it");
  ck(!touchWakesScreen(SOFF_TIMEOUT, false), "timed out with Tap wake off: it does not");

  // ---- PWR locks it
  pressPwr();
  ck(screenOff && gScreenOffWhy==SOFF_BUTTON, "PWR turns the screen off, as a lock");
  tapSky(); tapSky();
  ck(screenOff, "a touch does NOT wake a screen turned off with PWR (Tap wake on)");
  ck(gScreenOffWhy==SOFF_BUTTON, "and it is still locked");
  pressPwr();
  ck(!screenOff && gScreenOffWhy==SOFF_NONE, "PWR wakes it again");
  pump(5);

  // ---- the timeout does not lock it
  gScreenTimeout = 1;                       // 10 s
  lastInteract = millis() - 20000;
  pump(3);
  ck(screenOff && gScreenOffWhy==SOFF_TIMEOUT, "untouched on battery the timeout turns it off");
  gScreenTimeout = 0;                       // so it does not go off again under the test
  tapSky();
  ck(!screenOff && gScreenOffWhy==SOFF_NONE, "a touch wakes a screen the timeout turned off");

  // ---- with Tap wake off, the timeout's dark screen ignores touches too
  gTapWake = 0;
  gScreenTimeout = 1;
  lastInteract = millis() - 20000;
  pump(3);
  ck(screenOff && gScreenOffWhy==SOFF_TIMEOUT, "timed out again");
  gScreenTimeout = 0;
  tapSky();
  ck(screenOff, "with Tap wake off a touch does not wake it");
  pressPwr();
  ck(!screenOff, "PWR still does");
  gTapWake = 1;

  // ---- PWR on a timed-out screen wakes it, and the next PWR locks
  gScreenTimeout = 1;
  lastInteract = millis() - 20000;
  pump(3);
  gScreenTimeout = 0;
  pressPwr();
  ck(!screenOff, "PWR wakes a timed-out screen");
  pressPwr();
  ck(screenOff && gScreenOffWhy==SOFF_BUTTON, "and the next press locks it");
  tapSky();
  ck(screenOff, "so a touch is ignored");

  printf(bad ? "\n%d FAILED\n" : "\nall passed\n", bad);
  return bad ? 1 : 0;
}
