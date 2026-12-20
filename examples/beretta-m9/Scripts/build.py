# Cosmetic M9 display replica: exterior only, solid bodies, blind muzzle recess, nothing functional. mm. exec in Blender with ROOT set.
import sys, math, bpy, bmesh
from mathutils import Vector, Matrix
COLL_NAME = "M9_Replica"
exec(open(__import__("os").path.expanduser("~/.claude/skills/refmatch-hard-surface/scripts/hs_lib.py")).read(), globals())
exec(open(ROOT + "/Scripts/common.py").read(), globals())
exec(open(ROOT + "/Scripts/outlines.py").read(), globals())
import os
MARK = os.environ.get("PISTOL_MARK", "U.S. 9mm M9")      # engraving; the store copy uses a neutral one
GAME = bool(os.environ.get("PISTOL_GAME"))               # game version: open magazine well, so the magazine can come out
LOW = bool(os.environ.get("PISTOL_LOW"))                 # low-poly twin for baking: no checkering, strap grooves, engraving or screw threads
BZ = 17.3                                   # barrel axis height
# half widths by height, from the slide front and rear views
SEC = [(14.2, 0.0), (14.6, 0.7), (14.6, 13.35), *cr([(11.5, 16.0), (10.45, 18.3), (9.7, 20.6), (8.6, 23.0), (7.0, 25.15), (5.2, 26.65), (3.6, 27.4)], 4)]
turn = lambda s: Matrix.Rotation(s * math.pi / 2, 4, "Z")          # lathe axis x -> side face s

def ring_y(x, z, r, w, y):
    """hairline ring cutter on a side face, from y outwards"""
    s = 1 if y > 0 else -1
    a = cyl("c", "y", *sorted((y, y + s * 9)), x, z, r + w, 48); cut(a, [cyl("k", "y", *sorted((y - s, y + s * 12)), x, z, r, 48)]); return a

def side_cyl(s, y0, y1, x, z, r, n=40): return cyl("c", "y", *sorted((s * y0, s * y1)), x, z, r, n)
def slab(name, pts, s, y0, y1): return prism_xz(name, pts, *sorted((s * y0, s * y1)))

def build_slide():
    o = prism_xz("M9_Slide", O["slide"], -30, 30)
    intersect(o, prism_yz("k", SEC + [(-y, z) for y, z in SEC[::-1]], 0, 220))
    intersect(o, prism_xy("k", O["plan"] + [(x, -y) for x, y in O["plan"][::-1]], -5, 40))
    c = []
    for s in (-1, 1):                       # lower chamfer under the nose, running out at the full width
        c.append(hull("c", [(209, s * 7.2, -0.3), (209, s * 10.4, 3.4), (209, s * 20, -0.3), (209, s * 20, 3.4), (189, s * 14.5, -0.3), (189, s * 15.2, 0.4), (189, s * 20, -0.3), (189, s * 20, 0.4)]))
    # open top: long channel with a round front end
    ch = lambda r, e: [(96.5, r)] + [(e - r + r * math.sin(t), r * math.cos(t)) for t in (math.radians(7.5 * i) for i in range(25))] + [(96.5, -r)]
    flare = hull("c", [(x, y, z) for r, e, zz in ((8.0, 191.6, (13.4,)), (9.9, 193.0, (17.2, 60))) for x, y in ch(r, e) for z in zz])      # sloped lip down to the barrel
    cut(o, c + [prism_xy("c", ch(8.0, 191.6), 7.5, 60), flare])
    cut(o, [prism_xy("c", [(96.4, 11.0), (121, 11.0), (124, 9.6), (124, -9.6), (121, -11.0), (96.4, -11.0)], 12.2, 60),
            cyl("c", "x", 180, 215, 0, BZ, 7.95, 96), cyl("c", "x", 93, 98, 0, BZ, 7.9, 96), box("c", 2, 32.5, -5, 5, -2, 40)])
    L = lambda z, a: a + (z - 13.5) * 0.425                       # rear corners: a facet that follows the slanted back
    cut(o, [hull("c", [(L(z, x), s * y, z) for z in (-0.5, 20) for x, y in ((28.4, 14.65), (24.0, 10.6), (12, 10.6), (12, 30), (28.4, 30))]) for s in (-1, 1)])
    bevel(o, 0.35, 2, 26)
    # plain housing under the nose
    half = [math.radians(-9 * i) for i in range(21)]
    lug = prism_yz("l", [(7.4, 3)] + [(7.4 * math.cos(t), -2.7 + 7.4 * math.sin(t)) for t in half] + [(-7.4, 3)], 192, 207.5)
    back = prism_yz("l", [(8.9, 0.6)] + [(8.9 * math.cos(t), -1.3 + 8.9 * math.sin(t)) for t in half] + [(-8.9, 0.6)], 189.6, 204.8)
    bevel(lug, 0.4, 2, 30); bevel(back, 0.4, 2, 30)
    cut(lug, [cyl("c", "x", 206.9, 212, 0, -4.5, 4.1, 64)]); union(o, [lug, back])
    c = [prism_xz("c", [(133.8, -1), (133.8, 0), (131, 0.35), (127.3, 1.55), (115.4, 1.55), (115.4, -1)], 9.5, 30)]
    for i in range(18):                     # slanted serrations, pitch 2.03
        xt = 93.4 - 2.03 * i; xb = xt - 3.3
        for s in (-1, 1):
            c.append(hull("c", [(x + k, s * y, z) for x, z in ((xb, 0.75), (xt, 13.2)) for k, y in ((-0.28, 13.95), (0.28, 13.95), (-0.72, 14.9), (0.72, 14.9))]))
    for s in (-1, 1):
        c.append(side_cyl(s, 6.6, 20, 54.6, 23.6, 1.55))
        c.append(box("c", 109.5, 117.5, *sorted((s * 8.0, s * 11.9)), 10, 16.4))        # dark step beside the barrel
    c += [side_cyl(1, 9.0, 30, 40.3, 17.2, 7.75, 72), side_cyl(-1, 9.0, 30, 39.3, 17.8, 4.95, 72)]      # seats of the safety hubs
    heart = cr([(55.6, 13), (54.4, 8.6), (51, 4.6), (47.2, 2.2), (43.9, 1.5), (41.4, 2.3), (39.4, 5), (36.8, 9.6), (34.4, 13.6)], 5) + [(36, 17), (50, 17)]
    c += [prism_xz("c", heart, 13.95, 20), ring_y(43.0, 4.6, 1.5, 0.18, -14.3)]
    pill = lambda r: [(98, 21 + r)] + [(63 + r * math.cos(t), 21 + r * math.sin(t)) for t in (math.radians(90 + 12 * i) for i in range(16))] + [(98, 21 - r)]
    ext = prism_xz("c", pill(2.05), -12, -8.4); cut(ext, [prism_xz("k", [(x + (2 if x == 98 else 0), z) for x, z in pill(1.7)], -15, -5)]); c.append(ext)      # extractor outline
    c.append(zc(67.5, 1.6, 27.0, 28.3))
    if not LOW: c.append(place(text_cutter(MARK, 4.3, 0.22), Matrix.Translation((166, 14.6, 7.6))))
    cut(o, c); smooth(o, 24)
    p = zc(67.5, 1.3, 26.9, 27.37); p.name = "M9_SlidePin"; smooth(p, 30)
    g = dome("M9_GuideCap", 0, 0, 3.75, 0, 1, 1.25, 0.2); place(g, Matrix.Translation((207.1, 0, -4.5)) @ turn(-1)); smooth(g)
    d = cyl("M9_SafetyDotRed", "y", 13.5, 14.12, 44.2, 4.9, 1.45, 32); smooth(d)

