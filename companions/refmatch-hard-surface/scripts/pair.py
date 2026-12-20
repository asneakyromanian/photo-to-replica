# Side-by-side of a reference crop and a model render at the same height, for judging surface detail.
# usage: python pair.py SHEET.png x0 y0 x1 y1 RENDER.png OUT.png [bg_grey]
# A transparent render is composited on the sheet's background grey first.
import cv2, numpy as np, sys

a = sys.argv[1:]
x0, y0, x1, y1 = map(int, a[1:5])
ref = cv2.imread(a[0])[y0:y1, x0:x1]
bg = int(a[7]) if len(a) > 7 else int(np.median(ref[:4].reshape(-1, 3), axis=0).mean())
im = cv2.imread(a[5], cv2.IMREAD_UNCHANGED)
if im.shape[2] == 4:
    al = im[:, :, 3:4].astype(np.float32) / 255
    ys, xs = np.nonzero(im[:, :, 3] > 10)
    im = (im[:, :, :3] * al + bg * (1 - al)).astype(np.uint8)[max(0, ys.min() - 10):ys.max() + 10, max(0, xs.min() - 10):xs.max() + 10]
r = ref.shape[0] / im.shape[0]
im = cv2.resize(im, (int(im.shape[1] * r), ref.shape[0]), interpolation=cv2.INTER_AREA)
p = np.hstack([ref, np.full((ref.shape[0], 10, 3), 255, np.uint8), im])
scale = max(1.0, 900 / p.shape[1])
cv2.imwrite(a[6], cv2.resize(p, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC))
print("wrote", a[6], p.shape[1], "x", p.shape[0])
