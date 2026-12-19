#!/usr/bin/env python3
"""Fail if anything the player can SEE still says Pokemon.

StarGotchi is a fork of TamaPoke, and a leftover "POKEDEX" on a menu or a
PIKACHU in a roster is the kind of thing that survives a re-theme because
nobody opens that one screen. This checks what reaches a player:

  * every C string literal in the firmware (*.ino, *.cpp, *.h), with the
    comments stripped first -- the comments may say what the code used to
    be, the strings may not;
  * the web installer: index.html, its scripts and the manifests.

It looks for "poke"/"pokemon"/"pokedex"/"pokeball" in any case, and for the
names of the first 251 Pokemon as whole UPPERCASE words, which is how the
firmware wrote species names. The credit to TamaPoke, the project this was
forked from, is the one allowed mention.

    python3 tools/check_no_poke.py      # exit 1 and list every hit

run.sh runs it with the tests.
"""
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

POKE = re.compile(r'pok[e\u00e9]', re.I)
ALLOWED = re.compile(r'TamaPoke', re.I)     # the attribution to the upstream project

# Gen 1-2 names (no punctuation ones), as the firmware wrote them.
NAMES = set("""
    ABRA AERODACTYL AIPOM ALAKAZAM AMPHAROS ARBOK ARCANINE ARIADOS ARTICUNO AZUMARILL
    BAYLEEF BEEDRILL BELLOSSOM BELLSPROUT BLASTOISE BLISSEY BULBASAUR BUTTERFREE CATERPIE
    CELEBI CHANSEY CHARIZARD CHARMANDER CHARMELEON CHIKORITA CHINCHOU CLEFABLE CLEFAIRY
    CLEFFA CLOYSTER CORSOLA CROBAT CROCONAW CUBONE CYNDAQUIL DELIBIRD DEWGONG DIGLETT DITTO
    DODRIO DODUO DONPHAN DRAGONAIR DRAGONITE DRATINI DROWZEE DUGTRIO DUNSPARCE EEVEE EKANS
    ELECTABUZZ ELECTRODE ELEKID ENTEI ESPEON EXEGGCUTE EXEGGUTOR FARFETCHD FEAROW FERALIGATR
    FLAAFFY FLAREON FORRETRESS FURRET GASTLY GENGAR GEODUDE GIRAFARIG GLIGAR GLOOM GOLBAT
    GOLDEEN GOLDUCK GOLEM GRANBULL GRAVELER GRIMER GROWLITHE GYARADOS HAUNTER HERACROSS
    HITMONCHAN HITMONLEE HITMONTOP HOOTHOOT HOPPIP HORSEA HOUNDOOM HOUNDOUR HYPNO IGGLYBUFF
    IVYSAUR JIGGLYPUFF JOLTEON JUMPLUFF JYNX KABUTO KABUTOPS KADABRA KAKUNA KANGASKHAN
    KINGDRA KINGLER KOFFING KRABBY LANTURN LAPRAS LARVITAR LEDIAN LEDYBA LICKITUNG LUGIA
    MACHAMP MACHOKE MACHOP MAGBY MAGCARGO MAGIKARP MAGMAR MAGNEMITE MAGNETON MANKEY MANTINE
    MAREEP MARILL MAROWAK MEGANIUM MEOWTH METAPOD MEW MEWTWO MILTANK MISDREAVUS MOLTRES MUK
    MURKROW NATU NIDOKING NIDOQUEEN NIDORINA NIDORINO NINETALES NOCTOWL OCTILLERY ODDISH
    OMANYTE OMASTAR ONIX PARAS PARASECT PERSIAN PHANPY PICHU PIDGEOT PIDGEOTTO PIDGEY
    PIKACHU PILOSWINE PINECO PINSIR POLITOED POLIWAG POLIWHIRL POLIWRATH PONYTA PORYGON
    PRIMEAPE PSYDUCK PUPITAR QUAGSIRE QUILAVA QWILFISH RAICHU RAIKOU RAPIDASH RATICATE
    RATTATA REMORAID RHYDON RHYHORN SANDSHREW SANDSLASH SCIZOR SCYTHER SEADRA SEAKING SEEL
    SENTRET SHELLDER SHUCKLE SKARMORY SKIPLOOM SLOWBRO SLOWKING SLOWPOKE SLUGMA SMEARGLE
    SMOOCHUM SNEASEL SNORLAX SNUBBULL SPEAROW SPINARAK SQUIRTLE STANTLER STARMIE STARYU
    STEELIX SUDOWOODO SUICUNE SUNFLORA SUNKERN SWINUB TANGELA TAUROS TEDDIURSA TENTACOOL
    TENTACRUEL TOGEPI TOGETIC TOTODILE TYPHLOSION TYRANITAR TYROGUE UMBREON UNOWN URSARING
    VAPOREON VENOMOTH VENONAT VENUSAUR VICTREEBEL VILEPLUME VOLTORB VULPIX WARTORTLE WEEDLE
    WEEPINBELL WEEZING WIGGLYTUFF WOBBUFFET WOOPER XATU YANMA ZAPDOS ZUBAT
""".split())
NAME_RE = re.compile(r'\b(' + '|'.join(sorted(NAMES, key=len, reverse=True)) + r')\b')

