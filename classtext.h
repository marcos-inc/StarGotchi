#pragma once
#include <stdint.h>
#include "i18n.h"
#include "dex.h"
#include "pet.h"   // alignGray()

// Care by class. The four stats and every number behind them are the same for all three
// classes; what changes is the WORD: a droid charges, takes an oil bath and runs a repair
// cycle, a recruit eats rations, showers and meditates, a creature eats, washes and sleeps.
//
// One table, one door: every caller asks classStr() with the creature's word, so a screen
// can never show the droid's title over the creature's message. care_class_test walks it.
struct ClassText { StrId creature, droid, recruit; };
static const ClassText CLASS_TEXT[] = {
  { S_EATING,       S_CHARGING,     S_RATIONS_DOWN },
  { S_BAR_FOOD,     S_BAR_POWER,    S_BAR_RATIONS },
  { S_HUNGRY,       S_LOW_POWER,    S_HUNGRY },
  { S_NEEDS_BATH,   S_NEEDS_OIL,    S_NEEDS_SHOWER },
  { S_FOOD_TITLE,   S_CHARGE_TITLE, S_RATIONS_TITLE },
  { S_BATH_TITLE,   S_OIL_BATH,     S_SHOWER_TITLE },
  { S_QUICK_WASH,   S_QUICK_OIL,    S_QUICK_RINSE },
  { S_BUBBLE_BATH,  S_OIL_SOAK,     S_HOT_SHOWER },
  { S_SLEEP_TITLE,  S_REPAIR_TITLE, S_MEDITATE_TITLE },
  { S_SLEEP_NOW,    S_SHUT_DOWN,    S_MEDITATE_NOW },
  { S_CLEAN_DONE,   S_OILED_DONE,   S_FRESH_DONE },
  { S_PLACE_CENTER, S_REPAIR_BAY,   S_PLACE_CENTER },
  { S_CENTER_SHORT, S_REPAIR_BAY,   S_CENTER_SHORT },
  { S_NEEDS_CENTER, S_NEEDS_REPAIR, S_NEEDS_CENTER },
  { S_HEAL,         S_REPAIR_BTN,   S_HEAL },
  { S_HEALED,       S_REPAIRED,     S_HEALED },
  // The nursery's name follows the pair left there, not the companion: Pet::nurseryIsPens().
};
#define CLASS_TEXT_COUNT (sizeof(CLASS_TEXT) / sizeof(CLASS_TEXT[0]))

// The word for this class. A string with no class variants comes back as it is.
static inline StrId classStr(StrId s, uint8_t cls) {
  for (uint16_t i = 0; i < CLASS_TEXT_COUNT; i++) {
    if (CLASS_TEXT[i].creature != s) continue;
    return cls == CLS_DROID ? CLASS_TEXT[i].droid : cls == CLS_RECRUIT ? CLASS_TEXT[i].recruit : s;
  }
  return s;
}

// The recruit items, one stock per tier (pet.wildBalls), named by the CONTACT's class.
static const StrId RECRUIT_ITEM_NAME[CLS_COUNT][3] = {
  { S_RI_JERKY, S_RI_STEAK, S_RI_PEARL },          // creatures: treats
  { S_RI_SCRAP, S_RI_BOLT, S_RI_MASTER },          // droids: restraining bolts
  { S_RI_CHIT, S_RI_INVITE, S_RI_HOLOCRON },       // recruits: credits and invites
};
static inline StrId recruitItemName(uint8_t cls, uint8_t tier) {
  return RECRUIT_ITEM_NAME[cls < CLS_COUNT ? cls : 0][tier < 3 ? tier : 0];
}

// The saber colours a kyber crystal can take (SaberColour in pet.h, SABER_NONE first).
static const StrId SABER_NAME[6] = { S_SABER_BLUE, S_SABER_BLUE, S_SABER_GREEN, S_SABER_YELLOW, S_SABER_PURPLE, S_SABER_RED };
static const uint16_t SABER_RGB[6] = { 0x8410, 0x4D7F, 0x3FE8, 0xFFA0, 0xA81F, 0xF800 };

// The alignment band's name, for the player card.
static inline StrId alignBand(int8_t a) {
  if (a <= -60) return S_ALIGN_SITH;
  if (alignGray(a)) return S_ALIGN_GRAY;   // pet.h: one rule with the purple crystal
  if (a < 0) return S_ALIGN_DARK;
  if (a < 60) return S_ALIGN_LIGHT;
  return S_ALIGN_JEDI;
}
