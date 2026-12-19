#!/usr/bin/env python3
"""Generates trainers.h: the boss ladders, one per sector PER SIDE.

    python3 tools/gen_ladders.py           # write trainers.h
    python3 tools/gen_ladders.py --check   # exit 1 if trainers.h is stale or a rule is broken
    python3 tools/gen_ladders.py --print   # the ladders as text, squads included

The ladders themselves (names, avatars, specialties, signature squads) are hand-authored in
tools/sw_ladders.py; the companions come from tools/sw_data.py. This file turns them into
squads with a level ramp and checks the rules that keep a ladder honest:

  - a form is never fielded below the level it grows at (no level 12 KRAYT DRAGON, and a
    branch counts too: no level 20 JEDI MASTER);
  - at least half of every squad has the opponent's specialty affinity;
  - a villain (what the Light side fights) never brings a hero, and a hero never brings a
    villain (sw_ladders.CAMP);
  - names are at most 12 characters, and the lieutenant and the boss of every ladder are
    the THEME.md names (sw_ladders.NAMED);
  - NO PLACEHOLDER LEAD: the companion a fight opens on must have its own drawn sprite once
    its class's art has landed (tools/sprites_sw/species/ or recruits/). A class with no
    drawn art at all is still all placeholders and is reported, not failed.
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sw_data import DEX, SECTORS, AFF_NAMES, LEGENDARY, LINES, stats_for  # noqa: E402
import sw_ladders as LD  # noqa: E402

OUT = os.path.join(HERE, '..', 'trainers.h')
SIDES = ['light', 'dark']
NAME_MAX = 12
BY_NAME = {d['name']: i + 1 for i, d in enumerate(DEX)}


# ---------------------------------------------------------------- growth
def _parents():
    par = {}
    for i, d in enumerate(DEX):
        if d['evolvesTo']:
            par[d['evolvesTo']] = i + 1
        if d.get('branchFrom'):
            par[i + 1] = d['branchFrom']
    return par


PARENT = _parents()
CHILDREN = {}
for _c, _p in PARENT.items():
    CHILDREN.setdefault(_p, []).append(_c)


def reach(n):
    """The level a companion must be to BE this form (1 for a first form)."""
    p = PARENT.get(n)
    return DEX[p - 1]['evolveLevel'] if p else 1


def camp(n):
    return LD.CAMP.get(DEX[n - 1]['name'], 'neutral')


def allowed(n, side):
    """May an opponent on this side's ladder field companion n?"""
    foe = LD.FOE_CAMP[side]
    c = camp(n)
    return c == 'neutral' or c == foe


def lowered(n, level, side):
    """The most grown form of n's line, on n's own path, that `level` can reach."""
    while n and reach(n) > level:
        n = PARENT.get(n)
    return n if n and allowed(n, side) else None


def terminal(n, level, side):
    """True if n is as grown as this side can take it at `level`."""
    return not any(reach(c) <= level and allowed(c, side) for c in CHILDREN.get(n, []))


LEGEND_FILL_LV = 50   # below this, legendaries appear only as somebody's signature


def power(n):
    return sum(stats_for(DEX[n - 1]))


def has_aff(n, a):
    d = DEX[n - 1]
    return d['a1'] == a or d['a2'] == a


def candidates(level, side, spec=None, sector=None):
    out = []
    for n in range(1, len(DEX) + 1):
        d = DEX[n - 1]
        if reach(n) > level or not allowed(n, side) or not terminal(n, level, side):
            continue
        if spec and not has_aff(n, spec):
            continue
        if sector and d['sector'] != sector:
            continue
        out.append(n)
    # A legendary is a boss's signature, never filler on an early rung.
    if level < LEGEND_FILL_LV:
        out = [n for n in out if LINES[DEX[n - 1]['line']]['rarity'] != LEGENDARY]
    # strongest first (base-stat total), so filler is the best a pool has at that level
    out.sort(key=lambda n: (-power(n), n))
    return out


