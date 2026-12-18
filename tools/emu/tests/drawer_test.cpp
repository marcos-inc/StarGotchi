// The ball's ring home and its drawer, driven through real touches.
//
// What is pinned:
//   * a tap on the line at the bottom opens the drawer, and the drawer counts as a menu screen
//     (so the 3 s hold that releases the live pet cannot fire through it)
//   * every tile opens ITS screen and folds the drawer, so leaving that screen lands on home
//   * a tap above the drawer folds it, a swipe folds it
//   * a swipe up that STARTS on the line opens the drawer -- and one that starts anywhere else is
//     still the creature's card (the companion check: without it "swipe up opens the drawer"
//     would pass if every swipe up did)
//   * the four care buttons on the ring still open their menus
#include "Arduino.h"
#include "Arduino_GFX_Library.h"
#include "Preferences.h"
#include "pet.h"
#include "party.h"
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
extern const char *const SCREEN_NAME[];
extern uint32_t confirmUntil;
extern uint8_t dimStage;
extern Pet pet;
extern bool drawerOpen, mapOpen, missionsOpen, hubOpen, stepsOpen, partyOpen, gymOpen, gymCardOpen, cardOpen,
            foodOpen, bathOpen, sleepOpen, trainOpen, playerOpen, gymPick, galleryOpen, clockOpen, menuOpen;
extern uint8_t cardPage, choiceKind;
int drawerTileAt(int16_t x, int16_t y);
bool drawerHandleHit(int16_t x, int16_t y);
void uiButtonAt(int i, int *cx, int *cy, int *half);

static int bad=0;
static void ck(bool ok,const char*w){printf("%s  %s\n",ok?"PASS":"FAIL",w); if(!ok)bad++;}

static void pump(int n){ for(int i=0;i<n;i++){ std::this_thread::sleep_for(std::chrono::milliseconds(30)); loop(); } }
static void press(int x,int y){ g_touchX=x; g_touchY=y; g_touchDown=true; emuFireInterrupt(); pump(2); }
static void lift(){ g_touchDown=false; emuFireInterrupt(); pump(3); }
static void tap(int x,int y){ press(x,y); pump(2); lift(); }
static void swipe(int x0,int y0,int x1,int y1){
  press(x0,y0);
  for(int k=1;k<=4;k++){ g_touchX=x0+(x1-x0)*k/4; g_touchY=y0+(y1-y0)*k/4; emuFireInterrupt(); pump(1); }
  lift();
}
static void hold(int x,int y,int ms){ press(x,y); pump(ms/30); lift(); }
static void home(){
  drawerOpen=mapOpen=missionsOpen=hubOpen=stepsOpen=partyOpen=gymOpen=gymCardOpen=cardOpen=false;
  foodOpen=bathOpen=sleepOpen=trainOpen=playerOpen=gymPick=galleryOpen=clockOpen=menuOpen=false;
  choiceKind=0; confirmUntil=0; dimStage=0; pump(2);
  while (pet.hasLearnOffer()) pet.declineLearn();   // a level-up move offer is a screen of its own
  pump(1);
}
// the centre of a tile, found by asking the firmware rather than restating its layout
static bool tileCentre(int t,int *cx,int *cy){
  long sx=0,sy=0,n=0;
  for(int y=0;y<466;y+=2) for(int x=0;x<466;x+=2) if(drawerTileAt(x,y)==t){ sx+=x; sy+=y; n++; }
  if(!n) return false;
  *cx=(int)(sx/n); *cy=(int)(sy/n); return true;
}

