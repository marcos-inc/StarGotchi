"""The recruits' heads: hand-typed 14-wide grids, facing right (three-quarter view).

A head is a dict:
  rows   the grid (14 wide). Keys: s skin, S skin shade, z mouth/markings,
         h hair, H hair shade, x tattoo/markings, plus any gear keys
         (a/A/W armour, v/V visor, c/C accent, r/R robe, t/T tunic, f/F fur, m/M metal, y gold).
  eyes   where the eyes go, head-relative: a list of (x, y, kind) where kind is
         'dot' (1x2 dark eye), 'big' (Rodian: 2x3 with a glint), 'visor' (a glint
         that dims to blink), 'glow' (a lit eye, Sith yellow / mask red: key 'E'),
         or 'none'.
  back   optional rows drawn BEHIND the body but riding with the head (lekku, a
         hood's fall, a braid hanging behind), with its own (dx, dy) offset.
  dy     optional: how many rows the grid starts ABOVE the standard head top
         (a tall helmet, horns), so the face stays in the same place on the body.

The head grid's row 13 sits on the shoulders: the body draws first and the head
covers the neck.
"""

# -------------------------------------------------------------- humans

HUMAN_SHORT = dict(rows=[
    "....hhhhhh....",
    "..hhhhhhhhhh..",
    ".hhhhhhhhhhhh.",
    ".hhhhhhhhhhhhh",
    "hhhhhhhhhhhhhh",
    "hhhhhhhshhhhhh",
    "hhhhhsssssssshh"[:14],
    "hhhHssssssssss",
    "hHHSssssssssss",
    "HHsSSsssssssss",
    ".HSsSssssssss.",
    "..SSsssssssz..",
    "...SSsssssss..",
    ".....SSSSSS...",
], eyes=[(7, 7, 'dot'), (11, 7, 'dot')])

# youngling: close-cropped, one little braid tuft at the back
HUMAN_CROP = dict(rows=[
    "..............",
    "....HHHHHH....",
    "..HHhhhhhhHH..",
    ".HhhhhhhhhhhH.",
    ".Hhhhhhhhhhhhh",
    "Hhhhhhhhhhhhhh",
    "HhhhhssssssssH"[:14],
    "HhhSssssssssss",
    "HhSSssssssssss",
    ".HsSSsssssssss",
    ".HSsSssssssss.",
    "..SSsssssssz..",
    "...SSsssssss..",
    ".....SSSSSS...",
], eyes=[(7, 7, 'dot'), (11, 7, 'dot')],
    back=dict(rows=["hh", "hH", ".h", ".H", ".h"], dx=0, dy=4))

# padawan: short with the braid over the near shoulder
HUMAN_PADAWAN = dict(rows=[
    "....hhhhhh....",
    "..hhhhhhhhhh..",
    ".hhhhhhhhhhhh.",
    ".hhhhhhhhhhhhh",
    "hhhhhhhhhhhhhh",
    "hhhhhhhshhhhhh",
    "hhhhhssssssssh",
    "hhhHssssssssss",
    "hHHSssssssssss",
    "HHhSSsssssssss",
    ".hHsSssssssss.",
    "..hSsssssssz..",
    "..hHSsssssss..",
    "..h..SSSSSS...",
], eyes=[(7, 7, 'dot'), (11, 7, 'dot')],
    back=dict(rows=["h", "H", "h", "H", "h"], dx=2, dy=14))

# knight: longer, swept back to the collar
HUMAN_LONG = dict(rows=[
    "....hhhhhh....",
    "..hhhhhhhhhh..",
    ".hhhhhhhhhhhh.",
    "hhhhhhhhhhhhhh",
    "hhhhhhhhhhhhhh",
    "hhhhhhhhshhhhh",
    "hhhhhhsssssssh",
    "hhhHHsssssssss",
    "hhHHSsssssssss",
    "hHHhSSssssssss",
    "hHHhSssssssss.",
    ".hHHSsssssssz.",
    ".HHH.Sssssss..",
    "..H...SSSSS...",
], eyes=[(7, 7, 'dot'), (11, 7, 'dot')])

# master: grey hair and a full beard
HUMAN_BEARD = dict(rows=[
    "....hhhhhh....",
    "..hhhhhhhhhh..",
    ".hhhhhhhhhhhh.",
    "hhhhhhhhhhhhhh",
    "hhhhhhhhhhhhhh",
    "hhhhhhhsssshhh",
    "hhhhhsssssssss",
    "hhhHssssssssss",
    "hhHSssssssssss",
    "hHhSShssssssss",
    ".HhSShhhhhhhh.",
    "..HhhhhhhzHhh.",
    "...HhhhhhhhhH.",
    "....HHhhhhHH..",
    ".......HHH....",
], eyes=[(7, 7, 'dot'), (11, 7, 'dot')], dy=0)

