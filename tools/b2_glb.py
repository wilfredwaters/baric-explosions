"""Build a simple B-2 model from its planform: python3 -I tools/b2_glb.py out.glb

Outline traced from the public-domain US Army 3-view line drawing on Wikimedia Commons
(File:Northrop_B-2_3-view_line_drawing.png), scaled to the 52.4 m span. A flat wing with a raised centerbody;
enough for the map, not a scale replica.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from x3d_to_glb import write_glb, nose_turn  # noqa: E402

# Half outline, left wing, as (span m, forward m from the center trailing edge), nose to center trailing edge.
HALF = [(0, 20.4), (-26.2, 2.16), (-22.4, -0.34), (-13.67, 5.51), (-7.65, 0.83), (-4.0, 2.67), (0, 0)]
OUTLINE = HALF[:-1] + [(-b, f) for b, f in reversed(HALF[1:-1])]  # closed ring, counterclockwise from the nose


def height(b, f):
    """Top surface: thin wing, thick centerbody, highest a little behind the nose."""
    body = max(0.0, 1 - abs(b) / 7.0)
    return 0.35 + 1.9 * body


def ears(poly):
    """Ear-clipping triangulation of a simple polygon (indexes)."""
    idx = list(range(len(poly)))
    area = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
               for i in range(len(poly)))
    sign = 1 if area > 0 else -1
    cross = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    out = []
    while len(idx) > 3:
        for k in range(len(idx)):
            i, j, l = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = poly[i], poly[j], poly[l]
            if cross(a, b, c) * sign <= 0:
                continue
            if any(cross(a, b, poly[m]) * sign > 0 and cross(b, c, poly[m]) * sign > 0 and cross(c, a, poly[m]) * sign > 0
                   for m in idx if m not in (i, j, l)):
                continue
            out.append((i, j, l))
            idx.pop(k)
            break
        else:
            raise SystemExit('outline is not simple')
    out.append(tuple(idx))
    return out


def main():
    # Add a ridge point on the centerline so the centerbody rises in the middle, not only at nose and tail.
    poly = OUTLINE
    top = [(b, height(b, f), -f) for b, f in poly]
    bot = [(b, -0.25, -f) for b, f in poly]
    tris = []
    for i, j, l in ears(poly):
        tris.append([top[i], top[j], top[l]])
        tris.append([bot[i], bot[l], bot[j]])
    n = len(poly)
    for i in range(n):
        j = (i + 1) % n
        tris += [[top[i], bot[i], bot[j]], [top[i], bot[j], top[j]]]
    # Cockpit hump: a low pyramid on the centerbody behind the nose.
    apex, base = (0, 2.9, -13.5), [(-2.2, height(-2.2, 0), -16.5), (2.2, height(2.2, 0), -16.5),
                                   (2.2, height(2.2, 0), -9.0), (-2.2, height(-2.2, 0), -9.0)]
    for k in range(4):
        tris.append([apex, base[k], base[(k + 1) % 4]])
    print(sys.argv[1], write_glb([((0.22, 0.24, 0.27), tris)], sys.argv[1], nose_turn('-z')))


if __name__ == '__main__':
    main()