def build_barrel():
    b = lathe_x("M9_Barrel", [(0, 94), (7.5, 94), (7.5, 215.6), (7.1, 216.5), (6.4, 217), (5.7, 217), (5.2, 216.2), (5.2, 160), (0, 160)], BZ); smooth(b, 35)

def build_sights():
    f = prism_xz("M9_FrontSight", [(207.2, 26.6)] + cr([(207.2, 27.3), (205.6, 29.1), (203, 30.5), (200, 31.4), (197.3, 31.75)]) + [(196.9, 31.5), (195.8, 27.4), (195.8, 26.6)], -1.6, 1.6); bevel(f, 0.22, 2, 35); smooth(f, 30)
    d = cyl("M9_FrontDot", "x", -0.12, 0.35, 0, 0, 0.95, 32); place(d, Matrix.Translation((196.36, 0, 29.5)) @ Matrix.Rotation(math.radians(15), 4, "Y")); smooth(d)
    # rear sight: side shape from the slide sheet; notch, ribs and white mark from its own sheet
    r = prism_xz("M9_RearSight", [(48.4, 25.2), (46.3, 30.7), (45.6, 31.7), (42.8, 31.7), (42.1, 30.7), (40.1, 25.2)], -7.3, 7.3)
    intersect(r, prism_yz("k", [(-7.3, 24), (7.3, 24), (7.3, 29.4), (5.8, 31.8), (-5.8, 31.8), (-7.3, 29.4)], 30, 60)); bevel(r, 0.25, 2, 35)
    back = lambda z: 40.1 + (z - 25.2) * 2.0 / 5.5
    c = [box("c", 35, 55, -1.9, 1.9, 28.9, 40)]
    for i in range(8):
        z = 26.2 + 0.6 * i; c.append(hull("c", [(back(z) + a, y, z + b) for y in (-6.2, 6.2) for a, b in ((-1, -0.42), (-1, 0.42), (0.24, 0))]))
    cut(r, c); smooth(r, 30)
    m = prism_xz("M9_RearMark", [(back(26.9) - 0.08, 26.9), (back(26.9) + 0.6, 26.9), (back(28.8) + 0.6, 28.8), (back(28.8) - 0.08, 28.8)], -0.75, 0.75)

