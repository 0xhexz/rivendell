"""Generate the Rivendell scene as Sculta-Pipe source.

Coordinates: X along the valley, Y across it (+Y = the built side), Z up, metres.
Every part is registered with the views it belongs to so the same geometry can be
emitted twice: once as the full valley, once framed for the terrace close-up.
"""

import math
import random

SUN = (0.42, -0.62, 0.86)          # direction toward the light: high, valley side, east

PARTS = []                          # (name, code, views)


def emit(name, expr, ops=(), views=("wide", "detail")):
    code = "%s = %s" % (name, expr)
    for op in ops:
        code += "\n  | " + op
    PARTS.append((name, code, views))


def f(v):
    s = "%.3f" % v
    s = s.rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def pt(x, y, z):
    return "(%s,%s,%s)" % (f(x), f(y), f(z))


def vc(color, ao=1.0):
    return "vcolor(color=(%s,%s,%s), sun=(%s,%s,%s), ao=%s)" % (
        f(color[0]), f(color[1]), f(color[2]), f(SUN[0]), f(SUN[1]), f(SUN[2]), f(ao))


def mat(name, color, rough=0.9, metal=0.0, **kw):
    extra = "".join(", %s=%s" % (k, f(v) if isinstance(v, float) else v) for k, v in kw.items())
    return "mat(\"%s\", color=(%s,%s,%s), roughness=%s, metallic=%s%s)" % (
        name, f(color[0]), f(color[1]), f(color[2]), f(rough), f(metal), extra)


# ---------------------------------------------------------------- noise
_perm = list(range(256))
random.Random(7).shuffle(_perm)
_perm = _perm * 2


def _h(x, y):
    return _perm[(_perm[x & 255] + y) & 255] / 255.0


def _smooth_noise(x, y):
    xi, yi = math.floor(x), math.floor(y)
    xf, yf = x - xi, y - yi
    u = xf * xf * (3 - 2 * xf)
    v = yf * yf * (3 - 2 * yf)
    a = _h(xi, yi)
    b = _h(xi + 1, yi)
    c = _h(xi, yi + 1)
    d = _h(xi + 1, yi + 1)
    return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v


def fbm(x, y, octaves=4):
    total, amp, freq, norm = 0.0, 1.0, 1.0, 0.0
    for _ in range(octaves):
        total += amp * _smooth_noise(x * freq, y * freq)
        norm += amp
        amp *= 0.5
        freq *= 2.0
    return total / norm


def nz(x, y, octaves=4):
    """Signed fbm in roughly [-1, 1]."""
    return fbm(x, y, octaves) * 2.0 - 1.0
