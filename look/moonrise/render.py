"""Moonrise — procedural logo renderer for Makayla Moon. v2

The mark: a raised letter M whose two outer strokes flow upward into the horns
of a crescent moon. One continuous form. Built as signed distance fields ->
height field -> lit as physical material.

Usage: python look/moonrise/render.py [size] [outdir]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter

SIZE = int(sys.argv[1]) if len(sys.argv) > 1 else 2048
OUT = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else Path(__file__).resolve().parent / 'rendered'
OUT.mkdir(parents=True, exist_ok=True)
S = SIZE
yy, xx = np.mgrid[0:S, 0:S].astype(np.float64) / S


# ----------------------------------------------------------------- sdf helpers
def sdf_circle(cx, cy, r):
    return np.hypot(xx - cx, yy - cy) - r


def sdf_segment(p0, p1, r0, r1=None):
    """Tapered capsule: radius r0 at p0, r1 at p1."""
    if r1 is None:
        r1 = r0
    ax, ay = p0
    bx, by = p1
    vx, vy = bx - ax, by - ay
    ux, uy = xx - ax, yy - ay
    t = np.clip((ux * vx + uy * vy) / (vx * vx + vy * vy), 0, 1)
    r = r0 + (r1 - r0) * t
    return np.hypot(ux - t * vx, uy - t * vy) - r


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def union(*shapes, k=0.012):
    out = shapes[0]
    for s in shapes[1:]:
        out = smin(out, s, k)
    return out


def mark_sdf():
    """The Makayla Moon 'M-moonrise'.

    Coordinate frame is 0..1. The M sits low; its left stroke curves up and
    around into the crescent's upper horn; the crescent spans over the top.
    """
    # --- the letter M: four tapered strokes, feet wide, waist narrow
    base_y, cap_y, mid_y = 0.93, 0.46, 0.70
    xl, xr = 0.24, 0.76
    xc = 0.5
    leg_L = sdf_segment((xl, base_y), (xl, cap_y), 0.052, 0.040)
    leg_R = sdf_segment((xr, base_y), (xr, cap_y), 0.052, 0.040)
    diag_L = sdf_segment((xl, cap_y), (xc, mid_y), 0.040, 0.030)
    diag_R = sdf_segment((xc, mid_y), (xr, cap_y), 0.030, 0.040)
    M = union(leg_L, diag_L, diag_R, leg_R, k=0.02)

    # --- the crescent: a ribbon arc whose endpoints are the M's two cap
    # points (xl, cap_y) and (xr, cap_y); the arc bows up between them so the
    # horns naturally taper to points at the shoulder tips
    cxm, cym = (xl + xr) / 2, cap_y                # chord midpoint
    sagitta = 0.135                                # how high the arch bows
    Rm = ((xr - xl) ** 2 + 4 * sagitta ** 2) / (8 * sagitta)
    cxc, cyc = cxm, cap_y + Rm - sagitta           # circle centre below the chord
    rad = np.arctan2(yy - cyc, xx - cxc)           # -pi..pi around centre
    hornL = np.arctan2(cap_y - cyc, xl - cxc)
    hornR = np.arctan2(cap_y - cyc, xr - cxc)
    # angular sweep from hornL up through top to hornR
    in_arc = (rad >= hornL) & (rad <= hornR)
    rad_dist = np.where(in_arc, np.abs(np.hypot(xx - cxc, yy - cyc) - Rm), np.inf)
    dHornL = np.hypot(xx - xl, yy - cap_y)
    dHornR = np.hypot(xx - xr, yy - cap_y)
    ribbon_w = 0.024
    horns = np.minimum(rad_dist, np.minimum(dHornL, dHornR)) - ribbon_w

    # --- the star: four-point sparkle inside the crescent's embrace
    def star(cx0, cy0, ro, ri=0.22):
        a = np.abs(xx - cx0)
        b = np.abs(yy - cy0)
        h_outer = a + b - ro            # negative inside outer diamond
        h_hole = np.minimum(a - ri, b - ri)   # negative inside vertical OR horizontal strip
        return np.maximum(h_outer, h_hole)

    sparkle = star(0.5, cap_y - sagitta * 0.42, 0.062, 0.16)
    small = star(0.62, 0.26, 0.024, 0.15)

    body = union(M, horns, k=0.03)
    return body, sparkle, small


def to_height(d, bevel=0.010, bulge=0.35):
    """Signed distance -> raised height with rounded bevel and a convex dome."""
    inside = d < 0
    depth = np.clip(-d, 0, None)
    # edge bevel profile: quarter-circle falloff over `bevel` units
    b = np.clip(depth / bevel, 0, 1)
    profile = np.sqrt(1 - (1 - b) ** 2)
    # dome: convex swell in the interior
    dome = np.clip(1 - depth / 0.9, 0, 1) ** 0.5
    h = profile * (0.75 + bulge * dome)
    return h * inside, inside


def normals(h, strength):
    gy, gx = np.gradient(h * strength)
    n = np.dstack([-gx, -gy, np.ones_like(gx)])
    return n / np.linalg.norm(n, axis=2, keepdims=True)


def light(h, base, spec, rough=0.3, metal=0.0, L=(-0.5, -0.7, 0.8), ambient=0.25, strength=None, bump=None, ao=None):
    if bump is not None:
        h = h + bump
    n = normals(h, strength or S * 0.55)
    Lv = np.array(L, float)
    Lv /= np.linalg.norm(Lv)
    H = (Lv + np.array([0, 0, 1.0])) / np.linalg.norm(Lv + np.array([0, 0, 1.0]))
    ndl = np.clip((n * Lv).sum(2), 0, 1)
    ndh = np.clip((n * H).sum(2), 0, 1)
    shin = 2 / (rough ** 2) - 2
    fres = (1 - np.clip(n[..., 2], 0, 1)) ** 4
    rgb = (ndl[..., None] * base) * (1 - ambient) + ambient * base
    rgb = rgb + (ndh ** shin)[..., None] * spec * (0.3 + 0.7 * metal)
    rgb = rgb + fres[..., None] * spec * 0.3
    if ao is not None:
        rgb = rgb * ao[..., None]
    return rgb


def ao_of(inside, radius=0.025):
    far = distance_transform_edt(inside > 0.5)
    return 0.45 + 0.55 * np.clip(far / (radius * S), 0, 1) ** 0.6


def fbm(sigma0, octaves=4, seed=1):
    """Fractal (layered) noise — looks like material, not static."""
    r = np.random.default_rng(seed)
    out = np.zeros((S, S))
    amp, sig = 1.0, sigma0
    for _ in range(octaves):
        out += amp * gaussian_filter(r.standard_normal((S, S)), sig)
        amp *= 0.5
        sig *= 0.45
    out /= np.abs(out).max()
    return out


def save(rgb, a, name):
    img = Image.fromarray((np.clip(np.dstack([rgb, a]), 0, 1) * 255).astype(np.uint8), 'RGBA')
    img.save(OUT / name)
    print(name, img.size, (OUT / name).stat().st_size)


body, sparkle, small = mark_sdf()
d_all = union(body, sparkle, small, k=0.004)
alpha = np.clip(0.5 - d_all * S / 1.5, 0, 1)

# ----------------------------------------------------------------- materials
# A. OBSIDIAN & GOLD — glassy black-relief body; the bevelled edges wear gold
h_body, inside = to_height(body, bevel=0.012, bulge=0.45)
h_star, _ = to_height(union(sparkle, small, k=0.002), bevel=0.008, bulge=0.6)
h = np.maximum(h_body, h_star)
ao = ao_of(inside | (h_star > 0))
micro = fbm(S * 0.0012, 3, seed=3) * 0.015
glass = light(h, np.array([0.025, 0.035, 0.03]), np.array([0.9, 0.88, 0.82]), rough=0.16, metal=0.55, bump=micro, ao=ao)
# gold = where the surface turns away from the camera (the bevel) + the star entirely
edge = np.clip(1 - normals(h, S * 0.55)[..., 2] * 1.6 + 0.6, 0, 1) ** 2
goldn = light(h, np.array([0.80, 0.60, 0.26]), np.array([1.0, 0.93, 0.72]), rough=0.2, metal=1.0,
              bump=fbm(S * 0.002, 3, seed=5) * 0.01, ao=ao)
is_star = (h_star > 0).astype(float)
gold_mask = np.clip(edge * 1.3 + is_star, 0, 1)
obsidian = glass * (1 - gold_mask[..., None]) + goldn * gold_mask[..., None]
save(obsidian, alpha, 'moonrise-obsidian-gold.png')

# B. EMBOSSED VELVET — one colour, form read purely from raking light; fine nap
hv = np.maximum(to_height(body, bevel=0.016, bulge=0.25)[0], h_star)
nap = fbm(S * 0.0022, 3, seed=11) * 0.05
velvet = light(hv, np.array([0.040, 0.115, 0.085]), np.array([0.6, 0.85, 0.7]), rough=0.85,
               L=(-0.85, -0.3, 0.42), ambient=0.35, bump=nap, ao=ao_of(inside | (h_star > 0), 0.03))
save(velvet, alpha, 'moonrise-velvet.png')

# C. IVORY INTAGLIO — pale stone; the mark is raised, with a fine engraved outline
stone = fbm(S * 0.003, 5, seed=17) * 0.03 + fbm(S * 0.012, 2, seed=19) * 0.02
hi = np.maximum(to_height(body, bevel=0.010, bulge=0.3)[0], h_star)
ivory = light(hi, np.array([0.93, 0.89, 0.80]), np.array([1.0, 1.0, 0.96]), rough=0.45, ambient=0.5,
              bump=stone, ao=ao_of(inside | (h_star > 0), 0.02))
save(ivory, alpha, 'moonrise-ivory.png')

# D. MOLTEN — for the hero/gate: dark bronze body with a liquid-gold face, like poured metal
hm = np.maximum(to_height(body, bevel=0.014, bulge=0.55)[0], h_star)
flow = fbm(S * 0.004, 4, seed=23)
molten = light(hm, np.array([0.62, 0.45, 0.18]), np.array([1.0, 0.95, 0.8]), rough=0.14, metal=1.0,
               bump=flow * 0.02, L=(-0.35, -0.8, 0.6), ao=ao_of(inside | (h_star > 0), 0.02))
save(molten, alpha, 'moonrise-molten.png')

print('done ->', OUT)
