"""Convert a Savage X3D model to a GLB for Cesium: python3 -I tools/x3d_to_glb.py in.x3d out.glb [nose]

Takes Transforms, Shapes with Material colors, IndexedFaceSets, Boxes, Cylinders, Cones and simple Extrusions.
Inlines, textures, sounds and scripts are skipped. A ProtoDeclare's body is drawn in place of the scene.
Faces get flat normals and both sides drawn, so winding order does not matter.
nose: the model axis its nose points along, as in X3D axes (default -z); the GLB is turned so the nose
points along glTF +z, which Cesium flies forward.
"""
import json
import math
import struct
import sys
import xml.etree.ElementTree as ET


def nums(s):
    return [float(x) for x in s.replace(',', ' ').split()] if s else []


def matmul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def ident():
    return [[float(i == j) for j in range(4)] for i in range(4)]


def trans(t):
    m = ident()
    m[0][3], m[1][3], m[2][3] = t
    return m


def scale(s):
    m = ident()
    m[0][0], m[1][1], m[2][2] = s
    return m


def rot(r):
    x, y, z, a = r
    n = math.sqrt(x * x + y * y + z * z) or 1
    x, y, z = x / n, y / n, z / n
    c, s, t = math.cos(a), math.sin(a), 1 - math.cos(a)
    return [[t * x * x + c, t * x * y - s * z, t * x * z + s * y, 0],
            [t * x * y + s * z, t * y * y + c, t * y * z - s * x, 0],
            [t * x * z - s * y, t * y * z + s * x, t * z * z + c, 0],
            [0, 0, 0, 1]]


def apply(m, p):
    return [sum(m[i][k] * p[k] for k in range(3)) + m[i][3] for i in range(3)]


def transform_matrix(el):
    t = nums(el.get('translation')) or [0, 0, 0]
    c = nums(el.get('center')) or [0, 0, 0]
    r = nums(el.get('rotation')) or [0, 0, 1, 0]
    s = nums(el.get('scale')) or [1, 1, 1]
    so = nums(el.get('scaleOrientation')) or [0, 0, 1, 0]
    m = trans(t)
    for x in (trans(c), rot(r), rot(so), scale(s), rot([so[0], so[1], so[2], -so[3]]), trans([-v for v in c])):
        m = matmul(m, x)
    return m


