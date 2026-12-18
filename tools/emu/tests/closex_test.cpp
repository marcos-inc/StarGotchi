// The common close X: every screen a step away from home shows the same red X at the top centre,
// and a tap on it goes one step back. It is drawn once over every finished frame (uiPreFlush), so
// what is pinned here is both halves for every screen on the list: the X is really ON THE PANEL
// (its pixels, after a real render) and the tap really leaves. And the companions: home, a
// battle, a game and the "who do you replace?" party pick must NOT get one -- an X there would
// either do nothing or skip a choice that has to be made.
#include "Arduino.h"
#include "Arduino_GFX_Library.h"
#include "Preferences.h"
#include "pet.h"
#include "party.h"
#include <cstdio>
#include <cstring>
uint32_t g_seed=1234; FakeSerial Serial; FakeESP ESP; FakeWire Wire;
volatile int g_touchX=0,g_touchY=0; volatile bool g_touchDown=false;
void FakeESP::restart(){exit(0);}
int FakeSerial::available(){return 0;}
String FakeSerial::readStringUntil(char){return String("");}
void setup(); void loop(); void render();
void onTap(int16_t,int16_t);
bool closeXShown();
uint8_t uiCurrentScreen();
extern const char *const SCREEN_NAME[];
extern TpCanvas *gfx;
extern Pet pet;
extern bool menuOpen, drawerOpen, missionsOpen, hubOpen, mapOpen, foodOpen, stepsOpen, cardOpen, playerOpen,
            clockOpen, gymOpen, gymPick, partyOpen, boxOpen, partyPick, movePickOpen, trainOpen, battleOpen,
            pickOpen, shopOpen, gymCardOpen, albumOpen;
extern uint8_t fpMenuCat;
void startTrainerBattle(uint8_t, bool);

static int bad=0;
static void ck(bool ok,const char*w){printf("%s  %s\n",ok?"PASS":"FAIL",w); if(!ok)bad++;}
static void allShut(){
  menuOpen=drawerOpen=missionsOpen=hubOpen=mapOpen=foodOpen=stepsOpen=cardOpen=playerOpen=clockOpen=false;
  gymOpen=gymPick=partyOpen=boxOpen=partyPick=movePickOpen=trainOpen=battleOpen=pickOpen=shopOpen=false;
  gymCardOpen=albumOpen=false; fpMenuCat=0;
  while (pet.hasLearnOffer()) pet.declineLearn();
}
// is the top-centre X really on the panel? the red disc just right of the cross
static bool xOnPanel(){
  render();
  uint16_t c = gfx->buffer()[22*466 + 241];
  int r=(c>>11)<<3, g=((c>>5)&63)<<2, b=(c&31)<<3;
  return r>190 && g<130 && b<130;
}
static const char *scr(){ return SCREEN_NAME[uiCurrentScreen()]; }

struct Case { const char *name; bool *flag; bool *flag2; const char *after; };

int main(){
  setup();
  for(int i=0;i<4;i++) render();
  if (pet.awaitingStarter()) pet.chooseStarter(4);
  if (pet.isEgg()) pet.dbgHatchAs(25,false);
  pet.ageMinutes = 60UL*40;
  allShut();

  ck(strcmp(scr(),"main")==0, "starts on home");
  ck(!closeXShown() && !xOnPanel(), "home has no X");

  Case cases[] = {
    {"the menu", &menuOpen, nullptr, "main"},
    {"the missions", &missionsOpen, nullptr, "main"},
    {"the purse", &hubOpen, nullptr, "main"},
    {"the map", &mapOpen, nullptr, "main"},
    {"the food menu", &foodOpen, nullptr, "main"},
    {"the steps panel", &stepsOpen, nullptr, "main"},
    {"the creature's card", &cardOpen, nullptr, "main"},
    {"the player card", &playerOpen, nullptr, "main"},
    {"the clock", &clockOpen, nullptr, "main"},
    {"the gym chooser", &gymOpen, &gymPick, "main"},
    {"the party", &partyOpen, nullptr, "main"},
    {"the box", &partyOpen, &boxOpen, "party"},
    {"the game categories", &trainOpen, nullptr, "main"},
  };
  for (auto &c : cases) {
    allShut();
    *c.flag = true; if (c.flag2) *c.flag2 = true;
    char m[96];
    snprintf(m,sizeof(m),"%s shows the X on the panel", c.name);
    ck(closeXShown() && xOnPanel(), m);
    onTap(233, 22);
    snprintf(m,sizeof(m),"and the X goes back to %s (on '%s')", c.after, scr());
    ck(strcmp(scr(), c.after)==0, m);
  }
  // Full pages: the menus that used to be a box over a dimmed home cover the whole panel now, so
  // nothing of home (the clock, the name, the scenery) peeks out round them. Read the panel where
  // the old box's frame left home showing: below it, and either side of its top.
  {
    struct { const char *name; bool *flag; } pages[] = {
      {"the missions", &missionsOpen}, {"the purse", &hubOpen}, {"the map", &mapOpen},
      {"the food menu", &foodOpen}, {"the steps panel", &stepsOpen}, {"the shop", &shopOpen},
      {"the game categories", &trainOpen},
    };
    const int probe[][2] = { {233, 440}, {120, 420}, {346, 420}, {50, 150}, {416, 150}, {150, 50} };
    for (auto &p : pages) {
      allShut(); *p.flag = true;
      render();
      int off = 0;
      for (auto &q : probe) if (gfx->buffer()[q[1]*466 + q[0]] != 0xF77C) off++;   // UI_BG_DAY
      char m[96]; snprintf(m, sizeof(m), "%s is a full page (%d of 6 probes show something else)", p.name, off);
      ck(off == 0, m);
    }
  }

  // the ladder goes back to its region chooser, not straight home
  allShut(); gymOpen = true; gymPick = false;
  onTap(233, 22);
  ck(gymOpen && gymPick, "the gym ladder's X goes back to the region chooser");
  // a move picker goes back to the card it was opened from
  allShut(); cardOpen = true; movePickOpen = true;
  onTap(233, 22);
  ck(cardOpen && !movePickOpen, "the move picker's X goes back to the card");

  // the companions: no X where there must not be one
  allShut(); partyOpen = true; partyPick = true;
  ck(!closeXShown(), "choosing who to replace in the party has no X (it must be answered)");
  allShut(); drawerOpen = true;
  ck(!closeXShown() && !xOnPanel(), "the drawer has no X (the header stays in view; the line folds it)");
  allShut();
  startTrainerBattle(0, false);
  ck(strcmp(scr(),"battle")==0 && !closeXShown(), "a battle has no X");
  allShut();

  printf(bad ? "FAILURES\n" : "ALL PASS\n");
  return bad ? 1 : 0;
}
