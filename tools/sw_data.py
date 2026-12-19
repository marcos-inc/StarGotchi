# -*- coding: utf-8 -*-
"""StarGotchi's game data, hand-authored. The ONE source of truth for:

  dex.h     (tools/gen_dex.py)    the Databank: companions, affinities, sectors, branches
  moves.h   (tools/gen_moves.py)  the abilities and every companion's learnset
  docs/THEME.md's generated tables (tools/gen_theme_tables.py)

Nothing here is fetched. Names follow docs/THEME.md (the theme bible): when a
name changes, change it here and re-run the three generators.

Rules that keep saves valid (see CLAUDE.md, "uint8_t with a dex"):
  * a companion's NUMBER is its position in ROSTER (1-based) and is what NVS
    stores. Once a release has shipped, never insert or reorder: append.
    (Save schema v1 is a fresh start, so the order below is still free to be
    edited until StarGotchi's first release.)
  * an ability's number is its position in ABILITIES, stored raw in saves.
    New abilities go at the END, after STRUGGLE.
"""

# ---------------------------------------------------------------------------
# Classes: what kind of companion it is, and how it grows.
CREATURE, DROID, RECRUIT = 'creature', 'droid', 'recruit'
CLASSES = [CREATURE, DROID, RECRUIT]

# The words for each stage, by class (THEME.md "Growth").
STAGE_WORDS = {
    CREATURE: ['HATCHLING', 'JUVENILE', 'ADULT'],
    DROID: ['MK I', 'MK II', 'MK III'],
    RECRUIT: ['YOUNGLING', 'PADAWAN', 'KNIGHT', 'MASTER'],   # cadet/trooper/officer for military lines
}

# ---------------------------------------------------------------------------
# Affinities (the old types). Order = the enum in dex.h = what saves store.
# (name, colour, light-text?)  -- light-text: the chip is pale, so its label is dark ink
AFFINITIES = [
    ('light',   '#7cc8f8', True),
    ('dark',    '#c8303c', False),
    ('blaster', '#f0a030', True),
    ('blade',   '#a8b4c8', True),
    ('tech',    '#3ca898', False),
    ('ion',     '#8878f0', False),
    ('beast',   '#a07444', False),
    ('thermal', '#e85c30', False),
    ('cold',    '#a8e0f4', True),
    ('toxic',   '#7cc03c', True),
]
AFF_NAMES = [a[0] for a in AFFINITIES]

# Effectiveness: attacker -> {defender: multiplier}. Anything absent is 1x.
# Every affinity is strong against two and resisted by at least one, so no
# pick is dead weight. TOXIC cannot hurt TECH at all: droids don't breathe.
CHART = {
    'light':   {'dark': 2, 'toxic': 2, 'light': 0.5, 'tech': 0.5},
    'dark':    {'light': 2, 'beast': 2, 'dark': 0.5, 'tech': 0.5},
    'blaster': {'beast': 2, 'cold': 2, 'blade': 0.5, 'tech': 0.5},
    'blade':   {'blaster': 2, 'tech': 2, 'blade': 0.5, 'cold': 0.5},
    'tech':    {'blaster': 2, 'cold': 2, 'ion': 0.5, 'thermal': 0.5},
    'ion':     {'tech': 2, 'blaster': 2, 'beast': 0.5, 'ion': 0.5},
    'beast':   {'ion': 2, 'toxic': 2, 'thermal': 0.5, 'blade': 0.5},
    'thermal': {'cold': 2, 'beast': 2, 'tech': 2, 'thermal': 0.5, 'toxic': 0.5},
    'cold':    {'beast': 2, 'thermal': 2, 'cold': 0.5, 'tech': 0.5},
    'toxic':   {'beast': 2, 'light': 2, 'toxic': 0.5, 'tech': 0},
}

# ---------------------------------------------------------------------------
# Sectors (the old regions). Order = dex numbering = REGIONS in dex.h.
# scene: which of the firmware's 7 home scenes stands in until thread 5 draws
# the planets (0 meadow 1 beach 2 forest 3 volcano 4 mountain 5 snow 6 graveyard).
SECTORS = [
    ('tatooine',  'TATOOINE',  1),
    ('naboo',     'NABOO',     0),
    ('hoth',      'HOTH',      5),
    ('endor',     'ENDOR',     2),
    ('mustafar',  'MUSTAFAR',  3),
    ('coruscant', 'CORUSCANT', 4),
    ('korriban',  'KORRIBAN',  6),
]
SECTOR_KEYS = [s[0] for s in SECTORS]

