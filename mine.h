#pragma once
#include <stdint.h>

// Kessel (the old Mine, map page 3): tap the rock until it breaks. Strong miners break it in
// fewer taps. A dig costs energy and there are a few a day. The loot: credits, a ration,
// spare parts for the droid bag, kyber shards (SHARDS_PER_STONE make a kyber crystal, kept to
// CRYSTAL_MAX) and, rarely, an ancient egg (ML_FOSSIL keeps the engine's old name).
// The idea follows Mu-Muu/TamaPoke (MIT, see CREDITS.md); the rules, the numbers and the art are ours.
//
// Pure logic with host tests (mine_test.cpp). The ancient-egg species come from dex.h
// (ANCIENT_EGG_DEX, generated from sw_data.py), never a second copy of them here.
#include "dex.h"

#define MINE_DIGS_PER_DAY 5
#define MINE_ENERGY_COST 10
#define MINE_MIN_ENERGY 10          // too tired below this
#define SHARDS_PER_STONE 10
#define CRYSTAL_MAX 3            // crystals that can be kept

// diggers: tech (drills), blade, thermal and beast break rock fastest
static inline uint8_t mineTapsFor(uint8_t type1, uint8_t type2, uint16_t atk) {
  auto rank = [](uint8_t t) -> int {
    if (t == T_TECH || t == T_BLADE || t == T_THERMAL || t == T_BEAST) return 8;
    if (t == T_BLASTER || t == T_COLD) return 10;
    return 14;
  };
  int a = rank(type1), b = type2 == 255 ? 14 : rank(type2);
  int base = a < b ? a : b;
  base -= (int)(atk / 40);                                     // a strong arm saves taps
  if (base < 4) base = 4;
  return (uint8_t)base;
}

enum MineKind : uint8_t { ML_COINS = 0, ML_SHARD, ML_SNACK, ML_PART, ML_FOSSIL };

// roll 0..99
static inline MineKind mineLootKind(uint8_t roll) {
  if (roll < 3) return ML_FOSSIL;
  if (roll < 28) return ML_SHARD;
  if (roll < 73) return ML_COINS;
  if (roll < 88) return ML_PART;
  return ML_SNACK;
}

// 2..5 coins for a coin find
static inline uint8_t mineCoinsFor(uint8_t roll) { return (uint8_t)(2 + roll % 4); }

// the species an ancient egg from the Mine can hatch: the rare creature lines (dex.h)
#define FOSSIL_DEX ANCIENT_EGG_DEX
#define FOSSIL_COUNT ANCIENT_EGG_COUNT
static inline int16_t fossilPick(uint8_t roll) { return FOSSIL_DEX[roll % FOSSIL_COUNT]; }
static inline bool isFossilDex(int16_t d) {
  for (int i = 0; i < FOSSIL_COUNT; i++) if (FOSSIL_DEX[i] == d) return true;
  return false;
}

// A shard: SHARDS_PER_STONE of them make a stone. With the stones full the shards wait at one
// short of a stone, so the next free slot is not wasted.
struct ShardResult { uint8_t shards; uint8_t stones; bool stone; };
static inline ShardResult mineAddShard(uint8_t shards, uint8_t stones) {
  ShardResult r = { shards, stones, false };
  if (shards + 1 < SHARDS_PER_STONE) { r.shards = (uint8_t)(shards + 1); return r; }
  if (stones >= CRYSTAL_MAX) { r.shards = SHARDS_PER_STONE - 1; return r; }
  r.shards = 0;
  r.stones = (uint8_t)(stones + 1);
  r.stone = true;
  return r;
}

// digs left today: `day` is the day of the last count, `used` how many were done then
static inline uint8_t mineDigsLeft(uint32_t day, uint8_t used, uint32_t today) {
  if (day != today) return MINE_DIGS_PER_DAY;
  return used < MINE_DIGS_PER_DAY ? (uint8_t)(MINE_DIGS_PER_DAY - used) : 0;
}
