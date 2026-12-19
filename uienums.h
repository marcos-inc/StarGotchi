#pragma once
#include <stdint.h>
// UI identifiers the tests and the emulator address by NAME. Restating them as
// numbers is how they drift: when the language page went, every settings page
// after it moved down one, and each test that had copied the numbers was
// quietly looking at its neighbour.

// The settings pages, in the order they page.
enum { SET_TIME, SET_VOLUME, SET_BRIGHT, SET_ALARM, SET_PARENT, SET_CARE, SET_MODE, SET_REGIONS, SET_ABOUT, SET_RESTART, SET_TOUCH, SET_MOTION, SET_PAGES };

// What uiCurrentScreen() reports. Not saved anywhere (the crash breadcrumb
// stores the NAME), so it may be reordered; SCREEN_NAME must follow it.
enum : uint8_t {
  SCR_STARTER = 0, SCR_REGION, SCR_SIDE, SCR_CLASS, SCR_GALLERY, SCR_DEXPICK, SCR_MOVEPICK, SCR_BOX,
  SCR_PARTY, SCR_KEYBOARD, SCR_CARD, SCR_PLAYER, SCR_CLOCK, SCR_GYM, SCR_GYMPICK,
  SCR_LAN, SCR_PICK, SCR_BATTLE, SCR_WIN, SCR_LEARN, SCR_TRAIN, SCR_MENU,
  SCR_GAME, SCR_MAIN, SCR_COUNT
};
