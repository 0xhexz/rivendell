"""Terrain: the gorge walls, the river Bruinen, and the ridge backdrop.

Camera note: the studio iso view sits at (-X, -Y, +Z), so +X reads lower-right and
+Y upper-right. The built (north, +Y) wall therefore faces the camera, the near
(-Y) side is kept low enough to see over, and everything behind the city is +Y.
"""

import math

from gen import SUN, emit, f, pt, vc, mat, nz

X_MIN, X_MAX = -104.0, 104.0
NX = 128
NZ = 96


def xgrid(n=NX, x0=X_MIN, x1=X_MAX):
    return [x0 + (x1 - x0) * k / (n - 1) for k in range(n)]


def terrace(u, step):
    """Continuous shelf-forming curve: flat treads joined by steep risers."""
    q = math.floor(u / step) * step
    r = (u - q) / step
    return q + step * (r * r * (3 - 2 * r))


def wall_face(side, x, z, base, slope, bow, relief):
    y = base + slope * z + bow * (abs(x) / 104.0) ** 2
    y += relief * (1.35 * nz(x * 0.055, z * 0.05)
                   + 0.52 * nz(x * 0.16, z * 0.14)
                   + 0.24 * nz(x * 0.42, z * 0.36)
                   + 0.09 * nz(x * 0.95, z * 0.85))
    y += terrace(2.6 * nz(x * 0.062, z * 0.058), 0.95)
    return side * y


def sheet_part(name, rows, thickness, color, ao=0.9, views=("wide", "detail")):
    grid = ",\n    ".join(
        "[" + ", ".join("(%s,%s,%s)" % (f(a), f(b), f(c)) for a, b, c in r) + "]" for r in rows)
    emit(name, "sheet([\n    %s\n], t=%s)" % (grid, f(thickness)), [
        "smooth(34)",
        vc(color, ao),
        mat(name, color, rough=0.96),
    ], views=views)


