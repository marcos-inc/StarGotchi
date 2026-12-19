#!/usr/bin/env python3
"""Regenerate the data tables in docs/THEME.md from tools/sw_data.py (and the ladders
from tools/sw_ladders.py).

The roster, the affinity chart and the ability list in the theme bible are
DERIVED, never hand-copied: a second description of the roster is exactly
how a helper ends up with its own stale copy of a list (CLAUDE.md, trap 2).
Everything between

    <!-- BEGIN GENERATED: name -->  ...  <!-- END GENERATED: name -->

is rewritten; the prose around it is left alone.

    python3 tools/gen_theme_tables.py          # rewrite docs/THEME.md
    python3 tools/gen_theme_tables.py --check  # exit 1 if it is out of date
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sw_data as S  # noqa: E402

DOC = os.path.join(HERE, '..', 'docs', 'THEME.md')
CAT = {S.MC_PHYS: 'physical', S.MC_SPEC: 'ranged', S.MC_STATUS: 'status'}


def aff(e):
    return e['a1'] + ('/' + e['a2'] if e['a2'] else '')


def roster():
    out = []
    by_num = {i + 1: e for i, e in enumerate(S.DEX)}
    into = {}
    for i, e in enumerate(S.DEX):
        if e['evolvesTo']:
            into.setdefault(e['evolvesTo'], []).append(i + 1)
    for f, t, kind, tag in S.branches():
        into.setdefault(t, []).append(f)
    for key, label, _scene in S.SECTORS:
        nums = [n for n, e in by_num.items() if e['sector'] == key]
        out.append(f'\n#### {label.title()} ({len(nums)})\n')
        out.append('| # | Name | Class | Affinity | Rarity (base forms) | Stage | Grows from |')
        out.append('|---|---|---|---|---|---|---|')
        for n in nums:
            e = by_num[n]
            src = ', '.join(by_num[f]['name'] for f in sorted(set(into.get(n, []))))
            star = ' (starter)' if e.get('starter') else ''
            out.append(f"| {n} | {e['name']}{star} | {e['cls']} | {aff(e)} | "
                       f"{e['rarity'] or '-'} | {e['stage'] + 1} | {src or '-'} |")
    counts = {c: sum(1 for e in S.DEX if e['cls'] == c) for c in S.CLASSES}
    head = (f"**{S.DEX_COUNT} companions**: " +
            ', '.join(f'{counts[c]} {c}s' for c in S.CLASSES) + '.')
    return head + '\n' + '\n'.join(out)


def branches():
    by_num = {i + 1: e for i, e in enumerate(S.DEX)}
    out = ['| From | To | Decided by |', '|---|---|---|']
    for f, t, kind, tag in S.branches():
        how = f'{tag} alignment' if kind == 'align' else f'fitted part: {tag}'
        out.append(f"| {by_num[f]['name']} | {by_num[t]['name']} | {how} |")
    return '\n'.join(out)


def affinities():
    names = S.AFF_NAMES
    out = ['| Affinity | Colour | Strong against (2x) | Resisted by (1/2x) | No effect on |',
           '|---|---|---|---|---|']
    for n, col, _light in S.AFFINITIES:
        row = S.CHART.get(n, {})
        strong = ', '.join(d for d in names if row.get(d) == 2) or '-'
        weak = ', '.join(d for d in names if row.get(d) == 0.5) or '-'
        none = ', '.join(d for d in names if row.get(d) == 0) or '-'
        out.append(f'| {n} | `{col}` | {strong} | {weak} | {none} |')
    return '\n'.join(out)


def abilities():
    out = ['| # | Ability | Affinity | Kind | Power | Accuracy | Note |',
           '|---|---|---|---|---|---|---|']
    for i, a in enumerate(S.ABILITIES):
        name, af, cat, pw, acc = a[:5]
        note = a[12] if len(a) > 12 else ''
        out.append(f"| {i + 1} | {name} | {af} | {CAT[cat]} | {pw or '-'} | "
                   f"{acc or 'never misses'} | {note} |")
    return '\n'.join(out)


def first_boot():
    out = ['| Side | Creature | Droid | Recruit |', '|---|---|---|---|']
    for side, by_cls in S.FIRST_BOOT.items():
        out.append(f'| {side} | ' + ' | '.join(', '.join(by_cls[c]) for c in S.CLASSES) + ' |')
    return '\n'.join(out)


def ladders():
    import gen_ladders
    return gen_ladders.theme_table()


BLOCKS = {'roster': roster, 'branches': branches, 'affinities': affinities,
          'abilities': abilities, 'first-boot': first_boot, 'ladders': ladders}


def render(text):
    for name, fn in BLOCKS.items():
        pat = re.compile(r'(<!-- BEGIN GENERATED: %s -->\n).*?(<!-- END GENERATED: %s -->)'
                         % (re.escape(name), re.escape(name)), re.S)
        if not pat.search(text):
            sys.exit(f'docs/THEME.md has no GENERATED block named {name!r}')
        text = pat.sub(lambda m: m.group(1) + fn() + '\n' + m.group(2), text)
    return text


def main():
    old = open(DOC).read()
    new = render(old)
    if '--check' in sys.argv:
        if new != old:
            print('docs/THEME.md is out of date: run python3 tools/gen_theme_tables.py')
            sys.exit(1)
        print('docs/THEME.md tables match sw_data.py')
        return
    open(DOC, 'w').write(new)
    print('wrote docs/THEME.md')


if __name__ == '__main__':
    main()
