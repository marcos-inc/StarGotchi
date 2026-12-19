"""The boss ladders, hand-authored: one per sector, per side (docs/THEME.md, "Bosses").

    python3 tools/gen_ladders.py         # -> trainers.h and the THEME.md ladder tables

Who you fight depends on the side you picked at first boot:
  - LIGHT pilots fight the Empire, the Sith and the criminals (the 'villain' camp);
  - DARK pilots fight the Jedi, the Rebels and the Republic (the 'hero' camp).

Each ladder is 13 rows: 8 rungs (each wins one insignia), the elite four (three titled
elites and the LIEUTENANT, a named EU character) and the SECTOR BOSS (named). Named EU
characters appear ONLY as lieutenant and boss, by the panel name their portrait carries
(portraits.h, thread 4) -- everyone else is a title. Names are at most 12 characters.

A row is (name, avatar, specialty, signature):
  avatar     the player avatar drawn for a TITLED opponent (AVATARS[].name). Named bosses
             draw their own portrait; the avatar is their fallback until it exists.
  specialty  the affinity the opponent favours: at least half their squad has it, and it
             colours their insignia and picks the battle backdrop.
  signature  companions they always bring, by name, most grown form you want; the
             generator lowers a form that the level cannot reach yet and fills the rest.

The CAMP of every companion decides who may field it: a villain never brings a Jedi or a
Rebel, a hero never brings a Sith, an Inquisitor or a battle droid. Neutral companions
(beasts, the shared early recruit forms, most droids) can serve either side.
"""

# Levels: 8 rungs, 3 elites + lieutenant, the boss. The curve the engine was balanced on
# (a full three-day life retires at about level 73).
RUNG_LV = [12, 18, 24, 30, 36, 41, 46, 50]
ELITE_LV = [54, 56, 58, 60]
BOSS_LV = 63
RUNG_COUNT = [2, 2, 3, 3, 3, 4, 4, 5]
ELITE_COUNT = [5, 5, 5, 5]
BOSS_COUNT = 6

HERO, VILLAIN = 'hero', 'villain'

# Who may field whom. Anything not listed is neutral.
CAMP = {
    # villains: Imperial, Sith, criminal, Separatist
    'DEATH WATCH': VILLAIN, 'INFILTRATOR': VILLAIN, 'PALACE SPY': VILLAIN,
    'IMP OFFICER': VILLAIN, 'BIKER SCOUT': VILLAIN,
    'PROBE MK I': VILLAIN, 'PROBE MK II': VILLAIN, 'VIPER PROBE': VILLAIN, 'SEEKER': VILLAIN,
    'BATTLE MK I': VILLAIN, 'BATTLE MK II': VILLAIN, 'DROIDEKA': VILLAIN, 'MAGNAGUARD': VILLAIN,
    'APPRENTICE': VILLAIN, 'INQUISITOR': VILLAIN, 'GRAND INQUIS': VILLAIN,
    'FALLEN JEDI': VILLAIN, 'DARK JEDI': VILLAIN,
    "TUK'ATA PUP": VILLAIN, "TUK'ATA": VILLAIN, 'TERENTATEK': VILLAIN,
    'HUNTER MK I': VILLAIN, 'HUNTER MK II': VILLAIN, 'ASSASSIN': VILLAIN, 'BOUNTY DROID': VILLAIN,
    'SITH HOPEFUL': VILLAIN, 'ACOLYTE': VILLAIN, 'SITH WARRIOR': VILLAIN, 'SITH LORD': VILLAIN,
    'MAGMA WYRM': VILLAIN,
    # heroes: Jedi, Rebel, Republic, the good droids
    'PROTECTOR': HERO, 'AMBASSADOR': HERO, 'ROYAL GUARD': HERO, 'REBEL MAJOR': HERO,
    'PATHFINDER': HERO, 'DEFECTOR': HERO, 'WANDERER': HERO,
    'YOUNGLING': HERO, 'PADAWAN': HERO, 'JEDI KNIGHT': HERO, 'JEDI MASTER': HERO,
    'REDEEMED': HERO, 'GRAY JEDI': HERO, 'PORG ELDER': HERO, 'LOTH-CAT': HERO,
    'ASTRO MK I': HERO, 'ASTRO MK II': HERO, 'ASTRO JET': HERO, 'ASTRO WELDER': HERO,
    'MED MK I': HERO, 'MED MK II': HERO, 'SURGEON': HERO, 'BACTA UNIT': HERO,
}