# a hood up over the head (dark jedi, wanderer): face in shadow
def hooded(face_key='s', shade='S'):
    s, S = face_key, shade
    rows = [
        "....rrrrrr....",
        "..rrrrrrrrrr..",
        ".rrrrrrrrrrrr.",
        "rrrrrrrrrrrrrr",
        "rrrRRRRRRRRRrr",
        "rrRR" + S * 8 + "Rr",
        "rrR" + S + s * 9 + "R",
        "rrR" + S + s * 9 + "R",
        "rrR" + S + s * 9 + "r",
        "rrRR" + S + s * 8 + "r",
        "rrrR" + S + s * 7 + "z" + "r",
        "rrrrR" + S + s * 7 + "r",
        "rrrrrR" + S * 6 + "rr",
        "rrrrrrrrrrrrrr",
    ]
    return rows


HUMAN_HOOD = dict(rows=hooded(), eyes=[(8, 7, 'glow'), (11, 7, 'glow')])

# cadet's cap (grey) and the Imperial officer's peaked cap
HUMAN_CAP = dict(rows=[
    "..............",
    "....cccccc....",
    "..cccccccccc..",
    ".ccccccccccccC",
    ".CCCCCCCCCCCCC",
    "hhhhhhhhhCCCCC"[:14],
    "hhhhhsssssssss",
    "hhhHssssssssss",
    "hHHSssssssssss",
    "HHsSSsssssssss",
    ".HSsSssssssss.",
    "..SSsssssssz..",
    "...SSsssssss..",
    ".....SSSSSS...",
], eyes=[(7, 7, 'dot'), (11, 7, 'dot')])

HUMAN_PEAKED = dict(rows=[
    "...cccccc.....",
    ".cccccccccc...",
    "ccccccccccccc.",
    "cccccccccccccc",
    "CCCCCCyyCCCCCC",
    "...nnnnnnnnnnnn"[:14],
    "hhhhhsssssssss",
    "hhhHssssssssss",
    "hHHSssssssssss",
    "HHsSSsssssssss",
    ".HSsSssssssss.",
    "..SSsssssssz..",
    "...SSsssssss..",
    ".....SSSSSS...",
], eyes=[(7, 7, 'dot'), (11, 7, 'dot')])

# rebel major: beret, greying beard
HUMAN_BERET = dict(rows=[
    "...ccccccc....",
    ".cccccccccccc.",
    "cccccccccccccC",
    "CCcccccccccCCC",
    "hhCCCCCCCCCC..",
    "hhhhhhhhhhhhh.",
    "hhhhhsssssssss",
    "hhhHssssssssss",
    "hHHSssssssssss",
    "HHsSShssssssss",
    ".HSShhhhhhhhh.",
    "..ShhhhhhzHh..",
    "...HhhhhhhhH..",
    ".....HHHHHH...",
], eyes=[(7, 7, 'dot'), (11, 7, 'dot')])

# snow trooper: padded helmet with goggles pushed up, fur hood behind
HUMAN_SNOW = dict(rows=[
    "....aaaaaa....",
    "..aaaaaaaaaa..",
    ".aaaaaaaaaaaa.",
    "AaaaaaaaaaaaaW",
    "AavvvvvvvvvvvW",
    "AavVvvvvvVvvva",
    "AAAaaaaaaaaaaa",
    "AhhHssssssssss",
    "AhHSssssssssss",
    "AHsSSsssssssss",
    ".ASsSssssssss.",
    "..ASsssssssz..",
    "...ASsssssss..",
    ".....SSSSSS...",
], eyes=[(7, 8, 'dot'), (11, 8, 'dot')],
    back=dict(rows=["cCc", "cCcc", "ccCc", "cccc", "cCcc", "Ccc"], dx=-1, dy=5))

# -------------------------------------------------------------- other species

TWILEK = dict(rows=[
    "..............",
    "....ssssss....",
    "..ssssssssss..",
    ".sssssssssss..",
    ".sssssssssss..",
    "SssssssssssSs.",
    "Ssssssssssssss",
    "SSssssssssssss",
    "SSSsssssssssss",
    "SSSSssssssssss",
    ".SSSsssssssss.",
    "..SSsssssssz..",
    "...SSsssssss..",
    ".....SSSSSS...",
], eyes=[(7, 7, 'dot'), (11, 7, 'dot')],
    # the lekku drape over the back of the shoulder: over the body, under the head
    back=dict(rows=["SSss", "SSsss", "SSsss", ".SSss", ".SSss", ".SSss", "..SSs", "..SSs", "..SS.", "...S."], dx=-2, dy=9, z=3))

