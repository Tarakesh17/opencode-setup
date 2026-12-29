"""camkit — keyframes, 2.5D camera warps and planar tracking (house lane, §12).

Deps: numpy, opencv, scipy (all in ~/.venvs/japedit/bin/python). Standalone — no editkit import.
Images are OpenCV arrays (BGR / BGRA, uint8). Every transform maps REFERENCE pixels -> target pixels.

    import sys; sys.path.insert(0, "/Users/tarakesh/.agents/skills/video-edit/scripts")
    import camkit as ck

    # 1) keyframe track (scalar or tuple)
    z = ck.kf(t, [(0.0, 1.0), (0.6, 1.18), (1.0, 1.18)], ck.ease_out)
    # 2) 2.5D camera move on a still / page
    frame = ck.cam_warp(still, yaw=6, pitch=-2, roll=1.5, zoom=1.08)
    # 3) attach an RGBA overlay (authored in the reference frame) to a moving plane
    tr = ck.RefTracker(cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY), kind="sift")   # or "lk"
    H = tr.track(cv2.cvtColor(cur, cv2.COLOR_BGR2GRAY))                       # 3x3 or None
    out = ck.overlay_warp(cur, overlay_rgba, H)
"""
from __future__ import annotations

import math

import cv2
import numpy as np

# ---------------------------------------------------------------- easing + keyframes


def clamp01(t):
    return 0.0 if t < 0 else 1.0 if t > 1 else float(t)


def ease_linear(t):
    return clamp01(t)


def ease_io(t):  # cubic in-out (same curve as ek.ease_io)
    t = clamp01(t)
    return 4 * t ** 3 if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


def ease_out(t, p=3):
    return 1 - (1 - clamp01(t)) ** p


def ease_in(t, p=3):
    return clamp01(t) ** p


def ease_out_back(t, s=1.70158):  # overshoot then settle (~110 % at u≈0.6)
    t = clamp01(t) - 1
    return t * t * ((s + 1) * t + s) + 1


def kf(t, keys, ease=ease_io):
    """Value at time `t` from sorted [(time, value), ...]; holds before the first and after the last key.

    value: float or tuple/list (interpolated per component). The same ease runs on every segment.
    """
    if not keys:
        raise ValueError("empty keys")
    t = float(t)
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            e = ease((t - t0) / max(t1 - t0, 1e-9))
            if isinstance(v0, (int, float)):
                return v0 + (v1 - v0) * e
            return type(v0)(a + (b - a) * e for a, b in zip(v0, v1))
    return keys[-1][1]


# ---------------------------------------------------------------- 2.5D camera (pure rotation + zoom)

# Sign convention (measured on a test dot): +yaw pans the camera left (content slides right),
# +pitch tilts the camera down (content slides up), +roll turns the content clockwise on screen
# (y-down angle), zoom > 1 pushes in about the centre. Pure-rotation homography — right for a flat
# page/still or a distant background; add depth layers for parallax (see SKILL.md §12).


def rot_h(yaw=0.0, pitch=0.0, roll=0.0, zoom=1.0, w=1080, h=1920, f=None):
    """3x3 homography for a pure camera rotation + zoom on a flat plane. Angles in degrees.
    f = focal in pixels (defaults to w, ≈53° horizontal FOV). zoom > 1 pushes in."""
    f = float(f or w)
    y, p, r = (math.radians(a) for a in (yaw, pitch, roll))
    Ry = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    Rx = np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]])
    Rz = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]])
    K = np.array([[f, 0, w / 2], [0, f, h / 2], [0, 0, 1]], np.float64)
    Kz = np.array([[f * zoom, 0, w / 2], [0, f * zoom, h / 2], [0, 0, 1]], np.float64)
    H = Kz @ Rz @ Ry @ Rx @ np.linalg.inv(K)
    return H / H[2, 2]


def cam_warp(img, yaw=0.0, pitch=0.0, roll=0.0, zoom=1.0, f=None, border=cv2.BORDER_REFLECT101):
    """Warp a still/page by a virtual camera pose (same size). Returns the warped image."""
    h, w = img.shape[:2]
    H = rot_h(yaw, pitch, roll, zoom, w, h, f)
    return cv2.warpPerspective(img, H, (w, h), flags=cv2.INTER_LINEAR, borderMode=border)


# ---------------------------------------------------------------- planar tracking


def _as3(M):
    M = np.asarray(M, np.float64)
    return M if M.shape == (3, 3) else np.vstack([M, [0.0, 0.0, 1.0]])


