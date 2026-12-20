# mm grid crops. x=0 rear end .. 217 muzzle, z=0 slide/frame parting line, y=0 centre. Scales tied together by the markings sheet (217 mm overall).
import cv2, numpy as np
SS, SF, SM = .3576, .7183, .4498
V = {  # sheet, mm/px, u0, a0 (horizontal mm at u0), v at 0, direction, mm/px
 "slideL": ("slide", SS, 61, 217, 191.3, -1), "slideR": ("slide", SS, 631, 217, 335.5, 1),
 "frameL": ("frame", SF, 53, 191.8, 168, -1), "frameR": ("frame", SF, 644.5, 191.8, 168, 1),
 "markL": ("markings", SM, 54, 217, 235.8, -1), "markR": ("markings", SM, 643, 217, 235.8, 1),
 "slideF": ("slide", .1902, 840, 0, 273.5, 1), "slideB": ("slide", .1902, 1176, 0, 273.5, -1),
 "frameF": ("frame", SF, 834, 0, 173, 1), "frameB": ("frame", SF, 1158, 0, 173, -1),
 "slideT": ("slide", SS, 61, 217, 485, -1), "slideBo": ("slide", SS, 61, 217, 630, -1),
 "frameT": ("frame", SF, 53, 191.8, 560, -1), "frameBo": ("frame", SF, 378, 191.8, 560, -1)}
def crop(view, x0, x1, z0, z1, out=None, up=8, step=5):
    f, S, U, XR, VZ, d = V[view]; img = cv2.imread(f'Reference/{f}.webp')
    u = lambda x: U + d * (x - XR) / S; v = lambda z: VZ - z / S
    ua, ub = sorted((u(x0), u(x1))); va, vb = v(z1), v(z0); W, H = int((ub - ua) * up), int((vb - va) * up)
    c = cv2.warpAffine(img, np.float32([[up, 0, -ua * up], [0, up, -va * up]]), (W, H), flags=cv2.INTER_CUBIC)
    for x in range(int(np.ceil(x0 / step)) * step, int(x1) + 1, step):
        p = int((u(x) - ua) * up); m = x % (2 * step) == 0; cv2.line(c, (p, 0), (p, H), (0, 0, 255) if m else (255, 160, 0), 1)
        if m: cv2.putText(c, str(x), (p + 2, 14), 0, .5, (0, 0, 200), 1)
    for z in range(int(np.ceil(z0 / step)) * step, int(z1) + 1, step):
        p = int((v(z) - va) * up); m = z % (2 * step) == 0; cv2.line(c, (0, p), (W, p), (0, 0, 255) if m else (255, 160, 0), 1)
        if m: cv2.putText(c, str(z), (2, p - 3), 0, .5, (0, 0, 200), 1)
    if out: cv2.imwrite(out, c)
    return c
def vs(L, out):
    w = max(i.shape[1] for i in L); cv2.imwrite(out, np.vstack([cv2.copyMakeBorder(i, 0, 6, 0, w - i.shape[1], cv2.BORDER_CONSTANT) for i in L]))
def hs(L, out):
    h = max(i.shape[0] for i in L); cv2.imwrite(out, np.hstack([cv2.copyMakeBorder(i, 0, h - i.shape[0], 0, 6, cv2.BORDER_CONSTANT) for i in L]))
if __name__ == "__main__":
    vs([crop("slideL", 100, 220, -12, 34, up=5), crop("slideL", 12, 132, -12, 34, up=5)], 'Renders/g_slideL.png')
    vs([crop("slideR", 100, 220, -12, 34, up=5), crop("slideR", 12, 132, -12, 34, up=5)], 'Renders/g_slideR.png')
    crop("frameL", 60, 150, -58, 12, 'Renders/g_frameL1.png', 12)
    crop("frameR", -3, 107, -110, 28, 'Renders/g_frameR2.png', 10)
    hs([crop("slideF", -22, 22, -14, 34, up=3.4), crop("slideB", -22, 22, -14, 34, up=3.4)], 'Renders/g_slideFB.png')
    hs([crop("frameF", -24, 24, -112, 34, up=9), crop("frameB", -24, 24, -112, 34, up=9)], 'Renders/g_frameFB.png')
    vs([crop("slideT", 12, 220, -20, 20, up=2.8), crop("slideBo", 12, 220, -20, 20, up=2.8), crop("frameT", 0, 208, -20, 20, up=5.6), crop("frameBo", 0, 208, -20, 20, up=5.6)], 'Renders/g_top.png')
