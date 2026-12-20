# display magazine and baseplate from their own sheets (exterior shapes). Numbers are sheet pixels.
GROUND = -111.0
MAG_X = 30                                      # where the magazine sits when it is inside the grip (game version)
def mag_well():
    """blind well in the grip that takes the magazine with 0.35 mm of air"""
    S = 0.42; a, b, h = (111.8 - 165) * S - 0.35, (200.3 - 165) * S + 0.35, 26.6 * S + 0.35; L = 17 * S
    half = [(a, h - 1.0), (a + 1.0, h)] + [(b - L + L * math.sin(t), h * (0.30 + 0.70 * math.cos(t) ** 0.8)) for t in (math.radians(7.5 * i) for i in range(12))] + [(b, h * 0.30)]
    o = prism_xy("k", half + [(x, -y) for x, y in half[::-1]], -5, 107); M = Matrix.Identity(4); M[0][2] = 0.25; M[0][3] = -0.25 * 8 * S
    return place(place(o, M), Matrix.Translation((MAG_X, 0, GROUND)))
def build_mag(X0=255):
    S = 0.42; K = 0.25; V0 = 360.0
    xs = lambda u, v: (u - 165 - K * (352 - v)) * S; gz = lambda u, v: (xs(u, v), (V0 - v) * S)
    r0, r1, H = xs(111.8, 352), xs(200.3, 352), 26.6 * S
    def section(d):
        a, b, h = r0 + d, r1 - d, H - d; L = 17 * S
        half = [(a, h - 1.0), (a + 1.0, h)] + [(b - L + L * math.sin(t), h * (0.30 + 0.70 * math.cos(t) ** 0.8)) for t in (math.radians(7.5 * i) for i in range(12))] + [(b, h * 0.30)]
        return half + [(x, -y) for x, y in half[::-1]]
    def pill(r):
        a, b = gz(170, 301), gz(160, 335); mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; ln = (a[1] - b[1]) / 2
        return [(mx + r * math.cos(t), mz + (ln if i < 15 else -ln) + r * math.sin(t)) for i, t in enumerate(math.radians(180 / 14 * (i if i < 15 else i - 1)) for i in range(30))]
    body = prism_xy("M9_Magazine", section(0), (V0 - 353.5) * S, (V0 - 97) * S); c = []
    for s in (-1, 1):
        c.append(hull("c", [(gz(u, v)[0], s * y, gz(u, v)[1]) for u, v, y in ((220, 106, H + .2), (194.5, 152, H + .2), (194.5, 198, H + .2), (197.5, 211, H + .2), (221, 152, H + .2), (210, 138, H - 2.3), (202.5, 165, H - 2.0))]))
        c.append(hull("c", [(x, s * (H - 1.0), z) for x, z in pill(7 * S)] + [(x, s * (H + .1), z) for x, z in pill(9.2 * S)]))
    cut(body, c); bevel(body, 0.3, 2, 40)
    h = []
    for (u, v), n in zip([(169, 186.5), (155.5, 238.5), (142, 290.5)], ("5", "10", "15")):
        x, z = gz(u, v); h.append(cyl("c", "y", -30, 30, x, z, 4.6 * S, 40)); x, z = gz(u + (11 if n == "5" else 14), v + 2.5)
        for s in (1, -1): h.append(place(text_cutter(n, 4.4, 0.22), Matrix.Translation((x, s * H, z)) @ Matrix.Rotation(0 if s > 0 else math.pi, 4, "Z")))
    h += [prism_xz("c", [gz(*p) for p in ((213.5, 210.5), (236, 215), (236, 225.5), (211, 218.8))], *sorted((s * H * 0.66, s * 30))) for s in (-1, 1)]
    top = [(160, 100.8), (176, 100.8), (212, 99), (215, 99.6), (218, 103), (224, 112), (231, 120.3), (234, 122), (254, 126), (257, 127.5), (270, 130)]
    h.append(prism_xz("c", [gz(*p) for p in top] + [gz(270, 60), gz(160, 60)], -40, 40))
    h.append(prism_yz("c", [(y * S, (V0 - v) * S) for y, v in ((-12, 90), (-12, 108), (-9, 113.5), (0, 116), (9, 113.5), (12, 108), (12, 90))], r0 - 3, r0 + 12 * S))
    cav = prism_xy("c", section(1.1), -5, 130)                      # the wall stays closed behind the dents
    cut(cav, [hull("k", [(gz(u, v)[0], s * y, gz(u, v)[1]) for u, v in ((221, 100), (192, 150), (192, 200), (197, 216), (224, 152)) for y in (H - 3.4, H + 3)]) for s in (-1, 1)] +
        [prism_xz("k", pill(11 * S), *sorted((s * (H - 2.1), s * (H + 4)))) for s in (-1, 1)])
    h += [cav, box("c", r0 - 1, r0 + 0.16, -0.14, 0.14, 4, 102)]
    cut(body, h)
    bm = bmesh.new(); bm.from_mesh(body.data)
    for v in (155, 124, 108): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, (V0 - v) * S), plane_no=(0, 0, 1))
    for q in bm.verts: q.co.y *= lerp(V0 - q.co.z / S, [(400, 1), (155, 1), (124, 20.2 / 26.6), (108, 17.0 / 26.6), (99, 13.0 / 26.6)])
    bm.to_mesh(body.data); bm.free()
    core = prism_xy("M9_MagCore", [(x, y * .8) for x, y in section(1.6)], (V0 - 345) * S, (V0 - 158) * S)      # plain dark filler so the windows read black
    ins = prism_xz("M9_MagInsert", [gz(*p) for p in ((212, 101.5), (234, 100.2), (238, 102.5), (244, 107.8), (251, 109.8), (253.4, 113), (253.6, 119), (251.5, 150), (205, 150))], -13 * S, 13 * S)
    cut(ins, [cyl("c", "x", -60, 60, 0, (V0 - 92) * S, 18 * S, 64)]); bevel(ins, 0.3, 2, 35)
    a, b, w = (109 - 165) * S, (218.8 - 165) * S, 34 * S; q = [math.radians(15 * i) for i in range(7)]
    plan = lambda a, b, h, r: [(a, h - 1), (a + 1, h)] + [(b - r + r * math.sin(t), h - r * .8 + r * .8 * math.cos(t)) for t in q] + [(b - r + r * math.cos(t), -(h - r * .8) - r * .8 * math.sin(t)) for t in q] + [(a + 1, -h), (a, -h + 1)]
    foot = prism_xy("M9_MagFoot", plan(a, b, w, 9), 0, 7.2 * S); bevel(foot, 0.55, 3, 40)
    lip = prism_xy("l", plan((198 - 165) * S, b - .1, w - .3, 6.5), 3 * S, 9.4 * S); bevel(lip, 0.6, 2, 40); union(foot, [lip])
    sh = Matrix.Identity(4); sh[0][2] = K; sh[0][3] = -K * (V0 - 352) * S
    for o in (body, ins, core): place(o, sh)
    k = prism_xy("k", section(1.1), -5, 12); place(k, sh); cut(foot, [k])
    for o in (body, ins, foot, core): place(o, Matrix.Translation((X0, 0, GROUND))); smooth(o, 12 if o is body else 30)

