// Species with no art at all. They KEEP THEIR DEX NUMBERS -- removing one
// would renumber every species after it, and dex numbers are positional in
// saved data -- but they are kept out of the egg pool, since hatching one
// gives a creature that can only ever draw as a number.
//
// StarGotchi: tools/sprites_sw/build.py draws every species (a placeholder
// when there is no hand-made art yet), so this list is empty.
#pragma once

#define NO_ART_COUNT 0
static const int16_t NO_ART[NO_ART_COUNT ? NO_ART_COUNT : 1] = {
  0
};

static inline bool speciesHasArt(int16_t d) {
  for (int i = 0; i < NO_ART_COUNT; i++)
    if (NO_ART[i] == d) return false;
  return true;
}
