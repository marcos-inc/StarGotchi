# StarGotchi theme bible

The one place that says what everything in StarGotchi is called and what it is. Every
re-theming thread works from this page; if a name here and a name in the code disagree,
fix one of them, do not let them drift.

The plan this comes from is [`STARWARS-PLAN.md`](STARWARS-PLAN.md).

**Ground rules**

- Setting: the Star Wars **Expanded Universe** (Old Republic and KOTOR-era Sith, the
  Thrawn era, Mara Jade, Kyle Katarn, Mandalorians) alongside the films' planets.
- Personal, non-commercial fan project. **All art is original pixel art drawn in code.**
  Creatures and recruits are original designs *in the style of* the setting: a "Dewback" is
  our own lizard drawn in that spirit, never a traced or ripped sprite. Nothing is imported,
  nothing is AI-generated.
- **English only.** Every firmware string is plain ASCII: the bitmap font has nothing else.
- **Names are at most 12 ASCII characters** (the Databank and battle plates are sized for
  that). `tools/sw_data.py` `theme_check()` enforces it.
- **Named EU characters appear only as bosses.** Recruits are named by origin and rank
  (YOUNGLING, PADAWAN, TROOPER, SITH LORD...), so you never raise "Luke".
- Species and droid **models** use canon names (Dewback, Tauntaun, astromech, probe droid),
  because that is what they are; their art is still our own.
- Nothing the player sees says Pokemon, Poke or Pokedex. `tools/check_no_poke.py` greps for it
  and the test suite runs it. The only allowed mention is the credit to TamaPoke, the project
  StarGotchi was forked from.

## Where the data lives

`tools/sw_data.py` is the single source of truth for classes, affinities, the chart, sectors,
the roster, branches, abilities, learnsets and the first-boot starters. Everything else is
generated from it:

| Generated | By | What |
|---|---|---|
| `dex.h` | `tools/gen_dex.py` | classes, affinities + chart + colours, `DEX_TBL`, `DEX_<NAME>` constants, branch table, sectors, first-boot starters |
| `moves.h` | `tools/gen_moves.py` | abilities and learnsets |
| `trainers.h` | `tools/gen_ladders.py` | the boss ladders, per sector and side, from `tools/sw_ladders.py` |
| `insignia.h` | `tools/gen_insignia.py` | the insignia, 8 per sector per side |
| `tools/sdcard/mons/p*.bin`, `ps*.bin` | `tools/sprites_sw/build.py` | sprites, all 12 actions, normal and rare paint |
| `web/sprites-<sector>.pak` | `tools/sprites_sw/build.py --pack` | one pack per sector, plus `thumbs.bin` |
| the tables on this page | `tools/gen_theme_tables.py` | roster, branches, chart, abilities |

The C++ keeps the engine's old identifiers so the diff stayed surgical:
`REGION` = sector, `type`/`PkType`/`T_*` = affinity, `move`/`MOVE_TBL` = ability,
`shiny` = rare paint, `dex` = Databank number, `gym`/`trainer` = boss ladder.

**Append-only from v1.** Dex numbers, ability numbers, affinity order and sector order are
stored raw in saves (`stargotchi` NVS namespace, `SAVE_SCHEMA 1`). New companions and new
abilities go at the END. Never reorder, never insert.

## Classes

You raise one of three kinds of companion, each growing its own way:

| Class | Arrives as | Grows by | Stages |
|---|---|---|---|
| **Creature** | an **egg** | growing up with age | hatchling, juvenile, adult |
| **Droid** | a **parts crate** | being upgraded; at a fork, the **part fitted** decides the model | Mk I, Mk II, Mk III |
| **Recruit** | a **holo-transmission** | gaining experience; at a fork, **alignment** decides | Force: youngling, Padawan, Knight, Master. Military: cadet, trooper, officer |

## Sides and alignment

On first boot you pick a **side** (Light or Dark), then a **class**, then one of three starters.

Alignment is player-wide, from **-100 (Dark) to +100 (Light)**. Picking a side starts it at
+10 or -10 (`ALIGN_START`). Accessors are on `Pet`: `side()`, `alignment()`,
`setAlignment()` (clamped), `addAlignment()`, `alignedLight()`. Quest choices, how you treat
your companion and Patrol outcomes move it (thread 6). It decides recruit branches, unlocks
side-only gear, and gets a page on the player card.

### First-boot starters

<!-- BEGIN GENERATED: first-boot -->
| Side | Creature | Droid | Recruit |
|---|---|---|---|
| light | KAADU CHICK, TAUN CALF, LOTH-KIT | ASTRO MK I, PROBE MK I, MED MK I | YOUNGLING, CADET, FOUNDLING |
| dark | EMBERLING, TUK'ATA PUP, BOARWOLF PUP | BATTLE MK I, PROBE MK I, HUNTER MK I | SITH HOPEFUL, CADET, FOUNDLING |
<!-- END GENERATED: first-boot -->

## Affinities and the chart

Ten affinities replace the 18 types. Every affinity is strong against two others and resisted
by at least one, so no pick is dead weight. Toxic cannot hurt Tech at all: droids don't breathe.

<!-- BEGIN GENERATED: affinities -->
| Affinity | Colour | Strong against (2x) | Resisted by (1/2x) | No effect on |
|---|---|---|---|---|
| light | `#7cc8f8` | dark, toxic | light, tech | - |
| dark | `#c8303c` | light, beast | dark, tech | - |
| blaster | `#f0a030` | beast, cold | blade, tech | - |
| blade | `#a8b4c8` | blaster, tech | blade, cold | - |
| tech | `#3ca898` | blaster, cold | ion, thermal | - |
| ion | `#8878f0` | blaster, tech | ion, beast | - |
| beast | `#a07444` | ion, toxic | blade, thermal | - |
| thermal | `#e85c30` | tech, beast, cold | thermal, toxic | - |
| cold | `#a8e0f4` | beast, thermal | tech, cold | - |
| toxic | `#7cc03c` | light, beast | toxic | tech |
<!-- END GENERATED: affinities -->

Status effects ride on the affinities: Thermal burns, Cold freezes, Toxic poisons and Ion
stuns (paralysis). Each is immune to its own effect.

## Sectors

Seven sectors replace the seven regions. Each has its own Databank page, its own sprite pack
and its own boss ladder per side.

| Sector | Home scene (placeholder until thread 5) | Final scene |
|---|---|---|
| Tatooine | beach | desert, twin suns, moisture vaporators |
| Naboo | meadow | plains and lake, domed palace |
| Hoth | snow | ice plains, echo base |
| Endor | forest | forest moon, ewok village |
| Mustafar | volcano | lava rivers, mining facility |
| Coruscant | mountain | city skyline, air traffic |
| Korriban | graveyard | Valley of the Dark Lords, Sith tombs |

## The roster

About 96 companions, roughly 13-17 per sector, in lines of 1-4 stages. Every sector has all three classes, and a starter for each. Every companion has a **rare paint**
variant (a palette swap, standing in for shiny).

<!-- BEGIN GENERATED: roster -->
**96 companions**: 37 creatures, 25 droids, 34 recruits.

#### Tatooine (14)

| # | Name | Class | Affinity | Rarity (base forms) | Stage | Grows from |
|---|---|---|---|---|---|---|
| 1 | DEWLET (starter) | creature | beast | common | 1 | - |
| 2 | DEWBACK | creature | beast/thermal | - | 2 | DEWLET |
| 3 | KRAYTLING | creature | beast | rare | 1 | - |
| 4 | SAND KRAYT | creature | beast/thermal | - | 2 | KRAYTLING |
| 5 | KRAYT DRAGON | creature | beast/thermal | - | 3 | SAND KRAYT |
| 6 | WOMP RAT | creature | beast/toxic | common | 1 | - |
| 7 | ASTRO MK I (starter) | droid | tech | common | 1 | - |
| 8 | ASTRO MK II | droid | tech/ion | - | 2 | ASTRO MK I |
| 9 | ASTRO JET | droid | tech/blaster | - | 3 | ASTRO MK II |
| 10 | ASTRO WELDER | droid | tech/thermal | - | 3 | ASTRO MK II |
| 11 | FOUNDLING (starter) | recruit | blaster | common | 1 | - |
| 12 | MANDALORIAN | recruit | blaster/blade | - | 2 | FOUNDLING |
| 13 | PROTECTOR | recruit | blaster/light | - | 3 | MANDALORIAN |
| 14 | DEATH WATCH | recruit | blaster/dark | - | 3 | MANDALORIAN |