# ---------------------------------------------------------------------------
# Rarity of a line's base form (what an egg/crate/transmission can hold).
COMMON, RARE, LEGENDARY = 'common', 'rare', 'legendary'

# Base-stat profiles: weights for (hp, atk, def, spe, spa, spd); totals come
# from the stage (see stats_for()).
PROFILES = {
    'bal':   (1.0, 1.0, 1.0, 1.0, 1.0, 1.0),
    'atk':   (1.0, 1.4, 0.9, 1.0, 0.8, 0.9),
    'tank':  (1.3, 1.0, 1.4, 0.6, 0.8, 1.1),
    'fast':  (0.9, 1.1, 0.8, 1.5, 1.0, 0.8),
    'spec':  (0.9, 0.7, 0.9, 1.1, 1.5, 1.1),
    'wall':  (1.1, 0.7, 1.2, 0.7, 1.0, 1.4),
}

# ---------------------------------------------------------------------------
# The roster, as LINES. Each line is one growth path; the dex numbers come out
# in this order, so lines are grouped by sector.
#
# line fields:
#   sector, class, rarity, profile, part (placeholder-art shape hint),
#   stages: list of stage dicts in growth order. A stage is
#     (name, affinity1, affinity2-or-None)
#   levels: the level each stage grows at (len(stages)-1 of them)
#   branch: optional (stage_index, kind, [ (name, a1, a2, tag), ... ]) -- the
#     stage AFTER stage_index forks: kind 'align' (tag 'light'/'dark') or
#     'part' (tag = the droid part that leads there). A recruit's fork then
#     continues: 'cont' maps a branch name to the names that follow it.
#   starter: True if it is a sector starter (a sector's first eggs come from these).
#     Every sector has a non-legendary line of every class, and exactly one
#     starter per class; theme_check() fails otherwise. (First boot's picks are FIRST_BOOT, below.)
#
# Recruits have TWO kinds of line: Force lines (youngling -> padawan -> knight
# -> master, 4 stages, alignment fork at knight) and military lines (cadet ->
# trooper -> officer, 3 stages, alignment fork at officer).
LINES = [
    # ------------------------------------------------------------ TATOOINE
    dict(sector='tatooine', cls=CREATURE, rarity=COMMON, profile='tank', shape='lizard', starter=True,
         stages=[('DEWLET', 'beast', None), ('DEWBACK', 'beast', 'thermal')], levels=[18]),
    dict(sector='tatooine', cls=CREATURE, rarity=RARE, profile='atk', shape='serpent',
         stages=[('KRAYTLING', 'beast', None), ('SAND KRAYT', 'beast', 'thermal'),
                 ('KRAYT DRAGON', 'beast', 'thermal')], levels=[20, 40]),
    dict(sector='tatooine', cls=CREATURE, rarity=COMMON, profile='fast', shape='rodent',
         stages=[('WOMP RAT', 'beast', 'toxic')], levels=[]),
    dict(sector='tatooine', cls=DROID, rarity=COMMON, profile='bal', shape='dome', starter=True,
         stages=[('ASTRO MK I', 'tech', None), ('ASTRO MK II', 'tech', 'ion')], levels=[18, 36],
         branch=(1, 'part', [('ASTRO JET', 'tech', 'blaster', 'thruster'),
                             ('ASTRO WELDER', 'tech', 'thermal', 'arc welder')])),
    dict(sector='tatooine', cls=RECRUIT, rarity=COMMON, profile='atk', shape='helmet', starter=True,
         stages=[('FOUNDLING', 'blaster', None), ('MANDALORIAN', 'blaster', 'blade')], levels=[18, 36],
         branch=(1, 'align', [('PROTECTOR', 'blaster', 'light', 'light'),
                              ('DEATH WATCH', 'blaster', 'dark', 'dark')])),
    # ------------------------------------------------------------ NABOO
    dict(sector='naboo', cls=CREATURE, rarity=COMMON, profile='fast', shape='bird', starter=True,
         stages=[('KAADU CHICK', 'beast', None), ('KAADU', 'beast', 'cold')], levels=[16]),
    dict(sector='naboo', cls=CREATURE, rarity=COMMON, profile='tank', shape='quad',
         stages=[('FAMBAA CALF', 'beast', 'cold'), ('FAMBAA', 'beast', 'cold')], levels=[24]),
    dict(sector='naboo', cls=CREATURE, rarity=RARE, profile='atk', shape='fish',
         stages=[('OPEE FRY', 'cold', None), ('OPEE', 'cold', 'beast'), ('SEA KILLER', 'cold', 'beast')],
         levels=[18, 38]),
    dict(sector='naboo', cls=CREATURE, rarity=COMMON, profile='bal', shape='quad',
         stages=[('SHAAK', 'beast', None)], levels=[]),
    dict(sector='naboo', cls=CREATURE, rarity=COMMON, profile='fast', shape='bird',
         stages=[('NUNA', 'beast', 'toxic')], levels=[]),
    dict(sector='naboo', cls=DROID, rarity=COMMON, profile='spec', shape='humanoid', starter=True,
         stages=[('PROTO MK I', 'tech', None), ('PROTO MK II', 'tech', 'light')], levels=[18, 36],
         branch=(1, 'part', [('AMBASSADOR', 'tech', 'light', 'vocabulator'),
                             ('INFILTRATOR', 'tech', 'dark', 'cloak module')])),
    dict(sector='naboo', cls=RECRUIT, rarity=COMMON, profile='bal', shape='helmet', starter=True,
         stages=[('PALACE PAGE', 'blaster', None), ('SECURITY OFC', 'blaster', 'light')], levels=[18, 36],
         branch=(1, 'align', [('ROYAL GUARD', 'blaster', 'light', 'light'),
                              ('PALACE SPY', 'blaster', 'dark', 'dark')])),
    # ------------------------------------------------------------ HOTH
    dict(sector='hoth', cls=CREATURE, rarity=COMMON, profile='bal', shape='biped', starter=True,
         stages=[('TAUN CALF', 'beast', 'cold'), ('TAUNTAUN', 'beast', 'cold')], levels=[18]),
    dict(sector='hoth', cls=CREATURE, rarity=RARE, profile='atk', shape='ape',
         stages=[('WAMPA CUB', 'cold', None), ('WAMPA', 'cold', 'beast'), ('WAMPA ALPHA', 'cold', 'beast')],
         levels=[20, 40]),
    dict(sector='hoth', cls=DROID, rarity=COMMON, profile='fast', shape='probe', starter=True,
         stages=[('PROBE MK I', 'tech', None), ('PROBE MK II', 'tech', 'blaster')], levels=[18, 36],
         branch=(1, 'part', [('VIPER PROBE', 'tech', 'ion', 'sensor array'),
                             ('SEEKER', 'tech', 'blaster', 'blaster turret')])),
    dict(sector='hoth', cls=RECRUIT, rarity=COMMON, profile='bal', shape='helmet', starter=True,
         stages=[('CADET', 'blaster', None), ('TROOPER', 'blaster', 'cold')], levels=[18, 36],
         branch=(1, 'align', [('REBEL MAJOR', 'blaster', 'light', 'light'),
                              ('IMP OFFICER', 'blaster', 'dark', 'dark')])),
    # ------------------------------------------------------------ ENDOR
    dict(sector='endor', cls=CREATURE, rarity=COMMON, profile='atk', shape='quad', starter=True,
         stages=[('BOARWOLF PUP', 'beast', None), ('BOARWOLF', 'beast', 'blade')], levels=[18]),
    dict(sector='endor', cls=CREATURE, rarity=COMMON, profile='tank', shape='lizard',
         stages=[('BLURRGLING', 'beast', None), ('BLURRG', 'beast', 'toxic')], levels=[20]),
    dict(sector='endor', cls=CREATURE, rarity=COMMON, profile='fast', shape='bird',
         stages=[('PORGLET', 'beast', None), ('PORG', 'beast', 'cold'), ('PORG ELDER', 'beast', 'light')],
         levels=[14, 32]),
    dict(sector='endor', cls=CREATURE, rarity=LEGENDARY, profile='tank', shape='ape',
         stages=[('GORAX', 'beast', 'blade')], levels=[]),
    dict(sector='endor', cls=DROID, rarity=COMMON, profile='wall', shape='box', starter=True,
         stages=[('GONK DROID', 'tech', 'ion')], levels=[]),
    dict(sector='endor', cls=RECRUIT, rarity=COMMON, profile='fast', shape='helmet', starter=True,
         stages=[('SCOUT CADET', 'blaster', None), ('FOREST SCOUT', 'blaster', 'beast')], levels=[18, 36],
         branch=(1, 'align', [('PATHFINDER', 'blaster', 'light', 'light'),
                              ('BIKER SCOUT', 'blaster', 'dark', 'dark')])),
    # ------------------------------------------------------------ MUSTAFAR
    dict(sector='mustafar', cls=CREATURE, rarity=RARE, profile='spec', shape='serpent', starter=True,
         stages=[('EMBERLING', 'thermal', None), ('CINDER WYRM', 'thermal', 'beast'),
                 ('MAGMA WYRM', 'thermal', 'dark')], levels=[20, 40]),
    dict(sector='mustafar', cls=DROID, rarity=COMMON, profile='atk', shape='humanoid', starter=True,
         stages=[('BATTLE MK I', 'tech', 'blaster'), ('BATTLE MK II', 'tech', 'blaster')], levels=[18, 36],
         branch=(1, 'part', [('DROIDEKA', 'tech', 'ion', 'shield generator'),
                             ('MAGNAGUARD', 'tech', 'blade', 'electrostaff')])),
    dict(sector='mustafar', cls=RECRUIT, rarity=RARE, profile='spec', shape='robe', starter=True,
         stages=[('FORCE WAIF', 'dark', None), ('APPRENTICE', 'dark', 'blade')], levels=[15, 30, 48],
         branch=(1, 'align', [('DEFECTOR', 'light', 'blade', 'light'),
                              ('INQUISITOR', 'dark', 'blade', 'dark')]),
         cont={'DEFECTOR': [('WANDERER', 'light', 'blade')],
               'INQUISITOR': [('GRAND INQUIS', 'dark', 'thermal')]}),
    # ------------------------------------------------------------ CORUSCANT
    dict(sector='coruscant', cls=CREATURE, rarity=COMMON, profile='fast', shape='cat', starter=True,
         stages=[('LOTH-KIT', 'beast', None), ('LOTH-CAT', 'beast', 'light')], levels=[16]),
    dict(sector='coruscant', cls=CREATURE, rarity=COMMON, profile='fast', shape='bat',
         stages=[('MYNOCK', 'beast', 'ion')], levels=[]),
    dict(sector='coruscant', cls=DROID, rarity=COMMON, profile='wall', shape='humanoid', starter=True,
         stages=[('MED MK I', 'tech', None), ('MED MK II', 'tech', 'light')], levels=[18, 36],
         branch=(1, 'part', [('SURGEON', 'tech', 'blade', 'scalpel arm'),
                             ('BACTA UNIT', 'tech', 'cold', 'bacta pump')])),
    dict(sector='coruscant', cls=RECRUIT, rarity=COMMON, profile='spec', shape='robe', starter=True,
         stages=[('YOUNGLING', 'light', None), ('PADAWAN', 'light', 'blade')], levels=[15, 30, 48],
         branch=(1, 'align', [('JEDI KNIGHT', 'light', 'blade', 'light'),
                              ('FALLEN JEDI', 'dark', 'blade', 'dark')]),
         cont={'JEDI KNIGHT': [('JEDI MASTER', 'light', 'blade')],
               'FALLEN JEDI': [('DARK JEDI', 'dark', 'blade')]}),
    # ------------------------------------------------------------ KORRIBAN
    dict(sector='korriban', cls=CREATURE, rarity=COMMON, profile='atk', shape='quad', starter=True,
         stages=[("TUK'ATA PUP", 'dark', 'beast'), ("TUK'ATA", 'dark', 'beast')], levels=[20]),
    dict(sector='korriban', cls=CREATURE, rarity=LEGENDARY, profile='tank', shape='ape',
         stages=[('TERENTATEK', 'dark', 'beast')], levels=[]),
    dict(sector='korriban', cls=DROID, rarity=RARE, profile='atk', shape='humanoid', starter=True,
         stages=[('HUNTER MK I', 'tech', 'blaster'), ('HUNTER MK II', 'tech', 'blaster')], levels=[18, 36],
         branch=(1, 'part', [('ASSASSIN', 'tech', 'dark', 'stealth field'),
                             ('BOUNTY DROID', 'tech', 'blaster', 'tracking fob')])),
    dict(sector='korriban', cls=RECRUIT, rarity=COMMON, profile='atk', shape='robe', starter=True,
         stages=[('SITH HOPEFUL', 'dark', None), ('ACOLYTE', 'dark', 'blade')], levels=[15, 30, 48],
         branch=(1, 'align', [('REDEEMED', 'light', 'blade', 'light'),
                              ('SITH WARRIOR', 'dark', 'blade', 'dark')]),
         cont={'REDEEMED': [('GRAY JEDI', 'light', 'dark')],
               'SITH WARRIOR': [('SITH LORD', 'dark', 'ion')]}),
]