class Builder:
    def __init__(self, root):
        self.defs = {}
        for el in root.iter():
            if el.get('DEF'):
                self.defs.setdefault(el.get('DEF'), el)
        self.parts = []  # (color, [triangles of 3 points])

    def real(self, el):
        return self.defs.get(el.get('USE'), el) if el.get('USE') else el

    def walk(self, el, m):
        el = self.real(el)
        tag = el.tag
        if tag in ('Inline', 'Script', 'Sound', 'AudioClip', 'Viewpoint', 'ProtoInstance', 'ExternProtoDeclare',
                   'ProtoDeclare', 'ROUTE', 'TimeSensor', 'TouchSensor', 'PositionInterpolator',
                   'OrientationInterpolator', 'Background', 'NavigationInfo', 'WorldInfo'):
            return
        if tag == 'Transform':
            m = matmul(m, transform_matrix(el))
        if tag == 'Switch':
            kids = [k for k in el if k.tag not in ('IS', 'metadata')]
            w = int(el.get('whichChoice', '-1'))
            for k in kids[w:w + 1] if w >= 0 else []:
                self.walk(k, m)
            return
        if tag == 'LOD':
            kids = [k for k in el if k.tag != 'IS']
            if kids:
                self.walk(kids[0], m)
            return
        if tag == 'Shape':
            self.shape(el, m)
            return
        for k in el:
            self.walk(k, m)

    def shape(self, el, m):
        color = [0.6, 0.6, 0.6]
        tris = []
        for k in el:
            k = self.real(k)
            if k.tag == 'Appearance':
                for mat in k.iter('Material'):
                    mat = self.real(mat)
                    color = nums(mat.get('diffuseColor')) or color
            else:
                tris += self.geometry(k)
        if tris:
            self.parts.append((color[:3], [[apply(m, p) for p in t] for t in tris]))

    def geometry(self, g):
        tag = g.tag
        if tag == 'IndexedFaceSet':
            coord = next((self.real(c) for c in g if c.tag == 'Coordinate'), None)
            if coord is None:
                return []
            pts = nums(coord.get('point'))
            pts = [pts[i:i + 3] for i in range(0, len(pts) - 2, 3)]
            idx = [int(x) for x in nums(g.get('coordIndex'))]
            out, face = [], []
            for i in idx + [-1]:
                if i < 0:
                    for j in range(1, len(face) - 1):
                        if max(face[0], face[j], face[j + 1]) < len(pts):
                            out.append([pts[face[0]], pts[face[j]], pts[face[j + 1]]])
                    face = []
                else:
                    face.append(i)
            return out
        if tag == 'Box':
            x, y, z = [v / 2 for v in (nums(g.get('size')) or [2, 2, 2])]
            c = [[sx * x, sy * y, sz * z] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
            quads = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
            return [t for q in quads for t in ([c[q[0]], c[q[1]], c[q[2]]], [c[q[0]], c[q[2]], c[q[3]]])]
        if tag in ('Cylinder', 'Cone'):
            h = float(g.get('height', '2'))
            r0 = float(g.get('radius', g.get('bottomRadius', '1')))
            r1 = 0.0 if tag == 'Cone' else r0
            n, out = 16, []
            ring = lambda r, y: [[r * math.cos(2 * math.pi * i / n), y, r * math.sin(2 * math.pi * i / n)] for i in range(n)]
            lo, hi = ring(r0, -h / 2), ring(r1, h / 2)
            for i in range(n):
                j = (i + 1) % n
                out += [[lo[i], lo[j], hi[j]], [lo[i], hi[j], hi[i]]]
                out.append([[0, -h / 2, 0], lo[j], lo[i]])
                if r1:
                    out.append([[0, h / 2, 0], hi[i], hi[j]])
            return out
        if tag == 'Extrusion':
            cs = nums(g.get('crossSection')) or [1, 1, 1, -1, -1, -1, -1, 1, 1, 1]
            cs = [cs[i:i + 2] for i in range(0, len(cs) - 1, 2)]
            sp = nums(g.get('spine')) or [0, 0, 0, 0, 1, 0]
            sp = [sp[i:i + 3] for i in range(0, len(sp) - 2, 3)]
            sc = nums(g.get('scale')) or [1, 1]
            sc = [sc[i:i + 2] for i in range(0, len(sc) - 1, 2)]
            # Straight spines only (as in the Savage missiles): cross sections lie in x-z, stepped along the spine.
            rings = []
            for i, s in enumerate(sp):
                k = sc[min(i, len(sc) - 1)]
                rings.append([[s[0] + c[0] * k[0], s[1], s[2] + c[1] * k[1]] for c in cs])
            out = []
            for a, b in zip(rings, rings[1:]):
                for i in range(len(cs) - 1):
                    out += [[a[i], a[i + 1], b[i + 1]], [a[i], b[i + 1], b[i]]]
            return out
        return []


def nose_turn(nose):
    """Matrix taking the nose axis to glTF +z, with +y kept up: Cesium reads a glTF 2.0 model's +z as forward
    and turns it to +x, the axis a model flies along."""
    return matmul(rot([0, 1, 0, -math.pi / 2]), to_x(nose))


def to_x(nose):
    if nose == '-z':
        return rot([0, 1, 0, -math.pi / 2])
    if nose == '+z':
        return rot([0, 1, 0, math.pi / 2])
    if nose == '+x':
        return ident()
    if nose == '-x':
        return rot([0, 1, 0, math.pi])
    if nose == '+y':
        return rot([0, 0, 1, -math.pi / 2])
    raise SystemExit('nose must be one of -z +z +x -x +y')


def write_glb(parts, path, m):
    parts = [(c, [[apply(m, p) for p in t] for t in tris]) for c, tris in parts]
    allp = [p for _, tris in parts for t in tris for p in t]
    lo = [min(p[i] for p in allp) for i in range(3)]
    hi = [max(p[i] for p in allp) for i in range(3)]
    mid = [(lo[i] + hi[i]) / 2 for i in range(3)]
    size = max(hi[i] - lo[i] for i in range(3))
    k = 1.0 / size  # unit length: the longest side is 1, sized in the app
    bufs, views, accs, mats, prims = b'', [], [], [], []
    colors = {}
    for color, tris in parts:
        key = tuple(round(v, 3) for v in color)
        if key not in colors:
            colors[key] = len(mats)
            mats.append({'pbrMetallicRoughness': {'baseColorFactor': list(key) + [1], 'metallicFactor': 0.1,
                                                  'roughnessFactor': 0.7}, 'doubleSided': True})
        pos, nor = [], []
        for t in tris:
            q = [[(p[i] - mid[i]) * k for i in range(3)] for p in t]
            u = [q[1][i] - q[0][i] for i in range(3)]
            v = [q[2][i] - q[0][i] for i in range(3)]
            n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
            ln = math.sqrt(sum(x * x for x in n))
            if ln < 1e-12:
                continue
            n = [x / ln for x in n]
            for p in q:
                pos += p
                nor += n
        if not pos:
            continue
        for data, kind in ((pos, 'POSITION'), (nor, 'NORMAL')):
            raw = struct.pack('<%df' % len(data), *data)
            views.append({'buffer': 0, 'byteOffset': len(bufs), 'byteLength': len(raw), 'target': 34962})
            acc = {'bufferView': len(views) - 1, 'componentType': 5126, 'count': len(data) // 3, 'type': 'VEC3'}
            if kind == 'POSITION':
                acc['min'] = [min(data[i::3]) for i in range(3)]
                acc['max'] = [max(data[i::3]) for i in range(3)]
            accs.append(acc)
            bufs += raw
        prims.append({'attributes': {'POSITION': len(accs) - 2, 'NORMAL': len(accs) - 1}, 'material': colors[key]})
    gltf = {'asset': {'version': '2.0', 'generator': 'x3d_to_glb.py (Savage models, Web3D open-source license)'},
            'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0}], 'meshes': [{'primitives': prims}],
            'materials': mats, 'accessors': accs, 'bufferViews': views, 'buffers': [{'byteLength': len(bufs)}]}
    js = json.dumps(gltf, separators=(',', ':')).encode()
    js += b' ' * (-len(js) % 4)
    bufs += b'\0' * (-len(bufs) % 4)
    out = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(bufs))
    out += struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(bufs), 0x004E4942) + bufs
    open(path, 'wb').write(out)
    return len(prims), sum(len(t) for _, t in parts), [round((hi[i] - lo[i]) * k, 3) for i in range(3)]


def main():
    src, dst = sys.argv[1], sys.argv[2]
    nose = sys.argv[3] if len(sys.argv) > 3 else '-z'
    root = ET.parse(src).getroot()
    b = Builder(root)
    proto = root.find('.//ProtoDeclare/ProtoBody')
    scene = proto if proto is not None else root.find('Scene')
    for k in scene:
        b.walk(k, ident())
    print(dst, write_glb(b.parts, dst, nose_turn(nose)))


if __name__ == '__main__':
    main()