#### Naboo (17)

| # | Name | Class | Affinity | Rarity (base forms) | Stage | Grows from |
|---|---|---|---|---|---|---|
| 15 | KAADU CHICK (starter) | creature | beast | common | 1 | - |
| 16 | KAADU | creature | beast/cold | - | 2 | KAADU CHICK |
| 17 | FAMBAA CALF | creature | beast/cold | common | 1 | - |
| 18 | FAMBAA | creature | beast/cold | - | 2 | FAMBAA CALF |
| 19 | OPEE FRY | creature | cold | rare | 1 | - |
| 20 | OPEE | creature | cold/beast | - | 2 | OPEE FRY |
| 21 | SEA KILLER | creature | cold/beast | - | 3 | OPEE |
| 22 | SHAAK | creature | beast | common | 1 | - |
| 23 | NUNA | creature | beast/toxic | common | 1 | - |
| 24 | PROTO MK I (starter) | droid | tech | common | 1 | - |
| 25 | PROTO MK II | droid | tech/light | - | 2 | PROTO MK I |
| 26 | AMBASSADOR | droid | tech/light | - | 3 | PROTO MK II |
| 27 | INFILTRATOR | droid | tech/dark | - | 3 | PROTO MK II |
| 28 | PALACE PAGE (starter) | recruit | blaster | common | 1 | - |
| 29 | SECURITY OFC | recruit | blaster/light | - | 2 | PALACE PAGE |
| 30 | ROYAL GUARD | recruit | blaster/light | - | 3 | SECURITY OFC |
| 31 | PALACE SPY | recruit | blaster/dark | - | 3 | SECURITY OFC |

#### Hoth (13)

| # | Name | Class | Affinity | Rarity (base forms) | Stage | Grows from |
|---|---|---|---|---|---|---|
| 32 | TAUN CALF (starter) | creature | beast/cold | common | 1 | - |
| 33 | TAUNTAUN | creature | beast/cold | - | 2 | TAUN CALF |
| 34 | WAMPA CUB | creature | cold | rare | 1 | - |
| 35 | WAMPA | creature | cold/beast | - | 2 | WAMPA CUB |
| 36 | WAMPA ALPHA | creature | cold/beast | - | 3 | WAMPA |
| 37 | PROBE MK I (starter) | droid | tech | common | 1 | - |
| 38 | PROBE MK II | droid | tech/blaster | - | 2 | PROBE MK I |
| 39 | VIPER PROBE | droid | tech/ion | - | 3 | PROBE MK II |
| 40 | SEEKER | droid | tech/blaster | - | 3 | PROBE MK II |
| 41 | CADET (starter) | recruit | blaster | common | 1 | - |
| 42 | TROOPER | recruit | blaster/cold | - | 2 | CADET |
| 43 | REBEL MAJOR | recruit | blaster/light | - | 3 | TROOPER |
| 44 | IMP OFFICER | recruit | blaster/dark | - | 3 | TROOPER |

#### Endor (13)

| # | Name | Class | Affinity | Rarity (base forms) | Stage | Grows from |
|---|---|---|---|---|---|---|
| 45 | BOARWOLF PUP (starter) | creature | beast | common | 1 | - |
| 46 | BOARWOLF | creature | beast/blade | - | 2 | BOARWOLF PUP |
| 47 | BLURRGLING | creature | beast | common | 1 | - |
| 48 | BLURRG | creature | beast/toxic | - | 2 | BLURRGLING |
| 49 | PORGLET | creature | beast | common | 1 | - |
| 50 | PORG | creature | beast/cold | - | 2 | PORGLET |
| 51 | PORG ELDER | creature | beast/light | - | 3 | PORG |
| 52 | GORAX | creature | beast/blade | legendary | 1 | - |
| 53 | GONK DROID (starter) | droid | tech/ion | common | 1 | - |
| 54 | SCOUT CADET (starter) | recruit | blaster | common | 1 | - |
| 55 | FOREST SCOUT | recruit | blaster/beast | - | 2 | SCOUT CADET |
| 56 | PATHFINDER | recruit | blaster/light | - | 3 | FOREST SCOUT |
| 57 | BIKER SCOUT | recruit | blaster/dark | - | 3 | FOREST SCOUT |

#### Mustafar (13)

| # | Name | Class | Affinity | Rarity (base forms) | Stage | Grows from |
|---|---|---|---|---|---|---|
| 58 | EMBERLING (starter) | creature | thermal | rare | 1 | - |
| 59 | CINDER WYRM | creature | thermal/beast | - | 2 | EMBERLING |
| 60 | MAGMA WYRM | creature | thermal/dark | - | 3 | CINDER WYRM |
| 61 | BATTLE MK I (starter) | droid | tech/blaster | common | 1 | - |
| 62 | BATTLE MK II | droid | tech/blaster | - | 2 | BATTLE MK I |
| 63 | DROIDEKA | droid | tech/ion | - | 3 | BATTLE MK II |
| 64 | MAGNAGUARD | droid | tech/blade | - | 3 | BATTLE MK II |
| 65 | FORCE WAIF (starter) | recruit | dark | rare | 1 | - |
| 66 | APPRENTICE | recruit | dark/blade | - | 2 | FORCE WAIF |
| 67 | DEFECTOR | recruit | light/blade | - | 3 | APPRENTICE |
| 68 | WANDERER | recruit | light/blade | - | 4 | DEFECTOR |
| 69 | INQUISITOR | recruit | dark/blade | - | 3 | APPRENTICE |
| 70 | GRAND INQUIS | recruit | dark/thermal | - | 4 | INQUISITOR |

#### Coruscant (13)

| # | Name | Class | Affinity | Rarity (base forms) | Stage | Grows from |
|---|---|---|---|---|---|---|
| 71 | LOTH-KIT (starter) | creature | beast | common | 1 | - |
| 72 | LOTH-CAT | creature | beast/light | - | 2 | LOTH-KIT |
| 73 | MYNOCK | creature | beast/ion | common | 1 | - |
| 74 | MED MK I (starter) | droid | tech | common | 1 | - |
| 75 | MED MK II | droid | tech/light | - | 2 | MED MK I |
| 76 | SURGEON | droid | tech/blade | - | 3 | MED MK II |
| 77 | BACTA UNIT | droid | tech/cold | - | 3 | MED MK II |
| 78 | YOUNGLING (starter) | recruit | light | common | 1 | - |
| 79 | PADAWAN | recruit | light/blade | - | 2 | YOUNGLING |
| 80 | JEDI KNIGHT | recruit | light/blade | - | 3 | PADAWAN |
| 81 | JEDI MASTER | recruit | light/blade | - | 4 | JEDI KNIGHT |
| 82 | FALLEN JEDI | recruit | dark/blade | - | 3 | PADAWAN |
| 83 | DARK JEDI | recruit | dark/blade | - | 4 | FALLEN JEDI |

#### Korriban (13)