_LK = dict(winSize=(21, 21), maxLevel=3,
           criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 30, 0.01))


class RefTracker:
    """Motion of the reference frame inside later frames of the same shot.

    kind="sift": SIFT matches + RANSAC homography (3x3) — perspective-safe; use for screens,
                 floors, walls, pages. kind="lk": Good-Features + pyramidal LK from the reference
                 frame with forward-backward check + RANSAC similarity (3x3) — sub-pixel, fast,
                 no perspective (rotation/scale/translation only).

    Track each frame against the reference, never chain frame-to-frame; for big moves re-anchor
    every ~8 frames (new RefTracker on that frame) and accumulate H = H_new @ H_prev.
    track() returns 3x3 (reference -> frame) or None when the track is lost; check `.last_inliers`
    (on 960x720 SIFT is ~0.1-0.3 px while inliers stay in the hundreds; an implausible warp or a
    sudden inlier drop means re-anchor).
    """

    def __init__(self, g_ref, kind="sift", max_pts=300, quality=0.01, min_dist=12, fb=0.5,
                 min_inliers=12, min_ratio=0.35):
        self.kind = kind
        self.g_ref = g_ref
        self.fb = fb
        self.min_inliers = int(min_inliers)
        self.min_ratio = float(min_ratio)     # SIFT: inliers must be this share of good matches
        self.last_inliers = 0
        if kind == "lk":
            pts = cv2.goodFeaturesToTrack(g_ref, max_pts, quality, min_dist)
            self.p0 = None if pts is None else pts.reshape(-1, 2).astype(np.float32)
        elif kind == "sift":
            self.sift = cv2.SIFT_create()
            self.k0, self.d0 = self.sift.detectAndCompute(g_ref, None)
        else:
            raise ValueError("kind must be 'sift' or 'lk'")

    def track(self, g_cur):
        self.last_inliers = 0
        if self.kind == "lk":
            if self.p0 is None or len(self.p0) < 8:
                return None
            p1, st, _ = cv2.calcOpticalFlowPyrLK(self.g_ref, g_cur, self.p0, None, **_LK)
            pb, st2, _ = cv2.calcOpticalFlowPyrLK(g_cur, self.g_ref, p1, None, **_LK)
            fb = np.linalg.norm((pb - self.p0).reshape(-1, 2), axis=1)
            good = (st.ravel() == 1) & (st2.ravel() == 1) & (fb < self.fb)
            if good.sum() < 8:
                return None
            M, inl = cv2.estimateAffinePartial2D(self.p0[good], p1.reshape(-1, 2)[good],
                                                 method=cv2.RANSAC, ransacReprojThreshold=1.5)
            if M is None:
                return None
            self.last_inliers = int(inl.sum()) if inl is not None else int(good.sum())
            if self.last_inliers < self.min_inliers:
                return None
            return _as3(M)
        if self.d0 is None:
            return None
        k1, d1 = self.sift.detectAndCompute(g_cur, None)
        if d1 is None:
            return None
        mm = cv2.BFMatcher().knnMatch(self.d0, d1, k=2)
        good = [a for a, b in mm if a.distance < 0.75 * b.distance]
        if len(good) < 8:
            return None
        P0 = np.float32([self.k0[a.queryIdx].pt for a in good])
        P1 = np.float32([k1[a.trainIdx].pt for a in good])
        H, inl = cv2.findHomography(P0, P1, cv2.RANSAC, 2.0)
        if H is None:
            return None
        self.last_inliers = int(inl.sum()) if inl is not None else len(good)
        if self.last_inliers < self.min_inliers or self.last_inliers < self.min_ratio * len(good):
            return None
        return H


def overlay_warp(frame, overlay, H):
    """Alpha-composite an RGBA overlay (authored in reference-frame pixels) warped by H onto frame."""
    H = _as3(H)
    h, w = frame.shape[:2]
    ov = overlay if overlay.shape[2] == 4 else cv2.cvtColor(overlay, cv2.COLOR_BGR2BGRA)
    warped = cv2.warpPerspective(ov, H, (w, h), flags=cv2.INTER_LINEAR,
                                 borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    a = warped[..., 3:4].astype(np.float32) / 255.0
    out = frame.astype(np.float32) * (1 - a) + warped[..., :3].astype(np.float32) * a
    return np.clip(out, 0, 255).astype(np.uint8)