TWILEK_BAND = dict(TWILEK, rows=[
    "..............",
    "....ssssss....",
    "..ssssssssss..",
    ".sssssssssss..",
    ".cccccccccccc.",
    "SCCCCCCyCCCCc.",
    "Ssssssssssssss",
    "SSssssssssssss",
    "SSSsssssssssss",
    "SSSSssssssssss",
    ".SSSsssssssss.",
    "..SSsssssssz..",
    "...SSsssssss..",
    ".....SSSSSS...",
])

TWILEK_CAP = dict(TWILEK, rows=[
    "..............",
    "....cccccc....",
    "..cccccccccc..",
    ".ccccccccccccc",
    ".CcccccccccccC",
    "CCCCCCCCCCCCCC",
    "SCssssssssssss",
    "SCssssssssssss",
    "SSSsssssssssss",
    "SSSSssssssssss",
    ".SSSsssssssss.",
    "..SSsssssssz..",
    "...SSsssssss..",
    ".....SSSSSS...",
])

# royal guard: a tall crested helmet, lekku out the back
TWILEK_HELM = dict(TWILEK, rows=[
    ".....aWW......",
    "....aaaWW.....",
    "...aaaaaaW....",
    "..aaaaaaaaW...",
    ".aaaaaaaaaaWW.",
    "AaaaaaaaaaaaaW",
    "AAaaaaaaaaaaaa",
    "AAAssssssssssA",
    "AASsssssssssss",
    "AASSssssssssss",
    ".ASSsssssssss.",
    "..SSsssssssz..",
    "...SSsssssss..",
    ".....SSSSSS...",
], eyes=[(7, 8, 'dot'), (11, 8, 'dot')], dy=0)

TWILEK_HOOD = dict(TWILEK, rows=hooded(), eyes=[(8, 7, 'glow'), (11, 7, 'glow')])

RODIAN = dict(rows=[
    "......s.......",
    ".....sS..s....",
    "...ssssssS....",
    "..sssssssssss.",
    ".ssssssssssss.",
    "Sssssssssssss.",
    "Ssssssssssssss",
    "SSssssssssssss",
    "SSsSssssssssss",
    ".SSSsssssssssz",
    ".SSSSsssssszzz",
    "..SSSSssssss..",
    "...SSSSsss....",
    ".....SSSS.....",
], eyes=[(6, 6, 'big'), (10, 6, 'big')])

ZABRAK = dict(rows=[
    "...o.....o....",
    "...oo.o..oo...",
    "..ssososssos..",
    ".sssssssssss..",
    ".ssssssssssss.",
    "Sssssssssssss.",
    "Ssssssssssssss",
    "SSssssssssssss",
    "SSSsssssssssss",
    "SSSSssssssssss",
    ".SSSsssssssss.",
    "..SSsssssssz..",
    "...SSsssssss..",
    ".....SSSSSS...",
], eyes=[(7, 7, 'dot'), (11, 7, 'dot')], dy=1)

# zabrak with the dark side's face oarkings (stripes, not any one character's)
ZABRAK_INK = dict(ZABRAK, rows=[
    "...o.....o....",
    "...oo.o..oo...",
    "..ssosossxos..",
    ".ssssxsssxss..",
    ".sssssxsxssss.",
    "Sssssssssssss.",
    "Ssssssssssssss",
    "SSssssssssssss",
    "SSSsssssssssss",
    "SSSSsssssxssss",
    ".SSSsssssxsss.",
    "..SSsssssssz..",
    "...SSssxssss..",
    ".....SSSSSS...",
])

# wanderer: zabrak under a travelling hood, horn tips poking through
ZABRAK_HOOD = dict(rows=[
    "....o..o......",
    "..rrorrorrr...",
    ".rrrrrrrrrrrr.",
    "rrrrrrrrrrrrrr",
    "rrrRRRRRRRRRrr",
    "rrRRSSSSSSSSRr",
    "rrRSssssssssR.",
    "rrRSssssssssss",
    "rrRSssssssssss",
    "rrRRSsssssssss",
    "rrrRSssssssss.",
    "rrrrRSsssssz..",
    "rrrrrRSSSSSS..",
    "rrrrrrrrrrrr..",
], eyes=[(8, 7, 'dot'), (11, 7, 'dot')], dy=1)

# sith pureblood: face tendrils and a ridged brow
PUREBLOOD = dict(rows=[
    "..............",
    "....SSSSSS....",
    "..SssssssssS..",
    ".Sssssssssss..",
    ".sssssssssss..",
    "Sssssssssssss.",
    "SssSSSSSSSSSs.",
    "SSssssssssssss",
    "SSSsssssssssss",
    "SSSSssssssssss",
    ".SSSsssssSssS.",
    "..SSsssSssSz..",
    "...SSsSssSSs..",
    ".....S.S..S...",
], eyes=[(7, 7, 'glow'), (11, 7, 'glow')])

