"""Check reference images before building. Changes nothing in the folder it reads.

  python check_images.py FOLDER [--out DIR]                   table + numbered contact sheets
  python check_images.py FOLDER --master FILE --mm LENGTH     also says how many mm one pixel of the master is worth
  python check_images.py --compare A B [--mirror]             outline agreement of two single-view images

A "sheet" holds several views in one picture; a "single" holds one. Lengths are in pixels of the file itself.
"""
import argparse, glob, os, re, sys
import cv2, numpy as np


def load(path):
    i = cv2.imdecode(np.fromfile(path, np.uint8), cv2.IMREAD_UNCHANGED)
    if i is None: return None
    if i.ndim == 2: return cv2.cvtColor(i, cv2.COLOR_GRAY2BGR)
    if i.shape[2] == 4:                                   # transparent pictures: lay them on light grey
        a = i[:, :, 3:] / 255.0; i = (i[:, :, :3] * a + 220 * (1 - a)).astype(np.uint8)
    return i


def background(i):
    """colour of the paper, and how uneven it is between the corners"""
    h, w = i.shape[:2]; k = max(8, min(h, w) // 40)
    C = [np.median(i[y:y + k, x:x + k].reshape(-1, 3), 0) for y in (2, h - k - 2) for x in (2, w // 2, w - k - 2)]
    return np.median(C, 0), float(np.ptp(np.mean(C, 1)))


def subject(i):
    """solid outline mask: pixels clearly different from the paper, thin lines and letters removed"""
    bg, _ = background(i); d = np.abs(i.astype(int) - bg).max(2); m = (d > 60).astype(np.uint8)
    k = max(3, i.shape[1] // 270) | 1
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((k, k), np.uint8))
    return cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((2 * k + 1, 2 * k + 1), np.uint8))      # a bright reflection must not split a part in two


def blobs(m):
    H, W = m.shape; _, _, s, _ = cv2.connectedComponentsWithStats(m)
    return sorted([tuple(int(v) for v in r) for r in s[1:] if r[4] > 0.002 * H * W], key=lambda r: -r[4])


def fill(m):
    c, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); o = np.zeros_like(m); cv2.drawContours(o, c, -1, 1, -1); return o


def crop(m, b=None):
    if b: m = m[b[1]:b[1] + b[3], b[0]:b[0] + b[2]]
    ys, xs = np.where(m); return m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def agree(a, b, mirror):
    """overlap of two outlines drawn at the same length, and how much their height differs"""
    a, b = fill(crop(a)), fill(crop(b)); b = b[:, ::-1] if mirror else b; W = 1000
    f = lambda q: cv2.resize(q, (W, max(1, round(q.shape[0] * W / q.shape[1]))), interpolation=cv2.INTER_NEAREST)
    a, b = f(a), f(b); H = max(a.shape[0], b.shape[0]); best = 0
    for top in (True, False):                             # line them up on the top edge or the bottom edge, whichever fits
        p = [np.pad(q, ((0, H - q.shape[0]), (0, 0)) if top else ((H - q.shape[0], 0), (0, 0))) for q in (a, b)]
        best = max(best, 100 * (p[0] & p[1]).sum() / (p[0] | p[1]).sum())
    return best, 100 * (b.shape[0] / a.shape[0] - 1)


def check(path, mm):
    i = load(path)
    if i is None: return None, "cannot be read"
    H, W = i.shape[:2]; m = subject(i); B = blobs(m); bg, uneven = background(i); notes = []
    if not B: return i, f"{W}x{H}  nothing found on the background"
    cells = {(int((x + w / 2) / W * 4), int((y + h / 2) / H * 2)) for x, y, w, h, _ in B}; sheet = len(B) >= 4 and len(cells) >= 4
    if sheet:
        size = max(max(w, h) for _, _, w, h, _ in B); kind = "sheet "
        up = [b for b in B if b[1] + b[3] / 2 < H / 2]; T = [b for b in up if b[0] + b[2] / 2 < W * 0.52][:2]; T = sorted(T if len(T) == 2 else up[:2]); like = lambda p, q: abs(p - q) < 0.15 * max(p, q)
        if len(T) == 2 and like(T[0][2], T[1][2]) and like(T[0][3], T[1][3]):
            v, dh = agree(crop(m, T[0]), crop(m, T[1]), True); notes.append(f"left/right views agree {v:.1f}%" + ("  << check" if v < 97 else ""))
    else:
        xs = [b[0] for b in B] + [b[0] + b[2] for b in B]; ys = [b[1] for b in B] + [b[1] + b[3] for b in B]
        w, h = max(xs) - min(xs), max(ys) - min(ys); size = max(w, h); kind = "single"
        notes.append(f"fills {100 * w / W:.0f}% of the width")
        if min(xs) < 4 or min(ys) < 4 or max(xs) > W - 4 or max(ys) > H - 4: notes.append("touches the edge: cropped, or a close-up")
    if mm:
        w = max(r[2] for r in B) if sheet else size; notes.append(f"MASTER: {mm / w:.2f} mm per pixel" + ("  << small: ask for a bigger picture of the whole object" if w < 1000 else ""))
    if uneven > 18 and not any("touches" in t for t in notes): notes.append(f"background uneven ({uneven:.0f})")
    if bg.mean() < 150: notes.append("background is dark")
    x, y, w, h, _ = B[0]; sharp = cv2.Laplacian(cv2.cvtColor(i[y:y + h, x:x + w], cv2.COLOR_BGR2GRAY), cv2.CV_64F).var()
    if sharp < 40: notes.append(f"looks soft ({sharp:.0f})")
    return i, f"{W}x{H}  {kind}  longest view {size:4d} px  " + "; ".join(notes)


def main():
    p = argparse.ArgumentParser(); p.add_argument("folder", nargs="?"); p.add_argument("--mm", type=float, help="real length of the whole object"); p.add_argument("--master", default="", help="file name of the master image"); p.add_argument("--out"); p.add_argument("--compare", nargs=2); p.add_argument("--mirror", action="store_true"); a = p.parse_args()
    sys.stdout.reconfigure(encoding="utf8")
    if a.compare:
        M = [subject(load(f)) for f in a.compare]; v, dh = agree(M[0], M[1], a.mirror); print(f"outlines agree {v:.1f}%, height differs {dh:+.1f}% at the same length"); return
    if not a.folder: p.error("give a folder, or --compare A B")
    key = lambda f: [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", os.path.basename(f))]
    F = sorted([f for f in glob.glob(os.path.join(glob.escape(a.folder), "*")) if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))], key=key)
    print(f"{len(F)} images"); T = []
    for n, f in enumerate(F, 1):
        i, t = check(f, a.mm if a.master and os.path.basename(f) == os.path.basename(a.master) else None); print(f"{n:3d} {os.path.basename(f):28s} {t}")
        if i is None: continue
        k = min(640 / i.shape[1], 360 / i.shape[0]); s = cv2.resize(i, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); c = np.full((360, 640, 3), 255, np.uint8); c[:s.shape[0], :s.shape[1]] = s
        cv2.rectangle(c, (0, 336), (640, 360), (255, 255, 255), -1); cv2.putText(c, f"{n} {os.path.basename(f)}", (6, 354), 0, 0.5, (0, 0, 220), 1, cv2.LINE_AA); T.append(c)
    if a.out and T:
        os.makedirs(a.out, exist_ok=True)
        for q in range(0, len(T), 10):
            R = T[q:q + 10]; R += [np.full_like(T[0], 255)] * (len(R) % 2); f = os.path.join(a.out, f"contact_{q // 10 + 1}.png")
            cv2.imencode(".png", np.vstack([np.hstack(R[j:j + 2]) for j in range(0, len(R), 2)]))[1].tofile(f); print("contact sheet:", f)


if __name__ == "__main__": main()
