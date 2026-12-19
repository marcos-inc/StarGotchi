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
| `trainers.h` | `tools/gen_ladders.py` | placeholder boss ladders (thread 7 replaces them) |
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
Republic heroes. Thread 7 builds the ladders and portraits; until then `gen_ladders.py` emits
placeholder rungs (SCAVENGER, SMUGGLER, PILOT ... ELITE I-IV, SECTOR BOSS) with each sector's own
companions.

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

The map's names, as the firmware shows them (thread 9). Backgrounds are thread 5's; the
Patrol, Kessel, supply run, hyperspace route and pens/workshop are thread 6's.

| TamaPoke | StarGotchi | What changes inside |
|---|---|---|
| park | **LANDING PAD** | finds credits, a fruit, a stray companion |
| shop | **JAWA SHOP** (sandcrawler icon) | the capsule machine is the **Jawa grab bag**; the bag is the INVENTORY |
| garden | **HOMESTEAD** | a Tatooine moisture farm; the longer name overflowed the map tile |
| school | **ARCHIVES** (Light) / **ACADEMY** (Dark) | the quiz is NAV MATH |
| lake fishing | **NABOO LAKE** | catches: a rusty droid part, a gungan shell, a glow pearl |
| kitchen | **GALLEY** | |
| beach | **SCARIF** (the beach) | a sand bunker instead of a castle |
| library | **HOLOCRONS** | the holo library |
| music hall | **CANTINA** | the band plays here |
| contest | **GALA** | the Senate gala; honours instead of ribbons |
| arcade | **ARCADE** | holo-games; short names fit the map tiles |
| jobs | **JOB BOARD** | cantina shift, droid repair, cargo run |
| mail | **MESSAGES** | a quartermaster, a Jawa trader, a moisture farmer, an astromech, an old mentor, a squadmate |
| room | **QUARTERS** | |
| diary, piggy bank | **LOGBOOK**, **SAVINGS** | |
| Pokemon Center | Medbay | |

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

The 22 hats and 12 accessories keep their slots (and their save bits); only the name and the
art changed (`tools/gen_life_icons.py`, thread 9). **Side-only** pieces are sold, and come out
of the grab bag or a quest, only while the alignment leans that way (`hatSide()`/`accSide()` in
`pet.h`); the shop shows them greyed with "Light side only" / "Dark side only", and a piece
already owned stays wearable if the meter drifts.

| Slot | Pieces |
|---|---|
| head | rebel cap, side buns, Ewok hood, parka hood, festival hat, farmer hat, cantina hat, Naboo crown, cook hat, smuggler hat, loth-cat ears, scout helmet, comlink set, pilot helmet, trooper helm, Mando helmet, Life Day hood; prizes: holo cap, target visor |
| face | goggles, macrobinocs, target scope |
| neck | Hoth scarf, bandolier |
| back | jetpack, mynock wings |
| **Light only** | Jedi hood (head), Jedi robe (back), rebel vest (neck), hero medal (neck) |
| **Dark only** | Sith hood (head), Imperial cap (head), Sith cloak (back), Sith mask (face) |

Outfit sets (the contest's "Looking sharp!"): smuggler, Jedi, Sith, rebel pilot, cantina cook.

**Foods:** ration bar, bantha steak, gungan soup, portion loaf, jogan cake, porg cookie, Hoth
sorbet, blue milk, green milk; from the galley: muja pie, Mando stew, star parfait. The three
free fruits are meiloorun, jogan fruit and muja fruit.
**Toys and decor:** ball droid, loth-cat toy, porg float, holo blocks, Ewok drum, toy fighter,
Endor fern, Naboo flowers, glow lamp, bunk, supply crate, Sith lantern, holo cabinet, and the
saber hilt (the May the 4th gift, never sold).
**Quarters:** viewport, chrono, holo poster, shelf, crew bench, holovid, fish tank, datapad rack,
fire pit, bantha rug; walls in Naboo blue, Tatooine sand and hull grey.

### Events

| TamaPoke | StarGotchi | On the home screen / the gift |
|---|---|---|
| Christmas (24-26 Dec; the season 20 Dec - 6 Jan) | **Life Day** | the Life Day orb; the Life Day hood |
| new event | **May the 4th** (4 May only) | a holo banner; the saber hilt |
| Halloween (from 24 Oct; the gift on 31 Oct) | **Night of the Sith** | Sith lanterns and a Force ghost; the Sith lantern |
| New Year (1 Jan) | **Galactic New Year** | the festival hat |
| Valentine (14 Feb) | **a holo-card** | Naboo flowers |
| Easter week | **Jawa scavenger hunt** | hidden datacards instead of eggs |
| July | **Scarif summer** | a free Hoth sorbet |
| monthly birthday | **Remembrance Day** (Light) / **Empire Day** (Dark) | the same party |

### Missions and quests

Side-specific words over the same tasks (`lifetext.h`). Every daily mission has a Light and a
Dark wording with the same goal ("Base patrol: 3000 steps" / "Spy hunt: 3000 steps"),
and each week's quest is a different story per side on the same four steps, given by a
companion of that side:

| Week | Light | Dark |
|---|---|---|
| 1 | The stolen plans | Hunt the spy |
| 2 | Feed the refugees | Supply the garrison |
| 3 | Rescue the prisoner | Catch the deserter |
| 4 | A song for the cantina | Undercover in a cantina |
| 5 | The moisture farmer | Tax the moisture farm |
| 6 | A droid's headache | Wipe the droid's memory |
| 7 | A quiet night at base | The officers' banquet |
| 8 | A birthday on the base | A gift for the Moff |
| 9 | Repair the shield generator | Inspect the battle station |
| 10 | Learning to fly | Steal a starfighter |
| 11 | A night under two moons | Recover the holocron |
| 12 | First day at the Temple | First day at the Academy |

The companion also talks like its side (a few lines of each) and a droid says its needs its own
way ("Power low... recharge?").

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