# First boot: side, then class, then one of these three. Per side, so a Dark
# player is offered a Sith hopeful rather than a youngling.
FIRST_BOOT = {
    'light': {CREATURE: ['KAADU CHICK', 'TAUN CALF', 'LOTH-KIT'],
              DROID: ['ASTRO MK I', 'PROBE MK I', 'MED MK I'],
              RECRUIT: ['YOUNGLING', 'CADET', 'FOUNDLING']},
    'dark': {CREATURE: ['EMBERLING', "TUK'ATA PUP", 'BOARWOLF PUP'],
             DROID: ['BATTLE MK I', 'PROBE MK I', 'HUNTER MK I'],
             RECRUIT: ['SITH HOPEFUL', 'CADET', 'FOUNDLING']},
}

# A line's growth levels are listed per stage; for branched lines the level
# list continues through the branch (and its continuation).

# ---------------------------------------------------------------------------
# Abilities (the old moves). name <= 12 chars.
MC_PHYS, MC_SPEC, MC_STATUS = 0, 1, 2
AIL_NONE, AIL_PARA, AIL_BURN, AIL_POISON, AIL_SLEEP, AIL_FREEZE, AIL_CONFUSE = range(7)
EF_NONE, EF_STAGE, EF_RECOIL, EF_DRAIN, EF_FIXED_LVL, EF_FIXED, EF_PRIORITY, \
    EF_NEVER_MISS, EF_MULTI, EF_HEAL, EF_RECHARGE, EF_CHARGE = range(12)