def build_levers():
    """safety levers. The slide sheet draws two different shapes: large hub on the left, small slotted hub on the right"""
    hub = lathe("M9_SafetyL", [(0, 8.6), (7.3, 8.6), (7.3, 11.8), (5.9, 14.0), (0, 14.3)], 72, "x"); place(hub, Matrix.Translation((40.3, 0, 17.2)) @ turn(1))
    pad = slab("p", hull2(arc(53.0, 14.2, 3.15, 0, 360, 36) + arc(38.6, 14.2, 3.3, 0, 360, 36)), 1, 11.0, 17.0); bevel(pad, 1.2, 4, 35)
    cut(pad, [box("c", 47.5, 58, 16.6, 20, z - 0.22, z + 0.22) for z in (12.65, 13.7, 14.75, 15.8)] + [hull("c", [(x, y, z) for x, y in ((30, 14.2), (41, 14.9), (47, 17.2), (30, 19), (47, 19)) for z in (8, 20)])])
    union(hub, [pad]); smooth(hub, 30)
    hub = lathe("M9_SafetyR", [(0, 8.6), (4.6, 8.6), (4.6, 13.4), (4.1, 13.9), (0, 13.9)], 64, "x"); place(hub, Matrix.Translation((39.3, 0, 17.8)) @ turn(-1))
    pad = slab("p", hull2(arc(52.2, 13.8, 3.5, 0, 360, 36) + arc(40.9, 13.2, 3.1, 0, 360, 36)), -1, 11.5, 17.0); bevel(pad, 1.3, 4, 35)
    neck = slab("p", hull2(arc(43.2, 16.2, 2.4, 0, 360, 30) + arc(40.9, 13.4, 3.1, 0, 360, 30) + arc(47.0, 14.6, 2.4, 0, 360, 30)), -1, 11.5, 15.6); bevel(neck, 0.8, 3, 35)
    cut(pad, [hull("c", [(x, -y, z) for x, y in ((34, 14.0), (42.5, 15.0), (47.5, 17.2), (34, 19), (47.5, 19)) for z in (8, 20)])])
    t = math.radians(62); cut(hub, [hull("c", [(39.3 + a * 6 * math.cos(t) - b * .45 * math.sin(t), y, 17.8 + a * 6 * math.sin(t) + b * .45 * math.cos(t)) for a in (-1, 1) for b in (-1, 1) for y in (-12.9, -16)])])
    union(hub, [pad, neck]); smooth(hub, 30)

def frame_hw(x, z):
    w = lerp(x, [(191.8, 11.0), (134, 11.2), (100, 12.2), (92, 12.6), (0, 12.6)])
    if z > -20 and x < 24:                  # tang and rear cheeks, seen from above
        t = lerp(x, [(24, 12.6), (17, 10.2), (10, 9.6), (5, 9.4), (2, 8.0), (0.6, 5.2), (-0.2, 2.5)]); k = min(1, max(0, (z + 20) / 4)); w = w + (t - w) * k
    return w
def frame_rad(x, z):
    if z > -0.5 and x > 23.1 or x > 202: return 0.35
    if z < -101: return lerp(-z, [(101, 5.0), (106, 2.0), (107, 0.6)])
    if z > -0.5: return 0.8
    if x > 100: return lerp(x, [(191, 10.6), (158, 10.2), (152, 8.9), (146, 6.4), (140, 3.5), (135, 1.5), (131, 0.5), (100, 0.5)])      # round underside of the dust cover
    if x > 66.2 and z > -52: return 0.5
    if x > 50: return 5.0                                           # front strap
    if z > -16: return 3.2                                          # tang
    return 5.5                                                      # back strap

BUTTON = (63.3, -43.3)                     # one centre for the button, its pocket in the frame and the cut-out in both grips
NOTCH = 6.1
def button_pockets():
    """round seat around the button, with a small chamfered rim, on both sides"""
    out = []
    for s in (-1, 1):
        k = lathe("c", [(0, 10.4), (4.95, 10.4), (4.95, 12.1), (5.6, 12.75), (5.6, 20), (0, 20)], 72, "x"); out.append(place(k, Matrix.Translation((BUTTON[0], 0, BUTTON[1])) @ turn(s)))
    return out
GUARD_PAIRS = [((112, -19.1), (138, -11)), ((116, -20.6), (143, -16.2)), ((119.4, -23.6), (138.4, -18.2)), ((121.6, -27), (133, -22.2)), ((122.9, -31), (129.5, -27)), ((122.9, -35), (127.6, -32.5)), ((121.6, -39), (127, -39)), ((118.8, -43), (127.1, -45.6)),
               ((115, -46), (120, -48.4)), ((110, -48.2), (112, -50.8)), ((104, -49.6), (104.5, -52.3)), ((97, -50), (97, -52.8)), ((90, -49.6), (89.5, -52.2)), ((84, -48.3), (82, -50.6)), ((79.5, -46.4), (75.5, -50.1)), ((76.3, -44), (70.5, -52.5)),
               ((74, -41), (65.2, -60)), ((72.6, -37), (61.5, -50)), ((72.3, -33), (61.5, -34)), ((74.8, -25.8), (62, -22)), ((81, -20.4), (74, -12)), ((86.5, -19.1), (86.5, -11.7)), ((98, -19.1), (98, -11.3))]
def guard_hw(x, z):
    """7 mm at the opening; behind the trigger it slopes out to the full frame width, as shaded on the frame sheet"""
    w = lerp(x, [(147, 8.6), (136, 7.3), (127, 6.9), (80, 6.8), (70, 7.2), (62, 7.6)]); H = O["hole"]; best = (1e9, 0, 0)
    for (a, b), (c, d) in zip(H, H[1:] + H[:1]):                  # nearest point on the rim of the opening
        t = min(1, max(0, ((x - a) * (c - a) + (z - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2))); p, q = a + (c - a) * t, b + (d - b) * t; best = min(best, (math.hypot(x - p, z - q), p, q))
    ss = lambda v: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, v))); dist, p, q = best
    return w + (12.58 - w) * ss((dist + 0.4) / 6.0) * ss((z + 43 - 0.7 * (x - 66) + 15) / 8) * ss((97 - x) / 15)      # fades out smoothly along the bow and under the frame