def build_baseplate(X0=312):
    S = 0.2; p = lambda u, v: ((177 - u) * S, (265.5 - v) * S); X = lambda u: (177 - u) * S
    half = cr([(60, 38), (62.5, 49), (70, 60.5), (80, 69.5), (92, 76.8), (103, 81), (114, 82)], 3) + [(281, 82), (289, 79.5), (293, 74), (294, 66)]
    low = prism_xz("M9_Baseplate", [p(*q) for q in ((60, 250), (60, 261), (63, 264.5), (67, 265.5), (288, 265.5), (292.5, 263.5), (294, 260), (294, 236), (292, 233.5), (290, 233), (70.5, 233))], -90 * S, 90 * S)
    intersect(low, prism_xy("k", [(X(u), y * S) for u, y in half] + [(X(u), -y * S) for u, y in half[::-1]], -5, 30)); bevel(low, 0.8, 3, 32)
    lip = prism_xz("m", [p(*q) for q in ((71, 235), (76, 227), (78, 225.5), (89, 225.5), (90.5, 227), (90.5, 235))], -66.3 * S, 66.3 * S); parts = [lip]
    for s in (-1, 1):
        stem = box("w", X(289), X(112), *sorted((s * 55 * S, s * 64.5 * S)), p(0, 235)[1], p(0, 212)[1])
        rail = hull("w", [(X(u), s * y * S, p(0, v)[1]) for u, y, v in ((113, 52, 202), (113, 64, 202), (288, 52, 202), (288, 64, 202), (112, 52, 217), (289.5, 52, 217), (112, 64, 217), (130, 73, 210), (284, 73, 210), (130, 73, 217), (284, 73, 217), (289.5, 66, 217))]); bevel(rail, 0.15, 2, 30); parts += [stem, rail, box("w", X(293), X(211), *sorted((s * 38 * S, s * 57 * S)), p(0, 236)[1], p(0, 233)[1] - 0.06)]
    f = p(0, 233)[1]; cut(low, [box("c", X(296), X(92), -54 * S, 54 * S, f - 0.5, f + 0.4)]); union(low, parts)
    c = [lathe("c", [(0, 2), (13 * S, 2), (19.5 * S, f + .1), (0, f + .1)], 64, "z"), lathe("c", [(0, -1), (24.5 * S, -1), (24 * S, 0), (17.5 * S, 5 * S), (17.5 * S, 11 * S), (0, 11 * S)], 64, "z")]
    for k in c: place(k, Matrix.Translation((X(178.5), 0, 0)))
    cut(low, c)
    plug = lathe("M9_BaseplatePin", [(0, .1), (14.5 * S, .1), (16 * S, .1 + 1.5 * S), (16 * S, 10.5 * S), (0, 10.5 * S)], 64, "z"); place(plug, Matrix.Translation((X(178.5), 0, 0)))
    for o in (low, plug): place(o, Matrix.Translation((X0, 0, GROUND))); smooth(o, 30)
ACC_STEPS = [("magazine", build_mag), ("baseplate", build_baseplate)]