| # | Name | Class | Affinity | Rarity (base forms) | Stage | Grows from |
|---|---|---|---|---|---|---|
| 84 | TUK'ATA PUP (starter) | creature | dark/beast | common | 1 | - |
| 85 | TUK'ATA | creature | dark/beast | - | 2 | TUK'ATA PUP |
| 86 | TERENTATEK | creature | dark/beast | legendary | 1 | - |
| 87 | HUNTER MK I (starter) | droid | tech/blaster | rare | 1 | - |
| 88 | HUNTER MK II | droid | tech/blaster | - | 2 | HUNTER MK I |
| 89 | ASSASSIN | droid | tech/dark | - | 3 | HUNTER MK II |
| 90 | BOUNTY DROID | droid | tech/blaster | - | 3 | HUNTER MK II |
| 91 | SITH HOPEFUL (starter) | recruit | dark | common | 1 | - |
| 92 | ACOLYTE | recruit | dark/blade | - | 2 | SITH HOPEFUL |
| 93 | REDEEMED | recruit | light/blade | - | 3 | ACOLYTE |
| 94 | GRAY JEDI | recruit | light/dark | - | 4 | REDEEMED |
| 95 | SITH WARRIOR | recruit | dark/blade | - | 3 | ACOLYTE |
| 96 | SITH LORD | recruit | dark/ion | - | 4 | SITH WARRIOR |
<!-- END GENERATED: roster -->

### Branches

Where one stage can become one of several, the branch table (`BRANCH_TBL` in `dex.h`)
decides. It replaces Eevee's special case and the Mega forms, which are gone.

<!-- BEGIN GENERATED: branches -->
| From | To | Decided by |
|---|---|---|
| ASTRO MK II | ASTRO JET | fitted part: thruster |
| ASTRO MK II | ASTRO WELDER | fitted part: arc welder |
| MANDALORIAN | PROTECTOR | light alignment |
| MANDALORIAN | DEATH WATCH | dark alignment |
| PROTO MK II | AMBASSADOR | fitted part: vocabulator |
| PROTO MK II | INFILTRATOR | fitted part: cloak module |
| SECURITY OFC | ROYAL GUARD | light alignment |
| SECURITY OFC | PALACE SPY | dark alignment |
| PROBE MK II | VIPER PROBE | fitted part: sensor array |
| PROBE MK II | SEEKER | fitted part: blaster turret |
| TROOPER | REBEL MAJOR | light alignment |
| TROOPER | IMP OFFICER | dark alignment |
| FOREST SCOUT | PATHFINDER | light alignment |
| FOREST SCOUT | BIKER SCOUT | dark alignment |
| BATTLE MK II | DROIDEKA | fitted part: shield generator |
| BATTLE MK II | MAGNAGUARD | fitted part: electrostaff |
| APPRENTICE | DEFECTOR | light alignment |
| APPRENTICE | INQUISITOR | dark alignment |
| MED MK II | SURGEON | fitted part: scalpel arm |
| MED MK II | BACTA UNIT | fitted part: bacta pump |
| PADAWAN | JEDI KNIGHT | light alignment |
| PADAWAN | FALLEN JEDI | dark alignment |
| HUNTER MK II | ASSASSIN | fitted part: stealth field |
| HUNTER MK II | BOUNTY DROID | fitted part: tracking fob |
| ACOLYTE | REDEEMED | light alignment |
| ACOLYTE | SITH WARRIOR | dark alignment |
<!-- END GENERATED: branches -->

A branch is only offered if its target's sector pack is installed and it has art, the same
rule Eevee had (`Pet::branchOptions()`), so nobody owns a companion that draws as a number.

## Abilities

Abilities replace moves. They are stored by number, so **new ones go at the end**, under the
`APPEND-ONLY BELOW HERE` marker in `sw_data.py`. Every companion learns its class's opening
attack (creature CLAW, droid RAM, recruit STRIKE) at level 1.

<!-- BEGIN GENERATED: abilities -->
| # | Ability | Affinity | Kind | Power | Accuracy | Note |
|---|---|---|---|---|---|---|
| 1 | STRIKE | blade | physical | 40 | 100 | a plain hit |
| 2 | QUICK JAB | blade | physical | 40 | 100 | always first |
| 3 | VIBROBLADE | blade | physical | 60 | 100 | a humming knife |
| 4 | SABER SLASH | blade | physical | 80 | 100 | lightsaber cut |
| 5 | SABER THROW | blade | physical | 90 | 90 | thrown and recalled |
| 6 | WILD SWING | blade | physical | 120 | 100 | hurts the user too |
| 7 | SABER GUARD | blade | status | - | never misses | raises defence |
| 8 | FORCE PUSH | light | ranged | 40 | 100 | a shove of the Force |
| 9 | FORCE WAVE | light | ranged | 70 | 100 |  |
| 10 | FORCE BURST | light | ranged | 90 | 100 |  |
| 11 | FORCE LIGHT | light | ranged | 110 | 85 |  |
| 12 | MIND TRICK | light | ranged | 50 | 100 | may confuse |
| 13 | FORCE HEAL | light | status | - | never misses |  |
| 14 | MEDITATE | light | status | - | never misses |  |
| 15 | FORCE GRIP | dark | ranged | 40 | 100 |  |
| 16 | FORCE CHOKE | dark | ranged | 70 | 100 |  |
| 17 | DRAIN LIFE | dark | ranged | 60 | 100 |  |
| 18 | LIGHTNING | dark | ranged | 90 | 100 |  |
| 19 | FORCE STORM | dark | ranged | 150 | 90 |  |
| 20 | FORCE FEAR | dark | status | - | 100 |  |
| 21 | FORCE RAGE | dark | status | - | never misses |  |
| 22 | BLASTER SHOT | blaster | ranged | 40 | 100 |  |
| 23 | STUN BOLT | blaster | ranged | 40 | 100 |  |
| 24 | RAPID FIRE | blaster | physical | 18 | 90 |  |
| 25 | SNIPER SHOT | blaster | ranged | 70 | never misses |  |
| 26 | HEAVY BLAST | blaster | ranged | 90 | 100 |  |
| 27 | ROCKET | blaster | physical | 110 | 85 |  |
| 28 | TURBOLASER | blaster | ranged | 150 | 90 |  |
| 29 | TAKE AIM | blaster | status | - | never misses |  |
| 30 | RAM | tech | physical | 40 | 100 |  |
| 31 | CABLE LASH | tech | physical | 50 | 100 |  |
| 32 | ARC WELDER | tech | ranged | 65 | 100 |  |
| 33 | SONIC PULSE | tech | ranged | - | 100 |  |
| 34 | MASS DRIVER | tech | physical | 100 | 90 |  |
| 35 | OIL SLICK | tech | status | - | 100 |  |
| 36 | SLICE | tech | status | - | 100 |  |
| 37 | SHIELD UP | tech | status | - | never misses |  |
| 38 | OVERCHARGE | tech | status | - | never misses |  |
| 39 | REPAIR | tech | status | - | never misses |  |
| 40 | ION ZAP | ion | ranged | 40 | 100 |  |
| 41 | SHOCK PROD | ion | physical | 35 | 100 |  |
| 42 | ION PULSE | ion | ranged | 65 | 100 |  |
| 43 | ION BLAST | ion | ranged | 90 | 100 |  |
| 44 | ION CANNON | ion | ranged | 110 | 70 |  |
| 45 | EMP | ion | status | - | 100 |  |
| 46 | CLAW | beast | physical | 40 | 100 |  |
| 47 | BITE | beast | physical | 60 | 100 |  |
| 48 | PECK FLURRY | beast | physical | 15 | 85 |  |
| 49 | TAIL SWEEP | beast | physical | 65 | 100 |  |
| 50 | MAUL | beast | physical | 85 | 100 |  |
| 51 | BURROW | beast | physical | 80 | 100 |  |
| 52 | STAMPEDE | beast | physical | 120 | 100 |  |
| 53 | ROAR | beast | status | - | 100 |  |
| 54 | HOWL | beast | status | - | never misses |  |
| 55 | LICK WOUNDS | beast | status | - | never misses |  |
| 56 | EMBERS | thermal | ranged | 40 | 100 |  |
| 57 | LAVA SPIT | thermal | ranged | 60 | 100 |  |
| 58 | FLAMETHROWER | thermal | ranged | 90 | 100 |  |
| 59 | MAGMA SLAM | thermal | physical | 80 | 100 |  |
| 60 | THERMAL DET | thermal | ranged | 110 | 85 |  |
| 61 | FROST BITE | cold | physical | 40 | 100 |  |
| 62 | ICE SHARD | cold | physical | 40 | 100 |  |
| 63 | SNOW SPRAY | cold | ranged | 65 | 100 |  |
| 64 | CARBONITE | cold | ranged | 90 | 100 |  |
| 65 | BLIZZARD | cold | ranged | 110 | 70 |  |
| 66 | CHILL | cold | status | - | 100 |  |
| 67 | SPIT | toxic | ranged | 40 | 100 |  |
| 68 | STINGER | toxic | physical | 15 | 100 |  |
| 69 | GAS CLOUD | toxic | ranged | 65 | 100 |  |
| 70 | ACID SPRAY | toxic | ranged | 90 | 100 |  |
| 71 | NERVE TOXIN | toxic | physical | 80 | 90 |  |
| 72 | STRUGGLE | blade | physical | 50 | never misses |  |
<!-- END GENERATED: abilities -->