def ring_plate(name, inner, outer, pairs, hw, r=1.7, step=1.0):
    """closed ring between two outlines: sections join matching points, both rims get a true quarter round that always fits
    the local thickness. All quads, so thin bows stay smooth."""
    def dense(P):
        out = []
        for (x0, z0), (x1, z1) in zip(P, P[1:] + P[:1]):
            n = max(1, round(math.hypot(x1 - x0, z1 - z0) / 0.02)); out += [(x0 + (x1 - x0) * k / n, z0 + (z1 - z0) * k / n) for k in range(n)]
        return out
    def between(D, a, b, n):
        """n even points from a to b, the short way round the loop"""
        N = len(D); near = lambda p: min(range(N), key=lambda k: (D[k][0] - p[0]) ** 2 + (D[k][1] - p[1]) ** 2)
        i, j = near(a), near(b); d = (j - i) % N; d = d if d <= N / 2 else d - N
        return [D[round(i + d * k / n) % N] for k in range(n)]
    I, U = dense(inner), dense(outer); A, B = [], []
    for (a0, b0), (a1, b1) in zip(pairs, pairs[1:] + pairs[:1]):
        st = 4 if max(a0[1], a1[1]) > -19.2 and min(a0[1], a1[1]) > -19.2 else (1.2 if LOW else 0.4) if a0[0] < 80 else 1.4 if LOW else step      # fine where the side slopes, coarse where it is hidden
        n = max(2, round(max(math.dist(a0, a1), math.dist(b0, b1)) / st)); A += between(I, a0, a1, n); B += between(U, b0, b1, n)
    M = len(A)
    def relax(P, n):
        for _ in range(n): P = [tuple((P[k - 1][c] + 2 * P[k][c] + P[(k + 1) % M][c]) / 4 for c in (0, 1)) for k in range(M)]
        return P
    A = relax(A, 2)
    def normals(P, Q):
        """unit normals of P pointing towards Q, smoothed along the rim"""
        out = []
        for k in range(M):
            t = Vector(P[(k + 2) % M]) - Vector(P[k - 2]); n = Vector((-t.y, t.x)).normalized()
            if n.dot(Vector(Q[k]) - Vector(P[k])) < 0: n = -n
            out.append(tuple(n))
        return [Vector(n).normalized() for n in relax(out, 3)]
    nA, nB = normals(A, B), normals(B, A); ka = [math.radians(a) for a in ((0, 22.5, 45, 67.5, 90) if LOW else (0, 15, 30, 45, 60, 75, 90))]
    th = [min(r, 0.36 * min(min(math.dist(a, q) for q in B), min(math.dist(b, q) for q in A))) for a, b in zip(A, B)]      # local thickness, not the slanted distance
    ease = lambda q: [min(q[k], (q[k - 1] + 2 * q[k] + q[(k + 1) % M]) / 4) for k in range(M)]
    to = [min(t, max(0.2, 0.2 + (b[0] - 67) * 0.15)) if b[1] < -40 or b[0] < 70 else t for t, b in zip(th, B)]                # the outer rim ends inside the frame there: no round needed
    for _ in range(6): th, to = ease(th), ease(to)
    bm = bmesh.new(); rows = []
    for k in range(M):
        R = th[k]; a, b = Vector(A[k]), Vector(B[k])
        for_in = [(a + nA[k] * R * (1 - math.sin(t)), R * (1 - math.cos(t))) for t in ka]; for_out = [(b + nB[k] * to[k] * (1 - math.sin(t)), to[k] * (1 - math.cos(t))) for t in ka]
        p0, p1 = for_out[0][0], for_in[0][0]; mid = [(p0.lerp(p1, t), 0) for t in ((0.15, 0.3, 0.45, 0.59, 0.72, 0.83, 0.93) if LOW else (0.1, 0.2, 0.3, 0.39, 0.47, 0.54, 0.61, 0.67, 0.73, 0.79, 0.84, 0.89, 0.93, 0.97))]
        side = for_out[::-1] + mid + for_in                                                                          # outer rim -> flat -> inner rim
        rows.append([bm.verts.new((p.x, hw(p.x, p.y) - d, p.y)) for p, d in side] + [bm.verts.new((p.x, -(hw(p.x, p.y) - d), p.y)) for p, d in side[::-1]])
    for k in range(M):
        a, b = rows[k], rows[(k + 1) % M]; n = len(a)
        for q in range(n): bm.faces.new((a[q], a[(q + 1) % n], b[(q + 1) % n], b[q]))
    if globals().get("DEBUG"):
        from mathutils.bvhtree import BVHTree
        bm.faces.ensure_lookup_table(); t = BVHTree.FromBMesh(bm); L = {tuple(round(c) for c in bm.faces[a].calc_center_median()) for a, b in t.overlap(t) if a < b and not set(bm.faces[a].verts) & set(bm.faces[b].verts)}; print("LOG selfhit", len(L), sorted(L)[:20])
    return mesh_obj(name, bm)

