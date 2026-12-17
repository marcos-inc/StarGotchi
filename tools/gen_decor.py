#!/usr/bin/env python3
"""The holiday props on the main screen (snowman, pumpkin, ghost, Easter egg, lantern)
as small pixel art, written to decor.h. Shapes are built from shaded ellipses and then
touched up by hand below, so re-running reproduces decor.h exactly.

    python3 tools/gen_decor.py            # writes decor.h
    python3 tools/gen_decor.py --preview  # also writes /tmp/decor_*.png at 10x
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
PREVIEW = "--preview" in sys.argv

# ---- the snowman ----
W,H=28,40
g=[['.']*W for _ in range(H)]
def ball(cx,cy,r):
    for y in range(H):
        for x in range(W):
            dx,dy=x+0.5-cx,y+0.5-cy
            d=math.hypot(dx,dy)
            if d<=r:
                # light from upper-left
                nx,ny=dx/r,dy/r
                l=-0.6*nx-0.7*ny
                if d>r-1: c='1'
                elif l>0.35: c='4'
                elif l>-0.25: c='3'
                else: c='2'
                g[y][x]=c
ball(14,30,9.6)   # body
ball(14,16.5,7.2) # head
# outline between balls: redraw head bottom outline over body
for x in range(W):
    for y in range(H):
        dx,dy=x+0.5-14,y+0.5-16.5
        if 6.2<math.hypot(dx,dy)<=7.2 and y>=18: g[y][x]='1'
def put(x,y,c):
    if 0<=x<W and 0<=y<H: g[y][x]=c
# eyes
for (x,y) in [(11,14),(16,14)]: put(x,y,'5'); put(x,y+1,'5')
# carrot nose pointing right
put(14,17,'6');put(15,17,'6');put(16,17,'6');put(17,17,'7');put(18,17,'7');put(14,18,'7');put(15,18,'7')
# smile coal
for x,y in [(11,20),(12,21),(14,21),(16,21),(17,20)]: put(x,y,'5')
# scarf around neck y=22..23 and tail
for x in range(7,22):
    put(x,22,'8' if x%3 else '9'); put(x,23,'9' if x%3 else '8')
for y in range(24,30):
    put(18,y,'8'); put(19,y,'8' if y%2 else '9')
put(18,30,'9');put(19,30,'9')
# buttons
for y in [27,31,35]: put(14,y,'5')
# hat: brim y=9-10, crown y=2..8
for x in range(7,22): put(x,9,'b'); put(x,10,'b')
for x in [6,22]: put(x,10,'b')
for y in range(2,9):
    for x in range(9,20): put(x,y,'b')
for y in range(3,8): put(10,y,'c')
for x in range(9,20): put(x,7,'d'); 
for x in range(9,20): put(x,8,'d')
# stick arms
arm=[(5,26),(4,25),(3,24),(2,23),(3,22),(1,24)]
for p in arm: put(*p,'a')
arm=[(23,26),(24,25),(25,24),(26,23),(25,22),(27,24)]
for p in arm: put(*p,'a')
# snow highlight sparkle on head
put(11,12,'4')
snow = [list(r) for r in g]

# ---- the other props ----
def blank(W,H): return [['.']*W for _ in range(H)]
def shade_ball(g,cx,cy,rx,ry,cols,out='1'):
    H=len(g);W=len(g[0])
    for y in range(H):
        for x in range(W):
            dx,dy=(x+0.5-cx)/rx,(y+0.5-cy)/ry
            d=math.hypot(dx,dy)
            if d<=1:
                l=-0.6*dx-0.7*dy
                if d>1-1.0/min(rx,ry): c=out
                elif l>0.35: c=cols[0]
                elif l>-0.25: c=cols[1]
                else: c=cols[2]
                g[y][x]=c
# pumpkin 20x16: three lobes
pk=blank(20,17)
shade_ball(pk,6.5,10,5.6,6.2,'432')
shade_ball(pk,13.5,10,5.6,6.2,'432')
shade_ball(pk,10,10,5.8,6.6,'432')
for y in range(4,17):
    for x in [7,12]:
        if pk[y][x] in '432': pk[y][x]='2'
# stem
for y in range(1,5): pk[y][10]='6'; pk[y][11]='7' if y>1 else '.'
pk[1][11]='6';pk[0][12]='6'
# leaf
pk[3][12]='8';pk[3][13]='8';pk[2][13]='8';pk[4][13]='8'
# face: triangle eyes, jagged mouth (glowing yellow)
for (x,y) in [(6,8),(5,9),(6,9),(7,9),(13,8),(12,9),(13,9),(14,9)]: pk[y][x]='9'
for x in range(5,16): pk[12][x]='9'
for x in [6,9,12,15]: pk[13][x-1]='9'
for x in [7,10,13]: pk[11][x]='9'
pk[13][14]='9'
# ghost 18x20
gh=blank(18,20)
shade_ball(gh,9,8,7.6,7.6,'ab2'.replace('2','c'),'1')
for y in range(8,17):
    for x in range(1,17):
        dx=x+0.5-9
        if abs(dx)<7.6:
            edge = abs(dx)>6.6
            gh[y][x]='1' if edge else ('a' if dx<-2 else 'b' if dx<3 else 'c')
# wavy bottom
for x in range(1,17):
    k=(x-1)%5
    depth=[0,1,2,1,0][k]
    for y in range(17,17+depth): gh[y][x]='1' if y==16+depth else 'b'
    gh[16+depth][x]='1'
    if depth==0: gh[16][x]='1'
for (x,y) in [(6,7),(6,8),(11,7),(11,8)]: gh[y][x]='5'
for (x,y) in [(8,11),(9,11),(8,12),(9,12)]: gh[y][x]='5'
gh[4][5]='a';gh[5][4]='a'
# blush
gh[10][5]='d';gh[10][12]='d'
# easter egg 10x13 with zigzag band; colours via palette swap: e1 base,e2 shade,e3 band,1 outline
eg=blank(10,13)
shade_ball(eg,5,7,4.6,5.9,'wxy','1')
for x in range(1,9):
    y=6+(x%2)
    if eg[y][x] in 'wxy': eg[y][x]='z'
    if eg[y+1][x] in 'wxy': eg[y+1][x]='z'
for (x,y) in [(3,3),(6,10),(2,10)]:
    if eg[y][x] in 'wxy': eg[y][x]='z'
# lantern 10x14
ln=blank(10,14)
for x in range(3,7): ln[0][x]='5'; ln[1][x]='5'
shade_ball(ln,5,7.5,4.6,5.6,'wxy','1')
for y in range(3,13):
    for x in [3,6]:
        if ln[y][x] in 'wxy': ln[y][x]='y'
for x in range(3,7): ln[13][x]='5'
ln[5][2]='v'; ln[6][2]='v'

# ---- minigame props ----
# a round bush of three clumps
bush = blank(30, 22)
shade_ball(bush, 8, 14, 7.5, 7.5, '432')
shade_ball(bush, 22, 14, 7.5, 7.5, '432')
shade_ball(bush, 15, 10, 9.5, 9.5, '432')
for x in range(1, 29):                     # a flat dark base where it meets the ground
    for y in (20, 21):
        if bush[y][x] != '.': bush[y][x] = '1'
for (x, y) in [(11, 5), (12, 4), (6, 10), (20, 9), (13, 8), (25, 12)]:
    if bush[y][x] in '432': bush[y][x] = '5'   # leaf glints
# a grey rock
rock = blank(15, 10)
shade_ball(rock, 7.5, 5.5, 7, 4.6, '432')
rock[3][5] = '5'; rock[3][6] = '5'; rock[2][6] = '5'
# a snowy pine
pine = blank(15, 20)
for y in range(1, 17):
    half = y * 7 // 16 + (1 if y % 5 == 4 else 0)
    for x in range(7 - half, 8 + half):
        edge = x == 7 - half or x == 7 + half
        pine[y][x] = '1' if edge else ('3' if x < 7 else '2')
    if y % 5 == 0 or y < 4:
        for x in range(7 - half + 1, 8 + half - 1):
            pine[y][x] = '5'                     # snow on each tier
for y in range(17, 20):
    for x in (6, 7, 8): pine[y][x] = '6'
# a log seen from the side, a cut end on the right
log = blank(28, 7)
for y in range(7):
    for x in range(22):
        log[y][x] = '1' if y in (0, 6) or x == 0 else ('3' if y in (1, 2) else '2')
    for x in range(22, 28):
        dx, dy = (x - 24.5) / 3.4, (y - 3) / 3.4
        if dx * dx + dy * dy <= 1: log[y][x] = '1' if dx * dx + dy * dy > 0.55 else '7'
log[3][24] = '6'; log[2][24] = '6'; log[3][25] = '6'
# a splat of mud
mud = blank(14, 12)
shade_ball(mud, 6, 7, 5.6, 4.6, '432')
shade_ball(mud, 10, 4, 3.2, 3.0, '432')
shade_ball(mud, 3, 3, 2.2, 2.2, '432')
# a mole hole: the dark opening (drawn first) and the earth lip in front (drawn over the mole)
hole = blank(26, 9)
shade_ball(hole, 13, 4.5, 12.6, 4.2, '666', '1')
for x in range(3, 23):
    hole[1][x] = '2' if hole[1][x] != '.' else '.'
lip = blank(26, 4)
for y in range(4):
    for x in range(26):
        dx, dy = (x + 0.5 - 13) / 13, (y + 0.5) / 4
        if dx * dx + dy * dy * 0.0 <= 1 and abs(dx) <= 1 - 0.35 * dy * dy:
            lip[y][x] = '1' if y == 3 or abs(dx) > 1 - 0.35 * dy * dy - 0.09 else ('4' if y == 0 else '3' if y == 1 else '2')

d = {'pk': [''.join(r) for r in pk], 'eg': [''.join(r) for r in eg], 'ln': [''.join(r) for r in ln]}
snow = [''.join(r) for r in snow]
# tidy the snowman's bottom
snow[38]='..........1111111111........'[:28]
snow[39]='.'*28
gh='''......111111......
....11aaaaaa11....
...1aaaaaaabbb1...
..1aaaaaaabbbbb1..
..1aaaaabbbbbbb1..
.1aaaaabbbbbbbcc1.
.1aaa55bbbb55ccc1.
.1aaa55bbbb55ccc1.
.1aaaabbbbbbbccc1.
.1aadabbbbbbbdcc1.
.1aaaaabb55bbccc1.
.1aaaaabb55bbccc1.
.1aaaaabbbbbbccc1.
.1aaaaabbbbbbccc1.
.1aaaaabbbbbbccc1.
.1aaa1bbbb1bbcc1..
.1aa1.1bb1.1bc1...
..11...11...11....'''.split('\n')
assert all(len(r)==18 for r in gh),[len(r) for r in gh]
arts={
 'SNOWMAN':(snow,{'1':(58,74,107),'2':(150,174,210),'3':(212,226,242),'4':(255,255,255),'5':(30,34,48),'6':(240,138,48),'7':(184,85,28),'8':(216,64,58),'9':(142,36,48),'a':(107,74,46),'b':(38,42,56),'c':(84,92,120),'d':(200,58,58)}),
 'PUMPKIN':(d['pk'],{'1':(70,34,30),'2':(190,80,26),'3':(240,128,40),'4':(255,178,88),'6':(110,78,40),'7':(70,50,30),'8':(90,160,70),'9':(255,226,90)}),
 'GHOST':(gh,{'1':(54,54,90),'a':(255,255,255),'b':(232,236,248),'c':(186,196,224),'5':(40,40,56),'d':(244,160,180)}),
 'EGG':(d['eg'],{'1':(70,40,50),'w':None,'x':None,'y':None,'z':(255,255,255)}),
 'BUSH':([''.join(r) for r in bush],{'1':(30,80,46),'2':(46,118,62),'3':(74,160,84),'4':(130,206,120),'5':(200,240,170)}),
 'ROCK':([''.join(r) for r in rock],{'1':(64,66,80),'2':(110,114,128),'3':(150,154,166),'4':(196,200,210),'5':(236,238,242)}),
 'PINE':([''.join(r) for r in pine],{'1':(22,70,48),'2':(36,104,66),'3':(56,140,86),'5':(240,246,255),'6':(110,74,44)}),
 'LOG':([''.join(r) for r in log],{'1':(70,44,26),'2':(120,78,44),'3':(158,108,62),'6':(150,104,58),'7':(214,170,110)}),
 'MUD':([''.join(r) for r in mud],{'1':(50,32,18),'2':(78,52,30),'3':(110,74,44),'4':(150,104,64)}),
 'HOLE':([''.join(r) for r in hole],{'1':(60,40,24),'2':(96,66,40),'6':(26,18,14)}),
 'LIP':([''.join(r) for r in lip],{'1':(62,42,26),'2':(106,72,42),'3':(140,98,58),'4':(176,128,80)}),
 'LANTERN':(d['ln'],{'1':(70,34,30),'5':(40,40,56),'w':None,'x':None,'y':None,'v':(255,255,255)}),
}
def c565(r,g,b): return ((r>>3)<<11)|((g>>2)<<5)|(b>>3)
out=['// Generated by tools/gen_decor.py: the holiday props on the main screen, as pixel art.',
'// Each art is rows of palette keys: \'.\' is transparent, \'A\' is pal[0], \'B\' pal[1] and so on.',
'// An entry of 0 in a palette is a SWAP slot, filled by the caller (the egg and lantern colours).',
'#pragma once','#include <stdint.h>','']
for name,(rows,pal) in arts.items():
    keys=sorted(pal.keys())
    # swap slots first so callers know their index: w,x,y -> 0,1,2
    sw=[k for k in 'wxy' if k in pal]
    keys=sw+[k for k in keys if k not in sw]
    m={k:chr(65+i) for i,k in enumerate(keys)}
    rr=[''.join(m.get(c,'.') for c in r) for r in rows]
    H=len(rr);W=len(rr[0])
    out.append('#define DECOR_%s_W %d'%(name,W)); out.append('#define DECOR_%s_H %d'%(name,H))
    out.append('static const uint16_t DECOR_%s_PAL[%d] = { %s };'%(name,len(keys),', '.join('0x%04X'%(c565(*pal[k]) if pal[k] else 0) for k in keys)))
    out.append('static const char *const DECOR_%s[%d] = {'%(name,H))
    for r in rr: out.append('  "%s",'%r)
    out.append('};'); out.append('')
open(os.path.join(HERE, '..', 'decor.h'), 'w').write('\n'.join(out))
if PREVIEW:
    from PIL import Image
    for name, (rows, pal) in arts.items():
        im = Image.new('RGB', (len(rows[0]), len(rows)), (60, 90, 70))
        for y, r in enumerate(rows):
            for x, c in enumerate(r):
                if c != '.':
                    im.putpixel((x, y), pal[c] or (240, 138, 164))
        im.resize((im.width * 10, im.height * 10), Image.NEAREST).save('/tmp/decor_%s.png' % name.lower())
print('wrote decor.h')