# ---------------------------------------------------------------- squads
def build_row(sector, side, idx, row):
    name, avatar, spec, sig = row
    if idx < 8:
        lv, count = LD.RUNG_LV[idx], LD.RUNG_COUNT[idx]
    elif idx < 12:
        lv, count = LD.ELITE_LV[idx - 8], LD.ELITE_COUNT[idx - 8]
    else:
        lv, count = LD.BOSS_LV, LD.BOSS_COUNT
    # the ace comes out LAST at the top level; the lead first, two levels per slot lower
    levels = [max(2, lv - (count - 1 - k) * 2) for k in range(count)]
    need_spec = math.ceil(count / 2)

    # Signature companions take the TOP slots, the first-named as the ace.
    sig_slots = {}
    for j, sname in enumerate(sig[:count]):
        if sname not in BY_NAME:
            sys.exit('%s %s: signature %r is not a companion' % (sector, name, sname))
        slot = count - 1 - j
        n = lowered(BY_NAME[sname], levels[slot], side)
        if n:
            sig_slots[slot] = n

    team = [None] * count
    for s, n in sig_slots.items():
        team[s] = n
    used = set(sig_slots.values())

    def pool_for(slot, want_spec):
        lvl = levels[slot]
        pools = []
        if want_spec:
            pools += [candidates(lvl, side, spec, sector), candidates(lvl, side, spec)]
        pools += [candidates(lvl, side, None, sector), candidates(lvl, side)]
        return pools

    def pick(slot, want_spec):
        rot = idx * 3 + slot
        for pool in pool_for(slot, want_spec):
            fresh = [n for n in pool if n not in used]
            if fresh:
                top = fresh[:3]          # vary between ladders, but only among the strongest
                return top[rot % len(top)]
        for pool in pool_for(slot, want_spec):
            if pool:
                return pool[rot % len(pool)]
        return None

    # Fill from the top down so the stronger slots get first choice.
    for slot in range(count - 1, -1, -1):
        if team[slot] is not None:
            continue
        have = sum(1 for n in team if n is not None and has_aff(n, spec))
        empty = sum(1 for n in team if n is None)
        want = have < need_spec and (need_spec - have) >= 1 and empty > 0
        n = pick(slot, want)
        if n is None:
            sys.exit('%s %s %s: nothing can fill slot %d at level %d' % (sector, side, name, slot, levels[slot]))
        team[slot] = n
        used.add(n)
    return dict(name=name, avatar=avatar, spec=spec, sector=sector, side=side, idx=idx,
                team=list(zip(team, levels)))


def build_all():
    out = {}
    for key, _nm, _scene in SECTORS:
        for side in SIDES:
            rows = LD.LADDERS[key][side]
            if len(rows) != 13:
                sys.exit('%s %s: %d rows, want 13' % (key, side, len(rows)))
            out[(key, side)] = [build_row(key, side, i, r) for i, r in enumerate(rows)]
    return out


# ---------------------------------------------------------------- art (lead rule)
def own_art():
    """Names of companions with their own drawn sprite, and the classes that have any."""
    slugs = set()
    for sub in ('species', 'recruits'):
        d = os.path.join(HERE, 'sprites_sw', sub)
        if os.path.isdir(d):
            slugs |= {f[:-3] for f in os.listdir(d) if f.endswith('.py') and not f.startswith('_')}
    drawn = set()
    for i, d in enumerate(DEX):
        if re.sub(r'[^a-z0-9]', '_', d['name'].lower()) in slugs:
            drawn.add(i + 1)
    classes = {DEX[n - 1]['cls'] for n in drawn}
    return drawn, classes


def lead_problems(ladders, drawn, classes):
    """(failures, notes): leads with placeholder art whose class HAS drawn art fail."""
    fails, notes = [], []
    for (sector, side), rows in ladders.items():
        for r in rows:
            lead = r['team'][0][0]
            if lead in drawn:
                continue
            msg = '%s %s %s: lead %s is placeholder art' % (sector, side, r['name'], DEX[lead - 1]['name'])
            (fails if DEX[lead - 1]['cls'] in classes else notes).append(msg)
    return fails, notes