## Bosses

A ladder per sector, **different for each side**: 8 rungs, an elite four, then the sector boss.
The Light side fights Imperial, Sith and criminal bosses; the Dark side fights Jedi, Rebel and
Republic heroes. Your side is picked at first boot and fixed for the save, so the ladder you see
is always your side's, and the insignia stored per sector always mean that ladder.

The named characters below are the **lieutenant** (the last elite) and the **sector boss** of each
ladder, about 30 portraits in all.

| Sector | Light side fights: lieutenant | Light side fights: boss | Dark side fights: lieutenant | Dark side fights: boss |
|---|---|---|---|---|
| Tatooine | Dengar | Boba Fett | Jan Ors | Kyle Katarn |
| Naboo | Asajj Ventress | Darth Maul | Jacen Solo | Jaina Solo |
| Hoth | General Veers | Darth Vader | Corran Horn | Wedge Antilles |
| Endor | Captain Pellaeon | Grand Admiral Thrawn | Kyp Durron | Luke Skywalker |
| Mustafar | Jerec | Darth Sion | Jolee Bindo | Bastila Shan |
| Coruscant | Ysanne Isard | Emperor Palpatine | Mara Jade | Leia Organa Solo |
| Korriban | Uthar Wynn | Darth Malak | Kreia | Revan |

Boss names on the panel are 12 characters at most: THRAWN, DARTH MALAK, KYLE KATARN, MARA JADE,
PALPATINE, LEIA ORGANA.

Panel names are what `portraits.h` finds a portrait by: BOBA FETT, DENGAR, KYLE KATARN, JAN ORS,
DARTH MAUL, VENTRESS, JACEN SOLO, JAINA SOLO, DARTH VADER, VEERS, WEDGE, CORRAN HORN, THRAWN,
PELLAEON, LUKE, KYP DURRON, DARTH SION, JEREC, JOLEE BINDO, BASTILA, PALPATINE, YSANNE ISARD,
LEIA ORGANA, MARA JADE, DARTH MALAK, UTHAR WYNN, REVAN, KREIA.

Mara Jade is only on the Dark ladder (the New Republic Mara). The Light side meets the Emperor's
Hand as a **title**, EMPEROR HAND, Coruscant's second elite, never by her name.

### How a ladder is built

The ladders are hand-authored in `tools/sw_ladders.py`: for every row a name (a **title** for the
8 rungs and the first three elites, the named character for the lieutenant and the boss), an
**avatar** for titled opponents (`AVATARS[].name`; a named boss draws its own portrait from
`portraits.h` and falls back to the avatar), a **specialty affinity**, and an optional
**signature** squad. `tools/gen_ladders.py` fills the rest and writes `trainers.h`
(`LADDERS[side][sector]`; the firmware reads it only through `TRAINER_SETS`, which picks the
player's side). The rules it and `roster_test` enforce:

- **Levels**: rungs 12, 18, 24, 30, 36, 41, 46, 50; elites 54-60; the boss 63, the curve the engine
  was balanced on. Squads grow from 2 to 6, two levels apart, the ace last. The same in every
  sector: sectors are parallel, only a missing sprite pack locks one.
- **No form below its grow level**, branches included: no level 12 KRAYT DRAGON, no level 20
  JEDI MASTER.
- **At least half of every squad has the specialty.**
- **Camps** (`CAMP` in `sw_ladders.py`): villains (Imperial, Sith, criminal and Separatist
  companions) serve only Light-side ladders, heroes (Jedi, Rebel, Republic, the good droids)
  only Dark-side ones; beasts and the shared early forms serve both.
- **No placeholder lead**: the companion a fight opens on must have its own drawn sprite once its
  class's art has landed (`gen_ladders.py --check`, run by `tools/emu/tests/run.sh`).
- Easy and hard are the same ladder: hard caps your squad to the boss's size and level, gives the
  opponents perfect IVs and turns on the smart AI.

### Insignia

One per rung, 8 per sector, a set per side: 112 in all, drawn by `tools/gen_insignia.py` into
`insignia.h` (`--sheet out.png` draws the contact sheet). The **frame** is the rung (circle,
shield, hexagon, diamond, octagon, kite, pentagon, star), the **metal** the sector, the **enamel
and emblem** the rung's specialty (a radiant, an eclipse, a bolt, a saber, a gear, a fork of
lightning, claw rakes, a flame, a snowflake, a drip). **Light insignia are winged medals, Dark
ones toothed plaques**: generic heraldry of our own, not the Rebel or Imperial emblems. 32 px
for the player card, 48 px for the win screen, 4 bits a pixel. The elite four and the boss give
no insignia.

### Every ladder

<!-- BEGIN GENERATED: ladders -->
#### Tatooine

