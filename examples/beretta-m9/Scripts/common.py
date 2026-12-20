# helpers shared with the Desert Eagle build (copied so this folder stands alone; hs_lib comes from the refmatch skill)
import math, bpy, bmesh
from mathutils import Vector, Matrix
def mir(half):
    """right half (y>=0) listed top to bottom -> closed symmetric (y, z) section"""
    return half + [(-y, z) for y, z in reversed(half) if y > 1e-6]

def dome(name, x, z, r, y, s, h=1.4, flat=0.8):
    """round pin head: short cylinder with a domed face, on side s"""
    prof = [(0, y - 3), (r, y - 3), (r, y + flat)] + [(r * math.cos(math.radians(a)), y + flat + h * math.sin(math.radians(a))) for a in (15, 30, 45, 60, 75)] + [(0, y + flat + h)]
    ob = lathe(name, prof, 40, "x")             # about x; turn it onto y
    for v in ob.data.vertices:
        a, b, c = v.co; v.co = (x + b, s * a, z + c)
    if s > 0: ob.data.flip_normals()
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(ob.data); bm.free()
    return ob

def lathe_x(name, prof, z):
    ob = lathe(name, prof, 64, "x")
    for v in ob.data.vertices: v.co.z += z
    return ob

def soften(outline, weight, sigma=4.0, step=1.2):
    """steady a hand-read outline: low-pass along the rim where weight(x, z) is 1, without shrinking its large curves"""
    import numpy as np
    Q = []
    for (x0, z0), (x1, z1) in zip(outline, outline[1:] + outline[:1]):
        d = math.hypot(x1 - x0, z1 - z0)
        if d < 1e-3: continue
        n = max(1, round(d / step)) if weight((x0 + x1) / 2, (z0 + z1) / 2) else 1; Q += [(x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n) for i in range(n)]
    P = np.array(Q); L = np.hypot(*(np.roll(P, -1, 0) - P).T); s = np.concatenate([[0], np.cumsum(L)[:-1]]); T = L.sum(); m = (L + np.roll(L, 1)) / 2
    D = np.abs(s[:, None] - s[None]); D = np.minimum(D, T - D); G = np.exp(-D ** 2 / (2 * sigma ** 2)) * m; G /= G.sum(1, keepdims=True)
    S = G @ P; S = S + G @ (P - S); w = np.array([float(weight(*p)) for p in P]); W = np.exp(-D ** 2 / 8) * m; w = np.minimum(w, (W @ w) / W.sum(1)) ** 2
    return [tuple(p) for p in P + (S - P) * w[:, None]]

TRUE_N = {}                                    # part name -> exact surface normal of its rounded plate, used by true_normals()
def true_normals(ob):
    """custom normals from the formula of the surface, so the shading no longer depends on how the faces were cut"""
    f = TRUE_N[ob.name]; me = ob.data; N = [Vector(c.vector) for c in me.corner_normals]; memo = {}; hit = 0
    for p in me.polygons:
        for li in p.loop_indices:
            vi = me.loops[li].vertex_index
            if vi not in memo: memo[vi] = f(me.vertices[vi].co)
            n = memo[vi]
            if n is not None and n.dot(p.normal) > 0.8: N[li] = n; hit += 1
    me.normals_split_custom_set(N); return hit / len(N)