STRAPS = lambda x, z: (x < 24 and -100 < z < -24) or (54 < x < 69 and -100 < z < -56)          # long hand curves of the grip
def build_frame():
    O["frame"] = soften(O["frame"], STRAPS)
    f = rounded_plate("M9_Frame", O["frame"], [O["window"]], frame_hw, frame_rad, extra=[(128 + 1.3 * i, -16.4 + 1.1 * j) for i in range(26) for j in range(13)])
    c = [box("c", 191.8, 210, -20, 20, -20, 5), box("c", 6, 46, -5.2, 5.2, -3, 20)]                        # plain slot the hammer sits in
    pocket = [(64, -16.3), (38, -16.3), (35.3, -20), (33, -38), (28, -57), (22, -80), (15.5, -99), (40, -99), (44, -96), (46.5, -85), (54.5, -50), (54.5, -41), (60, -35.5), (62, -27)]
    plate = [(42, 2), (41.6, -6.5), (30.6, -18.4), (27, -18.2), (18.4, -9.8), (21.6, 2)]
    for s in (-1, 1):
        c += [slab("c", pocket, s, 11.7, 20), slab("c", plate, s, 12.15, 20), side_cyl(s, 9, 20, 26.6, -7.0, 2.3)]
        c += [side_cyl(s, 9, 20, x, z, r, 32) for x, z, r in ((29, -26, 1.6), (21.8, -56, 1.1), (12, -87.4, 2.3), (25.6, -102, 0.8))]
    c += [prism_xz("c", [(110, 2), (98.8, 2), (98.8, -14.6), (100.8, -16.6), (113, -16.6), (116, -9)], 11.2, 20), box("c", 35.9, 37.3, 11, 20, -3.8, -0.8), box("c", 27.6, 32.4, -20, -11, -3.2, 2)]
    c += [prism_xz("c", [(123.1 + sx * 2.6 + 2.3 * math.cos(t), -12.65 + 2.3 * math.sin(t)) for sx, a in ((1, -90), (-1, 90)) for t in (math.radians(a + 15 * i) for i in range(13))], -20, -10.5)]
    # grip-strap grooves follow the straps
    fs = [p for p in O["frame"] if p[0] > 55 and -105 < p[1] < -59.5]; bs = [p for p in O["frame"] if p[0] < 19.7 and -105 < p[1] < -37.6]
    for L, d in ((fs, 1), (bs, -1)) if not LOW else ():
        band = [(x - d * 0.45, z) for x, z in L] + [(x + d * 4, z) for x, z in L[::-1]]
        c += [prism_xz("c", band, y - 0.3, y + 0.3) for y in (i * 1.35 - 6.75 for i in range(11))]
    c += button_pockets()
    if not LOW: c.append(place(text_cutter(MARK, 3.2, 0.2), Matrix.Translation((159, 11.1, -3.9))))
    if GAME: c.append(mag_well())
    cut(f, c)
    bar = prism_xz("b", cr([(100.6, -6.2), (99.6, -3), (96.8, -1.6), (90, -1.5), (84.6, -1.7), (82.2, -3.6), (80.4, -6.9), (78.5, -7.7), (72, -7.8)], 4) + [(42, -7.0), (42, -15.6)] +
                   cr([(78, -15.6), (82, -14.4), (85.5, -11.9), (88, -11.2), (96.6, -11.1), (99.6, -9.5), (100.5, -6.6)], 4), -13.5, -11); bevel(bar, 0.35, 2, 35)
    bush = [slab("b", arc(x, z, 4.4, 0, 351, 39), 1 if n == "L" else -1, 9, 12.35) for n in "LR" for x, z in SCREWS[n]]
    union(f, [bar] + bush); smooth(f, 26)
    g = ring_plate("M9_TriggerGuard", O["hole"], O["guard"], GUARD_PAIRS, guard_hw)
    cut(g, [box("c", 126.75, 130, -5.6, 5.6, z - 0.3, z + 0.3) for z in (-33.5 - 1.15 * i for i in range(0 if LOW else 10))] + button_pockets()); smooth(g, 42)
    box("M9_Core", 34, 188, -8.5, 8.5, -2, 2)                       # light block in the seam between slide and frame

def checker_sheet(ob, border, holes, px, pz, y, h, s):
    """field of real diamond points, trimmed to the border outline and to round holes, joined into ob"""
    if LOW: return
    bb = (min(p[0] for p in border) - px, max(p[0] for p in border) + px, min(p[1] for p in border) - pz, max(p[1] for p in border) + pz)
    bm = bmesh.new(); V = {}
    def v(i, j, yy):
        if (i, j, yy) not in V: V[i, j, yy] = bm.verts.new((bb[0] + i * px / 2, s * yy, bb[2] + j * pz / 2))
        return V[i, j, yy]
    count = {}
    for i in range(1, int((bb[1] - bb[0]) / (px / 2))):
        for j in range(1, int((bb[3] - bb[2]) / (pz / 2))):
            if (i + j) % 2: continue
            R = [(i + 1, j), (i, j + 1), (i - 1, j), (i, j - 1)]; t = bm.verts.new((bb[0] + i * px / 2, s * (y + h), bb[2] + j * pz / 2))
            for k in range(4):
                a, b = R[k], R[(k + 1) % 4]; bm.faces.new((v(*a, y), v(*b, y), t)); count.setdefault(frozenset((a, b)), []).append((a, b))
            bm.faces.new([v(*q, y - 0.5) for q in R[::-1]])
    for L in count.values():
        if len(L) == 1: a, b = L[0]; bm.faces.new((v(*b, y), v(*a, y), v(*a, y - 0.5), v(*b, y - 0.5)))
    f = mesh_obj("c", bm); intersect(f, slab("k", border, s, y - 2, y + 3))
    if holes: cut(f, [side_cyl(s, y - 3, y + 4, x, z, r, 64) for x, z, r in holes])
    for m in (f, ob): m.data.materials.clear()
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.from_mesh(f.data); bm.to_mesh(ob.data); bm.free(); bpy.data.objects.remove(f)