ST_ATK, ST_DEF, ST_SPA, ST_SPD, ST_SPE = 1, 2, 4, 8, 16
TG_SELF, TG_FOE = 0, 1

# (name, affinity, category, power, accuracy, effect, param, statMask, stages,
#  target, ailment, ailChance, flavour)
def A(name, aff, cat, power, acc, eff=EF_NONE, param=0, mask=0, stages=0, tgt=TG_FOE,
      ail=AIL_NONE, ach=0, note=''):
    return (name, aff, cat, power, acc, eff, param, mask, stages, tgt, ail, ach, note)


ABILITIES = [
    # --- BLADE: melee. STRIKE is the fallback every companion can throw.
    A('STRIKE',       'blade',   MC_PHYS,  40, 100, note='a plain hit'),
    A('QUICK JAB',    'blade',   MC_PHYS,  40, 100, EF_PRIORITY, 1, note='always first'),
    A('VIBROBLADE',   'blade',   MC_PHYS,  60, 100, note='a humming knife'),
    A('SABER SLASH',  'blade',   MC_PHYS,  80, 100, note='lightsaber cut'),
    A('SABER THROW',  'blade',   MC_PHYS,  90,  90, note='thrown and recalled'),
    A('WILD SWING',   'blade',   MC_PHYS, 120, 100, EF_RECOIL, 3, note='hurts the user too'),
    A('SABER GUARD',  'blade',   MC_STATUS,  0,  0, EF_STAGE, 0, ST_DEF, 1, TG_SELF, note='raises defence'),
    # --- LIGHT
    A('FORCE PUSH',   'light',   MC_SPEC,  40, 100, note='a shove of the Force'),
    A('FORCE WAVE',   'light',   MC_SPEC,  70, 100),
    A('FORCE BURST',  'light',   MC_SPEC,  90, 100),
    A('FORCE LIGHT',  'light',   MC_SPEC, 110,  85),
    A('MIND TRICK',   'light',   MC_SPEC,  50, 100, ail=AIL_CONFUSE, ach=30, note='may confuse'),
    A('FORCE HEAL',   'light',   MC_STATUS,  0,  0, EF_HEAL, 50, tgt=TG_SELF),
    A('MEDITATE',     'light',   MC_STATUS,  0,  0, EF_STAGE, 0, ST_SPA | ST_SPD, 1, TG_SELF),
    # --- DARK
    A('FORCE GRIP',   'dark',    MC_SPEC,  40, 100),
    A('FORCE CHOKE',  'dark',    MC_SPEC,  70, 100),
    A('DRAIN LIFE',   'dark',    MC_SPEC,  60, 100, EF_DRAIN, 50),
    A('LIGHTNING',    'dark',    MC_SPEC,  90, 100, ail=AIL_PARA, ach=10),
    A('FORCE STORM',  'dark',    MC_SPEC, 150,  90, EF_RECHARGE),
    A('FORCE FEAR',   'dark',    MC_STATUS,  0, 100, EF_STAGE, 0, ST_ATK, -1, TG_FOE),
    A('FORCE RAGE',   'dark',    MC_STATUS,  0,  0, EF_STAGE, 0, ST_ATK, 2, TG_SELF),
    # --- BLASTER
    A('BLASTER SHOT', 'blaster', MC_SPEC,  40, 100),
    A('STUN BOLT',    'blaster', MC_SPEC,  40, 100, ail=AIL_PARA, ach=20),
    A('RAPID FIRE',   'blaster', MC_PHYS,  18,  90, EF_MULTI),
    A('SNIPER SHOT',  'blaster', MC_SPEC,  70,   0, EF_NEVER_MISS),
    A('HEAVY BLAST',  'blaster', MC_SPEC,  90, 100),
    A('ROCKET',       'blaster', MC_PHYS, 110,  85),
    A('TURBOLASER',   'blaster', MC_SPEC, 150,  90, EF_RECHARGE),
    A('TAKE AIM',     'blaster', MC_STATUS,  0,  0, EF_STAGE, 0, ST_SPA, 2, TG_SELF),
    # --- TECH
    A('RAM',          'tech',    MC_PHYS,  40, 100),
    A('CABLE LASH',   'tech',    MC_PHYS,  50, 100),
    A('ARC WELDER',   'tech',    MC_SPEC,  65, 100, ail=AIL_BURN, ach=10),
    A('SONIC PULSE',  'tech',    MC_SPEC,   0, 100, EF_FIXED_LVL),
    A('MASS DRIVER',  'tech',    MC_PHYS, 100,  90),
    A('OIL SLICK',    'tech',    MC_STATUS,  0, 100, EF_STAGE, 0, ST_SPE, -1, TG_FOE),
    A('SLICE',        'tech',    MC_STATUS,  0, 100, EF_STAGE, 0, ST_SPA | ST_ATK, -1, TG_FOE),
    A('SHIELD UP',    'tech',    MC_STATUS,  0,  0, EF_STAGE, 0, ST_DEF | ST_SPD, 1, TG_SELF),
    A('OVERCHARGE',   'tech',    MC_STATUS,  0,  0, EF_STAGE, 0, ST_ATK | ST_SPE, 1, TG_SELF),
    A('REPAIR',       'tech',    MC_STATUS,  0,  0, EF_HEAL, 50, tgt=TG_SELF),
    # --- ION
    A('ION ZAP',      'ion',     MC_SPEC,  40, 100, ail=AIL_PARA, ach=10),
    A('SHOCK PROD',   'ion',     MC_PHYS,  35, 100, ail=AIL_PARA, ach=20),
    A('ION PULSE',    'ion',     MC_SPEC,  65, 100),
    A('ION BLAST',    'ion',     MC_SPEC,  90, 100, ail=AIL_PARA, ach=10),
    A('ION CANNON',   'ion',     MC_SPEC, 110,  70, ail=AIL_PARA, ach=30),
    A('EMP',          'ion',     MC_STATUS,  0, 100, EF_STAGE, 0, ST_SPE, -2, TG_FOE),
    # --- BEAST
    A('CLAW',         'beast',   MC_PHYS,  40, 100),
    A('BITE',         'beast',   MC_PHYS,  60, 100),
    A('PECK FLURRY',  'beast',   MC_PHYS,  15,  85, EF_MULTI),
    A('TAIL SWEEP',   'beast',   MC_PHYS,  65, 100),
    A('MAUL',         'beast',   MC_PHYS,  85, 100),
    A('BURROW',       'beast',   MC_PHYS,  80, 100, EF_CHARGE, 1),
    A('STAMPEDE',     'beast',   MC_PHYS, 120, 100, EF_RECOIL, 3),
    A('ROAR',         'beast',   MC_STATUS,  0, 100, EF_STAGE, 0, ST_ATK, -1, TG_FOE),
    A('HOWL',         'beast',   MC_STATUS,  0,  0, EF_STAGE, 0, ST_ATK, 1, TG_SELF),
    A('LICK WOUNDS',  'beast',   MC_STATUS,  0,  0, EF_HEAL, 50, tgt=TG_SELF),
    # --- THERMAL
    A('EMBERS',       'thermal', MC_SPEC,  40, 100, ail=AIL_BURN, ach=10),
    A('LAVA SPIT',    'thermal', MC_SPEC,  60, 100, ail=AIL_BURN, ach=20),
    A('FLAMETHROWER', 'thermal', MC_SPEC,  90, 100, ail=AIL_BURN, ach=10),
    A('MAGMA SLAM',   'thermal', MC_PHYS,  80, 100, ail=AIL_BURN, ach=10),
    A('THERMAL DET',  'thermal', MC_SPEC, 110,  85, ail=AIL_BURN, ach=10),
    # --- COLD
    A('FROST BITE',   'cold',    MC_PHYS,  40, 100, ail=AIL_FREEZE, ach=10),
    A('ICE SHARD',    'cold',    MC_PHYS,  40, 100, EF_PRIORITY, 1),
    A('SNOW SPRAY',   'cold',    MC_SPEC,  65, 100),
    A('CARBONITE',    'cold',    MC_SPEC,  90, 100, ail=AIL_FREEZE, ach=10),
    A('BLIZZARD',     'cold',    MC_SPEC, 110,  70, ail=AIL_FREEZE, ach=10),
    A('CHILL',        'cold',    MC_STATUS,  0, 100, EF_STAGE, 0, ST_SPE, -1, TG_FOE),
    # --- TOXIC
    A('SPIT',         'toxic',   MC_SPEC,  40, 100, ail=AIL_POISON, ach=30),
    A('STINGER',      'toxic',   MC_PHYS,  15, 100, EF_MULTI, ail=AIL_POISON, ach=20),
    A('GAS CLOUD',    'toxic',   MC_SPEC,  65, 100, ail=AIL_POISON, ach=30),
    A('ACID SPRAY',   'toxic',   MC_SPEC,  90, 100, ail=AIL_POISON, ach=30),
    A('NERVE TOXIN',  'toxic',   MC_PHYS,  80,  90, ail=AIL_PARA, ach=20),
    # --- the fallback; never learned. APPEND-ONLY BELOW HERE.
    A('STRUGGLE',     'blade',   MC_PHYS,  50,   0, EF_RECOIL, 4),
]

