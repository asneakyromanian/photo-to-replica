# Silhouette match between one reference view and one model render (transparent PNG).
# usage: python silhouette_iou.py SHEET.png x0 y0 x1 y1 RENDER.png OVERLAY.png [--fit width|height] [--thresh 165]
#        [--see-through-min 400]   (holes in the reference larger than this, in px, are kept open: real openings)
# Both silhouettes are cropped to their bounding boxes, the render is scaled uniformly to the reference
# width (or height), centred, and compared. Overlay: grey = both, red = reference only, cyan = model only.
import cv2, numpy as np, sys

a = sys.argv[1:]
def opt(k, d):
    return type(d)(a[a.index(k) + 1]) if k in a else d
sheet, (x0, y0, x1, y1), render, overlay = a[0], map(int, a[1:5]), a[5], a[6]
FIT, TH, HOLE = opt("--fit", "width"), opt("--thresh", 165), opt("--see-through-min", 400)

img = cv2.imread(sheet)
g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)[y0:y1, x0:x1]
m = cv2.morphologyEx((g < TH).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(m)
big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
bx, by, bw, bh = st[big, :4]
ref = np.zeros_like(m)
for i in range(1, n):                       # main body plus sizeable parts next to it (sights, baseplate)
    cx, cy = st[i, 0] + st[i, 2] / 2, st[i, 1] + st[i, 3] / 2
    near = bx - 8 <= cx <= bx + bw + 8 and by - 8 <= cy <= by + bh + 8
    if i == big or (st[i, cv2.CC_STAT_AREA] > 300 and near):
        ref[lab == i] = 1
inv = (1 - ref) * 255
cv2.floodFill(inv, np.zeros((inv.shape[0] + 2, inv.shape[1] + 2), np.uint8), (0, 0), 0)
nh, hl, hs, _ = cv2.connectedComponentsWithStats((inv > 0).astype(np.uint8))
for i in range(1, nh):                      # fill specks and glints, keep real openings
    if hs[i, cv2.CC_STAT_AREA] < HOLE:
        ref[hl == i] = 1

r = cv2.imread(render, cv2.IMREAD_UNCHANGED)
mod = (r[:, :, 3] > 127).astype(np.uint8)


def bbox(mask):
    ys, xs = np.nonzero(mask)
    return mask[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


A0, B0 = bbox(ref), bbox(mod)
s = A0.shape[1] / B0.shape[1] if FIT == "width" else A0.shape[0] / B0.shape[0]
B0 = (cv2.resize(B0, (max(1, round(B0.shape[1] * s)), max(1, round(B0.shape[0] * s))), interpolation=cv2.INTER_AREA) > 0.5).astype(np.uint8)
H, W = max(A0.shape[0], B0.shape[0]), max(A0.shape[1], B0.shape[1])
A = np.zeros((H, W), np.uint8); B = np.zeros((H, W), np.uint8)
A[(H - A0.shape[0]) // 2:(H - A0.shape[0]) // 2 + A0.shape[0], (W - A0.shape[1]) // 2:(W - A0.shape[1]) // 2 + A0.shape[1]] = A0
B[(H - B0.shape[0]) // 2:(H - B0.shape[0]) // 2 + B0.shape[0], (W - B0.shape[1]) // 2:(W - B0.shape[1]) // 2 + B0.shape[1]] = B0
iou = (A & B).sum() / (A | B).sum()
ov = np.full((H, W, 3), 255, np.uint8)
ov[(A == 1) & (B == 1)] = (110, 110, 110); ov[(A == 1) & (B == 0)] = (0, 0, 230); ov[(A == 0) & (B == 1)] = (230, 200, 0)
cv2.imwrite(overlay, cv2.resize(ov, None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST))
print(f"IoU {iou * 100:.1f}%  aspect ref {A0.shape[1] / A0.shape[0]:.3f} model {B0.shape[1] / B0.shape[0]:.3f}  "
      f"ref-only px {int(((A == 1) & (B == 0)).sum())}  model-only px {int(((A == 0) & (B == 1)).sum())}")
