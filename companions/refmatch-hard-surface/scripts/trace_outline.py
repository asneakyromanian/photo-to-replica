# Trace one orthographic view of a reference sheet into model-space outlines in mm.
# usage: python trace_outline.py config.json
# Model frame: x along the object's length, z up. Config keys (sheet pixels unless noted):
#   image, crop [x0,y0,x1,y1], wipe [[x0,y0,x1,y1],...] (painted white: rulers, labels, other views)
#   threshold (grey < threshold = object, default 160), upsample (default 4)
#   origin_px [u,v]: sheet pixel that becomes model (0,0)
#   scale: either mm_per_px, or scale_px [u_a,u_b] + scale_mm (a known length between two columns)
#   x_dir: +1 if model +x points right in the image, -1 if left
#   parts: [{name, rows [v_top, v_bottom] (optional band), eps (simplify, upsampled px),
#            hole_name (optional: also save the biggest hole), inside_hole_name (optional: dark pixels in that hole),
#            clip_mm [x0, x1, z0, z1] (optional: only this model-space box; parts that touch are split on its edges),
#            mask_image (optional: binary png the size of the crop, e.g. a wood-only colour mask, used instead of the
#            threshold), open (optional: opening kernel in upsampled px, drops thin attachments like sling loops)}]
#   out: output json path, debug: overlay png path
import cv2, numpy as np, json, sys

cfg = json.load(open(sys.argv[1]))
img = cv2.imread(cfg["image"])
g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
for x0, y0, x1, y1 in cfg.get("wipe", []):
    g[y0:y1, x0:x1] = 255
X0, Y0, X1, Y1 = cfg["crop"]
UP = cfg.get("upsample", 4)
OU, OV = cfg["origin_px"]
S = cfg.get("mm_per_px") or cfg["scale_mm"] / abs(cfg["scale_px"][1] - cfg["scale_px"][0])
XD = cfg.get("x_dir", 1)


def to_model(u, v):
    x = X0 + (u + 0.5) / UP - 0.5
    y = Y0 + (v + 0.5) / UP - 0.5
    return round(XD * (x - OU) * S, 3), round((OV - y) * S, 3)


def to_big(x, z):
    return ((OU + XD * x / S) - X0 + 0.5) * UP - 0.5, ((OV - z / S) - Y0 + 0.5) * UP - 0.5


def row(v):
    return max(0, int(round((v - Y0 + 0.5) * UP - 0.5)))


crop = g[Y0:Y1, X0:X1]
big = cv2.GaussianBlur(cv2.resize(crop, None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC), (5, 5), 0)
mask = (big < cfg.get("threshold", 160)).astype(np.uint8) * 255
mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))


def poly(c, eps):
    return [to_model(p[0][0], p[0][1]) for p in cv2.approxPolyDP(c, eps, True)]


out = {"scale_mm_per_px": S}
for p in cfg["parts"]:
    if p.get("mask_image"):
        mi = cv2.imread(p["mask_image"], 0)
        m = (cv2.resize(mi, (mask.shape[1], mask.shape[0]), interpolation=cv2.INTER_NEAREST) > 127).astype(np.uint8) * 255
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    else:
        m = mask.copy()
    if p.get("clip_mm"):
        x0, x1, z0, z1 = p["clip_mm"]
        (ua, va), (ub, vb) = to_big(x0, z1), to_big(x1, z0)
        keep = np.zeros_like(m)
        keep[max(0, int(round(min(va, vb)))):max(0, int(round(max(va, vb)))), max(0, int(round(min(ua, ub)))):max(0, int(round(max(ua, ub))))] = 255
        m = cv2.bitwise_and(m, keep)
    if p.get("open"):
        k = int(p["open"]); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((k, k), np.uint8))
    if "rows" in p:
        m[:row(p["rows"][0]), :] = 0
        m[row(p["rows"][1]):, :] = 0
    cs, h = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    if not cs:
        print(p["name"], "nothing found"); continue
    oi = max(range(len(cs)), key=lambda i: cv2.contourArea(cs[i]) if h[0][i][3] == -1 else -1)
    out[p["name"]] = poly(cs[oi], p.get("eps", 1.2))
    holes = [cs[i] for i in range(len(cs)) if h[0][i][3] == oi]
    if p.get("hole_name") and holes:
        hull = cv2.convexHull(max(holes, key=cv2.contourArea))
        out[p["hole_name"]] = poly(hull, 1.0)
        if p.get("inside_hole_name"):
            hm = np.zeros_like(m); cv2.fillPoly(hm, [hull], 255)
            inner = cv2.bitwise_and(m, cv2.erode(hm, np.ones((3, 3), np.uint8)))
            ci, _ = cv2.findContours(inner, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
            if ci:
                out[p["inside_hole_name"]] = poly(max(ci, key=cv2.contourArea), 1.0)

json.dump(out, open(cfg["out"], "w"), indent=0)
for k, v in out.items():
    if isinstance(v, list) and v:
        xs = [q[0] for q in v]; zs = [q[1] for q in v]
        print(f"{k:16s} pts={len(v):4d}  x {min(xs):8.1f}..{max(xs):8.1f}  z {min(zs):8.1f}..{max(zs):8.1f} mm")
if cfg.get("debug"):
    dbg = cv2.cvtColor(big, cv2.COLOR_GRAY2BGR)
    cols = [(0, 0, 255), (0, 200, 0), (255, 0, 0), (0, 200, 255), (255, 0, 255), (255, 255, 0)]
    for i, (k, v) in enumerate((k, v) for k, v in out.items() if isinstance(v, list)):
        cv2.polylines(dbg, [np.array([to_big(x, z) for x, z in v], np.int32)], True, cols[i % len(cols)], 2)
    cv2.imwrite(cfg["debug"], dbg)