STRING = re.compile(r'"(?:[^"\\\n]|\\.)*"')


def strip_c_comments(text):
    """Blank out // and /* */ comments, leaving string literals alone."""
    out, i, n = [], 0, len(text)
    while i < n:
        c = text[i]
        if c == '"' or c == "'":
            j = i + 1
            while j < n and text[j] != c:
                j += 2 if text[j] == '\\' else 1
            out.append(text[i:j + 1]); i = j + 1
        elif text.startswith('//', i):
            j = text.find('\n', i)
            j = n if j < 0 else j
            i = j
        elif text.startswith('/*', i):
            j = text.find('*/', i + 2)
            j = n if j < 0 else j + 2
            out.append('\n' * text.count('\n', i, j)); i = j
        else:
            out.append(c); i += 1
    return ''.join(out)


def hits_in(text):
    for m in POKE.finditer(ALLOWED.sub('', text)):
        yield m.group(0)
    for m in NAME_RE.finditer(text):
        yield m.group(0)


def check_c(path, problems):
    text = strip_c_comments(open(path, encoding='utf-8', errors='replace').read())
    for ln, line in enumerate(text.split('\n'), 1):
        for lit in STRING.findall(line):
            for h in hits_in(lit):
                problems.append(f'{os.path.relpath(path, ROOT)}:{ln}: {h!r} in {lit}')


def check_web(path, problems):
    text = open(path, encoding='utf-8', errors='replace').read()
    # HTML comments are not shown
    text = re.sub(r'<!--.*?-->', lambda m: '\n' * m.group(0).count('\n'), text, flags=re.S)
    for ln, line in enumerate(text.split('\n'), 1):
        for h in hits_in(line):
            problems.append(f'{os.path.relpath(path, ROOT)}:{ln}: {h!r}: {line.strip()[:100]}')


# The life-sim words (thread 9): the TamaPoke holidays, items and places that the re-theme
# replaced. Checked only in the StrIds that thread owns -- other threads re-theme the rest
# (scenery names, minigames, the pens), and thread 11's final pass can widen the prefixes.
OFF_THEME = re.compile(r'\b(santa|witch|pumpkins?|christmas|halloween|easter|valentine|berry|berries|'
                       r'nursery|pirate|viking|rubber duck|beach ball|piggy|grandma|homework|sandcastle|'
                       r'capsule|ribbon)\b', re.I)
LIFE_PREFIXES = ('S_TK_', 'S_TALK_', 'S_MIS_', 'S_MISD_', 'S_QUEST_', 'S_QD_', 'S_QK_', 'S_QKD_',
                 'S_HAT_', 'S_ACC_', 'S_FOOD_', 'S_DEC_', 'S_FURN_', 'S_LETTER_', 'S_GIFT_', 'S_JOB_',
                 'S_RIB_', 'S_CHORE_', 'S_BERRY_', 'S_WISH_', 'S_TRO_')
LIFE_SKIP = {'S_TK_NURSERY_1', 'S_TK_NURSERY_2'}   # the pens are thread 6's


def life_strings():
    """(StrId, text) for the positional table, by reading i18n.h and i18n.cpp."""
    h = open(os.path.join(ROOT, 'i18n.h')).read()
    body = h[h.index('enum StrId'):]
    body = re.sub(r'//[^\n]*', '', body[body.index('{') + 1: body.index('STR_COUNT')])
    ids = [t.strip() for t in body.split(',') if t.strip()]
    src = open(os.path.join(ROOT, 'i18n.cpp')).read()
    a = src.index('STRINGS[LANG_COUNT][STR_COUNT]')
    a = src.index('{', src.index('{', a) + 1) + 1
    seg = strip_c_comments(src[a:src.index('\n  }\n};', a)])
    lits = STRING.findall(seg)
    if len(lits) != len(ids):
        return None, f'i18n: {len(ids)} ids but {len(lits)} strings'
    return list(zip(ids, (l[1:-1] for l in lits))), None


def check_life(problems):
    pairs, err = life_strings()
    if err:
        problems.append(err)
        return
    for sid, text in pairs:
        if sid in LIFE_SKIP or not sid.startswith(LIFE_PREFIXES):
            continue
        m = OFF_THEME.search(text)
        if m:
            problems.append(f'i18n.cpp: {sid} still says {m.group(0)!r}: "{text}"')


def main():
    problems = []
    check_life(problems)
    for f in sorted(os.listdir(ROOT)):
        if f.endswith(('.ino', '.cpp', '.h')):
            check_c(os.path.join(ROOT, f), problems)
    web = os.path.join(ROOT, 'web')
    for f in sorted(os.listdir(web)):
        if f.endswith(('.html', '.js', '.json')):
            check_web(os.path.join(web, f), problems)
    if problems:
        print('Pokemon (or a TamaPoke life-sim word) is still visible to the player:')
        for p in problems:
            print('  ' + p)
        sys.exit(1)
    print('check_no_poke: nothing the player sees says Pokemon')


if __name__ == '__main__':
    main()