| # | Light side fights | Squad | Dark side fights | Squad |
|---|---|---|---|---|
| 1 | SAND RAIDER (beast) | WOMP RAT 10, DEWLET 12 | FARMHAND (beast) | WOMP RAT 10, DEWLET 12 |
| 2 | SWOOP GANGER (blaster) | WOMP RAT 16, MANDALORIAN 18 | DESERT GUIDE (blaster) | WOMP RAT 16, MANDALORIAN 18 |
| 3 | JAWA BOSS (tech) | DEWBACK 20, PROBE MK II 22, BATTLE MK II 24 | MECHANIC (tech) | DEWBACK 20, ASTRO MK II 22, ASTRO MK I 24 |
| 4 | HUTT THUG (toxic) | DEWBACK 26, BLURRG 28, WOMP RAT 30 | SMUGGLER (blaster) | DEWBACK 26, FOREST SCOUT 28, MANDALORIAN 30 |
| 5 | SANDTROOPER (blaster) | DEWBACK 32, MANDALORIAN 34, DEATH WATCH 36 | PODRACER (ion) | DEWBACK 32, ASTRO MK II 34, MYNOCK 36 |
| 6 | SLAVER (thermal) | MANDALORIAN 35, DEATH WATCH 37, SAND KRAYT 39, DEWBACK 41 | REBEL AGENT (beast) | DEWBACK 35, PROTECTOR 37, SAND KRAYT 39, KRAYT DRAGON 41 |
| 7 | PIRATE ACE (ion) | KRAYT DRAGON 40, DEATH WATCH 42, GONK DROID 44, DROIDEKA 46 | OLD HERMIT (light) | KRAYT DRAGON 40, ASTRO WELDER 42, REBEL MAJOR 44, PROTECTOR 46 |
| 8 | MAJORDOMO (dark) | WOMP RAT 42, DEWBACK 44, IMP OFFICER 46, GRAND INQUIS 48, DEATH WATCH 50 | MANDO VET (blaster) | KRAYT DRAGON 42, ASTRO WELDER 44, PATHFINDER 46, ASTRO JET 48, PROTECTOR 50 |
| E1 | HUTT CAPTAIN (beast) | SEA KILLER 46, DEATH WATCH 48, DEWBACK 50, WOMP RAT 52, KRAYT DRAGON 54 | RIDGE RANGER (thermal) | PROTECTOR 46, ASTRO JET 48, ASTRO WELDER 50, DEWBACK 52, KRAYT DRAGON 54 |
| E2 | HUNTER CHIEF (tech) | KRAYT DRAGON 48, DEATH WATCH 50, VIPER PROBE 52, DROIDEKA 54, BOUNTY DROID 56 | ASTRO TECH (tech) | KRAYT DRAGON 48, PROTECTOR 50, SURGEON 52, ASTRO WELDER 54, ASTRO JET 56 |
| E3 | SLAVE LORD (thermal) | DEATH WATCH 50, WOMP RAT 52, GRAND INQUIS 54, DEWBACK 56, KRAYT DRAGON 58 | REBEL SNIPER (blaster) | KRAYT DRAGON 50, ASTRO WELDER 52, PATHFINDER 54, ASTRO JET 56, PROTECTOR 58 |
| LT | DENGAR (blaster) | WOMP RAT 52, DEWBACK 54, SEEKER 56, BOUNTY DROID 58, DEATH WATCH 60 | JAN ORS (blaster) | KRAYT DRAGON 52, ASTRO WELDER 54, PROTECTOR 56, ASTRO JET 58, REBEL MAJOR 60 |
| BOSS | BOBA FETT (blaster) | DEATH WATCH 53, SEEKER 55, KRAYT DRAGON 57, ASSASSIN 59, BOUNTY DROID 61, DEATH WATCH 63 | KYLE KATARN (light) | JEDI MASTER 53, REBEL MAJOR 55, KRAYT DRAGON 57, ASTRO JET 59, PROTECTOR 61, JEDI KNIGHT 63 |

#### Naboo

| # | Light side fights | Squad | Dark side fights | Squad |
|---|---|---|---|---|
| 1 | TRADE GUARD (tech) | SHAAK 10, BATTLE MK I 12 | PALACE PAGE (blaster) | SHAAK 10, PALACE PAGE 12 |
| 2 | BLOCKADER (blaster) | KAADU 16, SECURITY OFC 18 | GUNGAN SCOUT (beast) | SHAAK 16, KAADU 18 |
| 3 | POACHER (beast) | KAADU 20, NUNA 22, SHAAK 24 | HANDMAIDEN (blaster) | KAADU 20, FOREST SCOUT 22, SECURITY OFC 24 |
| 4 | DROID PILOT (tech) | FAMBAA 26, PROBE MK II 28, PROTO MK II 30 | LAKE WARDEN (cold) | KAADU 26, FAMBAA 28, OPEE 30 |
| 5 | VICEROY AIDE (cold) | KAADU 32, OPEE 34, FAMBAA 36 | ROYAL PILOT (tech) | FAMBAA 32, PROTO MK II 34, AMBASSADOR 36 |
| 6 | TANK COMMAND (blaster) | KAADU 35, FAMBAA 37, BIKER SCOUT 39, PALACE SPY 41 | GUNGAN GUARD (beast) | KAADU 35, ROYAL GUARD 37, SHAAK 39, FAMBAA 41 |
| 7 | PALACE MOLE (dark) | SEA KILLER 40, FAMBAA 42, INFILTRATOR 44, PALACE SPY 46 | DIPLOMAT (light) | SEA KILLER 40, FAMBAA 42, ROYAL GUARD 44, AMBASSADOR 46 |
| 8 | NIGHTSISTER (dark) | SEA KILLER 42, FAMBAA 44, BIKER SCOUT 46, INFILTRATOR 48, PALACE SPY 50 | JEDI ENVOY (light) | SEA KILLER 42, FAMBAA 44, PORG ELDER 46, AMBASSADOR 48, ROYAL GUARD 50 |
| E1 | DROID GENL (tech) | SEA KILLER 46, PALACE SPY 48, ASSASSIN 50, INFILTRATOR 52, DROIDEKA 54 | PALACE CAPT (blaster) | SEA KILLER 46, AMBASSADOR 48, ASTRO JET 50, PROTECTOR 52, ROYAL GUARD 54 |
| E2 | SEA HUNTER (cold) | INFILTRATOR 48, PALACE SPY 50, KAADU 52, FAMBAA 54, SEA KILLER 56 | GUNGAN GENL (cold) | AMBASSADOR 48, ROYAL GUARD 50, KAADU 52, FAMBAA 54, SEA KILLER 56 |
| E3 | SITH ADEPT (blade) | SEA KILLER 50, INFILTRATOR 52, MAGNAGUARD 54, GORAX 56, DARK JEDI 58 | JEDI SAGE (light) | SEA KILLER 50, FAMBAA 52, GRAY JEDI 54, ROYAL GUARD 56, AMBASSADOR 58 |
| LT | VENTRESS (blade) | SEA KILLER 52, GORAX 54, PALACE SPY 56, MAGNAGUARD 58, DARK JEDI 60 | JACEN SOLO (beast) | AMBASSADOR 52, SHAAK 54, FAMBAA 56, SEA KILLER 58, JEDI KNIGHT 60 |
| BOSS | DARTH MAUL (blade) | DARK JEDI 53, SEA KILLER 55, INFILTRATOR 57, DROIDEKA 59, MAGNAGUARD 61, SITH WARRIOR 63 | JAINA SOLO (light) | ASTRO JET 53, JEDI KNIGHT 55, SEA KILLER 57, AMBASSADOR 59, ROYAL GUARD 61, JEDI MASTER 63 |

#### Hoth

| # | Light side fights | Squad | Dark side fights | Squad |
|---|---|---|---|---|
| 1 | SNOWTROOPER (cold) | TAUN CALF 10, CADET 12 | ECHO RECRUIT (blaster) | TAUN CALF 10, CADET 12 |
| 2 | PROBE TECH (tech) | TAUN CALF 16, PROBE MK I 18 | TAUN RIDER (beast) | TAUN CALF 16, TAUNTAUN 18 |
| 3 | AT GUNNER (blaster) | TAUNTAUN 20, TROOPER 22, PROBE MK II 24 | DECK CHIEF (tech) | TAUNTAUN 20, ASTRO MK II 22, ASTRO MK I 24 |
| 4 | ICE HUNTER (cold) | TROOPER 26, TAUNTAUN 28, WAMPA 30 | SNOW RANGER (cold) | WAMPA 26, TAUNTAUN 28, TROOPER 30 |
| 5 | WALKER PILOT (ion) | TAUNTAUN 32, GONK DROID 34, VIPER PROBE 36 | ION GUNNER (ion) | TAUNTAUN 32, ASTRO MK II 34, MYNOCK 36 |
| 6 | BLIZZARD SGT (blaster) | WAMPA 35, TAUNTAUN 37, SEEKER 39, IMP OFFICER 41 | ECHO MEDIC (tech) | TROOPER 35, TAUNTAUN 37, ASTRO WELDER 39, MED MK II 41 |
| 7 | FLEET ENSIGN (tech) | IMP OFFICER 40, WAMPA ALPHA 42, SEEKER 44, VIPER PROBE 46 | ROGUE PILOT (blaster) | WAMPA ALPHA 40, TAUNTAUN 42, PATHFINDER 44, REBEL MAJOR 46 |
| 8 | DEATH SQUAD (cold) | SEEKER 42, IMP OFFICER 44, KAADU 46, WAMPA ALPHA 48, TAUNTAUN 50 | SHIELD CHIEF (cold) | SEA KILLER 42, REBEL MAJOR 44, FAMBAA 46, WAMPA ALPHA 48, TAUNTAUN 50 |
| E1 | WALKER CAPT (blaster) | VIPER PROBE 46, WAMPA ALPHA 48, BIKER SCOUT 50, IMP OFFICER 52, SEEKER 54 | ECHO GENERAL (blaster) | WAMPA ALPHA 46, TAUNTAUN 48, ASTRO JET 50, ROYAL GUARD 52, REBEL MAJOR 54 |
| E2 | PROBE MASTER (ion) | IMP OFFICER 48, WAMPA ALPHA 50, GONK DROID 52, SITH LORD 54, VIPER PROBE 56 | ROGUE ACE (tech) | TAUNTAUN 48, WAMPA ALPHA 50, SURGEON 52, AMBASSADOR 54, ASTRO JET 56 |
| E3 | VADER GUARD (dark) | VIPER PROBE 50, WAMPA ALPHA 52, SITH LORD 54, TERENTATEK 56, IMP OFFICER 58 | JEDI SCOUT (light) | WAMPA ALPHA 50, TAUNTAUN 52, AMBASSADOR 54, WANDERER 56, REBEL MAJOR 58 |
| LT | VEERS (blaster) | TAUNTAUN 52, PALACE SPY 54, WAMPA ALPHA 56, SEEKER 58, IMP OFFICER 60 | CORRAN HORN (blaster) | TAUNTAUN 52, PROTECTOR 54, REBEL MAJOR 56, ASTRO JET 58, JEDI KNIGHT 60 |
| BOSS | DARTH VADER (dark) | DARK JEDI 53, SEEKER 55, WAMPA ALPHA 57, VIPER PROBE 59, IMP OFFICER 61, SITH LORD 63 | WEDGE (blaster) | ASTRO WELDER 53, REBEL MAJOR 55, BACTA UNIT 57, WAMPA ALPHA 59, ASTRO JET 61, REBEL MAJOR 63 |

