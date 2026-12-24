"""Build a generic quadcopter model: python3 -I tools/drone_glb.py out.glb

Drawn by this project, no source drawing: a body, four arms, four rotor discs and a pod slung below. It stands
for "a drone" only. The type of the drones over Barič in December 2026 has not been published.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from x3d_to_glb import write_glb, nose_turn  # noqa: E402


def box(cx, cy, cz, sx, sy, sz):
    """Triangles of a box centered at c with sizes s (x forward, y up, z right)."""
    x0, x1, y0, y1, z0, z1 = cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2, cz - sz / 2, cz + sz / 2
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (3, 7, 6, 2), (0, 4, 7, 3), (1, 2, 6, 5)]
    out = []
    for a, b, c, d in faces:
        out += [[v[a], v[b], v[c]], [v[a], v[c], v[d]]]
    return out


def disc(cx, cy, cz, r, h, n=20):
    """A flat cylinder (rotor sweep) around the vertical axis."""
    ring = [(cx + r * math.cos(2 * math.pi * k / n), cz + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    top, bot = cy + h / 2, cy - h / 2
    out = []
    for k in range(n):
        (ax, az), (bx, bz) = ring[k], ring[(k + 1) % n]
        out.append([(cx, top, cz), (bx, top, bz), (ax, top, az)])
        out.append([(cx, bot, cz), (ax, bot, az), (bx, bot, bz)])
        out += [[(ax, bot, az), (ax, top, az), (bx, top, bz)], [(ax, bot, az), (bx, top, bz), (bx, bot, bz)]]
    return out


def main():
    body, arms, rotors = [], [], []
    body += box(0, 0, 0, 0.34, 0.12, 0.2)
    body += box(0.02, -0.12, 0, 0.16, 0.1, 0.09)     # the pod
    for sx in (1, -1):
        for sz in (1, -1):
            # Arm from the body out to the rotor at 45 degrees, as boxes along its length.
            ex, ez = sx * 0.32, sz * 0.32
            for t in (0.25, 0.5, 0.75, 1.0):
                arms += box(ex * t, 0, ez * t, 0.06, 0.04, 0.06)
            rotors += disc(ex, 0.05, ez, 0.17, 0.015)
    parts = [((0.12, 0.13, 0.14), body), ((0.3, 0.31, 0.33), arms), ((0.55, 0.57, 0.6), rotors)]
    print(sys.argv[1], write_glb(parts, sys.argv[1], nose_turn('+x')))


if __name__ == '__main__':
    main()
