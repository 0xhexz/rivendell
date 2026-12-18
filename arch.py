"""The city: terraces carved into the north cliff, its halls and towers."""

import math
import random

from gen import SUN, emit, f, pt, vc, mat

BOW = 13.0
# (top z, front edge y at x=0, half-width of the terrace)
LEVELS = [
    (9.0, 7.0, 84.0),
    (17.0, 12.0, 74.0),
    (25.0, 17.0, 63.0),
    (33.0, 22.0, 52.0),
    (41.0, 27.0, 40.0),
    (47.0, 31.0, 30.0),
]
DEPTH = 26.0
FLOOR_T = 1.4
STONE = (0.72, 0.70, 0.63)
STONE_WARM = (0.76, 0.71, 0.60)
STONE_PALE = (0.80, 0.78, 0.71)


def views_for(k):
    return ("wide", "detail") if k >= 4 else ("wide",)


def yf(k, x):
    return LEVELS[k][1] + BOW * (float(x) / 104.0) ** 2


def tangent_deg(k, x):
    slope = 2.0 * BOW * x / (104.0 ** 2)
    return math.degrees(math.atan(slope))


def span(k):
    hw = LEVELS[k][2]
    return -hw, hw


def band_poly(front, xa, xb, back, n=16):
    xs = [xa + (xb - xa) * i / (n - 1) for i in range(n)]
    pts = [(x, front(x)) for x in xs] + [(x, back(x)) for x in reversed(xs)]
    return ", ".join("(%s,%s)" % (f(a), f(b)) for a, b in pts)


def spandrel(w, hs, ht, segs=12):
    arc = [(w * math.cos(math.pi * i / segs), hs + w * math.sin(math.pi * i / segs))
           for i in range(segs + 1)]
    return "[" + ", ".join("(%s,%s)" % (f(a), f(b)) for a, b in arc + [(-w, ht), (w, ht)]) + "]"


def build():
    build_terraces()
    build_stairs()
    build_pavilion()
    build_towers()
    build_hall()
    build_bridge()
    build_waterfalls()
    build_planting()


# --------------------------------------------------------------- terraces
def build_terraces():
    for k, (z, y0, hw) in enumerate(LEVELS):
        xa, xb = span(k)
        # walking floor
        emit("terrace_%d" % k,
             "extrude2d([%s], %s, %s)" % (
                 band_poly(lambda x, k=k: yf(k, x), xa, xb,
                           lambda x, k=k: yf(k, x) + DEPTH), f(z - FLOOR_T), f(z)),
             ["smooth(24)", vc(STONE_PALE, 0.75),
              mat("pave_%d" % k, STONE_PALE, rough=0.9)],
             views=views_for(k))

        # arcaded riser carrying the terrace above the one below
        z_low = z - FLOOR_T - 7.2
        z_high = z - FLOOR_T
        if k == 0:
            z_low = 1.2
        nb = max(4, int(round((xb - xa) / 9.0)))
        w = (xb - xa) / nb
        for i in range(nb):
            xc = xa + w * (i + 0.5)
            h = z_high - z_low
            hs = h * 0.52
            emit("arcade_%d_%02d" % (k, i),
                 "extrude2d(%s, 0, 1.9)" % spandrel(min(w * 0.34, hs * 0.92), hs, h, 10),
                 ["rot(90, 0, 0)", "rot(0, 0, %s)" % f(-tangent_deg(k, xc)),
                  "move(%s, %s, %s)" % (f(xc), f(yf(k, xc) + 0.9), f(z_low)),
                  "smooth(24)", vc(STONE, 0.8), mat("arch_%d" % k, STONE, rough=0.92)],
                 views=views_for(k))

        # balustrade along the front edge
        zr = z + 1.05
        emit("rail_%d" % k,
             "extrude2d([%s], %s, %s)" % (
                 band_poly(lambda x, k=k: yf(k, x) + 0.15, xa, xb,
                           lambda x, k=k: yf(k, x) + 0.55, n=14), f(z + 0.92), f(zr)),
             ["smooth(20)", vc(STONE_PALE, 0.7), mat("rail_%d" % k, STONE_PALE, rough=0.85)],
             views=views_for(k))

        # balusters as one instanced prototype
        npost = max(6, int((xb - xa) / 1.6))
        pos = []
        for i in range(npost):
            x = xa + (xb - xa) * (i + 0.5) / npost
            pos.append((x, yf(k, x) + 0.35, z))
        emit("balusters_%d" % k,
             "inst(_bal, at=[%s], rot=[%s], scale=[(1,1,1)], name=\"bal_%d\"%s)" % (
                 ", ".join("(%s,%s,%s)" % (f(a), f(b), f(c)) for a, b, c in pos),
                 ", ".join("(0,0,%s)" % f(-tangent_deg(k, p[0])) for p in pos),
                 k, ", group=\"balustrade\""), views=views_for(k))