#### Endor

| # | Light side fights | Squad | Dark side fights | Squad |
|---|---|---|---|---|
| 1 | BIKE SCOUT (blaster) | GONK DROID 10, SCOUT CADET 12 | EWOK HUNTER (beast) | GONK DROID 10, PORGLET 12 |
| 2 | BUNKER GUARD (tech) | PORG 16, GONK DROID 18 | EWOK SCOUT (blaster) | GONK DROID 16, SCOUT CADET 18 |
| 3 | BEAST TAMER (beast) | BOARWOLF 20, PORG 22, BLURRG 24 | GLIDER ACE (beast) | BOARWOLF 20, BLURRG 22, PORG 24 |
| 4 | MARAUDER (blade) | BLURRG 26, APPRENTICE 28, BOARWOLF 30 | STRIKE TEAM (blaster) | BOARWOLF 26, MANDALORIAN 28, FOREST SCOUT 30 |
| 5 | PATROL SGT (blaster) | BOARWOLF 32, FOREST SCOUT 34, BIKER SCOUT 36 | EWOK SHAMAN (light) | BOARWOLF 32, DEFECTOR 34, PORG ELDER 36 |
| 6 | SWAMP WITCH (toxic) | GONK DROID 35, BOARWOLF 37, NUNA 39, BLURRG 41 | FOREST ELDER (beast) | FOREST SCOUT 35, BOARWOLF 37, BLURRG 39, PORG ELDER 41 |
| 7 | GARRISON LT (ion) | BIKER SCOUT 40, BOARWOLF 42, MYNOCK 44, GONK DROID 46 | SABOTEUR (tech) | PORG ELDER 40, PATHFINDER 42, ASTRO WELDER 44, GONK DROID 46 |
| 8 | MOON WARDEN (tech) | BIKER SCOUT 42, BOARWOLF 44, VIPER PROBE 46, DROIDEKA 48, GONK DROID 50 | EWOK CHIEF (blade) | PORG ELDER 42, PATHFINDER 44, JEDI KNIGHT 46, WANDERER 48, BOARWOLF 50 |
| E1 | FLEET CAPT (blaster) | BOARWOLF 46, BLURRG 48, BOUNTY DROID 50, BIKER SCOUT 52, IMP OFFICER 54 | STRIKE LEAD (blaster) | PORG ELDER 46, BOARWOLF 48, ASTRO JET 50, ROYAL GUARD 52, PATHFINDER 54 |
| E2 | NOGHRI (blade) | BIKER SCOUT 48, DARK JEDI 50, BOARWOLF 52, GORAX 54, ASSASSIN 56 | TREE WARDEN (beast) | GONK DROID 48, BOARWOLF 50, BLURRG 52, PORG ELDER 54, GORAX 56 |
| E3 | ISD CAPTAIN (ion) | GORAX 50, BIKER SCOUT 52, MYNOCK 54, SITH LORD 56, GONK DROID 58 | JEDI HEALER (light) | GORAX 50, BOARWOLF 52, GRAY JEDI 54, PATHFINDER 56, PORG ELDER 58 |
| LT | PELLAEON (tech) | GORAX 52, GONK DROID 54, DROIDEKA 56, SEEKER 58, IMP OFFICER 60 | KYP DURRON (light) | BOARWOLF 52, PORG ELDER 54, GORAX 56, PATHFINDER 58, JEDI KNIGHT 60 |
| BOSS | THRAWN (blaster) | ASSASSIN 53, BIKER SCOUT 55, GORAX 57, SEEKER 59, VIPER PROBE 61, IMP OFFICER 63 | LUKE (light) | JEDI KNIGHT 53, GORAX 55, PATHFINDER 57, PORG ELDER 59, ASTRO JET 61, JEDI MASTER 63 |

#### Mustafar

| # | Light side fights | Squad | Dark side fights | Squad |
|---|---|---|---|---|
| 1 | LAVA MINER (thermal) | BATTLE MK I 10, EMBERLING 12 | LAVA RUNNER (thermal) | FORCE WAIF 10, EMBERLING 12 |
| 2 | DROIDSMITH (tech) | EMBERLING 16, BATTLE MK I 18 | RESCUE PILOT (tech) | FORCE WAIF 16, ASTRO MK II 18 |
| 3 | INQUISITOR (dark) | CINDER WYRM 20, ACOLYTE 22, APPRENTICE 24 | ESCAPED WAIF (light) | CINDER WYRM 20, SECURITY OFC 22, MED MK II 24 |
| 4 | FORGE BOSS (thermal) | APPRENTICE 26, DEWBACK 28, CINDER WYRM 30 | FIRE WARDEN (thermal) | FORCE WAIF 26, DEWBACK 28, CINDER WYRM 30 |
| 5 | PURGE SGT (blaster) | INQUISITOR 32, BATTLE MK II 34, IMP OFFICER 36 | REPAIR CHIEF (tech) | DEFECTOR 32, ASTRO MK II 34, ASTRO WELDER 36 |
| 6 | SITH ACOLYTE (dark) | BATTLE MK II 35, MAGNAGUARD 37, INQUISITOR 39, MAGMA WYRM 41 | JEDI SEEKER (light) | FORCE WAIF 35, CINDER WYRM 37, PROTECTOR 39, DEFECTOR 41 |
| 7 | DARK ADEPT (blade) | DROIDEKA 40, MAGMA WYRM 42, MAGNAGUARD 44, INQUISITOR 46 | CINDER TAMER (beast) | DEFECTOR 40, FORCE WAIF 42, PORG ELDER 44, CINDER WYRM 46 |
| 8 | MINING BARON (thermal) | INQUISITOR 42, MAGNAGUARD 44, DEWBACK 46, GRAND INQUIS 48, MAGMA WYRM 50 | JEDI GUARD (blade) | FORCE WAIF 42, CINDER WYRM 44, DEFECTOR 46, JEDI MASTER 48, WANDERER 50 |
| E1 | GRAND INQUIS (dark) | DROIDEKA 46, MAGNAGUARD 48, SITH LORD 50, MAGMA WYRM 52, GRAND INQUIS 54 | BATTLEMASTER (blade) | DEFECTOR 46, FORCE WAIF 48, SURGEON 50, WANDERER 52, JEDI KNIGHT 54 |
| E2 | DROID WARDEN (tech) | MAGMA WYRM 48, GRAND INQUIS 50, ASSASSIN 52, DROIDEKA 54, MAGNAGUARD 56 | WANDERER (light) | FORCE WAIF 48, CINDER WYRM 50, ROYAL GUARD 52, JEDI MASTER 54, WANDERER 56 |
| E3 | MARAUDER (blade) | GRAND INQUIS 50, DROIDEKA 52, DARK JEDI 54, GORAX 56, MAGNAGUARD 58 | WATCHMAN (light) | CINDER WYRM 50, FORCE WAIF 52, ROYAL GUARD 54, JEDI MASTER 56, WANDERER 58 |
| LT | JEREC (dark) | MAGNAGUARD 52, DROIDEKA 54, MAGMA WYRM 56, DARK JEDI 58, GRAND INQUIS 60 | JOLEE BINDO (light) | FORCE WAIF 52, CINDER WYRM 54, ROYAL GUARD 56, WANDERER 58, JEDI MASTER 60 |
| BOSS | DARTH SION (dark) | MAGNAGUARD 53, DARK JEDI 55, DROIDEKA 57, MAGMA WYRM 59, GRAND INQUIS 61, SITH LORD 63 | BASTILA (light) | GRAY JEDI 53, JEDI KNIGHT 55, CINDER WYRM 57, ASTRO WELDER 59, WANDERER 61, JEDI MASTER 63 |

