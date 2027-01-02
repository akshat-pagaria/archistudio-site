#!/usr/bin/env python3
"""Founder Reels, step 2: the owner's footage, sharp and steady, with the laptop screen in a clear middle zone.

For each shot it finds the laptop screen in every frame, takes the hand-shake out, slides the picture so the screen sits
between the headline (above) and the graphics (on the keyboard, below), and blurs two private things that move with the
screen: the bookmarks bar and the pop-ups in the corner.

    python3 social/ugc/founder.py                                                          # step 1: voice and word times
    uv run --with opencv-python-headless --with numpy python social/ugc/founder_shot.py    # step 2: public/<reel>/bg.mp4

The clips are HDR (HLG). macOS's own avconvert turns them into normal colour first; without that the screen looks olive.
"""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).parent
STUDIO = HERE / "reel-studio"
CACHE = STUDIO / "out" / "sdr"
RAW = Path.home() / "Downloads"
FPS, W, H, TAIL = 30, 1080, 1920, 14  # TAIL: frames that run on under the rising end card

# One marked-up moment per clip. page: the web page (it can scroll). hide: what must not be read. All in that frame's pixels.
REFS = {
    "5386": dict(t=51.0, screen=[(-420, 395), (880, 400), (880, 1255), (-420, 1235)], page=[(-420, 535), (880, 535), (880, 1260), (-420, 1240)],
                 bar=[(-420, 385), (890, 385), (890, 700), (565, 700), (565, 600), (-420, 590)],
                 hide=[[(530, 398), (874, 398), (900, 440), (892, 716), (570, 716), (570, 496), (530, 492)],
                       [(-700, 470), (590, 476), (590, 530), (-700, 526)]]),
    "5387": dict(t=18.2, screen=[(-160, 325), (1070, 395), (1020, 1150), (-160, 1060)], page=[(-160, 470), (1070, 535), (1020, 1160), (-160, 1070)],
                 bar=[(-160, 320), (1090, 375), (1090, 655), (785, 650), (785, 560), (-160, 500)],
                 hide=[[(772, 360), (1110, 380), (1110, 668), (788, 660), (788, 458), (772, 450)],
                       [(-500, 362), (815, 428), (815, 486), (-500, 420)]]),
}

# Each shot: from (seconds in the clip), the segments of the voice it covers, zoom, and where the screen goes:
# cx = the point of the picture (0-1080) that sits in the middle, up = pixels the picture moves up.
# anchor: a moment whose page matches the marked-up one, for shots in which the page scrolls or changes.
SHOTS = {
    "board": [dict(clip="5386", t=40.2, segs=[0]), dict(clip="5386", t=36.9, segs=[1]), dict(clip="5386", t=45.3, segs=[2]),
              dict(clip="5386", t=42.75, segs=[3]), dict(clip="5386", t=52.1, segs=[4], anchor=52.1)],
    "board-short": [dict(clip="5386", t=40.2, segs=[0]), dict(clip="5386", t=45.3, segs=[1])],
    "portfolio": [dict(clip="5387", t=12.1, segs=[0, 1, 2, 3]), dict(clip="5387", t=5.0, segs=[4], anchor=7.4),
                  dict(clip="5387", t=30.3, segs=[5], anchor=30.4), dict(clip="5387", t=47.0, segs=[6, 7])],
}
HINGE_Y = 1115  # where the bottom edge of the screen sits in the Reel
HOLD = {"portfolio": 26}  # extra frames held after the last word


def sdr(clip):
    out = CACHE / f"{clip}.mov"
    if not out.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        subprocess.run(["avconvert", "-s", str(RAW / f"IMG_{clip}.MOV"), "-p", "PresetHighestQuality", "-o", str(out)], check=True, stdout=subprocess.DEVNULL)
    return out


def read(clip, t, n):
    p = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t:.3f}", "-i", str(sdr(clip)), "-frames:v", str(n), "-vf", f"fps={FPS}",
                        "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], check=True, stdout=subprocess.PIPE).stdout
    return np.frombuffer(p, np.uint8).reshape(-1, H, W, 3)


