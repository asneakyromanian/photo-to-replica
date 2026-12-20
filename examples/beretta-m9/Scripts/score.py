# outline IoU + side-by-side images:  python Scripts/score.py DIR
# Side views are scored against the slide + frame sheets laid together (composite.py); part views against their own panel.
import cv2, numpy as np, sys, os
D = sys.argv[1]; R = .2
def fill(m):
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); o = np.zeros_like(m); cv2.drawContours(o, [max(cs, key=cv2.contourArea)], -1, 1, -1); return o
def light_holes(img, m, amin):
    """real openings: big patches inside the outline that are as bright as the paper"""
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY); h = ((g > 205) & (m > 0)).astype(np.uint8); h = cv2.morphologyEx(h, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)); n, l, s, _ = cv2.connectedComponentsWithStats(h)
    o = np.zeros_like(m)
    for i in range(1, n):
        x, y, w, h_, ar = s[i]
        if ar > amin and (y > 175 or (max(w, h_) < 28 and ar > .6 * w * h_ and 0.75 < w / h_ < 1.33)): o |= (l == i).astype(np.uint8)
    return cv2.dilate(o, np.ones((5, 5), np.uint8)) & m
def over(a, b, out):
    v = np.full((*a.shape, 3), 255, np.uint8); v[(a > 0) & (b > 0)] = (120, 120, 120); v[(a > 0) & (b == 0)] = (0, 0, 230); v[(a == 0) & (b > 0)] = (230, 200, 0); cv2.imwrite(out, v); return v
def paper(f, size=None):
    r = cv2.imread(f, cv2.IMREAD_UNCHANGED).astype(float)
    if size: r = cv2.resize(r, size, interpolation=cv2.INTER_AREA)
    k = r[:, :, 3:] / 255; return (r[:, :, :3] * k + 225 * (1 - k)).astype(np.uint8), (r[:, :, 3] > 127).astype(np.uint8)
iou = lambda a, b: 100 * (a & b).sum() / max(1, (a | b).sum())
for n in ("left", "right", "bare_left", "bare_right"):
    f = f"{D}/{n}.png"
    if not os.path.exists(f): continue
    side = n.split("_")[-1]; t = cv2.imread(f"Renders/target_{side}.png"); m = fill((cv2.cvtColor(t, cv2.COLOR_BGR2GRAY) < 190).astype(np.uint8)); H, W = m.shape
    hole = light_holes(t, m, 120); img, a = paper(f, (W, H)); cut = int((35 + 107.1) / R); m2 = m & (1 - hole)
    hole = np.where(np.arange(H)[:, None] > 175, hole, 0).astype(np.uint8)
    if "bare" not in n:                              # the grips cover the window in the frame
        k, l, s, c = cv2.connectedComponentsWithStats(hole)
        for i in range(1, k):
            x = c[i][0] * R - 4 if side == "right" else 221 - c[i][0] * R
            if x < 60 and s[i, 4] > 3000: m2 |= (l == i).astype(np.uint8) & m
    m2[cut:] = 0; a[cut:] = 0; print(f"{n:11s} IoU {iou(m2, a):.1f}%"); over(m2, a, f"{D}/ov_{n}.png")
    cv2.imwrite(f"{D}/pair_{n}.png", np.vstack([t, img]))
P = {"up_front": ("slide", (755, 108, 932, 342)), "up_rear": ("slide", (1078, 108, 1272, 342)), "up_top": ("slide", (55, 430, 622, 540)), "grip_l": ("grip_left", (92, 96, 272, 362)), "grip_r": ("grip_right", (424, 107, 602, 360)),
     "mag_side": ("mag_body", (105, 94, 260, 364)), "mag_front": ("mag_body", (796, 94, 875, 364)), "mag_rear": ("mag_body", (1122, 94, 1202, 364)), "base_side": ("mag_baseplate", (56, 198, 298, 269)), "base_front": ("mag_baseplate", (738, 198, 933, 269)), "base_top": ("mag_baseplate", (56, 467, 298, 638))}
for n, (f, (x0, y0, x1, y1)) in P.items():
    if not os.path.exists(f"{D}/{n}.png"): continue
    i = cv2.imread(f"Reference/{f}.webp")[y0:y1, x0:x1]; k = 5; i = cv2.resize(i, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); g = cv2.cvtColor(i, cv2.COLOR_BGR2GRAY)
    m = fill(cv2.morphologyEx((g < 160).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))); m = fill(m)
    ys, xs = np.where(m); h, w = ys.max() - ys.min() + 1, xs.max() - xs.min() + 1; m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; i = i[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    img, a = paper(f"{D}/{n}.png"); a = fill(a); ys, xs = np.where(a); img = img[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; ar = a.shape[1] / a.shape[0]
    s = max(h, 1) / a.shape[0] if h > w else w / a.shape[1]; a2 = cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_NEAREST); img = cv2.resize(img, (a2.shape[1], a2.shape[0]), interpolation=cv2.INTER_AREA)
    HH, WW = max(h, a2.shape[0]), max(w, a2.shape[1]); pad = lambda q, v: cv2.copyMakeBorder(q, (HH - q.shape[0]) // 2, HH - q.shape[0] - (HH - q.shape[0]) // 2, (WW - q.shape[1]) // 2, WW - q.shape[1] - (WW - q.shape[1]) // 2, cv2.BORDER_CONSTANT, value=v)
    M, A = pad(m, 0), pad(a2, 0); print(f"{n:11s} IoU {iou(M, A):.1f}%  aspect sheet {w / h:.3f} model {ar:.3f}")
    L = [pad(i, (225,) * 3), pad(img, (225,) * 3), over(M, A, f"{D}/ov_{n}.png")]; cv2.imwrite(f"{D}/pair_{n}.png", np.vstack(L) if WW > 2 * HH else np.hstack(L))
