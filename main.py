#!/usr/bin/env python3
"""Loaf Achieved: a flour-dusted kitchen robot hoists its first sourdough.
Stdlib only. Procedurally drawn, supersampled 2x, deterministic.
Writes /output/entry.png (fallback ./entry.png)."""
import math, os, struct, zlib

S = 2                      # supersample factor
W = H = 1024 * S
buf = bytearray(W * H * 3)

def px(x, y, c, a=255):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 255:
            buf[i], buf[i+1], buf[i+2] = c
        elif a > 0:
            ia = 255 - a
            buf[i]   = (c[0]*a + buf[i]*ia) // 255
            buf[i+1] = (c[1]*a + buf[i+1]*ia) // 255
            buf[i+2] = (c[2]*a + buf[i+2]*ia) // 255

def rect(x0, y0, x1, y1, c, a=255):
    X0, Y0, X1, Y1 = int(x0*S), int(y0*S), int(x1*S), int(y1*S)
    for y in range(max(0, Y0), min(H, Y1)):
        base = y * W * 3
        for x in range(max(0, X0), min(W, X1)):
            i = base + x*3
            if a >= 255:
                buf[i], buf[i+1], buf[i+2] = c
            else:
                ia = 255 - a
                buf[i]   = (c[0]*a + buf[i]*ia) // 255
                buf[i+1] = (c[1]*a + buf[i+1]*ia) // 255
                buf[i+2] = (c[2]*a + buf[i+2]*ia) // 255