# The opening attack of each class, learned at level 1 by everyone in it.
CLASS_BASIC = {CREATURE: 'CLAW', DROID: 'RAM', RECRUIT: 'STRIKE'}
# Support abilities each class can be taught at the academy/workshop (TMs, level 0).
CLASS_TMS = {
    CREATURE: ['HOWL', 'LICK WOUNDS', 'BITE'],
    DROID: ['REPAIR', 'SHIELD UP', 'SONIC PULSE'],
    RECRUIT: ['SABER GUARD', 'QUICK JAB', 'BLASTER SHOT'],
}


# ---------------------------------------------------------------------------
# Derived data. Everything below is computed; edit LINES/ABILITIES above.

def _expand():
    """Flatten LINES into the dex: a list of dicts in dex order (1-based num)."""
    out = []
    for li, L in enumerate(LINES):
        first = len(out) + 1
        stages = L['stages']
        levels = list(L['levels'])
        for si, (nm, a1, a2) in enumerate(stages):
            out.append(dict(name=nm, a1=a1, a2=a2, cls=L['cls'], sector=L['sector'], line=li,
                            stage=si, profile=L['profile'], shape=L['shape'],
                            rarity=L['rarity'] if si == 0 else None, evolvesTo=0, evolveLevel=0,
                            branchTag=None, starter=bool(L.get('starter')) and si == 0))
        for si in range(len(stages) - 1):
            out[first - 1 + si]['evolvesTo'] = first + si + 1
            out[first - 1 + si]['evolveLevel'] = levels[si]
        if 'branch' in L:
            at, kind, opts = L['branch']
            assert at == len(stages) - 1, L
            parent = first - 1 + at
            cont = L.get('cont', {})
            for bi, (nm, a1, a2, tag) in enumerate(opts):
                num = len(out) + 1
                out.append(dict(name=nm, a1=a1, a2=a2, cls=L['cls'], sector=L['sector'], line=li,
                                stage=at + 1, profile=L['profile'], shape=L['shape'], rarity=None,
                                evolvesTo=0, evolveLevel=0, branchKind=kind, branchTag=tag,
                                branchFrom=parent + 1, starter=False))
                if bi == 0:
                    out[parent]['evolvesTo'] = num
                    out[parent]['evolveLevel'] = levels[at]
                prev = num
                for ci, (cn, c1, c2) in enumerate(cont.get(nm, [])):
                    cnum = len(out) + 1
                    out.append(dict(name=cn, a1=c1, a2=c2, cls=L['cls'], sector=L['sector'], line=li,
                                    stage=at + 2 + ci, profile=L['profile'], shape=L['shape'],
                                    rarity=None, evolvesTo=0, evolveLevel=0, branchTag=tag,
                                    starter=False))
                    out[prev - 1]['evolvesTo'] = cnum
                    out[prev - 1]['evolveLevel'] = levels[at + 1 + ci]
                    prev = cnum
    return out


