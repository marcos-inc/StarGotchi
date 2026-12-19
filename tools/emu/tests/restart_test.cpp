// Settings > New game: erasing the whole game from the panel.
//
// The most irreversible thing on the device, reached by touch, so what is pinned
// here is everything that keeps a stray finger from doing it (CLAUDE.md section 4):
//
//   * a TAP on the button does nothing, nor does a swipe that starts on it
//   * a hold shorter than RESTART_HOLD_MS does nothing
//   * a hold whose finger slides off the button does nothing, however long
//   * a full hold only opens a confirm; lifting the finger does not answer it
//   * KEEP, a tap anywhere else, and paging away all close it and erase nothing
//   * only ERASE erases, and the next boot is a new game (no save, starter pick)
//   * the device settings survive the restart, while the serial WIPE (a factory
//     reset) still takes them -- so the "kept" check cannot pass vacuously
//
// Every negative check has a positive twin: the full hold DOES open the confirm,
// so "a short hold does not" is not passing because holds never work at all.
#include "Arduino.h"
#include "Arduino_GFX_Library.h"
#include "Preferences.h"
#include "pet.h"
#include "party.h"
#include "i18n.h"
#include <cstdio>
#include <chrono>
#include <thread>
uint32_t g_seed=1234; FakeSerial Serial; FakeESP ESP; FakeWire Wire;
volatile int g_touchX=0,g_touchY=0; volatile bool g_touchDown=false;
static int restarts=0;
void FakeESP::restart(){ restarts++; }   // the board would reboot; here the NVS is inspected instead
int FakeSerial::available(){return 0;}
String FakeSerial::readStringUntil(char){return String("");}
void setup(); void loop(); void render();
void clockTap(int16_t,int16_t); void onSwipe(int);
bool restartConfirmOpen();
void wipeGame(bool);
extern Pet pet;
extern Arduino_Canvas *gfx;
extern Party party;
extern bool clockOpen, restartHold;
extern uint8_t settingsPage, dimStage;
extern uint32_t restartConfirmUntil;

static int bad=0;
static void ck(bool ok,const char*w){printf("%s  %s\n",ok?"PASS":"FAIL",w); if(!ok)bad++;}

#include "uienums.h"
// the button and the confirm, as in the sketch
#define BTN_X 233
#define BTN_Y (200 + 64/2)
#define KEEP_Y (206 + 52/2)
#define ERASE_Y (268 + 52/2)

static void pump(int n){ for(int i=0;i<n;i++){ std::this_thread::sleep_for(std::chrono::milliseconds(30)); loop(); } }
static void down(int x,int y){ g_touchX=x; g_touchY=y; g_touchDown=true; emuFireInterrupt(); pump(2); }
static void move(int x,int y){ g_touchX=x; g_touchY=y; emuFireInterrupt(); pump(2); }
static void up(){ g_touchDown=false; emuFireInterrupt(); pump(3); }
static void tap(int x,int y){ down(x,y); up(); }
static void holdFor(int x,int y,int ms){ down(x,y); pump(ms/30); up(); }
static void openPage(){ dimStage=0; clockOpen=true; settingsPage=SET_RESTART; restartConfirmUntil=0; pump(2); }

static uint8_t nvsU8(const char *k, uint8_t d){ Preferences p; p.begin("stargotchi", true); uint8_t v=p.getUChar(k,d); p.end(); return v; }
static bool nvsHas(const char *k){ Preferences p; p.begin("stargotchi", true); bool v=p.isKey(k); p.end(); return v; }

