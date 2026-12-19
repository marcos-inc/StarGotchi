#pragma once
// Life and activities (thread 9): what the missions, the weekly quests and the
// gear say and allow, by SIDE. The mechanics are the engine's own (pet.cpp
// counts the same steps for everybody); only the words, the quest-giver and the
// side-only gear differ, and they live here so the sketch and the tests ask one
// table rather than keeping a copy each.
//
// Pure data and inline functions: no Arduino, no Pet. Callers pass the side.
#include <stdint.h>
#include "i18n.h"
#include "dex.h"
#include "pet.h"

struct SideText { StrId light, dark; };
static inline StrId sideText(const SideText &t, uint8_t side) { return side == SIDE_DARK ? t.dark : t.light; }

// ---- daily missions: one pair per MissionId, in its order (append-only, like the enum)
static const SideText MISSION_TEXT[MIS_COUNT] = {
  { S_MIS_FEED, S_MISD_FEED },           { S_MIS_FEED_FAV, S_MISD_FEED_FAV },
  { S_MIS_PLAY, S_MISD_PLAY },           { S_MIS_STEPS, S_MISD_STEPS },
  { S_MIS_BATH, S_MISD_BATH },           { S_MIS_PET, S_MISD_PET },
  { S_MIS_TRAIN_ATK, S_MISD_TRAIN_ATK }, { S_MIS_TRAIN_SPE, S_MISD_TRAIN_SPE },
  { S_MIS_TRAIN_DEF, S_MISD_TRAIN_DEF }, { S_MIS_SCORE, S_MISD_SCORE },
  { S_MIS_BUBBLE, S_MISD_BUBBLE },       { S_MIS_TEETH, S_MISD_TEETH },
  { S_MIS_NAP, S_MISD_NAP },             { S_MIS_HOMEMEAL, S_MISD_HOMEMEAL },
  { S_MIS_SCORE, S_MISD_SCORE },         // MIS_SCORE_HI: the same words, a bigger number
  { S_MIS_TICKETS, S_MISD_TICKETS },
  { S_MIS_CAPSULE, S_MISD_CAPSULE },     { S_MIS_QUIZ, S_MISD_QUIZ },
  { S_MIS_CONTEST, S_MISD_CONTEST },
  { S_MIS_STEPS, S_MISD_STEPS },         // MIS_STEPS_BIG
  { S_MIS_PARK, S_MISD_PARK },           { S_MIS_ADV, S_MISD_ADV },
  { S_MIS_FISH, S_MISD_FISH },           { S_MIS_BEACH, S_MISD_BEACH },
  { S_MIS_CENTER, S_MISD_CENTER },       { S_MIS_COOK, S_MISD_COOK },
  { S_MIS_GARDEN, S_MISD_GARDEN },       { S_MIS_CHORES, S_MISD_CHORES },
  { S_MIS_READ, S_MISD_READ },           { S_MIS_STUDY, S_MISD_STUDY },
  { S_MIS_SONG, S_MISD_SONG },           { S_MIS_MAIL, S_MISD_MAIL },
  { S_MIS_PIGGY, S_MISD_PIGGY },         { S_MIS_BUY_FOOD, S_MISD_BUY_FOOD },
  { S_MIS_SHOP, S_MISD_SHOP },           { S_MIS_DECOR, S_MISD_DECOR },
};
static inline StrId missionTextFor(uint8_t m, uint8_t side) { return sideText(MISSION_TEXT[m % MIS_COUNT], side); }

// ---- weekly quests: a story per side on the same four steps (Pet::questStepKind)
struct QuestStory { StrId title; int16_t giver; };
static const QuestStory QUEST_STORY[2][QUEST_COUNT] = {
  { // Light: the Rebellion and the Jedi
    { S_QUEST_1, DEX_ASTRO_MK_II },   { S_QUEST_2, DEX_PALACE_PAGE },  { S_QUEST_3, DEX_REBEL_MAJOR },
    { S_QUEST_4, DEX_PORG },          { S_QUEST_5, DEX_DEWBACK },      { S_QUEST_6, DEX_GONK_DROID },
    { S_QUEST_7, DEX_TAUNTAUN },      { S_QUEST_8, DEX_LOTH_CAT },     { S_QUEST_9, DEX_PROTO_MK_II },
    { S_QUEST_10, DEX_PORGLET },      { S_QUEST_11, DEX_JEDI_MASTER }, { S_QUEST_12, DEX_YOUNGLING },
  },
  { // Dark: the Empire and the Sith
    { S_QD_1, DEX_PROBE_MK_II },      { S_QD_2, DEX_IMP_OFFICER },     { S_QD_3, DEX_HUNTER_MK_II },
    { S_QD_4, DEX_PALACE_SPY },       { S_QD_5, DEX_BOARWOLF },        { S_QD_6, DEX_INFILTRATOR },
    { S_QD_7, DEX_SECURITY_OFC },     { S_QD_8, DEX_AMBASSADOR },      { S_QD_9, DEX_BATTLE_MK_II },
    { S_QD_10, DEX_MYNOCK },          { S_QD_11, DEX_SITH_LORD },      { S_QD_12, DEX_CADET },
  },
};
static inline const QuestStory &questStory(uint8_t q, uint8_t side) {
  return QUEST_STORY[side == SIDE_DARK ? 1 : 0][q % QUEST_COUNT];
}

// one pair per QuestKind, in its order; the kinds that are also missions share their words
static const SideText QUEST_STEP_TEXT[QK_COUNT] = {
  { S_QK_PARK, S_QKD_PARK },       { S_QK_BEACH, S_QKD_BEACH },     { S_QK_READ, S_QKD_READ },
  { S_QK_FISH, S_QKD_FISH },       { S_QK_COOK, S_QKD_COOK },       { S_QK_MEAL, S_QKD_MEAL },
  { S_QK_ADV, S_QKD_ADV },         { S_QK_CENTER, S_QKD_CENTER },   { S_QK_BATH, S_QKD_BATH },
  { S_QK_SONG, S_QKD_SONG },       { S_QK_GAME, S_QKD_GAME },       { S_QK_STUDY, S_QKD_STUDY },
  { S_MIS_GARDEN, S_MISD_GARDEN }, { S_QK_CHORE, S_QKD_CHORE },     { S_MIS_NAP, S_MISD_NAP },
  { S_MIS_TEETH, S_MISD_TEETH },   { S_MIS_QUIZ, S_MISD_QUIZ },     { S_MIS_CAPSULE, S_MISD_CAPSULE },
  { S_QK_SHOP, S_QKD_SHOP },       { S_QK_TICKETS, S_QKD_TICKETS }, { S_QK_STEPS, S_QKD_STEPS },
  { S_MIS_FEED_FAV, S_MISD_FEED_FAV },
};
static inline StrId questStepTextFor(uint8_t kind, uint8_t side) { return sideText(QUEST_STEP_TEXT[kind % QK_COUNT], side); }

// ---- places whose name depends on the side
static inline StrId schoolName(uint8_t side) { return side == SIDE_DARK ? S_PLACE_SCHOOL_DARK : S_PLACE_SCHOOL; }
static inline StrId birthdayToast(uint8_t side) { return side == SIDE_DARK ? S_HAPPY_BIRTHDAY_DARK : S_HAPPY_BIRTHDAY; }