def feats(img, keep=None, drop=None):
    g = cv2.createCLAHE(2.0, (8, 8)).apply(cv2.cvtColor(cv2.resize(img, (W // 2, H // 2), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY))
    m = np.full(g.shape, 0 if keep is not None else 255, np.uint8)
    if keep is not None: cv2.fillPoly(m, [np.int32(np.array(keep) / 2)], 255)
    if drop is not None: cv2.fillPoly(m, [np.int32(np.array(drop) / 2)], 0)
    k, d = cv2.SIFT_create(2500, contrastThreshold=0.02).detectAndCompute(g, m)
    return np.float32([p.pt for p in k]) * 2, d


def fit(a, b, plane=True):
    """Transform taking picture a to picture b, or None when the frame is too blurred to tell."""
    if a[1] is None or b[1] is None or len(a[0]) < 12 or len(b[0]) < 12: return None
    m = [x for x, y in (p for p in cv2.BFMatcher().knnMatch(a[1], b[1], k=2) if len(p) == 2) if x.distance < 0.75 * y.distance]
    if len(m) < 14: return None
    s, d = np.float32([a[0][x.queryIdx] for x in m]), np.float32([b[0][x.trainIdx] for x in m])
    if plane:
        M, ok = cv2.findHomography(s, d, cv2.RANSAC, 4.0)
    else:
        M, ok = cv2.estimateAffinePartial2D(s, d, ransacReprojThreshold=5.0)
        M = None if M is None else np.vstack([M, [0, 0, 1]])
    return M if M is not None and ok.sum() >= 12 else None


def warp(pts, M):
    return cv2.perspectiveTransform(np.float32(pts).reshape(-1, 1, 2), M).reshape(-1, 2)


def smooth(x, sigma):
    r = int(sigma * 3) + 1
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2); k /= k.sum()
    pad = np.concatenate([2 * x[:1] - x[r:0:-1] if len(x) > r else np.repeat(x[:1], r, 0), x, 2 * x[-1:] - x[-2:-r - 2:-1] if len(x) > r + 1 else np.repeat(x[-1:], r, 0)])
    return np.stack([np.convolve(pad[:, c], k, "valid") for c in range(x.shape[1])], 1)


def render(shot, n):
    c = shot["clip"]; R = REFS[c]
    ref_img = read(c, R["t"], 1)[0]
    frames = read(c, shot["t"], n)
    n = len(frames)
    ref_f = feats(ref_img, keep=R["screen"])
    if "anchor" in shot:  # the page moves: follow the laptop itself, not the page
        a_img = read(c, shot["anchor"], 1)[0]
        A = fit(ref_f, feats(a_img))
        a_bar = feats(a_img, keep=warp(R["bar"], A))  # the browser's own bar stays put while the page scrolls
        def one(f):
            M = fit(a_bar, feats(f), plane=False)
            return None if M is None else M @ A
    else:
        one = lambda f: fit(ref_f, feats(f))
    with ThreadPoolExecutor(8) as ex: Ms = list(ex.map(one, frames))
    # follow the four corners of the screen; blurred frames take their neighbours' place
    box = np.array(R["screen"], np.float32)
    q = np.array([warp(box, M).ravel() if M is not None else np.full(8, np.nan) for M in Ms])
    med = np.nanmedian(q, 0)
    for i in range(1, n - 1):  # a lone jump is a bad match
        if np.isfinite(q[i - 1]).all() and np.isfinite(q[i + 1]).all() and np.isfinite(q[i]).all() and np.abs(q[i] - (q[i - 1] + q[i + 1]) / 2).max() > 60: q[i] = np.nan
    q[np.abs(q - med).max(1) > 900] = np.nan
    good = np.isfinite(q).all(1)
    for k in range(8): q[:, k] = np.interp(np.arange(n), np.flatnonzero(good), q[good, k])
    q = smooth(q, 0.8)
    # the screen as one simple pose per frame: a point low on the screen, its width scale, its tilt
    ref_vis = warp(box, np.eye(3))
    pose = []
    for i in range(n):
        S, _ = cv2.estimateAffinePartial2D(ref_vis, q[i].reshape(4, 2).astype(np.float32), method=cv2.LMEDS)
        pose.append((S[0, 0], S[1, 0], S[0, 2], S[1, 2]))
    pose = np.array(pose)
    slow = smooth(pose, 14)  # what is left once the shake is gone: the slow drift of the camera
    quads = q.reshape(n, 4, 2)
    # height of the screen's bottom edge under the middle of the picture
    def hinge(quad, x=540):
        (x3, y3), (x2, y2) = quad[3], quad[2]
        return y3 + (y2 - y3) * (x - x3) / (x2 - x3)
    hy = smooth(np.array([[hinge(quads[i])] for i in range(n)]), 14)[:, 0]
    zoom, dx = shot.get("zoom", 1.05), shot.get("dx", 0)
    Ts, lo, hi = [], np.zeros(n), np.zeros(n)
    for i in range(n):  # keep the picture's own left and right edges out of the frame
        S0 = np.array([[pose[i, 0], -pose[i, 1], pose[i, 2]], [pose[i, 1], pose[i, 0], pose[i, 3]], [0, 0, 1]])
        S1 = np.array([[slow[i, 0], -slow[i, 1], slow[i, 2]], [slow[i, 1], slow[i, 0], slow[i, 3]], [0, 0, 1]])
        z = zoom + shot.get("push", 0.0) * i / n
        F = np.array([[z, 0, 540 - z * 540 + dx], [0, z, HINGE_Y - z * hy[i]], [0, 0, 1]])
        Ts.append(F @ S1 @ np.linalg.inv(S0))
        c4 = warp([(0, 200), (0, 1800), (W, 200), (W, 1800)], Ts[i])
        lo[i], hi[i] = W - c4[2:, 0].min(), -c4[:2, 0].max()  # sideways shifts that leave no gap
    mid = (lo + hi) / 2; lo, hi = np.minimum(lo, mid), np.maximum(hi, mid)
    need = np.clip(0, lo, hi)
    for _ in range(12): need = np.clip(smooth(need[:, None], 3)[:, 0], lo, hi)
    gap = max(0.0, float((lo - need).max()), float((need - hi).max()))
    if gap > 1: print(f'  edge gap up to {gap:.0f}px', flush=True)
    out = []
    for i in range(n):
        T = np.array([[1, 0, need[i]], [0, 1, 0], [0, 0, 1]]) @ Ts[i]
        Mi = Ms[i] if Ms[i] is not None and good[i] else cv2.getPerspectiveTransform(box, quads[i].astype(np.float32))
        f = frames[i].copy()
        # private things: heavy blur, soft edge, in the frame's own pixels
        mask = np.zeros((H, W), np.uint8)
        for poly in R["hide"]: cv2.fillPoly(mask, [np.int32(warp(poly, Mi))], 255)
        if mask.any():
            small = cv2.resize(f, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
            soft = cv2.resize(cv2.GaussianBlur(small, (0, 0), 4.5), (W, H), interpolation=cv2.INTER_CUBIC)
            a = cv2.GaussianBlur(cv2.dilate(mask, np.ones((9, 9), np.uint8)), (0, 0), 5)[..., None].astype(np.float32) / 255
            pop = np.zeros((H, W), np.uint8); cv2.fillPoly(pop, [np.int32(warp(R["hide"][0], Mi))], 255)
            dim = 1 - 0.5 * cv2.GaussianBlur(pop, (0, 0), 14)[..., None].astype(np.float32) / 255  # sink the pop-up into the dark page
            f = np.clip(f * (1 - a) + soft * a * dim, 0, 255).astype(np.uint8)
        g = cv2.warpAffine(f, T[:2], (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT_101)
        # the picture was moved up: below its real bottom edge there is only dark
        foot = float((T @ np.array([540, H, 1]))[1]) - 40
        yy = np.arange(H, dtype=np.float32)
        fade = np.clip((foot - yy) / 170, 0, 1)[:, None, None] ** 0.8
        out.append(np.clip(g * fade + np.array([14, 15, 16], np.float32) * (1 - fade), 0, 255).astype(np.uint8))
    return out, int((~good).sum())


def reel(key):
    d = json.loads((STUDIO / "src" / "data" / f"{key}.json").read_text())
    at = [round(s["at"] * FPS) for s in d["segs"]] + [d["frames"]]
    dst = STUDIO / "public" / key / "bg.mp4"
    enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-vf", "hqdn3d=2:1.5:4:4,eq=contrast=1.05:brightness=0.012:gamma=1.1:saturation=1.1,unsharp=5:5:0.5", "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-g", "15",
                            "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", str(dst)], stdin=subprocess.PIPE)
    total = 0
    for k, s in enumerate(SHOTS[key]):
        last = k == len(SHOTS[key]) - 1
        n = at[s["segs"][-1] + 1] - at[s["segs"][0]] + (HOLD.get(key, 0) + TAIL if last else 0)
        fr, bad = render(s, n)
        fr += [fr[-1]] * (n - len(fr))
        for f in fr: enc.stdin.write(f.tobytes())
        total += n
        print(f"{key} shot {k + 1}: {n} frames, {bad} too blurred to track (filled in)", flush=True)
    enc.stdin.close(); enc.wait()
    print(f"{key}: {total} frames -> {dst}")


if __name__ == "__main__":
    for k in (sys.argv[1:] or list(SHOTS)): reel(k)
