"""The winged envelope on the "reply by email" line (src/img/icons/mail-wings.svg).

    python3 mail-wings.py [out.svg] [-v]

Three 48x25 frames stacked (wings up, level, down) on a 1px lattice, one
colour: style.css uses it as a mask in currentColor and steps mask-position
through the frames. fill-opacity carries the shading (outline 1, lit band 0.6,
fill 0.3), so the accent colour still themes it.

Every frame comes from one wing: the silhouette is turned about the shoulder
(0, 45, 90 degrees) and the feather lines, kept as polylines, are drawn after
the turn, so 1px lines never break; then each frame gets a closed outline and
a lit band on whichever edge faces up. The silhouette was first sketched after
a Pinterest angel-wing pattern; the tip, scallops and interior are ours.
Drawn 2026-12-04 with Hat, after a dozen tries: a fan of separate feathers read
as hands, a flipped down-frame as blobs, free rotation of the line art as mush.
"""
import sys, pathlib
SIL = """
..##.........
.####........
.######......
.########....
.##########..
############.
#############
#############
.############
..###########
.############
..###########
...##########
......######.
.......####..
"""
# Our interior, as polylines in pixel-centre coordinates so they redraw cleanly
# at any angle: a covert line under the lit band, three feather arcs.
LINES = [[(2,5),(4,5),(5,6)],
         [(5,8),(6,7),(8,7)],
         [(7,10),(8,9),(10,9)],
         [(3,11),(4,10),(5,10)]]
ALPHA = {"#": 1, "h": 0.6, "o": 0.3}
rows = SIL.strip("\n").split("\n"); RH, RW = len(rows), len(rows[0])
S0 = {(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == "#"}
PX = RW - 1                   # shoulder column
WW = max(RW, RH)              # wing box: a quarter turn swaps width and height
ENV_W, ENV_H, GAP = 16, 11, 1
W = WW * 2 + GAP * 2 + ENV_W
H, TOP = 25, 2
EX, EY = WW + GAP, TOP + 4
import math
ANGLE = {"up": 0, "level": 45, "down": 90}
PIV = (PX + 0.5, 5.5)          # shoulder pivot near the top of the shoulder; a pixel centre so 90 degrees is exact
def rot(px, py, deg):          # turns the up-left tip toward down-left as deg grows
    a = math.radians(deg); dx, dy = px - PIV[0], py - PIV[1]
    return PIV[0] + dx*math.cos(a) + dy*math.sin(a), PIV[1] - dx*math.sin(a) + dy*math.cos(a)
def silhouette(deg):
    out = set()
    for y in range(-8, RH + 10):
        for x in range(-8, RW + 10):
            n = 0
            for sy in (0.2, 0.5, 0.8):
                for sx in (0.2, 0.5, 0.8):
                    rx, ry = rot(x + sx, y + sy, -deg)
                    n += (math.floor(rx), math.floor(ry)) in S0
            if n >= 5: out.add((x, y))
    return out
def raster(deg):
    out = set()
    for poly in LINES:
        pts = [rot(x + 0.5, y + 0.5, deg) for x, y in poly]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(1, round(max(abs(x1-x0), abs(y1-y0)) * 2))
            for i in range(n + 1):
                out.add((math.floor(x0 + (x1-x0)*i/n), math.floor(y0 + (y1-y0)*i/n)))
    return out
def wing(mode):
    deg = ANGLE[mode]
    S = silhouette(deg); L = raster(deg) & S
    ox = (WW - 1) - max(x for x, _ in S)
    S = {(x + ox, y) for x, y in S}; L = {(x + ox, y) for x, y in L}
    out = {}
    for x, y in S:
        edge = any((x+dx, y+dy) not in S for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)))
        if edge or (x, y) in L: out[(x, y)] = "#"
        elif (x, y-1) not in S or (x, y-2) not in S : out[(x, y)] = "h"
        else: out[(x, y)] = "o"
    return out
def frame(mode):
    g = [["."] * W for _ in range(H)]
    for (x, y), c in wing(mode).items():
        Y = y + TOP
        if 0 <= x < WW and 0 <= Y < H: g[Y][x] = c; g[Y][W-1-x] = c
    for y in range(ENV_H):
        for x in range(ENV_W):
            edge = y in (0, ENV_H-1) or x in (0, ENV_W-1)
            g[EY+y][EX+x] = "#" if edge else ("h" if y == 1 else "o")
    for k in range(7):
        g[EY+1+k][EX+1+k] = "#"; g[EY+1+k][EX+ENV_W-2-k] = "#"
    return g
def paths(g, dy):
    by = {}
    for y, r in enumerate(g):
        x = 0
        while x < W:
            c = r[x]
            if c != ".":
                s = x
                while x < W and r[x] == c: x += 1
                by.setdefault(c, []).append(f"M{s} {y+dy}h{x-s}v1h-{x-s}z")
            else: x += 1
    return "".join(f'<path fill-opacity="{ALPHA[c]}" d="{"".join(d)}"/>' for c, d in by.items())
MODES = ["up", "level", "down"]
frames = [frame(m) for m in MODES]
if "-v" in sys.argv:
    for g in frames: print("\n".join("".join(r) for r in g).replace(".", " ").replace("o", ":").replace("h", "+")); print("-" * W)
OUT = next((a for a in sys.argv[1:] if not a.startswith('-')), 'src/img/icons/mail-wings.svg')
pathlib.Path(OUT).write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" fill="#000" viewBox="0 0 {W} {H*len(frames)}"><!-- Winged envelope: {len(frames)} {W}x{H} frames (wings up, level, down); fill-opacity is the shading. Source: mail-wings.py. -->'
    + "".join(paths(g, i * H) for i, g in enumerate(frames)) + "</svg>")