#### Coruscant

| # | Light side fights | Squad | Dark side fights | Squad |
|---|---|---|---|---|
| 1 | SHOCKTROOPER (blaster) | MYNOCK 10, FOUNDLING 12 | TEMPLE GUARD (light) | MYNOCK 10, YOUNGLING 12 |
| 2 | UNDERWORLDER (beast) | LOTH-KIT 16, MYNOCK 18 | LOTH TAMER (beast) | LOTH-CAT 16, LOTH-KIT 18 |
| 3 | SPY MAKER (tech) | MYNOCK 20, PROBE MK II 22, BATTLE MK II 24 | SENATE GUARD (blaster) | LOTH-CAT 20, MANDALORIAN 22, FOREST SCOUT 24 |
| 4 | ISB AGENT (blaster) | LOTH-KIT 26, PROBE MK II 28, MANDALORIAN 30 | MED TECH (tech) | LOTH-CAT 26, ASTRO MK II 28, MED MK II 30 |
| 5 | SWOOP BOSS (ion) | FALLEN JEDI 32, GONK DROID 34, MYNOCK 36 | SENTINEL (blade) | LOTH-CAT 32, JEDI KNIGHT 34, PADAWAN 36 |
| 6 | CRIME LORD (dark) | LOTH-KIT 35, MYNOCK 37, PALACE SPY 39, FALLEN JEDI 41 | CONSULAR (light) | MED MK II 35, SURGEON 37, JEDI KNIGHT 39, LOTH-CAT 41 |
| 7 | ISB COLONEL (tech) | FALLEN JEDI 40, MYNOCK 42, VIPER PROBE 44, INFILTRATOR 46 | SENATOR (light) | BACTA UNIT 40, SURGEON 42, LOTH-CAT 44, AMBASSADOR 46 |
| 8 | TRAITOR (dark) | LOTH-KIT 42, MYNOCK 44, FALLEN JEDI 46, GRAND INQUIS 48, DARK JEDI 50 | ARCHIVIST (light) | MYNOCK 42, SURGEON 44, JEDI KNIGHT 46, JEDI MASTER 48, LOTH-CAT 50 |
| E1 | RED GUARD (blade) | FALLEN JEDI 46, LOTH-KIT 48, GORAX 50, DARK JEDI 52, MAGNAGUARD 54 | BLADEMASTER (blade) | BACTA UNIT 46, LOTH-CAT 48, BOARWOLF 50, SURGEON 52, JEDI MASTER 54 |
| E2 | EMPEROR HAND (blade) | LOTH-KIT 48, MYNOCK 50, BOARWOLF 52, GORAX 54, DARK JEDI 56 | SURGEON GENL (tech) | MYNOCK 48, LOTH-CAT 50, ASTRO JET 52, BACTA UNIT 54, SURGEON 56 |
| E3 | SITH ADVISOR (dark) | MYNOCK 50, LOTH-KIT 52, DEATH WATCH 54, TERENTATEK 56, DARK JEDI 58 | COUNCIL SEAT (light) | BACTA UNIT 50, SURGEON 52, AMBASSADOR 54, LOTH-CAT 56, JEDI MASTER 58 |
| LT | YSANNE ISARD (tech) | DARK JEDI 52, MAGNAGUARD 54, ASSASSIN 56, INFILTRATOR 58, IMP OFFICER 60 | MARA JADE (blade) | MYNOCK 52, JEDI MASTER 54, SURGEON 56, LOTH-CAT 58, JEDI KNIGHT 60 |
| BOSS | PALPATINE (dark) | IMP OFFICER 53, INFILTRATOR 55, MAGNAGUARD 57, GRAND INQUIS 59, DARK JEDI 61, SITH LORD 63 | LEIA ORGANA (light) | JEDI KNIGHT 53, REBEL MAJOR 55, BACTA UNIT 57, LOTH-CAT 59, AMBASSADOR 61, JEDI MASTER 63 |

#### Korriban

| # | Light side fights | Squad | Dark side fights | Squad |
|---|---|---|---|---|
| 1 | TOMB ROBBER (beast) | HUNTER MK I 10, TUK'ATA PUP 12 | TOMB SCOUT (beast) | SHAAK 10, WOMP RAT 12 |
| 2 | SITH STUDENT (dark) | ACOLYTE 16, SITH HOPEFUL 18 | JEDI PILGRIM (light) | LOTH-CAT 16, YOUNGLING 18 |
| 3 | ACADEMY GRD (blaster) | TUK'ATA 20, PROBE MK II 22, HUNTER MK II 24 | REPUB GUARD (blaster) | TAUNTAUN 20, MANDALORIAN 22, FOREST SCOUT 24 |
| 4 | DROID HUNTER (tech) | ACOLYTE 26, HUNTER MK II 28, HUNTER MK I 30 | HOLOCRON KPR (light) | FAMBAA 26, SECURITY OFC 28, REDEEMED 30 |
| 5 | TOMB WARDEN (dark) | HUNTER MK II 32, SITH WARRIOR 34, TUK'ATA 36 | VALLEY GUIDE (beast) | REDEEMED 32, FAMBAA 34, TAUNTAUN 36 |
| 6 | SITH DUELIST (blade) | HUNTER MK II 35, BOUNTY DROID 37, SITH WARRIOR 39, ACOLYTE 41 | REDEEMED ONE (blade) | PORG ELDER 35, ROYAL GUARD 37, DEFECTOR 39, REDEEMED 41 |
| 7 | SHADOW HAND (tech) | TUK'ATA 40, SITH WARRIOR 42, BOUNTY DROID 44, ASSASSIN 46 | REPUB ENGNR (tech) | SEA KILLER 40, REDEEMED 42, ASTRO JET 44, AMBASSADOR 46 |
| 8 | SITH MASTER (dark) | TUK'ATA 42, BOUNTY DROID 44, SITH WARRIOR 46, ASSASSIN 48, SITH LORD 50 | GRAY WARDEN (light) | SEA KILLER 42, AMBASSADOR 44, REDEEMED 46, WANDERER 48, GRAY JEDI 50 |
| E1 | TOMB BEAST (beast) | BOUNTY DROID 46, ASSASSIN 48, KRAYT DRAGON 50, TUK'ATA 52, TERENTATEK 54 | JEDI SHADOW (blade) | REDEEMED 46, GRAY JEDI 48, BOARWOLF 50, GORAX 52, WANDERER 54 |
| E2 | DARK LORD (ion) | TUK'ATA 48, ASSASSIN 50, GONK DROID 52, DROIDEKA 54, SITH LORD 56 | BATTLE MEDIC (tech) | WANDERER 48, GRAY JEDI 50, SURGEON 52, AMBASSADOR 54, BACTA UNIT 56 |
| E3 | OVERSEER (blade) | TERENTATEK 50, SITH LORD 52, BOARWOLF 54, GORAX 56, SITH WARRIOR 58 | EXILE (light) | GORAX 50, JEDI MASTER 52, ROYAL GUARD 54, WANDERER 56, GRAY JEDI 58 |
| LT | UTHAR WYNN (dark) | TUK'ATA 52, BOUNTY DROID 54, TERENTATEK 56, SITH WARRIOR 58, SITH LORD 60 | KREIA (light) | GORAX 52, JEDI MASTER 54, REDEEMED 56, WANDERER 58, GRAY JEDI 60 |
| BOSS | DARTH MALAK (dark) | BOUNTY DROID 53, DARK JEDI 55, ASSASSIN 57, TERENTATEK 59, SITH WARRIOR 61, SITH LORD 63 | REVAN (light) | JEDI KNIGHT 53, ASTRO JET 55, REDEEMED 57, WANDERER 59, JEDI MASTER 61, GRAY JEDI 63 |
<!-- END GENERATED: ladders -->

