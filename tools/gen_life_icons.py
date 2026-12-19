#!/usr/bin/env python3
"""StarGotchi life-sim icons (thread 9): gear, foods, toys and decorations, the
quarters' furniture and the map's place icons, as original 16x16 pixel art.

Each icon is written as its COLOUR FILL only ('.' transparent, palette keys from
tools/sprites.py PALETTE); the black outline is added automatically around the
silhouette, so every piece gets the same 1 px line the old icons had. A row may
carry its own 'k' pixels for inner detail (eyes, seams).

The arrays keep the names the firmware already uses (SPR_HAT_CAP is still the
first HatId, now the rebel cap), so nothing in the sketch changes when the art
does. Existing arrays are rewritten in place inside species.h; new ones are
inserted before the table that indexes them.

    python3 tools/gen_life_icons.py            # rewrite species.h
    python3 tools/gen_life_icons.py --sheet out.png   # and draw a contact sheet
    python3 tools/gen_life_icons.py --check    # exit 1 if species.h is out of date
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
# the palette is tools/sprites.py's; read it as text so this runs without Pillow
PALETTE = dict(re.findall(r"^    '(.)': '(#[0-9a-fA-F]{6})',", open(os.path.join(HERE, 'sprites.py')).read(), re.M))


def outline(rows, keep_inner=True):
    """Pad to 16x16 and draw 'k' on every empty pixel touching a filled one (4-neighbour + diagonals)."""
    rows = [r.ljust(16, '.')[:16] for r in rows]
    assert len(rows) <= 16, rows
    rows = rows + ['.' * 16] * (16 - len(rows))     # top-aligned, as written
    g = [list(r) for r in rows[:16]]
    out = [row[:] for row in g]
    for y in range(16):
        for x in range(16):
            if g[y][x] != '.':
                continue
            near = False
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if (dx or dy) and 0 <= y + dy < 16 and 0 <= x + dx < 16 and g[y + dy][x + dx] not in '.k':
                        near = True
            if near:
                out[y][x] = 'k'
    return [''.join(r) for r in out]


# ---------------------------------------------------------------- gear: head (HatId order)
HATS = {
    'HAT_CAP': [        # rebel cap: olive, a small orange crest
        "", "", "", "", "", "",
        "......dddd",
        ".....dddddd",
        "....ddddoddd",
        "....dddoooddd",
        "....ddddddddG",
        "....dddddddGGGG",
        "",
    ],
    'HAT_BOW': [        # side buns: two coiled buns of hair over the ears
        "", "", "", "", "", "",
        "",
        ".CC........CC",
        "CccC......CccC",
        "CcCcC....CcCcC",
        "CccCc....cCccC",
        "CcccC....CcccC",
        ".CCC......CCC",
    ],
    'HAT_FLOWER': [     # Ewok hood: brown leather with two little ears
        "", "", "", "",
        "...cc......cc",
        "...cCc....cCc",
        "....cccccccc",
        "...cccccccccc",
        "..cccyyyyyyccc",
        "..ccyy....yycc",
        "..cc........cc",
        "..cc........cc",
    ],
    'HAT_BEANIE': [     # Hoth parka hood: fur trim round the face
        "", "", "", "",
        ".....ssssss",
        "....ssssssss",
        "...ssssssssss",
        "...sywywywyss",
        "..sywy....ywys",
        "..syw......wys",
        "..sy........ys",
        "..s..........s",
    ],
    'HAT_PARTY': [      # festival hat: a tall cone with stars, Galactic New Year
        "", "",
        ".......f",
        "......vvv",
        "......vfv",
        ".....vvvvv",
        ".....vvfvv",
        "....vvvvvvv",
        "....vfvvvfv",
        "...vvvvvvvvv",
        "...vvvvfvvvv",
        "..ffffffffff",
    ],
    'HAT_STRAW': [      # moisture farmer's wide hat
        "", "", "", "", "", "",
        "......hhhh",
        ".....hhhhhh",
        ".....HHHHHH",
        ".hhhhhhhhhhhhh",
        "hhhhhhhhhhhhhhH",
        ".HHHHHHHHHHHHH",
    ],
    'HAT_WITCH': [      # Sith hood: deep black-red, a dark face opening
        "", "", "",
        "......EEE",
        ".....EEEEE",
        "....EEEEEEE",
        "...EEEEEEEEE",
        "...EEERRRREEE",
        "..EEER....REEE",
        "..EER......REE",
        "..EE........EE",
        "..EE........EE",
    ],
    'HAT_SANTA': [      # Life Day hood: warm red-brown robe with a glowing orb clasp
        "", "", "",
        "......RRR",
        ".....RrrrR",
        "....RrrrrrR",
        "...RrrrrrrrR",
        "...RrrhhhrrrR",
        "..Rrrh...hrrR",
        "..Rrh..f..hrR",
        "..Rr.......rR",
        "..Rr.......rR",
    ],
    'HAT_TOPHAT': [     # cantina hat: a short round band hat
        "", "", "", "", "",
        ".....NNNNN",
        "....NNNNNNN",
        "....NNNNNNN",
        "....NNNNNNN",
        "....fffffff",
        "..NNNNNNNNNNN",
        "...MMMMMMMMM",
    ],
    'HAT_CROWN': [      # Naboo crown: a gold headdress with a red jewel
        "", "", "", "", "",
        "..f....f....f",
        "..ff..fff..ff",
        "..fff.fff.fff",
        "..fffffrffffY",
        "..ffffrrrfffY",
        "..YYYYYYYYYYY",
        "",
    ],
    'HAT_CHEF': [       # galley cook's hat
        "", "",
        "....ww.ww.ww",
        "...wwwwwwwwww",
        "...wwwwwwwwww",
        "....wwwwwwww",
        ".....wwwwww",
        ".....wwwwww",
        ".....wwwwww",
        ".....ssssss",
        "",
    ],
    'HAT_PIRATE': [     # smuggler's hat: a battered brown spacer's hat
        "", "", "", "", "",
        "......CCCC",
        ".....CcccC",
        ".....cccccc",
        "....cccccccc",
        "....nnnnnnnn",
        "..cccccccccccc",
        "...CCCCCCCCCC",
    ],
    'HAT_CATEARS': [    # loth-cat ears: big pointed ears with tufts
        "", "", "",
        ".cc........cc",
        ".cyc......cyc",
        ".cyyc....cyyc",
        ".cyyyc..cyyyc",
        ".ccccccccccccc",
        "",
    ],
    'HAT_BUNNY': [      # scout helmet: white dome, a dark visor stripe
        "", "", "", "",
        ".....xxxxxx",
        "....xwwwwwwx",
        "...xwwwwwwwwx",
        "...wwwwwwwwwx",
        "...wwwwwwwwwx",
        "...eeeeeeeeex",
        "....wwwwwwwx",
        "",
    ],
    'HAT_HEADPHONES': [  # comlink headset: band, earpiece, a mic boom
        "", "", "", "",
        ".....eeeeee",
        "....e......e",
        "...e........e",
        "...e........e",
        "..ee........ee",
        "..sse.......ss",
        "..sse.......ss",
        "....ej",
    ],
    'HAT_GRAD': [       # Imperial cap: grey-green officer's cap
        "", "", "", "", "",
        "....sssssss",
        "...sssssssss",
        "...ssssssssss",
        "...ssssssssss",
        "...SSSSSSSSSS",
        "...eeeeeeeeeeE",
        "",
    ],
    'HAT_WREATH': [     # Jedi hood: soft brown cloth, wide opening
        "", "", "",
        "......HHH",
        ".....HhhhH",
        "....HhhhhhH",
        "...HhhhhhhhH",
        "...Hhhhhhhhhh",
        "..Hhhh....hhhH",
        "..Hhh......hhH",
        "..Hh........hH",
        "..H..........H",
    ],
    'HAT_HELMET': [     # pilot helmet: orange with a white stripe and visor
        "", "", "",
        ".....oooooo",
        "....oowwwwoo",
        "...oooowwoooo",
        "...ooooooooooo",
        "...ooojjjjjooo",
        "...ooojJJJjooo",
        "...OOOOOOOOOOO",
        "...ss.......ss",
        "",
    ],
    'HAT_BERET': [      # trooper helm: white with a black brow and grille
        "", "", "",
        ".....xxxxxx",
        "....xwwwwwwx",
        "...xwwwwwwwwx",
        "...wwwwwwwwwwx",
        "...wEEEwwEEEwx",
        "...wwwwssswwwx",
        "...wwwEsEsEwwx",
        "....xxxxxxxxx",
        "",
    ],
    'HAT_VIKING': [     # Mandalorian-style helmet: steel, T visor
        "", "", "",
        ".....ssssss",
        "....ssssssss",
        "...ssssssssss",
        "...sEEEEEEEEs",
        "...ssssEEssss",
        "...ssssEEssss",
        "...SSSSEESSSS",
        "....SSSSSSSS",
        "",
    ],
    'HAT_ARCADE': [     # holo cap: a cap with a cyan holo band (arcade prize)
        "", "", "", "", "", "",
        "......NNNN",
        ".....NNNNNN",
        "....NNjjjjNN",
        "....NjjJJjjNN",
        "....NNNNNNNNM",
        "....NNNNNNNMMMM",
        "",
    ],
    'HAT_VISOR': [      # target visor: a red rangefinder over one eye (arcade prize)
        "", "", "", "", "", "",
        "....eeeeeeee",
        "...eeeeeeeeee",
        "...e........e",
        "...e........e",
        "...rr........",
        "...rr",
        "...e",
    ],
}

# ---------------------------------------------------------------- gear: face, neck, back (AccId order)
ACC = {
    'ACC_SUNGLASSES': [   # flight goggles
        "", "", "", "", "",
        "",
        "eeeeeeeeeeeeeeee",
        ".ejjjje..ejjjje",
        ".ejwJJe..ejwJJe",
        ".eJJJJe..eJJJJe",
        "..eeee....eeee",
    ],
    'ACC_STARGLASSES': [  # macrobinoculars
        "", "", "", "", "",
        "..eeeeeeeeeeee",
        ".eeeeeeeeeeeeee",
        ".eNNe.eeee.eNNe",
        ".eNbe.eeee.eNbe",
        ".eeee......eeee",
        "",
    ],
    'ACC_HEARTGLASSES': [  # Sith mask: a black face plate with red eye slits
        "", "", "", "",
        "...EEEEEEEEEE",
        "..EEEEEEEEEEEE",
        "..ErrrEEEErrrE",
        "..EEEEEEEEEEEE",
        "..EEEEsEEsEEEE",
        "...EEEsEEsEEE",
        "....EEEEEEEE",
    ],
    'ACC_MONOCLE': [      # target scope: a lens on one eye with a red dot
        "", "", "", "", "",
        "",
        "..........eee",
        ".........ejjje",
        ".........ejrje",
        "eeeeeeeeeejjje",
        "..........eee",
    ],
    'ACC_SCARF': [        # Hoth scarf: thick grey-blue wool
        "", "", "", "", "", "",
        "",
        "llllllllllllllll",
        "lwlllllllllllLLl",
        "llllllllllllllLl",
        "..........lllL",
        "..........llL",
        "..........lLL",
    ],
    'ACC_BOWTIE': [       # rebel vest: an orange flight vest front
        "", "", "", "", "",
        "...oo......oo",
        "...ooo....ooo",
        "...oooo..oooo",
        "...ooosoosooo",
        "...oooo..oooo",
        "...OOOO..OOOO",
        "...OOOO..OOOO",
    ],
    'ACC_MEDAL': [        # hero medal: gold on a blue ribbon
        "", "", "", "", "",
        "......bbbb",
        "......bBBb",
        ".......bb",
        "......ffff",
        ".....ffwfff",
        ".....fffffY",
        "......fffY",
    ],
    'ACC_BANDANA': [      # bandolier: a strap across with ammo pouches
        "", "", "", "",
        "..cc",
        "..ccc",
        "...cyc",
        "....ccyc",
        ".....cccyc",
        ".......cccyc",
        ".........cccc",
        "...........cc",
    ],
    'ACC_CAPE': [         # Jedi robe: brown cloak behind the body
        "", "",
        "...HHHHHHHHHH",
        "..HhhhhhhhhhhH",
        ".HhhhhhhhhhhhhH",
        ".HhhhhhhhhhhhhH",
        "HhhhhhhhhhhhhhHH",
        "HhhhhhhhhhhhhHHH",
        "HhhhhhhhhhhhhHHH",
        "HhhhhhhhhhhhHHHH",
        "HhhhhhhhhhhHHHHH",
        "HhhhhhhhhhHHHHHH",
        ".HHHhhhHHHHHHHH",
        "...HHHHHHHHHH",
    ],
    'ACC_BACKPACK': [     # jetpack: two tanks, flame jets
        "", "",
        "...ss......ss",
        "..ssss....ssss",
        "..sxss....sxss",
        "..ssss.ee.ssss",
        "..ssssseesssss",
        "..ssss.ee.ssss",
        "..SSSS....SSSS",
        "..SSSS....SSSS",
        "...ee......ee",
        "...of......of",
        "....o......o",
    ],
    'ACC_WINGS': [        # Sith cloak: black, red lining at the hem
        "", "",
        "...EEEEEEEEEE",
        "..EEEEEEEEEEEE",
        ".EEEEEEEEEEEEEE",
        ".EEEEEEEEEEEEEE",
        "EEEEEEEEEEEEEEEE",
        "EEEEEEEEEEEEEEEE",
        "EEEEEEEEEEEEEEEE",
        "EEEEEEEEEEEEEEEE",
        "EEEEEEEEEEEEEEEE",
        "ERRREEEEEEEERRRE",
        ".RRRRRRRRRRRRRR",
        "...RRRRRRRRRR",
    ],
    'ACC_BATWINGS': [     # mynock wings: leathery and ribbed
        "", "", "",
        "LL............LL",
        "LlL..........LlL",
        "LllL........LllL",
        "LlllLL....LLlllL",
        "LlLllll..llllLlL",
        "LlLlLll..llLlLlL",
        ".LlLlLl..lLlLlL",
        "..L.L.l..l.L.L",
        "",
    ],
}

# ---------------------------------------------------------------- foods (FoodId order)
FOODS = {
    'FOOD_SANDWICH': [    # ration bar: a wrapped bar
        "", "", "", "",
        "",
        "..ssssssssssss",
        ".sswwwwsswwwwss",
        ".ssyyyyyyyyyyss",
        ".ssYYYYYYYYYYss",
        "..ssssssssssss",
        "",
    ],
    'FOOD_CURRY': [       # bantha steak on a plate
        "", "", "", "",
        "....cccccc",
        "...cCcccCcc",
        "..ccccCccccc",
        "..cCcccccCcc",
        ".wwcccccccccww",
        "wwwwwwwwwwwwwwww",
        ".ssssssssssssss",
    ],
    'FOOD_SOUP': [        # gungan soup: a blue-green bowl
        "", "", "",
        "....j...j",
        ".....j...j",
        "....j...j",
        "",
        ".tTtgtTtgtTtgt",
        ".bbbbbbbbbbbbbb",
        "..bbbbbbbbbbbB",
        "...bbbbbbbbBB",
        ".....BBBBBB",
    ],
    'FOOD_ONIGIRI': [     # portion loaf: a puffed-up bread
        "", "", "",
        ".....yyyyy",
        "...yyyyyyyyy",
        "..yyyYyyyYyyy",
        ".yyyyyyyyyyyyy",
        ".yyyyyyyyyyyyY",
        ".YyyyyyyyyyyYY",
        "..YYYYYYYYYYY",
        "",
    ],
    'FOOD_CAKE': [        # jogan cake: purple fruit cake with cream
        "", "", "",
        ".......r",
        "......wwww",
        "...wwwwwwwwww",
        "...vvvvvvvvvv",
        "...wwwwwwwwww",
        "...vvvvvvvvvV",
        "...VVVVVVVVVV",
        ".ssssssssssssss",
    ],
    'FOOD_COOKIE': [      # porg cookie: round with a little porg face
        "", "", "",
        ".....cccccc",
        "...cccccccccc",
        "..ccckcccckccc",
        "..cccccccccccc",
        "..ccccoooccccc",
        "..cccccoccccCc",
        "...ccccccccCC",
        ".....CCCCCC",
    ],
    'FOOD_ICECREAM': [    # Hoth sorbet: icy blue scoops in a cone
        "", "",
        ".....bbbb",
        "....bwbbbb",
        "....bbbbbB",
        "...lllllllll",
        "...lwlllllllL",
        "....cccccccc",
        ".....cCcCcC",
        "......cccc",
        ".......cC",
        "",
    ],
    'FOOD_MILK': [        # blue milk: a jug of blue milk
        "", "",
        "......ss",
        ".....wwww",
        ".....bbbb",
        "....bbbbbb",
        "....bwbbbbs",
        "....bbbbbbs",
        "....bbbbbbs",
        "....bbbbbB",
        "....BBBBBB",
        "",
    ],
    'FOOD_JUICE': [       # green milk: a jug of pale green milk
        "", "",
        "......ss",
        ".....wwww",
        ".....tttt",
        "....tttttt",
        "....twttttts",
        "....tttttts",
        "....tttttts",
        "....tttttT",
        "....TTTTTT",
        "",
    ],
    'FOOD_PIE': [         # muja pie: a golden pie with red fruit
        "", "", "", "",
        "....yyyyyy",
        "..yyrryyrryy",
        ".yyrrryyrrryy",
        ".yyyyyyyyyyyy",
        ".YyyyyyyyyyyY",
        "..YYYYYYYYYY",
        "",
    ],
    'FOOD_STEW': [        # Mandalorian stew: a dark iron pot
        "", "", "",
        ".....r....o",
        "....rcrrocr",
        "...ccrcorcrc",
        "..eeeeeeeeeee",
        ".eeeeeeeeeeeee",
        ".eEeeeeeeeeeEe",
        "..eeeeeeeeeee",
        "...EEEEEEEEE",
    ],
    'FOOD_PARFAIT': [     # star parfait: layers in a glass with a star
        "", "",
        ".......f",
        "......fff",
        ".....wwwww",
        ".....vvvvv",
        ".....wwwww",
        ".....ppppp",
        "......www",
        ".......s",
        "......sss",
        "",
    ],
}

# ---------------------------------------------------------------- toys and decorations (DecorId order)
DECOR = {
    'DEC_BALL': [         # ball droid: a round body with a dome head
        "", "",
        ".......ww",
        "......wwwk",
        "......wsss",
        ".....wwwwww",
        "....wwooowww",
        "....woowoowx",
        "....wooooowx",
        "....wwooowwx",
        ".....xxxxxx",
        "",
    ],
    'DEC_PLUSH': [        # loth-cat toy
        "", "",
        "...cc....cc",
        "...cyc..cyc",
        "...yyyyyyyy",
        "...ykyyyyky",
        "...yyyoyyyy",
        "....yyyyyy",
        "...yyyyyyyy",
        "...yyyyyyyyc",
        "....yy..yy.c",
        "",
    ],
    'DEC_DUCK': [         # porg float: a little round porg toy
        "", "", "",
        "....ccccc",
        "...cwwkwwc",
        "...cwwwwwc",
        "...cwoooww",
        "..ccwwowwcc",
        ".cccwwwwwccc",
        "..ccwwwwwcc",
        "....ooooo",
        "",
    ],
    'DEC_BLOCKS': [       # holo blocks: glowing cubes
        "", "", "",
        "......jjjj",
        "......jJJj",
        "......jjjj",
        "..vvvvffff",
        "..vVVvfYYf",
        "..vvvvffff",
        "..vvvvffff",
        "",
    ],
    'DEC_DRUM': [         # Ewok drum: a hide drum with sticks
        "", "",
        "..c.......c",
        "...c.....c",
        "...hhhhhhh",
        "..hhhhhhhhh",
        "..nnnnnnnnn",
        "..ncncncncn",
        "..nnnnnnnnn",
        "..ncncncncn",
        "...nnnnnnn",
        "",
    ],
    'DEC_KITE': [         # toy starfighter: a little white fighter, red stripes
        "", "",
        "w............w",
        "ww..........ww",
        ".wwr......rww",
        "..wwwsssswww",
        "....ssjjss",
        "..wwwsssswww",
        ".wwr......rww",
        "ww..........ww",
        "w............w",
        "",
    ],
    'DEC_PLANT': [        # Endor fern in a pot
        "",
        "...g..g..g",
        "..gG.gG.gG",
        "..gg.gg.gg",
        "...gGggGgg",
        ".gg.gggg.gg",
        "..gGgggggG",
        "....gggg",
        "....cccc",
        "...cccccc",
        "....cccC",
        "....CCCC",
    ],
    'DEC_FLOWERS': [      # Naboo flowers: violet blooms in a vase
        "",
        "...v...p",
        "..vfv.pfp...v",
        "...v...p...vfv",
        "...g...g....v",
        "....g..g...g",
        ".....g.g..g",
        "......ggg",
        ".....bbbbb",
        ".....bwbbb",
        ".....bbbbB",
        "......BBB",
    ],
    'DEC_LAMP': [         # glow lamp: a cylinder of cyan light
        "",
        ".....eeeee",
        "......jjj",
        ".....jwjjj",
        ".....jjjjj",
        ".....jjjjJ",
        ".....jjjjJ",
        "......jjJ",
        ".......e",
        ".......e",
        ".....eeeee",
        "",
    ],
    'DEC_BED': [          # bunk: a metal bunk with a blanket
        "", "", "",
        ".s",
        ".s.........s",
        ".swwwww....s",
        ".swwwwlllllls",
        ".sllllllllllls",
        ".slllllllllLLs",
        ".ssssssssssssss",
        ".s...........s",
        "",
    ],
    'DEC_GIFT': [         # supply crate: a ribbed cargo box
        "", "", "",
        "..ssssssssssss",
        "..sxxxxxxxxxxs",
        "..sxSxSxxSxSxs",
        "..soooooooooos",
        "..sxSxSxxSxSxs",
        "..sxxxxxxxxxxs",
        "..SSSSSSSSSSSS",
        "",
    ],
    'DEC_PUMPKIN': [      # Sith lantern: an iron lantern with a red glow
        "",
        ".......e",
        "......eee",
        ".....eeeee",
        "....eerrree",
        "....errfrre",
        "....errffre",
        "....errrrre",
        "....eerrree",
        ".....eeeee",
        "....EEEEEEE",
        "",
    ],
    'DEC_CABINET': [      # holo cabinet: an arcade cabinet with a holo screen
        "",
        "....NNNNNNN",
        "...NNNNNNNNN",
        "...NjjjjjjjN",
        "...NjJjjvjjN",
        "...NjjjjjjjN",
        "...NNNNNNNNN",
        "..NNNrNNfNNNN",
        "...NNNNNNNNN",
        "...NNNNNNNNN",
        "...MMMMMMMMM",
        "",
    ],
    'DEC_SABER': [        # saber hilt on a stand (May the 4th)
        "", "",
        ".......b",
        ".......b",
        ".......b",
        ".......b",
        ".......b",
        "......sss",
        "......ses",
        "......sss",
        "......ses",
        "....nnnnnnn",
    ],
}

# ---------------------------------------------------------------- the quarters' furniture (FurnId order)
FURN = {
    'FURN_WINDOW': [      # viewport: a round port with stars
        "",
        ".....ssssss",
        "...ssMMMMMMss",
        "..sMMMwMMMMMMs",
        "..sMMMMMMMfMMs",
        ".sMMwMMMMMMMMMs",
        ".sMMMMMMMMMMMMs",
        ".sMMMMMMvvMMMMs",
        ".sMMMMMvvvvMMMs",
        "..sMMMMMvvMMMs",
        "...ssMMMMMMss",
        ".....ssssss",
    ],
    'FURN_CLOCK': [       # chrono: a wall display with digits
        "", "", "",
        "..eeeeeeeeeee",
        "..ejjejjejjje",
        "..ejeeeejejee",
        "..ejjeeejejje",
        "..eeejeeejeje",
        "..ejjejjejjje",
        "..eeeeeeeeeee",
        "",
    ],
    'FURN_PAINTING': [    # holo poster: a framed poster of a ship
        "",
        "..sssssssssss",
        "..sMMMMMMMMMs",
        "..sMwMMMMfMMs",
        "..sMMMMMMMMMs",
        "..sMMwwwwwMMs",
        "..sMwwsswwMMs",
        "..sMMoMMMoMMs",
        "..sMMMMMMMMMs",
        "..sssssssssss",
        "",
    ],
    'FURN_SHELF': [       # shelf: a metal shelf with a datapad and a cup
        "", "", "", "",
        "....j.....r",
        "...eje...rrr",
        "...eee...rrr",
        ".sssssssssssss",
        "..S..........S",
        "",
    ],
    'FURN_SOFA': [        # crew bench: a padded metal bench
        "", "", "",
        "..oooooooooooo",
        "..oooooooooooo",
        ".ooooooooooooooo",
        ".OOOOOOOOOOOOOO",
        ".ssssssssssssss",
        ".s.s........s.s",
        ".s.s........s.s",
        "",
    ],
    'FURN_TV': [          # holovid: a projector with a hologram
        "",
        "....j.j.j.j",
        ".....jjjjj",
        "....jjJjjjj",
        ".....jjjjj",
        "....j.jJj.j",
        ".....j.j.j",
        "",
        "...eeeeeeeee",
        "..eeejejejeee",
        "..EEEEEEEEEEE",
        "",
    ],
    'FURN_AQUARIUM': [    # fish tank with a little glow fish
        "", "",
        ".sssssssssssss",
        ".sbbbbbbbbbbbs",
        ".sbbwbbbbbbbbs",
        ".sbbbbbffbbbbs",
        ".sbbbbffffbbbs",
        ".sbbbbbffbbbbs",
        ".sggbbbbbbbggs",
        ".sssssssssssss",
        "",
    ],
    'FURN_BOOKCASE': [    # datapad rack: slots of glowing datapads
        "",
        "..sssssssssss",
        "..sejejejejes",
        "..sejejejejes",
        "..sssssssssss",
        "..sevevevevss",
        "..sevevevevss",
        "..sssssssssss",
        "..sefefefefes",
        "..sefefefefes",
        "..sssssssssss",
        "",
    ],
    'FURN_FIREPLACE': [   # fire pit: a metal brazier with flames
        "", "",
        "......f",
        ".....ff.f",
        "....frfffo",
        "....rrfrfr",
        "...rrrfrrr",
        "..eeeeeeeeee",
        "..eEEEEEEEEe",
        "...eeeeeeee",
        "...e......e",
        "",
    ],
    'FURN_RUG': [         # bantha rug: shaggy, with a pattern
        "", "", "", "", "",
        ".hhhhhhhhhhhhhh",
        "hhHhhHhhHhhHhhHh",
        "hHHHhhcchhcchHHh",
        "hhHhhHhhHhhHhhHh",
        ".hhhhhhhhhhhhhh",
        "",
    ],
    'FURN_PAPER_BLUE': [  # Naboo blue wall
        "",
        "..bbbbbbbbbbbb",
        "..bbBbbbbbBbbb",
        "..bbbbbbbbbbbb",
        "..bbbbbBbbbbbb",
        "..bBbbbbbbbbBb",
        "..bbbbbbbbbbbb",
        "..bbbbbBbbbbbb",
        "..bbbbbbbbbbbb",
        "..bbBbbbbbBbbb",
        "..bbbbbbbbbbbb",
        "",
    ],
    'FURN_PAPER_PINK': [  # Tatooine sand wall
        "",
        "..hhhhhhhhhhhh",
        "..hhHhhhhhHhhh",
        "..hhhhhhhhhhhh",
        "..hhhhhHhhhhhh",
        "..hHhhhhhhhhHh",
        "..hhhhhhhhhhhh",
        "..hhhhhHhhhhhh",
        "..hhhhhhhhhhhh",
        "..hhHhhhhhHhhh",
        "..hhhhhhhhhhhh",
        "",
    ],
    'FURN_PAPER_MINT': [  # hull grey wall: plates and rivets
        "",
        "..ssssssssssss",
        "..sSssssSsssSs",
        "..ssssssssssss",
        "..SSSSSSSSSSSS",
        "..ssssssssssss",
        "..sSssssSsssSs",
        "..ssssssssssss",
        "..SSSSSSSSSSSS",
        "..ssssssssssss",
        "..sSssssSsssSs",
        "",
    ],
}

# ---------------------------------------------------------------- the map's place icons
PLACES = {
    'PLACE_TREE': [       # landing pad: a little ship on a round pad
        "",
        "......ww",
        ".....wwww",
        "....wwssww",
        "...wwsjjsww",
        "..wwwssssww",
        ".www..ss..www",
        "ww.........ww",
        "",
        "..ssssssssss",
        ".sffsssssffss",
        "..SSSSSSSSSS",
    ],
    'PLACE_SHOP': [       # Jawa sandcrawler: a sloped front, a tall back, treads
        "", "",
        ".........cccc",
        ".......ccccccc",
        ".....cccCccccc",
        "...cccccccCccc",
        "..ccCccccccccc",
        ".cccccCcccCcccc",
        ".CCCCCCCCCCCCCC",
        ".eeeeeeeeeeeeee",
        ".eEeEeEeEeEeEee",
        "",
    ],
    'PLACE_SCHOOL': [     # holocron archive: a glowing cube
        "", "",
        ".......bb",
        ".....bbwbbb",
        "...bbbbwbbbbb",
        "...NbbbbbbbbN",
        "...NNNbbbbNNN",
        "...NNNNbNNNNN",
        "...NNNNbNNNNN",
        "....NNNbNNNN",
        "......NNN",
        "",
    ],
    'PLACE_BEACH': [      # Scarif beach: a palm on the sand by the sea
        "",
        "...gggg.ggg",
        "..gG..gGg..g",
        ".g.....c....",
        "......c",
        "......c",
        ".....c",
        ".....c",
        "bbbbbcbbbbbbbbbb",
        "bbbbhhhhhbbbbbbb",
        "hhhhhhhhhhhhhhhh",
        "",
    ],
    'PLACE_LIBRARY': [    # holo library: a pyramid holocron
        "", "",
        ".......r",
        "......rfr",
        ".....rrfrr",
        "....rrrfrrr",
        "...rrrrfrrrr",
        "..rrrrrfrrrrr",
        ".RRRRRRRRRRRRR",
        "",
    ],
    'PLACE_GALA': [       # Senate gala: a domed hall with columns
        "",
        "......ffff",
        "....ffffffff",
        "...ffffffffff",
        "..wwwwwwwwwwww",
        "..w.w.w..w.w.w",
        "..w.w.w..w.w.w",
        "..w.w.w..w.w.w",
        "..w.w.w..w.w.w",
        ".ssssssssssssss",
        "",
    ],
    'PLACE_JOBS': [       # job board: a datapad with a bounty puck
        "",
        "...eeeeeeeeee",
        "...ejjjjjjjje",
        "...ejJJJJjjje",
        "...ejjjjjjjje",
        "...ejJJJjjjje",
        "...ejjjjjjjje",
        "...ejjjjjfffe",
        "...eeeeeefwfe",
        ".........fff",
        "",
    ],
}

# ---------------------------------------------------------------- the seasonal props on the main screen
SEASON = {
    'SEASON_ORB': [       # Life Day: a glowing orb on a wooden stand
        "",
        ".....ffff",
        "....fwwfff",
        "...fwfffffo",
        "...ffffffoo",
        "...fffffooo",
        "....fffooo",
        ".....oooo",
        "......nn",
        ".....nnnn",
        "......nn",
        "......nn",
        "....nnnnnn",
        "...nnnnnnnn",
    ],
    'SEASON_GHOST': [     # Night of the Sith: a drifting Force ghost in a hood
        "",
        ".....jjjj",
        "....jjjjjj",
        "...jjJJJJjj",
        "...jjJwwJjj",
        "...jjJJJJjj",
        "..jjjjjjjjjj",
        "..jjjjjjjjjjj",
        ".jjjjjjjjjjjj",
        ".jjjjjjjjjjjj",
        ".jjjjjjjjjjjJ",
        "..jjjjjjjjjJ",
        "..jj.jjj.jj",
        "...j..j...j",
    ],
}

TABLES = [HATS, ACC, FOODS, DECOR, FURN, PLACES, SEASON]
NEW_BEFORE = {   # arrays that did not exist before: insert them before this line
    'DEC_SABER': 'static const char* const* const SPR_DECOR[] = {',
    'PLACE_SHOP': 'static const char* const SPR_PLACE_MAP[16] = {',
    'PLACE_SCHOOL': 'static const char* const SPR_PLACE_MAP[16] = {',
    'PLACE_BEACH': 'static const char* const SPR_PLACE_MAP[16] = {',
    'PLACE_LIBRARY': 'static const char* const SPR_PLACE_MAP[16] = {',
    'PLACE_GALA': 'static const char* const SPR_PLACE_MAP[16] = {',
    'PLACE_JOBS': 'static const char* const SPR_PLACE_MAP[16] = {',
    'SEASON_ORB': 'static const char* const SPR_PLACE_MAP[16] = {',
    'SEASON_GHOST': 'static const char* const SPR_PLACE_MAP[16] = {',
}


def all_icons():
    out = {}
    for t in TABLES:
        for k, rows in t.items():
            out[k] = outline(rows)
    return out


def validate(icons):
    ok = True
    for k, rows in icons.items():
        for r in rows:
            for ch in r:
                if ch not in '.k' and ch not in PALETTE:
                    print(f'{k}: colour {ch!r} is not in the palette'); ok = False
        if all(c == '.' for r in rows for c in r):
            print(f'{k}: empty'); ok = False
    return ok


def c_array(name, rows):
    body = ''.join(f'  "{r}",\n' for r in rows)
    return f'static const char* const SPR_{name}[16] = {{  // 16x16\n{body}}};\n'


def apply(src, icons):
    for name, rows in icons.items():
        pat = re.compile(r'static const char\* const SPR_' + name + r'\[16\] = \{[^\n]*\n(?:  "[^"]*",\n)+\};\n')
        arr = c_array(name, rows)
        if pat.search(src):
            src = pat.sub(lambda m: arr, src, count=1)
        else:
            anchor = NEW_BEFORE[name]
            assert anchor in src, anchor
            src = src.replace(anchor, arr + '\n' + anchor, 1)
    # the decor table gains the saber
    src = src.replace('SPR_DEC_PUMPKIN, SPR_DEC_CABINET,\n};', 'SPR_DEC_PUMPKIN, SPR_DEC_CABINET, SPR_DEC_SABER,\n};')
    return src


def sheet(icons, path, scale=6):
    from PIL import Image, ImageDraw
    names = list(icons)
    cols = 8
    cw, ch = 16 * scale + 16, 16 * scale + 28
    rows = (len(names) + cols - 1) // cols
    img = Image.new('RGB', (cols * cw, rows * ch), (242, 239, 225))
    d = ImageDraw.Draw(img)
    pal = dict(PALETTE)
    pal['k'] = '#1b1b25'
    for i, n in enumerate(names):
        ox, oy = (i % cols) * cw + 8, (i // cols) * ch + 6
        for y, r in enumerate(icons[n]):
            for x, c in enumerate(r):
                if c != '.':
                    d.rectangle([ox + x * scale, oy + y * scale, ox + x * scale + scale - 1, oy + y * scale + scale - 1], fill=pal[c])
        d.text((ox, oy + 16 * scale + 4), n.split('_', 1)[1][:14], fill=(40, 40, 54))
    img.save(path)
    print('saved', path)


if __name__ == '__main__':
    icons = all_icons()
    if not validate(icons):
        sys.exit(1)
    path = os.path.join(ROOT, 'species.h')
    src = open(path).read()
    new = apply(src, icons)
    if '--check' in sys.argv:
        if new != src:
            print('species.h is out of date: run tools/gen_life_icons.py'); sys.exit(1)
        sys.exit(0)
    if '--sheet' in sys.argv:
        sheet(icons, sys.argv[sys.argv.index('--sheet') + 1])
    if new != src:
        open(path, 'w').write(new)
        print('species.h updated')