def build_controls():
    t = prism_xz("M9_Trigger", O["trigger"], -3.5, 3.5); bevel(t, 0.8, 3, 30); smooth(t, 30)
    h = prism_xz("M9_Hammer", O["hammer"], -3.9, 3.9); bevel(h, 0.4, 2, 35)
    c = [cyl("c", "y", -9, 9, 22.35, 20.55, 2.0, 48)]
    for i in range(15):                     # spur ridges
        a = math.radians(62 + 8.4 * i); r = 4.15
        c.append(hull("c", [(22.35 + (r + k) * math.cos(a) + w * math.sin(a), y, 20.55 + (r + k) * math.sin(a) - w * math.cos(a)) for y in (-5, 5) for k, w in ((-0.32, 0), (0.5, -0.36), (0.5, 0.36))]))
    cut(h, c); smooth(h, 30)
    td = prism_xz("M9_TakedownLever", O["takedown"], 10.5, 13.6); bevel(td, 0.45, 3, 28)
    tab = box("p", 102.7, 112, 10.5, 13.9, -3.8, -0.2); cut(tab, [box("c", 100, 110.2, 13.3, 16, -2.45, -1.5)]); bevel(tab, 0.25, 2, 40)
    union(td, [tab, dome("p", 121.6, -12.3, 2.05, 13.4, 1, 1.0, 0.5)]); smooth(td, 30)
    # slide stop (own sheet, 0.153 mm/px so it spans the same 39 mm as on the frame sheet)
    S = .153; p = lambda u, v: (96.6 - (u - 62) * S, 0.7 - (v - 203) * S); rad = math.radians
    out = [(87 + 25 * math.cos(a), 246 + 25 * math.sin(a)) for a in (rad(55 + 9 * i) for i in range(22))] + [(122, 209.5), (202, 209.5), (206, 207), (210, 203)] + [(293 + 24.5 * math.sin(a), 227.5 - 24.5 * math.cos(a)) for a in (rad(12 * i) for i in range(16))] + [(122, 259), (112, 261)]
    st = prism_xz("M9_SlideStop", [p(*q) for q in out], 11.6, 14.4); bevel(st, 0.35, 2, 30)
    pad = prism_xz("p", [p(*q) for q in [(243, 203.5)] + [(293 + 23 * math.sin(a), 226.5 - 23 * math.cos(a)) for a in (rad(12 * i) for i in range(8))] + [(259, 227), (252, 217)]], 13.5, 17.0); bevel(pad, 0.4, 2, 35)
    cut(pad, [hull("c", [(x, y, p(0, v)[1] + k) for x in (50, 67.5) for y, k in ((16.4, 0), (18, 0.45), (18, -0.45))]) for v in (206.5, 210.5, 214.5, 218.5, 222.5)])
    cut(st, [prism_xz("c", [p(*q) for q in ((136, 235), (232, 233), (227, 240), (225, 262), (119, 262))], 13.5, 20)])
    cx, cz = p(87, 246); union(st, [pad, dome("p", cx, cz, 14 * S, 14.2, 1, 0.3, 0.5)]); smooth(st, 30)
    pins = [dome("M9_Pins", 92.5, -15.0, 2.3, 12.0, 1, 0.4, 0.5), dome("p", 92.7, -14.0, 1.3, 12.2, -1, 0.2, 0.25), dome("p", 117.6, -4.4, 3.1, 11.2, -1, 0.9, 0.6)]
    union(pins[0], pins[1:]); smooth(pins[0], 30)
    # release button: ring and checkered face from its own sheet; plain cap on the right
    S = 4.4 / 85; x, z = BUTTON
    b = lathe("M9_MagButton", [(0, 9), (3.2, 9), (3.2, 12.2), (82 * S, 12.2), (85 * S, 12.5), (85 * S, 13.9), (76 * S, 14.6), (73.5 * S, 14.6), (73 * S, 14.35), (0, 14.35)], 72, "x"); place(b, Matrix.Translation((x, 0, z)) @ turn(1))
    checker_sheet(b, arc(x, z, 73.2 * S, 0, 354, 60), [], 0.82, 0.82, 14.37, 0.36, 1); smooth(b, 26)
    q = lathe("M9_MagButtonR", [(0, 9), (3.2, 9), (3.2, 12.2), (82 * S, 12.2), (85 * S, 12.5), (85 * S, 13.7), (74 * S, 14.5), (40 * S, 14.75), (0, 14.8)], 72, "x"); place(q, Matrix.Translation((x, 0, z)) @ turn(-1)); smooth(q, 30)
    mb = prism_xz("M9_MagFloor", [(6, -106.9), (56.4, -106.9), (57.8, -108.2), (57.8, -110), (56.8, -111), (5, -111), (4, -110), (4, -108.4)], -12, 12)
    intersect(mb, prism_xy("k", [(4, 11), (5, 12), (46, 12)] + [(46 + 11.8 * math.sin(a), 12 * math.cos(a)) for a in (rad(10 * i) for i in range(1, 18))] + [(46, -12), (5, -12), (4, -11)], -115, -100)); bevel(mb, 0.5, 2, 40); smooth(mb, 30)