# --------------------------------------------------------------- stairs
def build_stairs():
    for k, (z, y0, hw) in enumerate(LEVELS[:-1]):
        z2 = LEVELS[k + 1][0]
        x = -14.0 + 2.0 * k
        n = int((z2 - z) / 0.19)
        steps = []
        for i in range(n):
            zz = z + (z2 - z) * i / n
            yy = yf(k, x) + 1.4 + 0.31 * i
            steps.append((x, yy, zz))
        emit("stair_%d" % k,
             "inst(_step, at=[%s], scale=[(1,1,1)], name=\"st_%d\", group=\"stair\")" % (
                 ", ".join("(%s,%s,%s)" % (f(a), f(b), f(c)) for a, b, c in steps), k),
             views=views_for(k))


# --------------------------------------------------------------- pavilion
def build_pavilion():
    cx, cz = 8.0, LEVELS[5][0]
    cy = yf(5, cx) + 7.0

    profile = [(0,0),(11.2,0),(11.2,1.3),(10.3,1.9),(10.3,3.4),(9.5,3.9),
               (9.5,8.6),(10.9,9.2),(10.9,10.1),(8.5,10.7),(8.5,17.5),
               (9.2,18.0),(9.2,18.7),(7.6,19.3),(7.6,26.0),(8.1,26.5),
               (8.1,27.1),(6.4,27.8),(6.4,33.5),(4.6,37.0),(2.6,40.0),(1.2,43.0),(0,45.0)]
    prof = ", ".join("(%s,%s)" % (f(a), f(b)) for a, b in profile)
    emit("pavilion_tower", "revolve([%s], segs=48)" % prof,
         ["smooth(38)", "move(%s, %s, %s)" % (f(cx), f(cy), f(cz)),
          vc(STONE_PALE, 0.8), mat("pav", STONE_PALE, rough=0.86)])

    # colonnade ringing the lower gallery
    cols = [(cx + 10.1 * math.cos(2 * math.pi * i / 24.0),
             cy + 10.1 * math.sin(2 * math.pi * i / 24.0), cz + 3.9) for i in range(24)]
    emit("pavilion_colonnade",
         "inst(_col, at=[%s], scale=[(1,1,1)], name=\"col\", group=\"pavilion/colonnade\")" % (
             ", ".join("(%s,%s,%s)" % (f(a), f(b), f(c)) for a, b, c in cols)))

    # deep-set windows around the shaft
    wins = [(cx + 7.7 * math.cos(2 * math.pi * i / 20.0),
             cy + 7.7 * math.sin(2 * math.pi * i / 20.0), cz + 11.4) for i in range(20)]
    emit("pavilion_windows",
         "inst(_slot, at=[%s], rot=[%s], scale=[(1,1,1)], name=\"win\", group=\"pavilion\")" % (
             ", ".join("(%s,%s,%s)" % (f(a), f(b), f(c)) for a, b, c in wins),
             ", ".join("(0,0,%s)" % f(360.0 * i / 20.0) for i in range(20))))

    # cornice rings catching the light
    for i, (r, dz) in enumerate([(11.0, 9.65), (9.35, 18.35), (8.2, 26.8)]):
        emit("pavilion_cornice_%d" % i, "torus(%s, 0.30, segs=64, rings=10)" % f(r),
             ["smooth(40)", "scale(1, 1, 0.62)", "move(%s, %s, %s)" % (f(cx), f(cy), f(cz + dz)),
              vc((0.82, 0.79, 0.70), 0.55), mat("cor_%d" % i, (0.82, 0.79, 0.70), rough=0.8)])

    emit("pavilion_finial", "revolve([(0,0),(0.9,0),(0.9,0.5),(0.45,1.2),(0.5,2.6),(0,3.4)], segs=16)",
         ["smooth(40)", "move(%s, %s, %s)" % (f(cx), f(cy), f(cz + 44.6)),
          vc((0.86, 0.80, 0.60), 0.5), mat("gold", (0.86, 0.80, 0.60), rough=0.32, metal=0.85)])