def build():
    # ---- the cliff the city is carved into, with a broken crest
    xs = xgrid()
    coltop = [100.0 + 15.0 * nz(x * 0.021, 5.0) + 7.0 * nz(x * 0.06, 9.0) for x in xs]
    rows = []
    for k in range(NZ):
        row = []
        for j, x in enumerate(xs):
            z = max(4.0, coltop[j]) * (k / (NZ - 1))
            row.append((x, wall_face(1.0, x, z, 6.0, 0.90, 16.0, 3.4), z))
        rows.append(row)
    sheet_part("cliff_n", rows, 0.5, (0.50, 0.47, 0.41), views=("wide",))

    # local rock behind the upper terraces, for the close-up view
    xs_c = [-48.0 + 116.0 * k / 95.0 for k in range(96)]
    rows = []
    for k in range(74):
        row = []
        for x in xs_c:
            z = 33.0 + 56.0 * (k / 73.0)
            row.append((x, wall_face(1.0, x, z, 6.0, 0.90, 16.0, 3.4), z))
        rows.append(row)
    sheet_part("cliff_core", rows, 0.5, (0.50, 0.47, 0.41), views=("detail",))

    # ---- near shoulder: low, so the camera looks over it into the gorge
    xs2 = xgrid(60)
    coltop2 = [15.0 + 8.0 * nz(x * 0.03 + 7, 2.0) for x in xs2]
    rows = []
    for k in range(27):
        row = []
        for j, x in enumerate(xs2):
            z = max(3.0, coltop2[j]) * (k / 26.0)
            y = -(20.0 + 0.55 * z + 10.0 * (abs(x) / 104.0) ** 2
                  + 2.6 * (1.3 * nz(x * 0.05 + 4, z * 0.05)
                           + 0.5 * nz(x * 0.17, z * 0.15))
                  + 0.8 * terrace(2.2 * nz(x * 0.07 + 2, z * 0.06), 0.8))
            row.append((x, y, z))
        rows.append(row)
    sheet_part("cliff_s", rows, 0.4, (0.44, 0.43, 0.38), views=("wide",))

    # ---- one continuous valley floor so nothing floats above the gorge
    xf = xgrid(50)
    floor = [(x, -74.0 + 5.0 * nz(x * 0.02, 41)) for x in xf] + \
            [(x, 12.0 + 3.0 * nz(x * 0.03, 43)) for x in reversed(xf)]
    emit("valley_floor", "extrude2d([%s], -3.4, -0.35)" % ", ".join(
        "(%s,%s)" % (f(a), f(b)) for a, b in floor),
         ["smooth(30)", vc((0.40, 0.39, 0.35), 0.95), mat("floor", (0.40, 0.39, 0.35), 0.97)],
         views=("wide",))

    # ---- talus apron at the foot of the built cliff
    talus = [(x, 7.0 + 1.6 * nz(x * 0.06, 51)) for x in xf] + \
            [(x, 14.0 + 1.6 * nz(x * 0.05, 53)) for x in reversed(xf)]
    emit("talus", "extrude2d([%s], -0.9, %s)" % (
        ", ".join("(%s,%s)" % (f(a), f(b)) for a, b in talus), f(1.6)),
         ["smooth(35)", vc((0.47, 0.45, 0.40), 0.9), mat("talus", (0.47, 0.45, 0.40), 0.96)],
         views=("wide",))

    # ---- the gorge floor and the Bruinen
    xl = xgrid(44)
    bed = [(x, -6.6 - 0.7 * nz(x * 0.09, 0)) for x in xl] + \
          [(x, 6.6 + 0.7 * nz(x * 0.09, 3)) for x in reversed(xl)]
    bed_poly = ", ".join("(%s,%s)" % (f(a), f(b)) for a, b in bed)
    emit("riverbed", "extrude2d([%s], -2.6, -0.5)" % bed_poly,
         ["smooth(30)", vc((0.29, 0.28, 0.24), 0.9), mat("bed", (0.29, 0.28, 0.24), 0.97)],
         views=("wide",))

    water = [(x, -6.2 + 0.55 * nz(x * 0.07, 21)) for x in xl] + \
            [(x, 6.2 + 0.55 * nz(x * 0.07, 27)) for x in reversed(xl)]
    water_poly = ", ".join("(%s,%s)" % (f(a), f(b)) for a, b in water)
    emit("river", "extrude2d([%s], -0.55, 0.15)" % water_poly, [
        "smooth(45)",
        "vcolor(color=(0.34,0.47,0.46), sun=(%s,%s,%s), ao=0)" % (f(SUN[0]), f(SUN[1]), f(SUN[2])),
        mat("water", (0.34, 0.47, 0.46), rough=0.1, transmission=0.72, ior=1.33),
    ], views=("wide",))

    build_backdrop()


def build_backdrop():
    """Ridges beyond the built cliff (+Y), paler with distance."""
    layers = [
        (150.0, 132.0, (0.44, 0.46, 0.44), 0),
        (215.0, 158.0, (0.55, 0.58, 0.60), 1),
        (300.0, 186.0, (0.66, 0.70, 0.74), 2),
    ]
    for i, (y0, h, col, seed) in enumerate(layers):
        xs = xgrid(46)
        crest = []
        for x in xs:
            c = h * (0.40 + 0.60 * math.cos(min(1.0, abs(x) / 190.0) * 1.2))
            c += 0.16 * h * nz(x * 0.028 + i * 7, i * 2.0)
            crest.append(max(8.0, c))
        rows = []
        for k in range(9):
            row = []
            for j, x in enumerate(xs):
                z = crest[j] * (k / 8.0)
                yy = y0 + 14.0 * nz(x * 0.017 + i * 7, k * 0.5 + i * 3)
                row.append((x, yy, z))
            rows.append(row)
        sheet_part("ridge_%d" % i, rows, 1.2, col, ao=0.35, views=("wide",))