def ellipse(cx, cy, rx, ry, c, a=255, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    R = max(rx, ry)
    X0, X1 = int((cx-R)*S), int((cx+R)*S)+1
    Y0, Y1 = int((cy-R)*S), int((cy+R)*S)+1
    for Y in range(max(0, Y0), min(H, Y1)):
        dy = Y/S - cy
        for X in range(max(0, X0), min(W, X1)):
            dx = X/S - cx
            u = (dx*cr + dy*sr) / rx
            v = (-dx*sr + dy*cr) / ry
            if u*u + v*v <= 1.0:
                px(X, Y, c, a)

def circle(cx, cy, r, c, a=255):
    ellipse(cx, cy, r, r, c, a)

def poly(pts, c, a=255):
    P = [(x*S, y*S) for x, y in pts]
    Y0 = max(0, int(min(p[1] for p in P)))
    Y1 = min(H-1, int(max(p[1] for p in P))+1)
    n = len(P)
    for Y in range(Y0, Y1):
        xs = []
        for i in range(n):
            x1, y1 = P[i]; x2, y2 = P[(i+1) % n]
            if (y1 <= Y < y2) or (y2 <= Y < y1):
                xs.append(x1 + (Y-y1) * (x2-x1) / (y2-y1))
        xs.sort()
        for k in range(0, len(xs)-1, 2):
            for X in range(max(0, int(xs[k])), min(W, int(xs[k+1])+1)):
                px(X, Y, c, a)

def capsule(x1, y1, x2, y2, r, c, a=255):
    X0, X1 = int((min(x1, x2)-r)*S), int((max(x1, x2)+r)*S)+1
    Y0, Y1 = int((min(y1, y2)-r)*S), int((max(y1, y2)+r)*S)+1
    dx, dy = x2-x1, y2-y1
    L2 = dx*dx + dy*dy or 1.0
    for Y in range(max(0, Y0), min(H, Y1)):
        py = Y/S
        for X in range(max(0, X0), min(W, X1)):
            pxx = X/S
            t = max(0.0, min(1.0, ((pxx-x1)*dx + (py-y1)*dy) / L2))
            ex, ey = pxx-(x1+t*dx), py-(y1+t*dy)
            if ex*ex + ey*ey <= r*r:
                px(X, Y, c, a)

def curve(pts, r, c, a=255):
    # Catmull-Rom through pts, drawn as capsules
    P = [pts[0]] + list(pts) + [pts[-1]]
    prev = None
    for i in range(1, len(P)-2):
        p0, p1, p2, p3 = P[i-1], P[i], P[i+1], P[i+2]
        steps = 24
        for j in range(steps+1):
            t = j/steps; t2, t3 = t*t, t*t*t
            x = 0.5*((2*p1[0]) + (-p0[0]+p2[0])*t + (2*p0[0]-5*p1[0]+4*p2[0]-p3[0])*t2 + (-p0[0]+3*p1[0]-3*p2[0]+p3[0])*t3)
            y = 0.5*((2*p1[1]) + (-p0[1]+p2[1])*t + (2*p0[1]-5*p1[1]+4*p2[1]-p3[1])*t2 + (-p0[1]+3*p1[1]-3*p2[1]+p3[1])*t3)
            if prev:
                capsule(prev[0], prev[1], x, y, r, c, a)
            prev = (x, y)

def rrect(x0, y0, x1, y1, r, c, a=255):
    rect(x0+r, y0, x1-r, y1, c, a)
    rect(x0, y0+r, x1, y1-r, c, a)
    for cx, cy in ((x0+r, y0+r), (x1-r, y0+r), (x0+r, y1-r), (x1-r, y1-r)):
        circle(cx, cy, r, c, a)

def blob(cx, cy, r, c, a=255, seed=1):
    # irregular splotch: overlapping circles, deterministic pseudo-random
    s = seed * 2654435761 % 2**32
    for k in range(9):
        s = (s * 1664525 + 1013904223) % 2**32
        ang = (s % 628) / 100.0
        s = (s * 1664525 + 1013904223) % 2**32
        d = r * 0.55 * ((s % 100) / 100.0)
        s = (s * 1664525 + 1013904223) % 2**32
        rr = r * (0.35 + 0.4 * ((s % 100) / 100.0))
        circle(cx + d*math.cos(ang), cy + d*math.sin(ang), rr, c, a)
    circle(cx, cy, r*0.62, c, a)

# ---------- palette ----------
INK    = (74, 44, 34)
WALL_T = (250, 214, 160); WALL_B = (238, 166, 110)
CREAM  = (255, 246, 226); FLOUR = (255, 252, 244)
METAL  = (214, 226, 228); METAL_D = (150, 172, 178); METAL_L = (240, 248, 248)
TEAL   = (46, 140, 140);  TEAL_D = (32, 104, 110)
AMBER  = (255, 176, 46);  AMBER_L = (255, 214, 110)
CRUST  = (198, 122, 52);  CRUST_D = (150, 82, 34); CRUST_L = (232, 168, 92)
WOOD   = (166, 108, 62);  WOOD_D = (122, 74, 40)
PINK   = (248, 150, 140)
BAG    = (222, 196, 152); BAG_D = (184, 154, 108)

# ---------- background: warm wall gradient ----------
for Y in range(H):
    t = Y / H
    c = tuple(int(WALL_T[i] + (WALL_B[i]-WALL_T[i]) * t) for i in range(3))
    base = Y * W * 3
    row = bytes(c) * W
    buf[base:base+W*3] = row
# soft radial glow behind hero
for r, a in ((560, 26), (440, 30), (330, 34)):
    circle(512, 470, r, (255, 240, 200), a)

# window, upper right, with sun light
rrect(726, 56, 968, 330, 26, WOOD_D)
rrect(742, 72, 952, 314, 18, (255, 226, 158))
circle(880, 140, 44, (255, 248, 205))
ellipse(800, 250, 90, 34, (255, 240, 196), 160)
rect(838, 72, 856, 314, WOOD_D)
rect(742, 184, 952, 202, WOOD_D)
poly([(742, 330), (952, 330), (1024, 760), (560, 760)], (255, 238, 190), 42)  # light shaft

# hanging pans / utensils, upper left (kept sparse)
capsule(96, 40, 96, 120, 5, INK)
circle(96, 168, 52, (120, 96, 88)); circle(96, 168, 40, (150, 124, 112))
capsule(196, 40, 196, 110, 5, INK)
ellipse(196, 150, 30, 46, WOOD); ellipse(196, 150, 20, 34, (196, 142, 92))
# shelf with jars, left mid
rect(36, 372, 268, 392, WOOD_D); rect(36, 392, 268, 400, WOOD)
for jx, jc in ((70, (214, 120, 84)), (140, (120, 168, 140)), (210, (232, 188, 110))):
    rrect(jx-26, 300, jx+26, 372, 10, jc)
    rrect(jx-28, 288, jx+28, 306, 6, WOOD_D)
    ellipse(jx-8, 330, 8, 22, (255, 255, 255), 70)

# ---------- counter ----------
rect(0, 838, 1024, 1024, (146, 92, 56))
rect(0, 838, 1024, 872, (184, 124, 74))
rect(0, 872, 1024, 882, WOOD_D)
for gx in range(60, 1024, 150):
    capsule(gx, 910, gx+90, 910, 3, (128, 78, 46), 120)
    capsule(gx+30, 962, gx+120, 962, 3, (128, 78, 46), 100)
ellipse(512, 872, 330, 34, (90, 52, 30), 70)   # contact shadow

# ---------- flour bag, tipped over (left) ----------
poly([(118, 846), (128, 706), (252, 668), (316, 756), (300, 846)], BAG)
poly([(118, 846), (128, 706), (190, 690), (196, 846)], BAG_D, 90)
poly([(252, 668), (316, 756), (268, 780), (214, 700)], (240, 220, 180))  # folded mouth
ellipse(292, 770, 34, 20, FLOUR)                                        # flour at mouth
rrect(158, 742, 252, 806, 8, (250, 240, 216))
capsule(205, 748, 205, 796, 4, CRUST)                                   # wheat stalk
for gy in (754, 766, 778):
    capsule(205, gy, 186, gy-12, 4, CRUST)
    capsule(205, gy, 224, gy-12, 4, CRUST)
# spilled flour puddle + footprints of dust
blob(340, 856, 74, FLOUR, 235, seed=7)
blob(452, 868, 52, FLOUR, 220, seed=11)
blob(210, 866, 58, FLOUR, 225, seed=13)
for fx, fy, fr in ((392, 820, 10), (430, 838, 8), (368, 842, 7)):
    circle(fx, fy, fr, FLOUR, 200)
# bowl + eggs, right counter (small, uncluttered)
ellipse(856, 852, 86, 30, TEAL_D)
ellipse(856, 838, 86, 26, TEAL)
ellipse(856, 834, 70, 18, (240, 220, 190))
circle(824, 822, 17, CREAM); circle(862, 814, 17, CREAM); circle(896, 824, 15, CREAM)
# rolling pin right
capsule(742, 896, 918, 896, 17, (214, 164, 108))
capsule(706, 896, 744, 896, 9, WOOD_D); capsule(916, 896, 954, 896, 9, WOOD_D)

# ---------- robot arms (behind board, reaching up) ----------
for sx, hx in ((356, 268), (668, 756)):
    capsule(sx, 700, (sx+hx)//2 + (30 if sx < 512 else -30), 520, 34, INK)
    capsule(sx, 700, (sx+hx)//2 + (30 if sx < 512 else -30), 520, 27, METAL_D)
    capsule((sx+hx)//2 + (30 if sx < 512 else -30), 520, hx, 356, 30, INK)
    capsule((sx+hx)//2 + (30 if sx < 512 else -30), 520, hx, 356, 23, METAL)
    circle((sx+hx)//2 + (30 if sx < 512 else -30), 520, 34, INK)       # elbow joint
    circle((sx+hx)//2 + (30 if sx < 512 else -30), 520, 26, METAL_D)
    circle((sx+hx)//2 + (30 if sx < 512 else -30), 520, 11, AMBER)

# ---------- robot body + apron ----------
ellipse(512, 782, 196, 168, INK)
ellipse(512, 778, 186, 158, METAL)
ellipse(448, 716, 96, 84, METAL_L, 120)
# apron
poly([(414, 668), (610, 668), (656, 920), (368, 920)], INK)
poly([(424, 676), (600, 676), (644, 912), (380, 912)], TEAL)
poly([(424, 676), (512, 676), (500, 912), (380, 912)], TEAL_D, 80)
capsule(424, 676, 600, 676, 7, TEAL_D)
rrect(462, 806, 562, 878, 12, TEAL_D)                                   # pocket
rrect(462, 806, 562, 828, 10, (64, 160, 158))
circle(500, 848, 11, CREAM); circle(524, 848, 11, CREAM)                # stitched heart
poly([(490, 852), (534, 852), (512, 876)], CREAM)
# flour handprints + splotches on apron
blob(452, 740, 34, FLOUR, 215, seed=21)
blob(588, 768, 28, FLOUR, 205, seed=23)
blob(448, 902, 30, FLOUR, 160, seed=27)
for hx, hy in ((446, 724), (462, 718), (436, 736)):
    circle(hx, hy, 7, FLOUR, 220)
# neck + collar light
rect(478, 616, 546, 664, METAL_D)
circle(512, 648, 13, AMBER); circle(512, 648, 7, AMBER_L)

# ---------- robot head ----------
# antenna with flour-dusted bulb
capsule(512, 392, 512, 330, 9, INK)
capsule(512, 392, 512, 330, 6, METAL_D)
circle(512, 318, 24, INK); circle(512, 318, 18, AMBER); circle(505, 310, 6, AMBER_L)
blob(524, 306, 13, FLOUR, 230, seed=31)
# ear caps
for ex in (318, 706):
    circle(ex, 540, 42, INK); circle(ex, 540, 34, METAL_D); circle(ex, 540, 16, AMBER)
ellipse(512, 536, 212, 196, INK)                                        # head outline
ellipse(512, 530, 202, 186, METAL)
ellipse(438, 452, 118, 84, METAL_L, 130)                                # sheen
# face screen
ellipse(512, 552, 162, 138, (52, 58, 74))
ellipse(512, 544, 154, 130, (66, 74, 94))
ellipse(452, 478, 78, 44, (120, 134, 160), 90)
# flour dusted all over head top + cheek
blob(420, 392, 52, FLOUR, 235, seed=37)
blob(560, 366, 44, FLOUR, 230, seed=41)
blob(648, 424, 36, FLOUR, 220, seed=43)
blob(392, 560, 30, FLOUR, 200, seed=47)
blob(628, 612, 26, FLOUR, 190, seed=53)
# rosy cheeks
ellipse(410, 606, 34, 20, PINK, 165)
ellipse(614, 606, 34, 20, PINK, 165)
# eyes: left squinting with pride (happy arc, glowing), right wide & hopeful
for r, a in ((46, 60), (34, 80)):
    circle(448, 536, r, AMBER, a)
curve([(414, 544), (448, 512), (482, 544)], 13, AMBER)                 # squint arc
curve([(414, 544), (448, 512), (482, 544)], 6, AMBER_L)
for r, a in ((52, 55), (40, 75)):
    circle(578, 534, r, AMBER, a)
ellipse(578, 534, 27, 34, AMBER)
ellipse(578, 538, 13, 18, (90, 52, 20))
circle(568, 520, 8, (255, 252, 240))
# proud brows
curve([(410, 492), (448, 476), (486, 490)], 9, INK)
curve([(540, 488), (578, 474), (614, 490)], 9, INK)
# small open proud smile
curve([(478, 618), (512, 646), (548, 616)], 10, AMBER_L)
ellipse(513, 632, 20, 13, (120, 60, 50))
ellipse(513, 638, 13, 7, PINK)
# flour nose smudge
blob(512, 580, 15, FLOUR, 235, seed=59)

# ---------- board + lopsided loaf (the trophy) ----------
# hands gripping board underside
for hx in (268, 756):
    circle(hx, 352, 34, INK); circle(hx, 352, 27, METAL)
    for fx in (-18, 0, 18):
        capsule(hx+fx, 330, hx+fx, 306, 9, INK)
        capsule(hx+fx, 330, hx+fx, 308, 6, METAL_D)
# board, tilted slightly (left high, right low -> loaf sliding that way)
poly([(196, 322), (836, 362), (828, 398), (188, 356)], INK)
poly([(204, 326), (828, 364), (822, 390), (196, 350)], WOOD)
capsule(240, 344, 780, 376, 4, WOOD_D, 130)
capsule(300, 358, 700, 384, 3, WOOD_D, 100)
ellipse(520, 352, 250, 22, (90, 52, 30), 60)                            # loaf shadow on board

# loaf body: huge, lopsided, sagging right, drooping well over the board edge
ellipse(738, 340, 94, 116, INK, rot=0.24)                               # droop outline
ellipse(766, 434, 48, 46, INK, rot=0.15)                                # stretched drip tip outline
ellipse(508, 252, 262, 128, INK, rot=0.06)
ellipse(738, 336, 85, 108, CRUST, rot=0.24)                             # drooping lobe, flopping past the board
ellipse(766, 432, 40, 39, CRUST, rot=0.15)                              # doughy drip tip
ellipse(508, 246, 252, 120, CRUST, rot=0.06)
ellipse(652, 292, 110, 72, CRUST, rot=0.18)                             # bridge: one sagging mass
ellipse(452, 196, 168, 74, CRUST_L, 150, rot=0.06)                      # top light
ellipse(706, 282, 54, 46, CRUST_L, 130, rot=0.24)
ellipse(600, 312, 140, 54, CRUST_D, 110, rot=0.10)                      # underside shade
ellipse(762, 414, 42, 40, CRUST_D, 120)                                 # droop tip shade
curve([(648, 344), (700, 378), (758, 386)], 6, CRUST_D, 130)            # sag crease where it folds over the board
# left end smaller / higher (lopsided)
ellipse(300, 238, 74, 66, CRUST_L, 90, rot=-0.15)
# scoring slashes (cream, opening up)
for sx, sy, ln in ((386, 204, 84), (498, 180, 96), (604, 202, 84)):
    curve([(sx-ln//2, sy+24), (sx-6, sy+2), (sx+ln//2, sy-26)], 12, (250, 228, 180))
    curve([(sx-ln//2, sy+24), (sx-6, sy+2), (sx+ln//2, sy-26)], 5, CREAM)
# flour dusting on crust
blob(430, 168, 30, FLOUR, 95, seed=61)
blob(580, 150, 26, FLOUR, 90, seed=67)
blob(688, 232, 22, FLOUR, 85, seed=71)
# crackle speckles
s = 12345
for _ in range(46):
    s = (s * 1664525 + 1013904223) % 2**32
    ang = (s % 628) / 100.0
    s = (s * 1664525 + 1013904223) % 2**32
    d = 0.82 * ((s % 100) / 100.0)
    circle(508 + 240*d*math.cos(ang), 246 + 108*d*math.sin(ang), 4, CRUST_D, 110)
# steam curls: soft S-curves (many control points so they read as rising
# vapour, not zigzag marks), tapering and fading as they climb
for sx, ph in ((420, 0), (540, 1), (650, 0)):
    pts = []
    for k in range(13):
        t = k / 12.0
        pts.append((sx + 22 * math.sin(ph * 1.7 + t * 4.6) * (0.35 + 0.65 * t),
                    112 - 96 * t))
    for k in range(len(pts) - 1):
        t = k / (len(pts) - 2)
        capsule(pts[k][0], pts[k][1], pts[k+1][0], pts[k+1][1],
                9 - 4.5 * t, (255, 255, 255), int(105 - 45 * t))
        capsule(pts[k][0], pts[k][1], pts[k+1][0], pts[k+1][1],
                4.5 - 2 * t, (255, 255, 255), int(150 - 60 * t))

# ---------- flour dust puffs in the air ----------
for cx, cy, r, sd in ((252, 470, 40, 73), (786, 500, 46, 79), (180, 620, 34, 83),
                      (852, 648, 38, 89), (330, 300, 28, 97), (700, 250, 24, 101)):
    blob(cx, cy, r, FLOUR, 82, seed=sd)
    blob(cx, cy, r*0.6, FLOUR, 112, seed=sd+2)
# sparkles of pride
for sx, sy, sr in ((238, 210, 20), (806, 168, 16), (872, 430, 14), (150, 430, 14)):
    poly([(sx, sy-sr), (sx+sr*0.28, sy-sr*0.28), (sx+sr, sy), (sx+sr*0.28, sy+sr*0.28),
          (sx, sy+sr), (sx-sr*0.28, sy+sr*0.28), (sx-sr, sy), (sx-sr*0.28, sy-sr*0.28)],
         (255, 224, 130), 230)
# vignette
for r, a in ((760, 22), (660, 22)):
    # ring via big ellipse outline approximation: darken corners with blobs
    for cx, cy in ((0, 0), (1024, 0), (0, 1024), (1024, 1024)):
        circle(cx, cy, r*0.52, (90, 48, 28), a)

# ---------- downsample 2x + PNG encode ----------
OW = OH = 1024
out = bytearray(OW * OH * 3)
for y in range(OH):
    r0 = (2*y) * W * 3
    r1 = (2*y+1) * W * 3
    o = y * OW * 3
    for x in range(OW):
        i0 = r0 + 6*x; i1 = r1 + 6*x; j = o + 3*x
        out[j]   = (buf[i0]   + buf[i0+3] + buf[i1]   + buf[i1+3]) >> 2
        out[j+1] = (buf[i0+1] + buf[i0+4] + buf[i1+1] + buf[i1+4]) >> 2
        out[j+2] = (buf[i0+2] + buf[i0+5] + buf[i1+2] + buf[i1+5]) >> 2

def chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)

raw = b"".join(b"\x00" + bytes(out[y*OW*3:(y+1)*OW*3]) for y in range(OH))
png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", OW, OH, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(raw, 9))
       + chunk(b"IEND", b""))

try:
    os.makedirs("/output", exist_ok=True)
    path = "/output/entry.png"
    with open(path, "wb") as f:
        f.write(png)
except OSError:
    path = "entry.png"
    with open(path, "wb") as f:
        f.write(png)
print(f"wrote {path}: {OW}x{OH}, {len(png)} bytes")