int main(){
  setup();
  for(int i=0;i<4;i++) render();
  if (pet.awaitingStarter()) pet.chooseStarter(4);
  if (pet.isEgg()) pet.dbgHatchAs(7,false);
  pet.saveNow();
  PartyMon m; m.dex=25; m.level=30; m.ivAtk=m.ivDef=m.ivSpe=m.ivHp=20;
  party.slots[0]=m; party.save();
  { Preferences p; p.begin("stargotchi", false); p.putUChar("bri", 4); p.putUChar("h24", 1); p.end(); }
  const int16_t species = pet.speciesId;
  ck(!pet.awaitingStarter() && party.count()==1, "a game is under way before any of this");

  // the page draws, and flushes
  openPage();
  gfx->frameReady=false; render();
  ck(gfx->frameReady, "the New game page flushes");

  // a tap does nothing
  tap(BTN_X, BTN_Y);
  ck(!restartConfirmOpen() && restarts==0, "a tap on the button does nothing");
  ck(clockOpen && settingsPage==SET_RESTART, "and leaves the page where it is");

  // a swipe that starts on the button neither pages nor arms anything
  down(BTN_X+100, BTN_Y); move(BTN_X-20, BTN_Y); move(BTN_X-100, BTN_Y); up();
  ck(!restartConfirmOpen() && settingsPage==SET_RESTART, "a swipe across the button does nothing");

  // a short hold does nothing
  holdFor(BTN_X, BTN_Y, 1500);
  ck(!restartConfirmOpen() && restarts==0, "a 1.5 s hold does nothing");

  // sliding off mid-hold cancels it, even if the finger then stays down for long
  down(BTN_X, BTN_Y); pump(30);
  ck(restartHold, "mid-hold, the hold is live");
  move(BTN_X, BTN_Y + 120);
  ck(!restartHold, "sliding off the button cancels the hold");
  pump(110);
  ck(!restartConfirmOpen(), "and staying down afterwards does not bring it back");
  up();
  ck(!restartConfirmOpen() && restarts==0 && settingsPage==SET_RESTART, "nothing happened");

  // the full hold opens the confirm, and only the confirm
  down(BTN_X, BTN_Y); pump(115);
  ck(restartConfirmOpen(), "a 3 s hold opens the confirm");
  up();
  ck(restartConfirmOpen(), "lifting the finger does not answer it");
  ck(restarts==0 && pet.speciesId==species && party.count()==1, "and nothing is erased yet");
  gfx->frameReady=false; render();
  ck(gfx->frameReady, "the confirm flushes");

  // KEEP keeps
  tap(BTN_X, KEEP_Y);
  ck(!restartConfirmOpen() && restarts==0, "KEEP closes it and erases nothing");

  // a tap anywhere else (here the OK button) keeps too
  down(BTN_X, BTN_Y); pump(115); up();
  ck(restartConfirmOpen(), "held again: the confirm is back");
  clockTap(233, 380);
  ck(!restartConfirmOpen() && restarts==0 && clockOpen, "a tap outside its buttons closes it, erases nothing, and does not close settings");

  // paging away drops the question
  down(BTN_X, BTN_Y); pump(115); up();
  ck(restartConfirmOpen(), "held once more: the confirm is back");
  onSwipe(-1); render(); onSwipe(1); render();
  ck(settingsPage==SET_RESTART && !restartConfirmOpen(), "paging away and back leaves no confirm up");
  ck(restarts==0 && pet.speciesId==species, "and still nothing is erased");

  // ERASE erases
  down(BTN_X, BTN_Y); pump(115); up();
  ck(restartConfirmOpen(), "and once more for the real thing");
  tap(BTN_X, ERASE_Y);
  ck(restarts==1, "ERASE restarts the board");
  { Pet fresh; fresh.begin();
    ck(fresh.awaitingStarter(), "the next boot finds no save: region and starter choice"); }
  { Party p2; p2.begin();
    ck(p2.count()==0, "the party is gone"); }
  ck(nvsU8("h24", 255)==1, "the clock format survives the restart");
  ck(nvsU8("bri", 255)==4, "and so does the brightness");

  // the serial WIPE is a full factory reset: the same erase, settings included
  { Preferences p; p.begin("stargotchi", false); p.putUChar("h24", 1); p.end(); }
  wipeGame(false);
  ck(!nvsHas("h24") && !nvsHas("bri"), "WIPE takes the settings too, so the kept check is not vacuous");

  if (bad) printf("FAILURES\n");
  return bad ? 1 : 0;
}