# --------------------------------------------------------------- towers
def build_towers():
    spots = [
        (-24.0, 3, 1.0), (34.0, 3, 0.86), (-40.0, 2, 0.72),
        (46.0, 2, 0.66), (-6.0, 4, 0.55), (22.0, 4, 0.5),
    ]
    for i, (x, k, s) in enumerate(spots):
        z = LEVELS[k][0]
        y = yf(k, x) + 5.0
        emit("tower_%d" % i,
             "revolve([(0,0),(3.4,0),(3.4,1.4),(2.9,2.4),(2.9,4.0),(3.1,4.6),(3.1,14.0),(2.3,16.0),(2.3,18.0),(0.9,22.0),(0,26.0),(0,27.0)], segs=32)",
             ["smooth(38)", "scale(%s, %s, %s)" % (f(s), f(s), f(s)),
              "move(%s, %s, %s)" % (f(x), f(y), f(z)),
              vc(STONE_PALE, 0.7), mat("twr_%d" % i, STONE_PALE, rough=0.85)],
             views=("wide", "detail") if k >= 4 else ("wide",))
        emit("tower_cap_%d" % i, "cone(2.5, 0.05, 7.0, segs=24)",
             ["move(%s, %s, %s)" % (f(x), f(y), f(z + 26.0 * s)), "smooth(36)",
              vc((0.62, 0.66, 0.62), 0.7), mat("cap_%d" % i, (0.62, 0.66, 0.62), rough=0.55, metal=0.4)],
             views=("wide", "detail") if k >= 4 else ("wide",))


# --------------------------------------------------------------- great hall
def build_hall():
    z = LEVELS[3][0]
    cx = -46.0
    cy = yf(3, cx) + 9.0
    emit("hall_body", "box(40, 13, 9.5, z0=0)",
         ["bevel(vertical, 0.5, segs=2)", "smooth(30)",
          "move(%s, %s, %s)" % (f(cx), f(cy), f(z)),
          vc(STONE, 0.78), mat("hall", STONE, rough=0.9)],
         views=("wide",))
    emit("hall_roof",
         "loft([(0, [(-21,-8),(21,-8),(21,8),(-21,8)]), (3.0, [(-18,-6.4),(18,-6.4),(18,6.4),(-18,6.4)]), (7.0, [(-2,-0.7),(2,-0.7),(2,0.7),(-2,0.7)])], segs=24)",
         ["smooth(36)", "move(%s, %s, %s)" % (f(cx), f(cy), f(z + 9.5)),
          vc((0.50, 0.56, 0.53), 0.7), mat("hallroof", (0.50, 0.56, 0.53), rough=0.6, metal=0.3)],
         views=("wide",))


# --------------------------------------------------------------- bridge
def build_bridge():
    x = -58.0
    z = 15.0
    emit("bridge_deck",
         "extrude2d([(-2.6,-30),(2.6,-30),(2.6,8),(-2.6,8)], 0, 1.1)",
         ["rot(90, 0, 0)", "smooth(26)", "move(%s, %s, %s)" % (f(x), f(-14.0), f(z)),
          vc(STONE_PALE, 0.75), mat("deck", STONE_PALE, rough=0.9)],
         views=("wide",))
    for i in range(3):
        r = 9.0 - 2.0 * i
        emit("bridge_arch_%d" % i, "arc_tube(center=(0,0,0), rx=%s, rz=%s, start=0, end=180, r=0.42)" % (
            f(r), f(r * 0.62)),
             ["rot(90, 0, 0)", "move(%s, %s, %s)" % (f(x), f(-14.0 + (i - 1) * 7.0), f(z - 0.6)),
              "smooth(34)", vc(STONE_PALE, 0.7), mat("barch_%d" % i, STONE_PALE, rough=0.88)],
         views=("wide",))