# ---------- grips: each side from its own sheet ----------
GL = lambda u, v: (57.5 - (u - 137) * .39, lerp(v, [(60, 9.5), (100, -5.0), (209, -44.5), (358.5, -105.5), (380, -114)]))
GR = lambda u, v: (57.5 + (u - 545) * .41, lerp(v, [(70, 10.5), (111, -5.0), (215, -44.5), (356.5, -105.5), (380, -115)]))
SCREWS = {"L": [GL(154, 139), GL(199.5, 315)], "R": [GR(527, 178), GR(490.5, 314)]}
GRIP_L = [(137, 100), (234, 100), (238, 103.5)] + cr([(245, 127), (243, 132), (238, 136), (232, 141), (226, 148), (222, 157), (219.5, 167), (219, 177), (220.5, 187), (224, 199), (229, 212), (235, 226), (241, 240), (247, 255), (253, 270), (258, 283), (262, 296), (265, 310), (266, 322), (265.5, 335), (263, 350)], 3) + [(261, 356), (258, 358.5), (143, 358.5), (140.5, 356)] + \
    cr([(140.7, 352), (141.7, 344), (142, 335), (141, 324), (139, 312), (136, 299), (132, 284), (127, 266), (122, 248), (119, 238), (116.6, 230.5), (116.4, 227), (118.6, 224), (123, 221), (127, 216), (128.3, 209), (127, 202), (122.5, 196), (117.4, 193.2), (115, 190.6), (113.6, 187)], 3) + [(106, 157), (101, 137)] + cr([(98.2, 125), (98.8, 118), (101.5, 114.2), (106, 112.5)], 3) + [(130, 112), (134, 110), (136, 106)]
GRIP_R = [(460, 111), (594, 111)] + cr([(597, 112.5), (599, 117), (598.5, 122), (595, 137), (590, 152), (584.5, 157), (578, 165), (573.5, 174), (570.5, 186), (569, 193), (567.6, 198), (564.5, 202), (561, 206), (558.8, 211), (558, 218), (560.2, 225), (561.8, 228.5), (561.6, 232), (559, 241), (553, 262), (547, 285), (541, 306), (538, 318), (537, 330), (538, 345), (539, 352)], 3) + [(537, 356.5), (435, 356.5), (432, 353)] + cr([(430, 343), (428, 325), (428.5, 310), (431, 298), (436, 284), (443, 268), (451, 248), (459, 228), (466, 209), (472, 194), (474.5, 182), (474, 170), (471, 160), (466, 152), (459, 145), (452.5, 139), (451.8, 133)], 3) + [(455, 122), (458, 113)]
TEX_L = [(112, 139), (181, 139), (206, 164), (206, 180), (210, 200), (222, 232), (236, 262), (246, 290), (252, 310), (253, 330), (251, 341), (168, 341), (164, 338), (160, 318), (150, 275), (143, 245), (138, 232), (137, 226), (141, 215), (142, 205), (139, 196), (133, 188), (124, 184), (121, 180)]
TEX_R = [(512, 145), (574, 145), (575, 148), (564, 191), (556, 194), (549, 201), (547, 210), (547, 219), (551, 229), (545, 255), (534, 295), (525, 334), (522, 339), (440, 339), (437, 334), (437, 317), (441, 300), (452, 270), (466, 234), (479, 205), (483, 186), (483, 174)]
EAR_L = [(178, 103), (227, 103), (234, 122), (213, 146), (206, 147.5), (198, 144), (172, 114), (172, 107)]
EAR_R = [(468, 115), (512, 115), (521, 122), (522, 126), (497, 151), (489, 155.5), (482, 154), (464, 134)]
HY = 16.6
def inpoly(P, x, z):
    r = False
    for (a, b), (c, d) in zip(P, P[1:] + P[:1]):
        if (b > z) != (d > z) and x < a + (z - b) * (c - a) / (d - b): r = not r
    return r