DEX = _expand()
DEX_COUNT = len(DEX)


def branches():
    """(from, to, kind, tag) for every fork, in dex order."""
    return [(d['branchFrom'], i + 1, d['branchKind'], d['branchTag'])
            for i, d in enumerate(DEX) if d.get('branchFrom')]


def stats_for(d):
    """Base stats (hp, atk, def, spe, spa, spd) from the stage and profile.

    Totals climb with the stage the way the old ones did (about 300 -> 405 ->
    520, a 4th stage 560); a single-stage line sits mid-way, legendaries high.
    """
    L = LINES[d['line']]
    nst = len(L['stages']) + (1 if 'branch' in L else 0) + (len(next(iter(L.get('cont', {}).values()), [])))
    if nst == 1:
        total = 600 if L['rarity'] == LEGENDARY else 430
    else:
        steps = {2: [310, 470], 3: [300, 410, 525], 4: [290, 380, 470, 560]}[nst]
        total = steps[d['stage']]
    w = PROFILES[d['profile']]
    # a little per-name variety so two lines on the same profile differ
    h = sum(ord(c) for c in d['name'])
    w = [w[i] * (0.94 + ((h >> i) % 5) * 0.03) for i in range(6)]
    s = sum(w)
    vals = [max(15, min(200, int(round(total * x / s)))) for x in w]
    return tuple(vals)


