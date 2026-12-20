# Hard-surface helpers for reference-matched builds (exec inside Blender; set COLL_NAME first if you like).
# Convention: 1 Blender unit = 1 mm while building. X = length axis, Y = left (+) / right (-), Z = up.
# make_root() parents everything to an empty scaled 0.001 so exports come out in metres.
import bpy, bmesh, math
from mathutils import Vector

scene = bpy.context.scene
COLL_NAME = globals().get("COLL_NAME", "RefModel")


# ---------- collection / objects ----------
def coll():
    c = bpy.data.collections.get(COLL_NAME)
    if c is None:
        c = bpy.data.collections.new(COLL_NAME); scene.collection.children.link(c)
    return c


def mesh_obj(name, bm, link=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    if link:
        coll().objects.link(ob)
    return ob


def wipe(names):
    for n in names:
        ob = bpy.data.objects.get(n)
        if ob:
            bpy.data.objects.remove(ob)


# ---------- primitives (all in mm) ----------
def _prism(name, pts, a0, a1, mk):
    bm = bmesh.new()
    v0 = [bm.verts.new(mk(p, a0)) for p in pts]
    v1 = [bm.verts.new(mk(p, a1)) for p in pts]
    bm.faces.new(v0); bm.faces.new(list(reversed(v1)))
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((v0[i], v0[j], v1[j], v1[i]))
    return mesh_obj(name, bm)


def prism_xz(name, pts, y0, y1):
    """side outline [(x, z), ...] extruded from y0 to y1 (the workhorse: traced outline -> part)"""
    return _prism(name, pts, y0, y1, lambda p, y: (p[0], y, p[1]))


def prism_yz(name, pts, x0, x1):
    """front-view outline [(y, z), ...] extruded along x"""
    return _prism(name, pts, x0, x1, lambda p, x: (x, p[0], p[1]))


def prism_xy(name, pts, z0, z1):
    """top-view outline [(x, y), ...] extruded along z (use with intersect() to round a part seen from above)"""
    return _prism(name, pts, z0, z1, lambda p, z: (p[0], p[1], z))


def hull(name, pts):
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    res = bmesh.ops.convex_hull(bm, input=bm.verts)
    junk = list({id(g): g for g in res["geom_interior"] + res["geom_unused"] if isinstance(g, bmesh.types.BMVert)}.values())
    if junk:
        bmesh.ops.delete(bm, geom=junk, context="VERTS")
    return mesh_obj(name, bm)


def box(name, x0, x1, y0, y1, z0, z1):
    xs, ys, zs = sorted((x0, x1)), sorted((y0, y1)), sorted((z0, z1))
    return hull(name, [(x, y, z) for x in xs for y in ys for z in zs])


def obox(name, cx, cz, u, hu, hv, y0, y1):
    """box in the XZ plane centred on (cx, cz), half-length hu along unit dir u, half-width hv across it"""
    ux, uz = u; vx, vz = -uz, ux
    return hull(name, [(cx + su * hu * ux + sv * hv * vx, y, cz + su * hu * uz + sv * hv * vz)
                       for su in (-1, 1) for sv in (-1, 1) for y in (y0, y1)])


def cyl(name, axis, a0, a1, c1, c2, r, seg=64):
    """axis 'x': circle centred (y=c1, z=c2) from x=a0..a1; axis 'y': circle centred (x=c1, z=c2) from y=a0..a1"""
    pts = [(c1 + r * math.cos(2 * math.pi * i / seg), c2 + r * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
    if axis == "x":
        return prism_yz(name, pts, a0, a1)
    return _prism(name, pts, a0, a1, lambda p, y: (p[0], y, p[1]))


def ellipsoid(name, c, r, seg=32, rings=16):
    """ellipsoid centred at c with radii r=(rx, ry, rz): rivet and screw heads (flatten one radius for a dome)"""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    for v in bm.verts:
        v.co = Vector((c[0] + v.co.x * r[0], c[1] + v.co.y * r[1], c[2] + v.co.z * r[2]))
    return mesh_obj(name, bm)


def lathe(name, prof, seg=72, axis="z"):
    """revolve an (r, h) profile, listed from one end to the other, about z (or x) - rounds, knobs, barrels"""
    bm = bmesh.new(); rings = []
    for r, h in prof:
        ring = [(0, 0, h)] if r < 1e-6 else [(r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), h) for i in range(seg)]
        if axis == "x":
            ring = [(c[2], c[0], c[1]) for c in ring]
        rings.append([bm.verts.new(c) for c in ring])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        if len(a) == 1:
            for i in range(seg): bm.faces.new((a[0], b[i], b[(i + 1) % seg]))
        elif len(b) == 1:
            for i in range(seg): bm.faces.new((a[i], b[0], a[(i + 1) % seg]))
        else:
            for i in range(seg): bm.faces.new((a[i], b[i], b[(i + 1) % seg], a[(i + 1) % seg]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    return mesh_obj(name, bm)


# ---------- 2D outlines ----------
def rrect(x0, x1, z0, z1, r, seg=5):
    """rounded rectangle (x0 < x1, z0 > z1)"""
    pts = []
    for cx, cz, a0 in ((x1 - r, z0 - r, 0), (x0 + r, z0 - r, 90), (x0 + r, z1 + r, 180), (x1 - r, z1 + r, 270)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return pts


def stadium(c, length, r, tilt, seg=10):
    """pill shape centred at c, long axis tilted from vertical by tilt (radians)"""
    ax, az = -math.sin(tilt), math.cos(tilt); h = length / 2 - r; pts = []
    for end, a0 in ((1, 0), (-1, 180)):
        ex, ez = c[0] + ax * h * end, c[1] + az * h * end
        base = math.degrees(math.atan2(az, ax)) - 90
        for i in range(seg + 1):
            a = math.radians(base + a0 + 180 * i / seg)
            pts.append((ex + r * math.cos(a), ez + r * math.sin(a)))
    return pts


def circle(cx, cz, r, seg=40):
    return [(cx + r * math.cos(2 * math.pi * i / seg), cz + r * math.sin(2 * math.pi * i / seg)) for i in range(seg)]


def offset_polyline(pts, d):
    """offset an open 2D polyline (list of Vector) sideways by d (for a part's thickness band, e.g. a trigger blade)"""
    out = []
    for i, p in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        t = (b - a).normalized(); out.append(p + Vector((t.y, -t.x)) * d)
    return out


def edge_x(outline, z, xmin=-1e9, xmax=1e9, front=True):
    """front-most (or rear-most) x of a traced outline at height z: place ribs and grooves that follow a curved edge"""
    best = None
    for i in range(len(outline)):
        (x0, z0), (x1, z1) = outline[i - 1], outline[i]
        if (z0 - z) * (z1 - z) <= 0 and z0 != z1:
            x = x0 + (z - z0) / (z1 - z0) * (x1 - x0)
            if xmin <= x <= xmax and (best is None or (x > best if front else x < best)):
                best = x
    return best


# ---------- modifiers / booleans ----------
def apply_mods(ob):
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = bpy.data.meshes.new_from_object(ev); old = ob.data
    ob.modifiers.clear(); ob.data = me; me.name = ob.name
    bpy.data.meshes.remove(old)


def cut(ob, cutters):
    """EXACT boolean difference with every cutter at once, applied; cutters are deleted"""
    c = bpy.data.collections.new("cut_" + ob.name)
    for k in cutters:
        for u in list(k.users_collection):
            u.objects.unlink(k)
        c.objects.link(k)
    m = ob.modifiers.new("cut", "BOOLEAN"); m.operation = "DIFFERENCE"
    m.operand_type = "COLLECTION"; m.collection = c; m.solver = "EXACT"
    apply_mods(ob)
    for k in list(c.objects):
        bpy.data.objects.remove(k)
    bpy.data.collections.remove(c)


def union(ob, others):
    for k in others:
        m = ob.modifiers.new("u", "BOOLEAN"); m.operation = "UNION"; m.object = k; m.solver = "EXACT"
        apply_mods(ob); bpy.data.objects.remove(k)


def intersect(ob, other):
    m = ob.modifiers.new("i", "BOOLEAN"); m.operation = "INTERSECT"; m.object = other; m.solver = "EXACT"
    apply_mods(ob); bpy.data.objects.remove(other)


def clean_for_bevel(ob, merge=0.05, flat_deg=0.5):
    """Boolean slivers (edges of a few microns) make the bevel's clamp-overlap shrink the WHOLE bevel to ~0,
    so the part renders razor-sharp with smoothing streaks. Weld near verts, drop degenerate faces and dissolve
    coplanar faces / collinear edges before bevelling."""
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=merge)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=merge)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(flat_deg), verts=bm.verts, edges=bm.edges,
                             delimit={'NORMAL'})
    bm.to_mesh(ob.data); bm.free(); ob.data.update()


def _bevel_collapsed(ob):
    """True when the bevel produced (almost) only coincident verts: the clamp shrank it to nothing"""
    bm = bmesh.new(); bm.from_mesh(ob.data); n0 = len(bm.verts)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-3); n1 = len(bm.verts); bm.free()
    return n1 < 0.6 * n0


def bevel(ob, width, segs=3, angle=30, clean=True):
    """angle-limited bevel. Cleans boolean slivers first; if the clamp still collapses the bevel, redo it
    without the clamp (and say so) so the part keeps rounded, light-catching edges."""
    if clean:
        clean_for_bevel(ob)
    keep = ob.data.copy()
    m = ob.modifiers.new("bevel", "BEVEL")
    m.width = width; m.segments = segs; m.limit_method = "ANGLE"; m.angle_limit = math.radians(angle)
    m.use_clamp_overlap = True; m.miter_outer = "MITER_ARC"
    apply_mods(ob)
    if _bevel_collapsed(ob):
        old = ob.data; ob.data = keep; bpy.data.meshes.remove(old)
        m = ob.modifiers.new("bevel", "BEVEL")
        m.width = width; m.segments = segs; m.limit_method = "ANGLE"; m.angle_limit = math.radians(angle)
        m.use_clamp_overlap = False; m.miter_outer = "MITER_ARC"
        apply_mods(ob)
        print(f"bevel: clamp collapsed the bevel on {ob.name}; redone unclamped ({width} mm)")
    else:
        bpy.data.meshes.remove(keep)


def weighted_prism(name, pts, hw, keep_sharp=lambda a, b: False):
    """outline extruded +-hw; the edges around both side faces get bevel weight 1 unless keep_sharp(a, b)
    (a, b = edge end points) says that stretch of the outline stays sharp (e.g. a parting line)"""
    ob = prism_xz(name, pts, -hw, hw); me = ob.data
    att = me.attributes.get("bevel_weight_edge") or me.attributes.new("bevel_weight_edge", "FLOAT", "EDGE")
    for e in me.edges:
        a, b = me.vertices[e.vertices[0]].co, me.vertices[e.vertices[1]].co
        cap = abs(abs(a.y) - hw) < 1e-4 and abs(abs(b.y) - hw) < 1e-4 and abs(a.y - b.y) < 1e-4
        att.data[e.index].value = 1.0 if (cap and not keep_sharp(a, b)) else 0.0
    return ob


def wbevel(ob, width, segs):
    keep = ob.data.copy()
    m = ob.modifiers.new("wb", "BEVEL"); m.width = width; m.segments = segs; m.limit_method = "WEIGHT"
    m.use_clamp_overlap = True; m.miter_outer = "MITER_ARC"
    apply_mods(ob)
    if _bevel_collapsed(ob):      # a micro segment in the traced outline clamped the whole bevel to ~0
        old = ob.data; ob.data = keep; bpy.data.meshes.remove(old)
        m = ob.modifiers.new("wb", "BEVEL"); m.width = width; m.segments = segs; m.limit_method = "WEIGHT"
        m.use_clamp_overlap = False; m.miter_outer = "MITER_ARC"
        apply_mods(ob)
        print(f"wbevel: clamp collapsed the bevel on {ob.name}; redone unclamped ({width} mm)")
    else:
        bpy.data.meshes.remove(keep)


def region(name, outline, hw, bevel_w, segs, keep_box, keep_sharp=lambda a, b: False):
    """one width zone of a part: extrude the full traced outline at this zone's half-width, bevel the side edges,
    then keep only keep_box=(x0, x1, z0, z1). Union the zones afterwards (frame = upper + dust cover + guard + grip)."""
    ob = weighted_prism(name, outline, hw, keep_sharp); wbevel(ob, bevel_w, segs)
    x0, x1, z0, z1 = keep_box
    intersect(ob, box("k", x0, x1, -500, 500, z0, z1))
    return ob


def chamfer_cutter(outline_at, y_floor, y_face, ch, side=1):
    """pocket cutter with straight walls from y_floor to the surface y_face and a ch-wide 45 deg chamfered rim.
    outline_at(grow) -> [(x, z)] outline grown by `grow` mm. Only for convex outlines (it is a hull)."""
    pts = []
    for y, grow in ((y_floor, 0.0), (y_face - ch, 0.0), (y_face + 0.02, ch), (y_face + 4, ch)):
        pts += [(x, side * y, z) for x, z in outline_at(grow)]
    return hull("c", pts)


def serrations(x_start, pitch, count, width, y_face, depth, z0, z1, both_sides=True):
    """vertical groove cutters on the side faces (slide serrations, grip grooves, control ridges)"""
    out = []
    for s in ((-1, 1) if both_sides else (1,)):
        for i in range(count):
            x = x_start + i * pitch
            out.append(box("c", x, x + width, s * (y_face - depth), s * (y_face + 3), z0, z1))
    return out


def dedupe(ob):
    """weld coincident verts and delete duplicate faces left by coplanar booleans (they z-fight). Returns count."""
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    seen, kill = set(), []
    for f in bm.faces:
        k = frozenset(v.index for v in f.verts)
        (kill.append(f) if k in seen else seen.add(k))
    bmesh.ops.delete(bm, geom=kill, context="FACES_ONLY")
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-5)
    bm.to_mesh(ob.data); bm.free(); ob.data.update()
    return len(kill)