def rounded_plate(name, outline, holes, hw, rad, grid=4.0, extra=(), extra_drop=1.0, extra_gap=0.0):
    """solid with the exact side outline and a true rounded rim: half width y = hw(x,z) minus a quarter-round that depends
    on the distance to the outline, radius rad(x,z) read at the nearest rim point. Immune to bevel clamping on fine curves."""
    import numpy as np
    from mathutils.geometry import delaunay_2d_cdt
    loops = []
    for P in [outline] + holes:
        Q = []
        for (x0, z0), (x1, z1) in zip(P, P[1:] + P[:1]):
            d = math.hypot(x1 - x0, z1 - z0)
            if d < 1e-3: continue
            n = max(1, round(d / 1.6)); Q += [(x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n) for i in range(n)]
        loops.append(Q)
    A = np.array([p for Q in loops for p in Q]); B = np.array([p for Q in loops for p in Q[1:] + Q[:1]])
    E = B - A; L2 = (E ** 2).sum(1)
    # rim radius per segment, averaged along the rim so it never jumps
    RAD, k = [], 0
    for Q in loops:
        m = len(Q); q = np.array([rad(*((A[k + i] + B[k + i]) / 2)) for i in range(m)]); sm = np.where(q <= 0.5, q, sum(np.roll(q, j) for j in range(-3, 4)) / 7)
        RAD += list(sm); k += m
    RAD = np.array(RAD); RA, RB, MA, MB, k = np.empty(len(RAD)), np.empty(len(RAD)), np.empty((len(RAD), 2)), np.empty((len(RAD), 2)), 0
    for Q in loops:                             # radius and outward direction at both ends of every segment, so both run on smoothly
        m = len(Q); q = RAD[k:k + m]; e = E[k:k + m] / np.sqrt(L2[k:k + m])[:, None]; nn = np.stack([e[:, 1], -e[:, 0]], 1)
        if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(Q, Q[1:] + Q[:1])) < 0: nn = -nn
        if k: nn = -nn                          # holes: away from the material
        prev = np.roll(nn, 1, 0); av = nn + prev; av /= np.maximum(1e-6, np.hypot(*av.T))[:, None]; soft = (nn * prev).sum(1) > 0.87
        va = np.where(soft[:, None], av, nn); vb = np.where(np.roll(soft, -1)[:, None], np.roll(av, -1, 0), nn); qa = (q + np.roll(q, 1)) / 2
        RA[k:k + m], RB[k:k + m], MA[k:k + m], MB[k:k + m] = qa, np.roll(qa, -1), va, vb; k += m
    def drop(p, w=1e9):
        """how far the surface sits below the flat side: the deepest round of any rim segment near p (continuous)"""
        t = np.clip(((p - A) * E).sum(1) / L2, 0, 1); c = A + E * t[:, None]; d = np.hypot(*(p - c).T)
        r = np.minimum(RA + (RB - RA) * t, w * 0.9); u = np.clip(r - d, 0, None); return float((r - np.sqrt(np.maximum(0, r * r - u * u))).max())
    def normal(co):
        p = np.array((co.x, co.z)); w = hw(*p); s = 1 if co.y > 0 else -1; t = np.clip(((p - A) * E).sum(1) / L2, 0, 1); c = A + E * t[:, None]; d = np.hypot(*(p - c).T)
        r = np.minimum(RA + (RB - RA) * t, w * 0.9); u = np.clip(r - d, 0, None); S = np.sqrt(np.maximum(0, r * r - u * u)); dr = r - S; i = int(dr.argmax()); h = 0.25
        if abs(abs(co.y) - (w - dr[i])) > 0.05: return None                    # cut surface, not the plate itself
        g = np.array((hw(p[0] + h, p[1]) - hw(p[0] - h, p[1]), hw(p[0], p[1] + h) - hw(p[0], p[1] - h))) / (2 * h)
        if u[i] <= 0: v = -g; y = 1.0
        else:
            m = MA[i] + (MB[i] - MA[i]) * t[i]; m = m / max(1e-6, np.hypot(*m)); v = u[i] * m + (S[i] - d[i]) * (RB[i] - RA[i]) / L2[i] * E[i] - S[i] * g; y = S[i]
        return Vector((v[0], s * y, v[1])).normalized()
    TRUE_N[name] = normal
    def inside(p):
        c = ((A[:, 1] > p[1]) != (B[:, 1] > p[1]))
        with np.errstate(divide="ignore", invalid="ignore"): xi = A[:, 0] + (p[1] - A[:, 1]) / E[:, 1] * E[:, 0]
        return bool((c & (p[0] < xi)).sum() % 2)
    pts = [tuple(p) for p in A]; cell = {}
    key = lambda p: (int(p[0] // 0.5), int(p[1] // 0.5))
    def add(p, gap=0.07):
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for q in cell.get((key(p)[0] + i, key(p)[1] + j), ()):
                    if math.hypot(p[0] - q[0], p[1] - q[1]) < gap: return
        cell.setdefault(key(p), []).append(p); pts.append(tuple(p))
    N = np.stack([-E[:, 1], E[:, 0]], 1) / np.sqrt(L2)[:, None]
    k = 0
    for Q in loops:
        m = len(Q)
        for i in range(m):
            n0, n1 = N[k + (i - 1) % m], N[k + i]; n = n0 + n1; n = n / max(1e-6, np.hypot(*n)); mit = 1 / max(0.35, float(n @ n1))
            r = (RAD[k + (i - 1) % m] + RAD[k + i]) / 2
            for deg in (18, 36, 54, 72, 90) if r > 0.6 else (45, 90):     # rings straight in from each rim point
                d = r * (1 - math.cos(math.radians(deg))); want = r - math.sqrt(max(0, r * r - (r - d) ** 2))
                for sg in (1, -1):
                    q = A[k + i] + n * sg * d * mit
                    if inside(q) and drop(q) < want + 0.12 * r: add(q)
        k += m
    for q in extra:
        q = np.array(q)
        if inside(q) and drop(q) < extra_drop and np.hypot(*(q - A - E * np.clip(((q - A) * E).sum(1) / L2, 0, 1)[:, None]).T).min() >= extra_gap: add(q, 0.3)
    x0, z0 = A.min(0); x1, z1 = A.max(0)
    for x in np.arange(x0 + grid / 2, x1, grid):
        for z in np.arange(z0 + grid / 2, z1, grid):
            p = np.array((x, z))
            if inside(p) and drop(p) < 1e-4: add(p, 1.0)
    edges, k = [], 0
    for Q in loops:
        edges += [(k + i, k + (i + 1) % len(Q)) for i in range(len(Q))]; k += len(Q)
    V, _, F, orig, _, _ = delaunay_2d_cdt([Vector(p) for p in pts], edges, [], 0, 1e-5)
    nb = k; bm = bmesh.new(); up, dn = [], []
    for i, v in enumerate(V):
        rim = any(o < nb for o in orig[i]); p = np.array((v.x, v.y)); w = hw(v.x, v.y)
        y = max(0.25, w - drop(p, w))
        up.append(bm.verts.new((v.x, y, v.y))); dn.append(bm.verts.new((v.x, -y, v.y)))
    count = {}
    for f in F:
        c = sum((V[i] for i in f), Vector((0, 0))) / len(f)
        if not inside(np.array((c.x, c.y))): continue
        bm.faces.new([up[i] for i in f]); bm.faces.new([dn[i] for i in reversed(f)])
        for i, j in zip(f, f[1:] + f[:1]): count[(min(i, j), max(i, j))] = count.get((min(i, j), max(i, j)), 0) + 1
    for (i, j), n in count.items():
        if n == 1: bm.faces.new((up[i], up[j], dn[j], dn[i]))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    return mesh_obj(name, bm)

def lerp(t, K):
    for (a, u), (b, v) in zip(K, K[1:]):
        if (a - t) * (b - t) <= 0: return u + (v - u) * (t - a) / (b - a)
    return K[0][1] if abs(t - K[0][0]) < abs(t - K[-1][0]) else K[-1][1]

def place(ob, M):
    ob.data.transform(M); ob.data.update(); return ob

def text_cutter(body, size, depth):
    """solid letters in the xz plane, centred, readable from +y, spanning y -depth..depth"""
    cu = bpy.data.curves.new("t", "FONT"); cu.body = body; cu.size = size; cu.extrude = depth; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.resolution_u = 3
    t = bpy.data.objects.new("t", cu); coll().objects.link(t)
    me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("t", me); coll().objects.link(o)
    return place(o, Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1))))

def zc(x, r, z0, z1):
    """vertical cylinder cutter (hs_lib.cyl only knows x and y)"""
    return place(lathe("c", [(0, z0), (r, z0), (r, z1), (0, z1)], 48, "z"), Matrix.Translation((x, 0, 0)))

def cr(pts, n=5):
    """Catmull-Rom through an open list of points: smooth curves from few readings"""
    P=[pts[0]]+list(pts)+[pts[-1]]; out=[]
    for i in range(1,len(P)-2):
        p0,p1,p2,p3=P[i-1:i+3]
        for k in range(n):
            t=k/n; out.append(tuple(0.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for a,b,c,d in zip(p0,p1,p2,p3)))
    return out+[tuple(pts[-1])]

def arc(cx,cz,r,a0,a1,n=16):
    return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)),cz+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]

def hull2(P):
    P=sorted(set(P)); c=lambda o,a,b:(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    def h(Q):
        r=[]
        for p in Q:
            while len(r)>1 and c(r[-2],r[-1],p)<=0: r.pop()
            r.append(p)
        return r[:-1]
    return h(P)+h(P[::-1])