# sith lord: hood and a metal half-mask
PUREBLOOD_MASK = dict(rows=[
    "....rrrrrr....",
    "..rrrrrrrrrr..",
    ".rrrrrrrrrrrr.",
    "rrrrrrrrrrrrrr",
    "rrrRRRRRRRRRrr",
    "rrRRSSSSSSSSRr",
    "rrRSssssssssR.",
    "rrRmmmmmmmmmmm",
    "rrRmMMMmmmMMmm",
    "rrRmmmmmmmmmmm",
    "rrrRMmmmMmmmm.",
    "rrrrRmMmMmMm..",
    "rrrrrRMMMMMM..",
    "rrrrrrrrrrrr..",
], eyes=[(8, 7, 'glow'), (11, 7, 'glow')])

PUREBLOOD_HOOD = dict(PUREBLOOD, rows=hooded())

WOOKIEE_KID = dict(rows=[
    "..............",
    "....ffffff....",
    "..ffffFfffff..",
    ".fffFffffFfff.",
    ".fFfffffffffff",
    "ffffFFFFFFFfff",
    "fFfFffffffffff",
    "FfFfffssssssff",
    "FFffffssssssss",
    "FfFffffsssssz.",
    ".FFfffffffff..",
    "..FFfFffffff..",
    "...FFffffff...",
    ".....FFFFF....",
], eyes=[(8, 7, 'dot'), (11, 7, 'dot')])

WOOKIEE = dict(rows=[
    "....ffffff....",
    "..ffffffffff..",
    ".fffFfffFffff.",
    "fffffffffffff.",
    "fFffFFFFFFFFff",
    "fffFFffffffFff",
    "FfFffffffffffs",
    "FffffffssssssS",
    "FFfffffssssssz",
    "FfFffffffssszz",
    "FFfFfffffffff.",
    ".FFffFfffffff.",
    "..FFffFfffff..",
    "...FFFfffff...",
], eyes=[(8, 6, 'dot'), (11, 6, 'dot')])

# -------------------------------------------------------------- helmets

# the clan helm (MANDALORIAN line): a crested dome, a visor band that dips to a V
# at the front, cheek plates in the clan colour. Our own design.
MANDO = dict(rows=[
    "....aaWWaa....",
    "..aaaaaWWaaa..",
    ".aaaaaaaaaaaa.",
    ".Aaaaaaaaaaaaa",
    "AAaavvvvvvvvva",
    "AAaaavvvvvvvva",
    "AAaaaaavvvvaaa",
    "AAaaaaaavvaaaa",
    "AAaccaaaaaacca",
    "AAaccaaaaaacca",
    ".AAaaaaaaaaaa.",
    ".AAAaaammmaaa.",
    "..AAAaaaaaaa..",
    "...AAAAAAAAA..",
], eyes=[(10, 4, 'visor')])

# the ranger helm (BIKER SCOUT): a brimmed dome, one wide goggle band, and the
# wearer's fur and a breath filter showing below it. Our own design.
SCOUT = dict(rows=[
    "....aaaaaa....",
    "..aaaaaaaaWW..",
    ".aaaaaaaaaaaW.",
    "AaaaaaaaaaaaaW",
    "AAAAAAAAAAAAAa",
    "AavvvvvvvvvvvA",
    "AavvvvvvvvvvvA",
    "AAaaaaaaaaaaaa",
    "FAffffffffffff",
    "FFfffffmmmmfff",
    ".FFffffmMMmff.",
    "..FFffffffff..",
    "...FFfffffff..",
    ".....FFFFF....",
], eyes=[(7, 5, 'visor'), (11, 5, 'visor')])

# grand inquisitor: the same markings, the skin gone pale, the eyes lit
ZABRAK_PALE = dict(ZABRAK_INK, eyes=[(7, 7, 'glow'), (11, 7, 'glow')])

# sith warrior: a horned battle helm with a dark faceplate
SITH_HELM = dict(rows=[
    "W............W",
    "aW..aaaaaa..Wa",
    ".aaaaaaaaaaaa.",
    ".aaaaaaaaaaaaa",
    "AaaaaaaaaaaaaW",
    "AAaavvvvvvvvva",
    "AAaavvvvvvvvva",
    "AAaaaaaavvaaaa",
    "AAaaaaaavvaaaa",
    "AAAaaaaaavaaa.",
    ".AAaaaaaavaaa.",
    "..AAAaaaaaaa..",
    "...AAAaaaaa...",
    ".....AAAAA....",
], eyes=[(8, 5, 'glow'), (11, 5, 'glow')], dy=1)

HEADS = {k: v for k, v in dict(globals()).items() if k.isupper() and isinstance(v, dict)}
