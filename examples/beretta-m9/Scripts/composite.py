# side-view target = frame sheet + slide sheet laid together at the calibrated scales (0.2 mm/px). Colours and shapes are untouched.
import cv2, numpy as np
from grid import V
R = .2; W, H = int(225 / R), int(150 / R)           # x -4..221, z 35..-115
PANEL = {'slideL': (28, 72, 660, 235), 'slideR': (28, 236, 660, 366), 'frameL': (40, 76, 334, 364), 'frameR': (364, 76, 657, 364)}
def warp(view, left):
    f, S, U, XR, VZ, d = V[view]; i = cv2.imread(f'Reference/{f}.webp'); a, b, c, e = PANEL[view]; o = np.full_like(i, 225); o[b:e, a:c] = i[b:e, a:c]; i = o; k = S / R; sgn = -1 if left else 1
    cx = (221 - XR) / R if left else (XR + 4) / R
    return cv2.warpAffine(i, np.float32([[k, 0, cx - U * k], [0, k, 35 / R - VZ * k]]), (W, H), flags=cv2.INTER_CUBIC, borderValue=(225, 225, 225))
def mask(i):
    m = (cv2.cvtColor(i, cv2.COLOR_BGR2GRAY) < 150).astype(np.uint8); n, l, s, _ = cv2.connectedComponentsWithStats(m); m = (l == 1 + np.argmax(s[1:, 4])).astype(np.uint8)
    return cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
for left, a, b, n in ((True, "slideL", "frameL", "left"), (False, "slideR", "frameR", "right")):
    s, f = warp(a, left), warp(b, left); box = np.ones((H, W, 3), np.uint8) * 225
    ms, mf = mask(s[:, :]), mask(f[:, :])
    c, _ = cv2.findContours(ms, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(ms, [max(c, key=cv2.contourArea)], -1, 1, -1)      # reflections belong to the slide
    k = mf[:int(35 / R)].copy(); u = int((221 - 21) / R) if left else int((4 + 21) / R); k[:int((35 - 8.4) / R)] = 0
    if left: k[:, :u] = 0
    else: k[:, u:] = 0
    mf[:int(35 / R)] = k                              # above the parting line only the raised tang shows; the slide covers the rails
    box[mf > 0] = f[mf > 0]; box[ms > 0] = s[ms > 0]
    cv2.imwrite(f'Renders/target_{n}.png', box); cv2.imwrite(f'Renders/target_{n}_mask.png', ((mf | ms) * 255))
    print(n, "x span", np.where((mf | ms).any(0))[0][[0, -1]] * R, "z span", 35 - np.where((mf | ms).any(1))[0][[0, -1]] * R)