def regions():
    """(KEY, lo, hi, starters) per sector, dex ranges contiguous."""
    out = []
    for key, name, _scene in SECTORS:
        nums = [i + 1 for i, d in enumerate(DEX) if d['sector'] == key]
        assert nums == list(range(nums[0], nums[-1] + 1)), key
        st = [n for n in nums if DEX[n - 1]['starter']]
        out.append((name, nums[0], nums[-1], st))
    return out


def learnset(num):
    """[(ability name, level)] for dex number `num`. Level 0 = taught (a TM)."""
    d = DEX[num - 1]
    byname = {a[0]: a for a in ABILITIES}

    def pool(aff):
        return sorted([a for a in ABILITIES[:-1] if a[1] == aff and a[2] != MC_STATUS],
                      key=lambda a: (a[3] or 55))
    def support(aff):
        return [a for a in ABILITIES[:-1] if a[1] == aff and a[2] == MC_STATUS]

    rows = [(CLASS_BASIC[d['cls']], 1)]
    p1 = pool(d['a1'])
    lv1 = [1, 8, 18, 30, 42, 55, 70]
    for i, a in enumerate(p1[:6]):
        rows.append((a[0], lv1[i] if i else 3))
    if d['a2']:
        p2 = pool(d['a2'])
        for i, a in enumerate(p2[:4]):
            rows.append((a[0], [12, 24, 38, 52][i]))
    for i, a in enumerate(support(d['a1'])[:2]):
        rows.append((a[0], [15, 34][i]))
    for t in CLASS_TMS[d['cls']]:
        rows.append((t, 0))
    seen, out = set(), []
    for nm, lv in rows:
        if nm in seen or nm not in byname:
            continue
        seen.add(nm)
        out.append((nm, lv))
    return out