## TamaPoke to StarGotchi: the full name map

### Core

| TamaPoke | StarGotchi |
|---|---|
| Pokemon | companion |
| Pokedex | **Databank** |
| region | **sector** |
| type | **affinity** |
| move | **ability** |
| evolution | grow-up (creature), upgrade (droid), promotion (recruit) |
| shiny | **rare paint** |
| egg | **egg** (creature), **parts crate** (droid), **holo-transmission** (recruit) |
| trainer | **pilot** (the player card) |
| party / team | **squad** |
| box | box (droid locker / creature pens / barracks in the art) |
| gym leaders, Elite 4, champion | **boss ladder**: rungs, elite four, sector boss |
| badges | **insignia** |
| Pokemon Center | **Medbay**, with a bacta tank (droids get the repair bay) |
| coins | **credits** |
| Mega Evolution, Mega stones | **removed** |
| mine: Mega stones, fossils | **Kessel**: credits, spare parts, **kyber shards** (10 make a crystal: a cosmetic saber colour and a small boost for a recruit), and rare **ancient eggs** (krayt, opee, wampa, emberling) |
| tall grass + Poke Balls | **Patrol**: scanner contacts (one a day, plus one per 500 steps), recruited with a recruit item |
| trip / adventure route | **supply run** / **hyperspace route** with stops |
| link battle | **holo-duel** (LAN) |
| playdate | **holo-call** |
| boot logo | the STARGOTCHI wordmark |

### Recruit items (3 tiers per class)

Replace the three ball tiers. Today the firmware shows neutral placeholders (Lure Mk1-3);
thread 6 splits them by class.

| Tier | Creature (treats) | Droid (restraining bolts) | Recruit (credits/invites) |
|---|---|---|---|
| 1 | Womp Jerky | Scrap Bolt | Credit Chit |
| 2 | Nerf Steak | Restraining Bolt | Holo-Invite |
| 3 | Krayt Pearl | Master Bolt | Holocron Invite |

### Places

| TamaPoke | StarGotchi |
|---|---|
| market | Mos Eisley market |
| shop | Jawa sandcrawler shop |
| garden | moisture farm |
| school | Jedi Temple archives (Light) / Imperial Academy (Dark) |
| lake fishing | Naboo lake fishing |
| kitchen | cantina kitchen |
| beach | Scarif beach |
| library | holocron library |
| music hall | cantina band |
| contest | Senate gala |
| jobs | cargo runs and bounties |
| mine | Kessel mine |
| nursery | creature pens / droid workshop |
| room | quarters |
| park | landing platform |
| Pokemon Center | Medbay |

### Minigames

Thread 8 re-themes all of them; these are the working names.

| TamaPoke | StarGotchi |
|---|---|
| punching bag | saber training remote |
| reaction test | quick draw |
| ball game | ball droid keepy-up |
| Mole Pop | Whack the Womp Rat (avoid the detonators) |
| Higher/Lower | Sabacc |
| Flappy | Endor speeder run |
| Brick Bash | shield breakout |
| Dance | cantina band |
| Left/Right | dodge the bolts |
| Who's that | holo-silhouette (Databank quiz) |
| Drop | supply drop |
| Rope | Ewok rope swing |
| Hide and seek | hide from the patrol |
| Memory | holo-cards |
| Simon | astromech chirps |
| Maze | Death Star vents |
| Balloon | gas bag (Bespin) |
| Shake | power converter shake |
| Catch | catch the porgs |
| Balance | ridge walk |
| Quiz | affinity quiz |
| Slide | sliding tile puzzle (holocron) |
| Bubbles | bacta bubbles |
| Draw | holo-sketch |
| Merge | 2048-style kyber merge |
| Marble Roll | thermal detonator roll |
| Run | Loth-cat run |
| Sled | Hoth snow speeder |
| Falls | Naboo falls |
| Runner | Tatooine dune runner |
| Peek | peek-a-Jawa |
| Song | cantina song |
| Keepy | keepy-up |
| Clean | droid oil bath |
| Shield | deflector shield |
| Gears | droid gears |
| Stadium (tournament) | Boonta Eve games: podrace dash, hurdles, swim, jumps, weights, climb, dive, skate, torch run, trail run |

### Gear (hats and outfits)

Pilot helmet, trooper bucket, scout trooper helmet, Mandalorian helmet, Jedi robe, Sith cloak,
Sith mask, flight goggles, bandolier, smuggler's vest, rebel vest, Imperial cap, Ewok hood,
Wookiee bandolier, Hoth parka, cantina hat. Light-only and Dark-only pieces unlock by alignment.

### Events

| TamaPoke | StarGotchi |
|---|---|
| Christmas (December) | **Life Day** (December) |
| new event | **May the 4th** (4 May) |
| Halloween | **Night of the Sith** (31 October) |
| New Year, Valentine | kept, re-themed (Galactic New Year, a holo-card) |
| birthday | Empire Day (Dark) / Remembrance Day (Light) on the anniversary |

### Missions and quests

Side-specific. Light: smuggle the plans, rescue the prisoner, repair the shield generator.
Dark: hunt the spy, inspect the battle station, recover the holocron.

### Sound

Original chiptunes and synth cries only: no film-score transcriptions. Droids beep, creatures
growl (thread 10). `cries.h` is still the TamaPoke data until then.

## Notes for the art threads

- Sprites are code-drawn in `tools/sprites_sw/`. A species gets its own art by adding
  `tools/sprites_sw/species/<slug>.py` (slug = the name lowercased, non-alphanumerics as `_`).
  Without one, `placeholder.py` draws a neutral shape from the class, stage and affinity.
- The canvas is 56 x 56 with the ground at y = 52. `actions.py` turns one drawn pose into the
  12 actions the firmware plays (idle, walk L/R, sleep, eat, hurt, attack, pose, hop, nod,
  breath, sit). A species can override any action with its own `ACTIONS`.
- Rare paint is a `RARE` palette override in the species file, or a hue shift by default.
- `python3 tools/sprites_sw/build.py --sheet out.png` draws a contact sheet; `--pack` writes the
  `.bin` files, `thumbs.bin` and the seven `web/sprites-<sector>.pak`.
- The format is TPK2: `"TPK2"`, u8 action count, u16 palette count, u16 RGB565 palette, then per
  action u8 id, w, h, frame count, u16 frame ms[], u8 index pixels (0xFF transparent).