# --------------------------------------------------------------- water
def build_waterfalls():
    """Cascades from the upper terraces down into the Bruinen."""
    for wi, (x0, k_top) in enumerate([(-64.0, 4), (40.0, 3)]):
        z_top = LEVELS[k_top][0]
        z_bot = 0.4
        rows = []
        nrow = 26
        for j in range(nrow):
            t = j / (nrow - 1.0)
            z = z_top + (z_bot - z_top) * t
            # the fall steps out over each terrace lip as it descends
            y = yf(k_top, x0) - 1.0 - 6.5 * t + 2.2 * math.sin(t * 7.0 + wi)
            row = []
            for i in range(9):
                u = (i / 8.0 - 0.5)
                xx = x0 + u * (7.5 + 5.0 * t)
                yy = y + 0.7 * math.sin(u * 9.0 + t * 11.0 + wi * 2.0)
                row.append((xx, yy, z))
            rows.append(row)
        grid = ",\n    ".join(
            "[" + ", ".join("(%s,%s,%s)" % (f(a), f(b), f(c)) for a, b, c in r) + "]" for r in rows)
        emit("fall_%d" % wi, "sheet([\n    %s\n], t=0.28)" % grid, [
            "smooth(50)",
            "vcolor(color=(0.80,0.86,0.88), sun=(%s,%s,%s), ao=0)" % (f(SUN[0]), f(SUN[1]), f(SUN[2])),
            mat("fall_%d" % wi, (0.80, 0.86, 0.88), rough=0.08, transmission=0.55, ior=1.33),
        ], views=("wide",))

    # mist gathering at the plunge pools
    for mi, (x0, z0) in enumerate([(-64.0, 1.2), (40.0, 1.2)]):
        emit("mist_%d" % mi, "icosphere(1.0, subdiv=2)",
             ["scale(9.0, 6.0, 2.6)", "move(%s, %s, %s)" % (f(x0), f(3.0), f(z0)),
              "smooth(50)",
              mat("mist_%d" % mi, (0.90, 0.93, 0.94), rough=1.0, alpha=0.30)],
         views=("wide",))


# --------------------------------------------------------------- planting
def build_planting():
    rng = random.Random(11)
    golds = [(0.80, 0.56, 0.15), (0.74, 0.45, 0.13), (0.68, 0.53, 0.20), (0.60, 0.45, 0.18)]
    greens = [(0.27, 0.39, 0.24), (0.22, 0.33, 0.22), (0.32, 0.43, 0.26)]
    for k in range(6):
        for gi, pal in enumerate([golds, greens]):
            n = int(11 - 1.2 * k) if gi == 0 else int(7 - 0.8 * k)
            pts, scal, rots = [], [], []
            xa, xb = span(k)
            for i in range(max(3, n)):
                x = rng.uniform(xa * 0.9, xb * 0.9)
                y = yf(k, x) + rng.uniform(2.0, 14.0)
                z = LEVELS[k][0]
                pts.append((x, y, z))
                sc = rng.uniform(1.5, 2.6)
                scal.append((sc * rng.uniform(0.85, 1.2), sc * rng.uniform(0.85, 1.2), sc * rng.uniform(0.9, 1.3)))
                rots.append((rng.uniform(0, 30), rng.uniform(0, 30), rng.uniform(0, 360)))
            if not pts:
                continue
            emit("grove_%d_%d" % (k, gi),
                 "inst(_blossom, at=[%s], rot=[%s], scale=[%s], name=\"tree_%d_%d\", group=\"grove\")" % (
                     ", ".join("(%s,%s,%s)" % (f(a), f(b), f(c)) for a, b, c in pts),
                     ", ".join("(%s,%s,%s)" % (f(a), f(b), f(c)) for a, b, c in rots),
                     ", ".join("(%s,%s,%s)" % (f(a), f(b), f(c)) for a, b, c in scal), k, gi),
                 views=views_for(k))