def theme_check():
    """Raises on anything the firmware or the theme bible would choke on."""
    names = [d['name'] for d in DEX]
    assert len(set(names)) == len(names), 'duplicate companion name'
    for n in names:
        assert len(n) <= 12 and n.isascii() and n == n.upper(), n
    for a in ABILITIES:
        assert len(a[0]) <= 12 and a[0].isascii(), a[0]
        assert a[1] in AFF_NAMES, a
    for side, by in FIRST_BOOT.items():
        for c, nm in by.items():
            assert len(nm) == 3, (side, c)
            for n in nm:
                d = DEX[names.index(n)]
                assert d['cls'] == c and d['stage'] == 0, n
    for d in DEX:
        assert d['a1'] in AFF_NAMES and (d['a2'] is None or d['a2'] in AFF_NAMES), d
    for k, v in CHART.items():
        assert k in AFF_NAMES and all(x in AFF_NAMES for x in v), k
    # a starter per class per sector, wherever that class has a line to start from
    for key, _name, _scene in SECTORS:
        for c in (CREATURE, DROID, RECRUIT):
            bases = [d for d in DEX if d['sector'] == key and d['cls'] == c and d['stage'] == 0
                     and d['rarity'] != LEGENDARY]
            st = [d for d in DEX if d['sector'] == key and d['cls'] == c and d['starter']]
            assert bases, (key, c, 'every sector needs a line of every class')
            assert len(st) == 1, (key, c, [d['name'] for d in st])
    return True


theme_check()

if __name__ == '__main__':
    from collections import Counter
    print(len(DEX), 'companions', Counter(d['cls'] for d in DEX))
    print(Counter(d['sector'] for d in DEX))
    print(len(ABILITIES), 'abilities')
    for i, d in enumerate(DEX):
        print(i + 1, d['name'], d['cls'], d['sector'], d['a1'], d['a2'], '->', d['evolvesTo'],
              d['evolveLevel'], d.get('branchKind', ''), d['branchTag'] or '', stats_for(d))