def build_grips():
    for s, n, G, out, tex, ear, med, R in ((1, "L", GL, GRIP_L, TEX_L, EAR_L, (178, 224), 9.9), (-1, "R", GR, GRIP_R, TEX_R, EAR_R, (511.5, 228.5), 9.4)):
        P = [G(*q) for q in out]; bx, bz = BUTTON; near = [k for k, (x, z) in enumerate(P) if x > 55 and -54.8 < z < -33.2]
        cut_out = cr([(67.7, -32.6), (67.1, -35.0), (66.0, -36.7)] + arc(bx, bz, NOTCH, 78, 282, 14) + [(65.6, -50.0), (65.8, -51.7), (65.2, -54.2)], 2) if s > 0 else \
            cr([(68.2, -32.6), (67.3, -35.0), (66.1, -36.7)] + arc(bx, bz, NOTCH, 78, 272, 14) + [(64.3, -49.75), (64.8, -50.7), (64.6, -52.2), (63.7, -54.4)], 2)
        if P[near[0]][1] < P[near[-1]][1]: cut_out = cut_out[::-1]                  # left sheet runs upwards here, right sheet downwards
        P = P[:near[0]] + cut_out + P[near[-1] + 1:]; T = [G(*q) for q in tex]; E = [G(*q) for q in ear]; mx, mz = G(*med); scr = SCREWS[n]
        P = soften(P, lambda x, z: -99 < z < -8 if x < 34 - 12 * (z < -60) else -99 < z < -58 and x > 50)
        E = [(x, min(z, -7.0)) for x, z in E]    # keeps a solid lip above the scoop
        # thumb scoop: a smooth bowl with a defined edge, part of the surface itself
        cx, cz = sum(q[0] for q in E) / len(E), sum(q[1] for q in E) / len(E); H = []
        for (a, b), (c, d) in zip(E, E[1:] + E[:1]):
            l = math.hypot(c - a, d - b); u, v = (b - d) / l, (c - a) / l; k = u * (cx - a) + v * (cz - b); H.append((u, v, a, b) if k > 0 else (-u, -v, a, b))
        def grip_hw(x, z, H=H):
            q = [u * (x - a) + v * (z - b) for u, v, a, b in H]; lo = min(q)
            if lo <= -1.5: return HY
            d = lo - 1.3 * math.log(sum(math.exp(-(k - lo) / 1.3) for k in q)); t = min(1, max(0, (d + 0.2) / 6.3)); return HY - 1.75 * (1 - (1 - t) ** 2)
        rings = []                              # mesh points follow the edge of the scoop, so the edge stays clean
        for i in range(84):
            a = math.tau * i / 84; lo, hi = 0.0, 30.0
            for _ in range(24): m = (lo + hi) / 2; lo, hi = (m, hi) if grip_hw(cx + m * math.cos(a), cz + m * math.sin(a)) < HY - 1e-5 else (lo, m)
            rings += [(cx + r * math.cos(a), cz + r * math.sin(a)) for r in [lo + 0.5, lo, lo - 0.35, lo - 0.9, lo - 1.7, lo - 2.7, lo - 3.9] + ([lo * 0.4, lo * 0.2] if i % 3 == 0 else [])]
        o = rounded_plate("M9_Grip" + n, P, [], grip_hw, lambda x, z: 0.5 if z > -5.6 or z < -105 else 1.3 if math.hypot(x - BUTTON[0], z - BUTTON[1]) < NOTCH + 1.5 else lerp(-z, [(50, 1.3), (60, 2.8)]) if x > 57 else 2.8,
            extra=rings, extra_drop=1e-6, extra_gap=1.0)
        cut(o, [box("c", -10, 100, *sorted((-s * 40, s * 12.35)), -130, 20)])
        field = slab("c", T, s, HY - (0.25 if LOW else 0.55), HY + 5); cut(field, [side_cyl(s, 5, 40, bx, bz, NOTCH + 2.2, 72)])
        cut(o, [field] + [side_cyl(s, 10, 20, x, z, 4.92, 48) for x, z in scr])
        ring = lathe("m", [(0, HY - 1), (R, HY - 1), (R, HY + 0.02), (R - 0.35, HY + 0.2), (R - 0.8, HY + 0.05), (R - 1.0, HY - 0.25), (0, HY - 0.25)], 72, "x"); place(ring, Matrix.Translation((mx, 0, mz)) @ turn(s)); union(o, [ring])
        checker_sheet(o, T, [(bx, bz, NOTCH + 2.12), (mx, mz, R + 0.15)] + [(x, z, 5.25) for x, z in scr], 1.5, 2.0, HY - 0.53, 0.55, s); smooth(o, 40)
        for i, (x, z) in enumerate(scr):
            w = make_screw(f"M9_GripScrew{n}{i + 1}"); place(w, Matrix.Translation((x, s * (HY + 0.35), z)) @ turn(s) @ Matrix.Rotation(math.radians(25 + 40 * i), 4, "X"))

def make_screw(name):
    """axis x, slotted face at x = 0 pointing to +x; plain rings stand in for the thread"""
    S = 4.75 / 80; P = [(71, 0), (71, 61), (83, 80), (112, 80), (117, 76), (117.5, 47), (121, 42), (160, 42), (166, 37)]
    for i in range(0 if LOW else 12): u = 168 + 10.6 * i; P += [(u, 36), (u + 4, 42), (u + 6, 42)]
    P += [(297, 36), (300, 33), (300, 0)]
    b = lathe(name, [(r * S, (71 - u) * S) for u, r in P], 36, "x"); cut(b, [box("c", -11 * S, 1, -90 * S, 90 * S, -10.5 * S, 10.5 * S)]); smooth(b, 28); return b

exec(open(ROOT + "/Scripts/accessories.py").read(), globals())
STEPS = [("barrel", build_barrel), ("slide", build_slide), ("sights", build_sights), ("safety levers", build_levers), ("frame and trigger guard", build_frame), ("trigger, hammer and levers", build_controls), ("grips and screws", build_grips)]