# Which camp each side FIGHTS.
FOE_CAMP = {'light': VILLAIN, 'dark': HERO}

L = 'light'
D = 'dark'

# fmt: (name, avatar, specialty, [signature])
LADDERS = {
    'tatooine': {
        L: [
            ('SAND RAIDER', 'SCOUT', 'beast', []),
            ('SWOOP GANGER', 'SMUGGLER', 'blaster', []),
            ('JAWA BOSS', 'SCOUT', 'tech', []),
            ('HUTT THUG', 'SMUGGLER', 'toxic', ['WOMP RAT']),
            ('SANDTROOPER', 'TROOPER', 'blaster', []),
            ('SLAVER', 'SMUGGLER', 'thermal', ['DEWBACK']),
            ('PIRATE ACE', 'SMUGGLER', 'ion', []),
            ('MAJORDOMO', 'SITH', 'dark', []),
            ('HUTT CAPTAIN', 'SMUGGLER', 'beast', ['KRAYT DRAGON']),
            ('HUNTER CHIEF', 'TROOPER', 'tech', ['BOUNTY DROID']),
            ('SLAVE LORD', 'SMUGGLER', 'thermal', []),
            ('DENGAR', 'TROOPER', 'blaster', ['DEATH WATCH', 'BOUNTY DROID', 'SEEKER']),
            ('BOBA FETT', 'TROOPER', 'blaster',
             ['DEATH WATCH', 'BOUNTY DROID', 'ASSASSIN', 'KRAYT DRAGON', 'SEEKER', 'DEATH WATCH']),
        ],
        D: [
            ('FARMHAND', 'SCOUT', 'beast', ['DEWLET']),
            ('DESERT GUIDE', 'SCOUT', 'blaster', []),
            ('MECHANIC', 'PILOT', 'tech', ['ASTRO MK I']),
            ('SMUGGLER', 'SMUGGLER', 'blaster', []),
            ('PODRACER', 'PILOT', 'ion', []),
            ('REBEL AGENT', 'SCOUT', 'beast', []),
            ('OLD HERMIT', 'JEDI', 'light', []),
            ('MANDO VET', 'SMUGGLER', 'blaster', ['PROTECTOR']),
            ('RIDGE RANGER', 'SCOUT', 'thermal', ['KRAYT DRAGON']),
            ('ASTRO TECH', 'PILOT', 'tech', ['ASTRO JET', 'ASTRO WELDER']),
            ('REBEL SNIPER', 'SCOUT', 'blaster', []),
            ('JAN ORS', 'PILOT', 'blaster', ['REBEL MAJOR', 'ASTRO JET', 'PROTECTOR']),
            ('KYLE KATARN', 'JEDI', 'light',
             ['JEDI KNIGHT', 'PROTECTOR', 'ASTRO JET', 'KRAYT DRAGON', 'REBEL MAJOR', 'JEDI MASTER']),
        ],
    },
    'naboo': {
        L: [
            ('TRADE GUARD', 'TROOPER', 'tech', ['BATTLE MK I']),
            ('BLOCKADER', 'TROOPER', 'blaster', []),
            ('POACHER', 'SCOUT', 'beast', []),
            ('DROID PILOT', 'TROOPER', 'tech', []),
            ('VICEROY AIDE', 'SMUGGLER', 'cold', ['FAMBAA']),
            ('TANK COMMAND', 'TROOPER', 'blaster', []),
            ('PALACE MOLE', 'SMUGGLER', 'dark', ['PALACE SPY']),
            ('NIGHTSISTER', 'SITH', 'dark', []),
            ('DROID GENL', 'TROOPER', 'tech', ['DROIDEKA']),
            ('SEA HUNTER', 'SCOUT', 'cold', ['SEA KILLER']),
            ('SITH ADEPT', 'SITH', 'blade', []),
            ('VENTRESS', 'SITH', 'blade', ['DARK JEDI', 'MAGNAGUARD', 'PALACE SPY']),
            ('DARTH MAUL', 'SITH', 'blade',
             ['SITH WARRIOR', 'MAGNAGUARD', 'DROIDEKA', 'INFILTRATOR', 'SEA KILLER', 'DARK JEDI']),
        ],
        D: [
            ('PALACE PAGE', 'PILOT', 'blaster', ['PALACE PAGE']),
            ('GUNGAN SCOUT', 'SCOUT', 'beast', ['KAADU']),
            ('HANDMAIDEN', 'PILOT', 'blaster', []),
            ('LAKE WARDEN', 'SCOUT', 'cold', ['OPEE']),
            ('ROYAL PILOT', 'PILOT', 'tech', []),
            ('GUNGAN GUARD', 'SCOUT', 'beast', ['FAMBAA']),
            ('DIPLOMAT', 'PILOT', 'light', ['AMBASSADOR']),
            ('JEDI ENVOY', 'JEDI', 'light', []),
            ('PALACE CAPT', 'PILOT', 'blaster', ['ROYAL GUARD']),
            ('GUNGAN GENL', 'SCOUT', 'cold', ['SEA KILLER']),
            ('JEDI SAGE', 'JEDI', 'light', []),
            ('JACEN SOLO', 'JEDI', 'beast', ['JEDI KNIGHT', 'SEA KILLER', 'FAMBAA']),
            ('JAINA SOLO', 'PILOT', 'light',
             ['JEDI MASTER', 'ROYAL GUARD', 'AMBASSADOR', 'SEA KILLER', 'JEDI KNIGHT', 'ASTRO JET']),
        ],
    },
    'hoth': {
        L: [
            ('SNOWTROOPER', 'TROOPER', 'cold', ['TROOPER']),
            ('PROBE TECH', 'TROOPER', 'tech', ['PROBE MK I']),
            ('AT GUNNER', 'TROOPER', 'blaster', []),
            ('ICE HUNTER', 'SCOUT', 'cold', ['WAMPA']),
            ('WALKER PILOT', 'TROOPER', 'ion', []),
            ('BLIZZARD SGT', 'TROOPER', 'blaster', ['IMP OFFICER']),
            ('FLEET ENSIGN', 'TROOPER', 'tech', ['VIPER PROBE']),
            ('DEATH SQUAD', 'TROOPER', 'cold', []),
            ('WALKER CAPT', 'TROOPER', 'blaster', ['SEEKER']),
            ('PROBE MASTER', 'TROOPER', 'ion', ['VIPER PROBE']),
            ('VADER GUARD', 'SITH', 'dark', []),
            ('VEERS', 'TROOPER', 'blaster', ['IMP OFFICER', 'SEEKER', 'WAMPA ALPHA']),
            ('DARTH VADER', 'SITH', 'dark',
             ['SITH LORD', 'IMP OFFICER', 'VIPER PROBE', 'WAMPA ALPHA', 'SEEKER', 'DARK JEDI']),
        ],
        D: [
            ('ECHO RECRUIT', 'SCOUT', 'blaster', ['CADET']),
            ('TAUN RIDER', 'SCOUT', 'beast', ['TAUNTAUN']),
            ('DECK CHIEF', 'PILOT', 'tech', ['ASTRO MK I']),
            ('SNOW RANGER', 'SCOUT', 'cold', []),
            ('ION GUNNER', 'PILOT', 'ion', []),
            ('ECHO MEDIC', 'PILOT', 'tech', ['MED MK II']),
            ('ROGUE PILOT', 'PILOT', 'blaster', ['REBEL MAJOR']),
            ('SHIELD CHIEF', 'PILOT', 'cold', []),
            ('ECHO GENERAL', 'PILOT', 'blaster', ['REBEL MAJOR']),
            ('ROGUE ACE', 'PILOT', 'tech', ['ASTRO JET']),
            ('JEDI SCOUT', 'JEDI', 'light', []),
            ('CORRAN HORN', 'PILOT', 'blaster', ['JEDI KNIGHT', 'ASTRO JET', 'REBEL MAJOR']),
            ('WEDGE', 'PILOT', 'blaster',
             ['REBEL MAJOR', 'ASTRO JET', 'WAMPA ALPHA', 'BACTA UNIT', 'REBEL MAJOR', 'ASTRO WELDER']),
        ],
    },
    'endor': {
        L: [
            ('BIKE SCOUT', 'SCOUT', 'blaster', ['SCOUT CADET']),
            ('BUNKER GUARD', 'TROOPER', 'tech', []),
            ('BEAST TAMER', 'SCOUT', 'beast', ['BLURRG']),
            ('MARAUDER', 'SMUGGLER', 'blade', []),
            ('PATROL SGT', 'SCOUT', 'blaster', ['BIKER SCOUT']),
            ('SWAMP WITCH', 'SITH', 'toxic', []),
            ('GARRISON LT', 'TROOPER', 'ion', []),
            ('MOON WARDEN', 'TROOPER', 'tech', []),
            ('FLEET CAPT', 'TROOPER', 'blaster', ['IMP OFFICER']),
            ('NOGHRI', 'SITH', 'blade', ['ASSASSIN']),
            ('ISD CAPTAIN', 'TROOPER', 'ion', []),
            ('PELLAEON', 'TROOPER', 'tech', ['IMP OFFICER', 'SEEKER', 'DROIDEKA']),
            ('THRAWN', 'TROOPER', 'blaster',
             ['IMP OFFICER', 'VIPER PROBE', 'SEEKER', 'GORAX', 'BIKER SCOUT', 'ASSASSIN']),
        ],
        D: [
            ('EWOK HUNTER', 'SCOUT', 'beast', ['PORGLET']),
            ('EWOK SCOUT', 'SCOUT', 'blaster', ['SCOUT CADET']),
            ('GLIDER ACE', 'SCOUT', 'beast', ['PORG']),
            ('STRIKE TEAM', 'SCOUT', 'blaster', []),
            ('EWOK SHAMAN', 'JEDI', 'light', ['PORG ELDER']),
            ('FOREST ELDER', 'SCOUT', 'beast', []),
            ('SABOTEUR', 'SCOUT', 'tech', ['GONK DROID']),
            ('EWOK CHIEF', 'SCOUT', 'blade', ['BOARWOLF']),
            ('STRIKE LEAD', 'SCOUT', 'blaster', ['PATHFINDER']),
            ('TREE WARDEN', 'SCOUT', 'beast', ['GORAX']),
            ('JEDI HEALER', 'JEDI', 'light', []),
            ('KYP DURRON', 'JEDI', 'light', ['JEDI KNIGHT', 'PATHFINDER', 'GORAX']),
            ('LUKE', 'JEDI', 'light',
             ['JEDI MASTER', 'ASTRO JET', 'PORG ELDER', 'PATHFINDER', 'GORAX', 'JEDI KNIGHT']),
        ],
    },
    'mustafar': {
        L: [
            ('LAVA MINER', 'SMUGGLER', 'thermal', ['EMBERLING']),
            ('DROIDSMITH', 'TROOPER', 'tech', ['BATTLE MK I']),
            ('INQUISITOR', 'SITH', 'dark', ['APPRENTICE']),
            ('FORGE BOSS', 'SMUGGLER', 'thermal', []),
            ('PURGE SGT', 'TROOPER', 'blaster', []),
            ('SITH ACOLYTE', 'SITH', 'dark', []),
            ('DARK ADEPT', 'SITH', 'blade', []),
            ('MINING BARON', 'SMUGGLER', 'thermal', ['MAGMA WYRM']),
            ('GRAND INQUIS', 'SITH', 'dark', ['GRAND INQUIS']),
            ('DROID WARDEN', 'TROOPER', 'tech', ['MAGNAGUARD']),
            ('MARAUDER', 'SITH', 'blade', []),
            ('JEREC', 'SITH', 'dark', ['GRAND INQUIS', 'DARK JEDI', 'MAGMA WYRM']),
            ('DARTH SION', 'SITH', 'dark',
             ['SITH LORD', 'GRAND INQUIS', 'MAGMA WYRM', 'DROIDEKA', 'DARK JEDI', 'MAGNAGUARD']),
        ],
        D: [
            ('LAVA RUNNER', 'SCOUT', 'thermal', ['EMBERLING']),
            ('RESCUE PILOT', 'PILOT', 'tech', []),
            ('ESCAPED WAIF', 'JEDI', 'light', []),
            ('FIRE WARDEN', 'SCOUT', 'thermal', []),
            ('REPAIR CHIEF', 'PILOT', 'tech', ['ASTRO WELDER']),
            ('JEDI SEEKER', 'JEDI', 'light', ['DEFECTOR']),
            ('CINDER TAMER', 'SCOUT', 'beast', ['CINDER WYRM']),
            ('JEDI GUARD', 'JEDI', 'blade', []),
            ('BATTLEMASTER', 'JEDI', 'blade', ['JEDI KNIGHT']),
            ('WANDERER', 'JEDI', 'light', ['WANDERER']),
            ('WATCHMAN', 'JEDI', 'light', []),
            ('JOLEE BINDO', 'JEDI', 'light', ['JEDI MASTER', 'WANDERER', 'MAGMA WYRM']),
            ('BASTILA', 'JEDI', 'light',
             ['JEDI MASTER', 'WANDERER', 'ASTRO WELDER', 'CINDER WYRM', 'JEDI KNIGHT', 'GRAY JEDI']),
        ],
    },
    'coruscant': {
        L: [
            ('SHOCKTROOPER', 'TROOPER', 'blaster', []),
            ('UNDERWORLDER', 'SMUGGLER', 'beast', ['MYNOCK']),
            ('SPY MAKER', 'TROOPER', 'tech', []),
            ('ISB AGENT', 'TROOPER', 'blaster', []),
            ('SWOOP BOSS', 'SMUGGLER', 'ion', []),
            ('CRIME LORD', 'SMUGGLER', 'dark', []),
            ('ISB COLONEL', 'TROOPER', 'tech', ['INFILTRATOR']),
            ('TRAITOR', 'SITH', 'dark', []),
            ('RED GUARD', 'TROOPER', 'blade', ['MAGNAGUARD']),
            ('EMPEROR HAND', 'SITH', 'blade', ['DARK JEDI']),
            ('SITH ADVISOR', 'SITH', 'dark', []),
            ('YSANNE ISARD', 'TROOPER', 'tech', ['IMP OFFICER', 'INFILTRATOR', 'ASSASSIN']),
            ('PALPATINE', 'SITH', 'dark',
             ['SITH LORD', 'DARK JEDI', 'GRAND INQUIS', 'MAGNAGUARD', 'INFILTRATOR', 'IMP OFFICER']),
        ],
        D: [
            ('TEMPLE GUARD', 'JEDI', 'light', ['YOUNGLING']),
            ('LOTH TAMER', 'SCOUT', 'beast', ['LOTH-KIT']),
            ('SENATE GUARD', 'PILOT', 'blaster', []),
            ('MED TECH', 'PILOT', 'tech', ['MED MK II']),
            ('SENTINEL', 'JEDI', 'blade', ['PADAWAN']),
            ('CONSULAR', 'JEDI', 'light', []),
            ('SENATOR', 'PILOT', 'light', ['AMBASSADOR']),
            ('ARCHIVIST', 'JEDI', 'light', []),
            ('BLADEMASTER', 'JEDI', 'blade', ['JEDI MASTER']),
            ('SURGEON GENL', 'PILOT', 'tech', ['SURGEON', 'BACTA UNIT']),
            ('COUNCIL SEAT', 'JEDI', 'light', []),
            ('MARA JADE', 'JEDI', 'blade', ['JEDI KNIGHT', 'LOTH-CAT', 'SURGEON']),
            ('LEIA ORGANA', 'JEDI', 'light',
             ['JEDI MASTER', 'AMBASSADOR', 'LOTH-CAT', 'BACTA UNIT', 'REBEL MAJOR', 'JEDI KNIGHT']),
        ],
    },
    'korriban': {
        L: [
            ('TOMB ROBBER', 'SMUGGLER', 'beast', ["TUK'ATA PUP"]),
            ('SITH STUDENT', 'SITH', 'dark', ['SITH HOPEFUL']),
            ('ACADEMY GRD', 'TROOPER', 'blaster', []),
            ('DROID HUNTER', 'TROOPER', 'tech', ['HUNTER MK I']),
            ('TOMB WARDEN', 'SITH', 'dark', ["TUK'ATA"]),
            ('SITH DUELIST', 'SITH', 'blade', ['ACOLYTE']),
            ('SHADOW HAND', 'SITH', 'tech', ['ASSASSIN']),
            ('SITH MASTER', 'SITH', 'dark', []),
            ('TOMB BEAST', 'SITH', 'beast', ['TERENTATEK']),
            ('DARK LORD', 'SITH', 'ion', ['SITH LORD']),
            ('OVERSEER', 'SITH', 'blade', ['SITH WARRIOR']),
            ('UTHAR WYNN', 'SITH', 'dark', ['SITH LORD', 'SITH WARRIOR', 'TERENTATEK']),
            ('DARTH MALAK', 'SITH', 'dark',
             ['SITH LORD', 'SITH WARRIOR', 'TERENTATEK', 'ASSASSIN', 'DARK JEDI', 'BOUNTY DROID']),
        ],
        D: [
            ('TOMB SCOUT', 'SCOUT', 'beast', []),
            ('JEDI PILGRIM', 'JEDI', 'light', ['YOUNGLING']),
            ('REPUB GUARD', 'SCOUT', 'blaster', []),
            ('HOLOCRON KPR', 'JEDI', 'light', []),
            ('VALLEY GUIDE', 'SCOUT', 'beast', []),
            ('REDEEMED ONE', 'JEDI', 'blade', ['REDEEMED']),
            ('REPUB ENGNR', 'PILOT', 'tech', []),
            ('GRAY WARDEN', 'JEDI', 'light', ['GRAY JEDI']),
            ('JEDI SHADOW', 'JEDI', 'blade', []),
            ('BATTLE MEDIC', 'PILOT', 'tech', ['BACTA UNIT']),
            ('EXILE', 'JEDI', 'light', ['GRAY JEDI']),
            ('KREIA', 'JEDI', 'light', ['GRAY JEDI', 'WANDERER', 'REDEEMED']),
            ('REVAN', 'JEDI', 'light',
             ['GRAY JEDI', 'JEDI MASTER', 'WANDERER', 'REDEEMED', 'ASTRO JET', 'JEDI KNIGHT']),
        ],
    },
}

# The named lieutenants and bosses, per sector and side, as THEME.md lists them (panel
# names). gen_ladders.py asserts the table above agrees, so the two cannot drift.
NAMED = {
    'tatooine':  {L: ('DENGAR', 'BOBA FETT'), D: ('JAN ORS', 'KYLE KATARN')},
    'naboo':     {L: ('VENTRESS', 'DARTH MAUL'), D: ('JACEN SOLO', 'JAINA SOLO')},
    'hoth':      {L: ('VEERS', 'DARTH VADER'), D: ('CORRAN HORN', 'WEDGE')},
    'endor':     {L: ('PELLAEON', 'THRAWN'), D: ('KYP DURRON', 'LUKE')},
    'mustafar':  {L: ('JEREC', 'DARTH SION'), D: ('JOLEE BINDO', 'BASTILA')},
    'coruscant': {L: ('YSANNE ISARD', 'PALPATINE'), D: ('MARA JADE', 'LEIA ORGANA')},
    'korriban':  {L: ('UTHAR WYNN', 'DARTH MALAK'), D: ('KREIA', 'REVAN')},
}