def smooth(ob, angle=34):
    for p in ob.data.polygons:
        p.use_smooth = True
    try:
        ob.data.set_sharp_from_angle(angle=math.radians(angle))
    except Exception:
        pass


def finish_meshes():
    """dedupe + weighted normals on every mesh in the collection; returns {name: tris}"""
    tris = {}
    for o in coll().all_objects:
        if o.type != "MESH":
            continue
        dedupe(o)
        if not any(m.type == "WEIGHTED_NORMAL" for m in o.modifiers):
            o.modifiers.new("wn", "WEIGHTED_NORMAL").keep_sharp = True
        tris[o.name] = sum(len(p.vertices) - 2 for p in o.data.polygons)
    return tris


def make_root(name="Root"):
    """empty scaled 0.001 (mm -> m) that parents every top-level mesh of the collection, for export"""
    r = bpy.data.objects.get(name) or bpy.data.objects.new(name, None)
    if r.name not in coll().objects:
        coll().objects.link(r)
    r.scale = (0.001, 0.001, 0.001)
    for o in coll().all_objects:
        if o.type == "MESH" and o.parent is None:
            o.parent = r
    return r


# ---------- materials (object space, so noise scales are in mm) ----------
def hexlin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def finish(name, hex_colour, metallic, rough, bump_scale=None, bump_strength=0.05, grain=(1, 1, 1),
           cavity=0.45, edge_radius=0.6, pebble=None):
    """one finish read off the reference.
    rough: a number, or (lo, hi) driven by fine noise. grain: mapping scale, e.g. (0.04, 3, 3) = lengthwise brushing
    along x. bump_scale: noise scale per mm for micro texture. pebble: Voronoi scale per mm for stippled grips.
    Crevices darken by an AO term (cavity = colour multiplier in grooves); a Bevel node rounds hard-edge shading."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    for n in list(N):
        N.remove(n)
    out = N.new("ShaderNodeOutputMaterial"); b = N.new("ShaderNodeBsdfPrincipled")
    L.new(b.outputs[0], out.inputs[0])
    col = hexlin(hex_colour)
    ao = N.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = 1.4
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"
    mx.inputs[6].default_value = (col[0] * cavity, col[1] * cavity, col[2] * cavity, 1)
    mx.inputs[7].default_value = (*col, 1)
    L.new(ao.outputs["AO"], mx.inputs[0]); L.new(mx.outputs[2], b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = metallic
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = grain; L.new(tc.outputs["Object"], mp.inputs["Vector"])
    if isinstance(rough, tuple):
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 6.0; nz.inputs["Detail"].default_value = 8.0
        L.new(mp.outputs[0], nz.inputs["Vector"])
        mr = N.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = rough
        L.new(nz.outputs["Fac"], mr.inputs["Value"]); L.new(mr.outputs["Result"], b.inputs["Roughness"])
    else:
        b.inputs["Roughness"].default_value = rough
    bv = N.new("ShaderNodeBevel"); bv.samples = 8; bv.inputs["Radius"].default_value = edge_radius
    normal = bv.outputs["Normal"]
    if bump_scale:
        nz2 = N.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = bump_scale; nz2.inputs["Detail"].default_value = 6.0
        L.new(mp.outputs[0], nz2.inputs["Vector"])
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump_strength; bp.inputs["Distance"].default_value = 0.5
        L.new(nz2.outputs["Fac"], bp.inputs["Height"]); L.new(normal, bp.inputs["Normal"]); normal = bp.outputs["Normal"]
    if pebble:
        vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = pebble
        try:
            vo.feature = "SMOOTH_F1"
        except Exception:
            pass
        L.new(tc.outputs["Object"], vo.inputs["Vector"])
        inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
        L.new(vo.outputs["Distance"], inv.inputs[1])
        bp2 = N.new("ShaderNodeBump"); bp2.inputs["Strength"].default_value = 0.75; bp2.inputs["Distance"].default_value = 0.35
        L.new(inv.outputs[0], bp2.inputs["Height"]); L.new(normal, bp2.inputs["Normal"]); normal = bp2.outputs["Normal"]
    L.new(normal, b.inputs["Normal"])
    return m


def set_mat(ob, m):
    ob.data.materials.clear(); ob.data.materials.append(m)
    for p in ob.data.polygons:
        p.material_index = 0


def add_mat_where(ob, m, pick):
    """append material m and assign it to polygons where pick(polygon) is True (grip panels, bore, inserts)"""
    ob.data.materials.append(m); i = len(ob.data.materials) - 1
    for p in ob.data.polygons:
        if pick(p):
            p.material_index = i