int main(){
  setup();
  for(int i=0;i<4;i++) render();
  if (pet.awaitingStarter()) pet.chooseStarter(4);
  if (pet.isEgg()) pet.dbgHatchAs(25,false);
  pet.ageMinutes = 60UL*40;
  while (pet.hasLearnOffer()) pet.declineLearn();
  if (pet.sleeping) pet.toggleLight();
  home();
  printf("      starting on '%s'\n", SCREEN_NAME[uiCurrentScreen()]);
  ck(strcmp(SCREEN_NAME[uiCurrentScreen()],"main")==0, "the test starts on the home screen");

  // ---- the handle
  tap(233, 440);
  ck(drawerOpen, "a tap on the line opens the drawer");
  ck(strcmp(SCREEN_NAME[uiCurrentScreen()],"menu")==0, "and the drawer counts as a menu screen");
  tap(233, 120);
  ck(!drawerOpen, "a tap above the drawer folds it");
  ck(strcmp(SCREEN_NAME[uiCurrentScreen()],"main")==0, "back on home");

  // ---- every tile opens its own screen and folds the drawer
  {
    const int NT = 9;
    bool *want[NT] = { &mapOpen, &missionsOpen, &hubOpen, &stepsOpen, &partyOpen, &gymOpen,
                       &cardOpen, &galleryOpen, &clockOpen };
    const char *what[NT] = { "the map", "the missions", "the purse", "the steps panel", "the team", "the gym ladder",
                             "the stats", "the Databank", "Settings" };
    ck(drawerTileAt(-1000,-1000)<0, "tile lookup misses off the panel");
    for(int t=0;t<NT;t++){
      home();
      tap(233, 440);
      int cx=0,cy=0;
      if(!tileCentre(t,&cx,&cy)){ printf("FAIL  tile %d has no hit area\n",t); bad++; continue; }
      tap(cx,cy);
      char m[80]; snprintf(m,sizeof(m),"tile %d opens %s and folds the drawer",t,what[t]);
      ck(*want[t] && !drawerOpen, m);
      // and only that one
      int others=0; for(int k=0;k<NT;k++) if(k!=t && *want[k]) others++;
      snprintf(m,sizeof(m),"tile %d opens nothing else",t);
      ck(others==0, m);
      if(t==6){ snprintf(m,sizeof(m),"the stats tile lands on the stats page (page %u)",(unsigned)cardPage); ck(cardPage==1, m); }
    }
    // every tile is fully on the round panel, so none is cut by the bezel
    for(int t=0;t<NT;t++){
      int cx,cy; tileCentre(t,&cx,&cy);
      int far=0;
      for(int y=0;y<466;y++) for(int x=0;x<466;x++) if(drawerTileAt(x,y)==t){
        long dx=x-233, dy=y-233; if(dx*dx+dy*dy>228L*228) far++; }
      char m[64]; snprintf(m,sizeof(m),"tile %d sits inside the round panel",t);
      ck(far==0, m);
    }
  }

  // ---- a miss inside the drawer does nothing (between two tiles)
  {
    home();
    tap(233, 440);
    int ax,ay,bx,by; tileCentre(0,&ax,&ay); tileCentre(1,&bx,&by);
    int mx=(ax+bx)/2, my=ay;
    if(drawerTileAt(mx,my)<0){
      tap(mx,my);
      ck(drawerOpen && !mapOpen && !missionsOpen, "a tap between two tiles leaves the drawer open");
    } else { printf("FAIL  no gap between tiles 0 and 1 to test\n"); bad++; }
    swipe(233, 300, 233, 420);
    ck(!drawerOpen, "a swipe folds the drawer");
  }

  // ---- swipe up: from the line it is the drawer, from anywhere else the card
  home();
  swipe(233, 450, 233, 300);
  ck(drawerOpen && !cardOpen, "a swipe up that starts on the line opens the drawer");
  home();
  swipe(233, 330, 233, 150);
  ck(cardOpen && !drawerOpen, "a swipe up that starts elsewhere still opens the creature's card");

  // ---- the hold that releases the live pet cannot fire through the drawer
  home();
  tap(233, 440);
  hold(233, 130, 3400);    // above the drawer: inPetZone, and on home this WOULD arm the release
  ck(confirmUntil==0, "a 3 s hold with the drawer open does not offer to release the pet");
  home();
  hold(233, 200, 3400);
  ck(confirmUntil!=0, "while the same hold on home does (the guard is what stopped it)");
  home();

  // ---- the old menu is gone from the ring home: the cog opens Settings
  home();
  tap(233, 50);
  ck(clockOpen && !menuOpen, "the cog band beside the clock opens Settings, not a menu");
  home();

  // ---- retiring moved from the menu to the creature's profile page
  {
    home();
    cardOpen = true; cardPage = 0; pump(2);
    ck(pet.canRetireNow(), "a hatched creature can retire (the precondition)");
    tap(233, 421);
    ck(choiceKind==3 && !cardOpen, "RETIRE on the profile page asks the retire question");
    home();
    cardOpen = true; cardPage = 1; pump(2);
    tap(233, 421);
    ck(choiceKind==0, "the stats page has no RETIRE button");
    home();
  }

  // ---- the ring's care buttons
  {
    bool *want[4] = { &foodOpen, &sleepOpen, &bathOpen, &trainOpen };
    for(int i=0;i<4;i++){
      home();
      int bx,by,h; uiButtonAt(i,&bx,&by,&h);
      tap(bx,by);
      char m[64]; snprintf(m,sizeof(m),"care button %d on the ring opens its menu",i);
      ck(*want[i], m);
    }
    int mx,my,h; uiButtonAt(4,&mx,&my,&h);
    ck(mx<0, "the map is not on the ring (it is in the drawer)");
    ck(!drawerHandleHit(165,379) && !drawerHandleHit(301,379), "the handle's strip is clear of LIGHT and BATH");
  }

  printf(bad ? "FAILURES\n" : "ALL PASS\n");
  return bad ? 1 : 0;
}