# ---------------------------------------------------------------- rules
def rule_problems(ladders):
    bad = []
    for (sector, side), rows in ladders.items():
        lt, boss = LD.NAMED[sector][side]
        if rows[11]['name'] != lt or rows[12]['name'] != boss:
            bad.append('%s %s: lieutenant/boss are %s/%s, THEME.md says %s/%s'
                       % (sector, side, rows[11]['name'], rows[12]['name'], lt, boss))
        for r in rows:
            if len(r['name']) > NAME_MAX or not r['name'].isascii():
                bad.append('%s %s: name %r is over %d characters' % (sector, side, r['name'], NAME_MAX))
            if r['spec'] not in AFF_NAMES:
                bad.append('%s %s %s: no affinity %r' % (sector, side, r['name'], r['spec']))
            spec_n = sum(1 for n, _ in r['team'] if has_aff(n, r['spec']))
            if spec_n * 2 < len(r['team']):
                bad.append('%s %s %s: only %d of %d share the specialty %s'
                           % (sector, side, r['name'], spec_n, len(r['team']), r['spec']))
            for n, lv in r['team']:
                if lv < reach(n):
                    bad.append('%s %s %s: %s at level %d, grows at %d'
                               % (sector, side, r['name'], DEX[n - 1]['name'], lv, reach(n)))
                if not allowed(n, side):
                    bad.append('%s %s %s: fields %s, from the wrong camp'
                               % (sector, side, r['name'], DEX[n - 1]['name']))
        # every row named once in a ladder
        names = [r['name'] for r in rows]
        if len(set(names)) != len(names):
            bad.append('%s %s: a name repeats' % (sector, side))
    return bad


# ---------------------------------------------------------------- output
def c_ident(s):
    return re.sub(r'[^A-Z0-9]', '_', s.upper())


def render_h(ladders):
    o = ['#pragma once\n#include <stdint.h>\n#include "dex.h"\n\n',
         '// GENERATED by tools/gen_ladders.py from tools/sw_ladders.py + tools/sw_data.py - do not edit.\n',
         '//\n// The boss ladders: one per sector PER SIDE (docs/THEME.md, "Bosses"). The Light side\n',
         '// fights Imperial, Sith and criminal bosses; the Dark side fights Jedi, Rebel and\n',
         '// Republic heroes. The firmware picks the set for the player\'s side in ONE place\n',
         '// (TRAINER_SETS in StarGotchi.ino); nothing else should index LADDERS by hand.\n\n',
         '#define TRAINER_TEAM_MAX 6\n#define MAX_TRAINER_LEVEL 100\n\n',
         'struct TrainerMon {\n  uint16_t dex;      // NOT uint8_t\n  uint8_t level;\n};\n\n',
         'struct Trainer {\n  const char *name;    // the panel name, <= 12 characters; a named boss\'s\n'
         '                       // portrait is found by it (portraitFind)\n'
         '  const char *place;   // the sector the fight is in\n'
         '  uint8_t type;        // the specialty affinity: squad, insignia colour, backdrop\n'
         '  uint8_t count;\n  TrainerMon team[TRAINER_TEAM_MAX];\n'
         '  const char *avatar;  // AVATARS[].name drawn for a titled opponent, and the\n'
         '                       // fallback for a named one with no portrait\n};\n\n',
         '// index 0-7 are the insignia rungs, 8-11 the elite four (11 = the lieutenant),\n'
         '// 12 the sector boss\n'
         '#define TRAINER_COUNT 13\n#define TRAINER_GYMS 8\n#define TRAINER_ELITE4 4\n\n',
         'struct TrainerSet {\n  const Trainer *list;\n  const char *region;\n};\n\n']
    for side in SIDES:
        for key, nm, _ in SECTORS:
            rows = ladders[(key, side)]
            o.append('static const Trainer TRAINERS_%s_%s[TRAINER_COUNT] = {\n' % (side.upper(), nm))
            for r in rows:
                mons = ','.join('{%d,%d}' % (n, lv) for n, lv in r['team'])
                o.append('  { "%s", "%s", T_%s, %d, { %s }, "%s" },\n'
                         % (r['name'], nm, r['spec'].upper(), len(r['team']), mons, r['avatar']))
            o.append('};\n\n')
    o.append('// One ladder per sector, in the same order as REGIONS in dex.h, per side\n'
             '// (SIDE_LIGHT = 0, SIDE_DARK = 1, as pet.h stores it).\n')
    o.append('#define GYM_REGIONS %d\n#define LADDER_SIDES 2\n' % len(SECTORS))
    o.append('static const TrainerSet LADDERS[LADDER_SIDES][GYM_REGIONS] = {\n')
    for side in SIDES:
        o.append('  {\n')
        for key, nm, _ in SECTORS:
            o.append('    { TRAINERS_%s_%s, "%s" },\n' % (side.upper(), nm, nm))
        o.append('  },\n')
    o.append('};\n\n')
    o.append('// The ladders the player FIGHTS: their side\'s set. Defined once, in StarGotchi.ino\n'
             '// (it reads pet.side()); every screen, the battle and the tests ask this one name, so\n'
             '// the side is never decided twice.\n'
             'const TrainerSet *ladderSets();\n#define TRAINER_SETS (ladderSets())\n\n')
    o.append('// Who may field whom, for roster_test: 0 neutral, 1 hero (the Dark side fights them),\n'
             '// 2 villain (the Light side fights them). From sw_ladders.CAMP.\n'
             '#define CAMP_NEUTRAL 0\n#define CAMP_HERO 1\n#define CAMP_VILLAIN 2\n')
    vals = [{'neutral': 0, 'hero': 1, 'villain': 2}[camp(n)] for n in range(1, len(DEX) + 1)]
    o.append('static const uint8_t DEX_CAMP[DEX_COUNT + 1] = { 0, %s };\n\n' % ', '.join(map(str, vals)))
    o.append('// Hard mode reruns the same ladder with perfect IVs and a smarter AI.\n'
             '#define HARD_IV 31\n#define EASY_IV 16\n')
    return ''.join(o)


