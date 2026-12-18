"""Assemble and render the Rivendell scene files."""

import os
import subprocess
import sys

import arch
import gen
import terrain

SCULTA = "./node_modules/.bin/sculta"
OUT = "out"

HEADER = '''
_bal = revolve([(0,0),(0.075,0),(0.09,0.08),(0.05,0.26),(0.062,0.54),(0.088,0.68),(0.07,0.84),(0,0.88)], segs=10) | smooth(30)
_step = box(3.6, 0.99, 0.21, z0=0) | smooth(20)
_slot = box(0.42, 0.30, 3.4, z0=0) | smooth(20)
_col = revolve([(0,0),(0.42,0),(0.46,0.18),(0.34,0.5),(0.30,5.6),(0.40,5.9),(0.52,6.1),(0.44,6.35),(0,6.4)], segs=16) | smooth(34)
_blossom = union([icosphere(1.0, subdiv=2) | scale(1.25, 1.2, 0.85), icosphere(0.72, subdiv=2) | move(0.85, 0.2, 0.35), icosphere(0.62, subdiv=2) | move(-0.75, -0.25, 0.25)]) | flat()
'''


def write(path, parts):
    with open(path, "w") as fh:
        fh.write('units("m")\n')
        fh.write(HEADER)
        for _, code, _ in parts:
            fh.write("\n" + code + "\n")


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "wide"
    view = sys.argv[2] if len(sys.argv) > 2 else "iso"
    size = sys.argv[3] if len(sys.argv) > 3 else "1400"

    terrain.build()
    arch.build()

    key = "wide" if which == "wide" else "detail"
    parts = [p for p in gen.PARTS if key in p[2]]

    src = os.path.join(OUT, "rivendell_%s.sculta" % which)
    write(src, parts)
    print("parts:", len(parts))
    png = os.path.join(OUT, "rivendell_%s_%s.png" % (which, view))
    r = subprocess.run([SCULTA, "eval", "--scene", "--strict", "--size", size,
                        "--view", view, "--render", png, src],
                       capture_output=True, text=True)
    lines = [l for l in r.stdout.strip().splitlines() if l.strip()]
    print("\n".join(lines[-3:]))
    if r.returncode != 0:
        print("EXIT", r.returncode)
        print(r.stdout[-4000:])
        print(r.stderr[-2000:])


main()