def theme_table(ladders=None):
    """The ladder tables for docs/THEME.md (gen_theme_tables.py calls this)."""
    ladders = ladders or build_all()
    out = []
    for key, nm, _ in SECTORS:
        out.append('#### %s\n' % nm.title())
        out.append('| # | Light side fights | Squad | Dark side fights | Squad |')
        out.append('|---|---|---|---|---|')
        for i in range(13):
            cells = []
            for side in SIDES:
                r = ladders[(key, side)][i]
                sq = ', '.join('%s %d' % (DEX[n - 1]['name'], lv) for n, lv in r['team'])
                cells += ['%s (%s)' % (r['name'], r['spec']), sq]
            rank = str(i + 1) if i < 8 else ('E%d' % (i - 7) if i < 11 else ('LT' if i == 11 else 'BOSS'))
            out.append('| %s | %s |' % (rank, ' | '.join(cells)))
        out.append('')
    return '\n'.join(out).rstrip()


def main():
    ladders = build_all()
    bad = rule_problems(ladders)
    drawn, classes = own_art()
    fails, notes = lead_problems(ladders, drawn, classes)
    if '--print' in sys.argv:
        for (key, side), rows in ladders.items():
            print('==', key, side)
            for r in rows:
                print('  %-13s %-8s %s' % (r['name'], r['spec'],
                      ', '.join('%s %d' % (DEX[n - 1]['name'], lv) for n, lv in r['team'])))
    for b in bad + fails:
        print('FAIL ', b)
    if notes:
        print('note: %d leads are placeholder art in classes with no drawn art yet' % len(notes))
    if bad or fails:
        sys.exit(1)
    text = render_h(ladders)
    if '--check' in sys.argv:
        if open(OUT).read() != text:
            print('trainers.h is out of date: run python3 tools/gen_ladders.py')
            sys.exit(1)
        print('trainers.h matches sw_ladders.py; every ladder rule holds')
        return
    if '--print' in sys.argv:
        return
    open(OUT, 'w').write(text)
    print('saved', os.path.normpath(OUT))


if __name__ == '__main__':
    main()
