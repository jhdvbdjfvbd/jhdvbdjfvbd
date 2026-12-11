"""Ray-traced 3D planet shots (ringed gas giant + moon) for the Cosmo 9D promo.

Usage: python3 render3d.py <out_dir>   -> planetA.mp4, planetB.mp4 (1080x1920, 30fps)
"""
import sys, subprocess, math
import numpy as np
from PIL import Image, ImageFilter

W, H, FPS = 1080, 1920, 30
RW, RH = 540, 960          # ray-trace resolution, upscaled afterwards
out_dir = sys.argv[1]

def norm(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)

# --------------------------------------------------------------- sky map
def smooth_noise(h, w, cells, seed):
    r = np.random.default_rng(seed).random((cells[0], cells[1])).astype(np.float32)
    return np.asarray(Image.fromarray((r * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255

SKY_H, SKY_W = 1024, 2048
n1 = smooth_noise(SKY_H, SKY_W, (6, 12), 1)
n2 = smooth_noise(SKY_H, SKY_W, (16, 32), 2)
n3 = smooth_noise(SKY_H, SKY_W, (40, 80), 3)
neb = np.clip((n1 * 0.6 + n2 * 0.3 + n3 * 0.1 - 0.45) * 2.2, 0, 1) ** 1.6
hue = smooth_noise(SKY_H, SKY_W, (5, 10), 4)[..., None]
SKY = neb[..., None] * (np.array([0.35, 0.15, 0.65]) * (1 - hue) + np.array([0.1, 0.45, 0.75]) * hue) * 0.75
SKY += np.array([0.01, 0.01, 0.035])
rng = np.random.default_rng(7)
for _ in range(5000):
    y, x = rng.integers(0, SKY_H), rng.integers(0, SKY_W)
    b = rng.random() ** 6 * 1.6 + 0.15
    SKY[y, x] += b * np.array([0.9, 0.95, 1.0])
SKY = np.asarray(Image.fromarray((np.clip(SKY, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)), np.float32) / 255 * 1.5

def sky(d):
    lon = np.arctan2(d[..., 0], -d[..., 2])
    lat = np.arcsin(np.clip(d[..., 1], -1, 1))
    x = ((lon / (2 * np.pi) + 0.5) * (SKY_W - 1)).astype(int)
    y = ((0.5 - lat / np.pi) * (SKY_H - 1)).astype(int)
    return SKY[y, x]

# --------------------------------------------------------------- planet texture
rng = np.random.default_rng(11)
WAVES = [(norm(rng.normal(size=3)), f, rng.uniform(0, 6.28)) for f in (2, 3, 5, 8, 13, 21) for _ in range(2)]

def fbm(p):
    v = np.zeros(p.shape[:-1], np.float32)
    for dvec, f, ph in WAVES:
        v += np.sin((p @ dvec) * f + ph) / f
    return v

PAL = np.array([[0.10, 0.10, 0.40], [0.42, 0.20, 0.72], [0.25, 0.72, 0.90],
                [0.95, 0.80, 0.95], [0.55, 0.30, 0.80], [0.12, 0.30, 0.65]], np.float32)

def palette(v):
    v = np.clip(v, 0, 0.999) * (len(PAL) - 1)
    i = v.astype(int); f = (v - i)[..., None]
    return PAL[i] * (1 - f) + PAL[i + 1] * f

def rot_y(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], np.float32)

def rot_z(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], np.float32)

TILT = rot_z(0.38)
RING_N = TILT @ np.array([0, 1, 0], np.float32)
LIGHT = norm(np.array([0.45, 0.45, 0.8], np.float32))
R_IN, R_OUT = 1.35, 2.45

def ring_tex(r):
    u = (r - R_IN) / (R_OUT - R_IN)
    bands = 0.55 + 0.25 * np.sin(u * 55) + 0.2 * np.sin(u * 140 + 1.3)
    gap = 1 - 0.9 * np.exp(-((u - 0.62) / 0.025) ** 2)
    edge = np.clip(u * 12, 0, 1) * np.clip((1 - u) * 8, 0, 1)
    a = np.clip(bands * gap * edge, 0, 1) * 0.85
    col = np.array([0.95, 0.85, 0.80]) * (1 - u[..., None]) + np.array([0.55, 0.75, 1.0]) * u[..., None]
    return col, a

def sphere_hit(C, d, center, rad):
    oc = C - center
    b = (d * oc).sum(-1)
    c = (oc * oc).sum() - rad * rad
    disc = b * b - c
    t = -b - np.sqrt(np.maximum(disc, 0))
    hit = (disc > 0) & (t > 0)
    closest = np.sqrt(np.maximum(c - b * b + rad * rad, 0))  # distance from center to ray line
    return hit, t, closest, b

def render(C, target, spin, moon_ang, fov=58):
    C = np.asarray(C, np.float32)
    fwd = norm(np.asarray(target, np.float32) - C)
    right = norm(np.cross(fwd, np.array([0, 1, 0], np.float32)))
    up = np.cross(right, fwd)
    th = math.tan(math.radians(fov) / 2)
    ys, xs = np.mgrid[0:RH, 0:RW].astype(np.float32)
    u = (xs / RW * 2 - 1) * th * RW / RH
    v = (1 - ys / RH * 2) * th
    d = norm(fwd + u[..., None] * right + v[..., None] * up)

    img = sky(d)
    # --- planet
    hit, t, closest, b = sphere_hit(C, d, np.zeros(3, np.float32), 1.0)
    P = C + d * t[..., None]
    N = P
    Nl = N @ (TILT @ rot_y(spin)).astype(np.float32)   # into planet-local frame
    lat = Nl[..., 1]
    turb = fbm(Nl * 1.0)
    turb2 = fbm(Nl * 2.7 + 1.7)
    bandv = 0.5 + 0.3 * np.sin(lat * 15 + turb * 1.8 + 0.6 * np.sin(Nl[..., 0] * 4 + Nl[..., 2] * 3)) + 0.2 * np.sin(lat * 37 + turb2 * 2.5)
    storm = np.exp(-(((Nl[..., 1] + 0.35) / 0.09) ** 2 + ((np.arctan2(Nl[..., 0], Nl[..., 2]) - 1.0) / 0.22) ** 2))
    base = palette(bandv * 0.8 + 0.1) * (1 - storm[..., None] * 0.6) + np.array([1.0, 0.45, 0.6]) * storm[..., None] * 0.6
    diff = np.clip((N * LIGHT).sum(-1), 0, 1)
    # ring shadow on planet
    tr = -(P @ RING_N) / (LIGHT @ RING_N)
    Q = P + LIGHT * tr[..., None]
    rq = np.linalg.norm(Q, axis=-1)
    _, ra = ring_tex(np.clip(rq, R_IN, R_OUT))
    rshadow = np.where((tr > 0) & (rq > R_IN) & (rq < R_OUT), 1 - ra * 0.7, 1)
    view = np.clip(-(N * d).sum(-1), 0, 1)
    fres = (1 - view) ** 3
    lit = base * (0.04 + 1.05 * diff * rshadow)[..., None] + np.array([0.35, 0.7, 1.0]) * fres[..., None] * (0.25 + diff[..., None])
    planet_col = np.where(hit[..., None], lit, img)
    # atmosphere glow outside the disk
    glow = np.where(~hit & (b < 0), np.exp(-np.maximum(closest - 1, 0) / 0.06), 0)
    img = planet_col + glow[..., None] * np.array([0.3, 0.6, 1.0]) * 0.8
    tP = np.where(hit, t, np.inf)

    # --- moon
    mc = np.array([3.4 * math.cos(moon_ang), 0.6 + 0.3 * math.sin(moon_ang), 3.4 * math.sin(moon_ang)], np.float32)
    mh, mt, _, _ = sphere_hit(C, d, mc, 0.22)
    mvis = mh & (mt < tP)
    MN = norm(C + d * mt[..., None] - mc)
    crater = 0.75 + 0.25 * np.sin(fbm(MN * 3) * 6)
    mcol = np.array([0.8, 0.78, 0.9]) * crater[..., None] * (0.03 + np.clip((MN * LIGHT).sum(-1), 0, 1))[..., None]
    img = np.where(mvis[..., None], mcol, img)
    tP = np.where(mvis, mt, tP)

    # --- rings (alpha over, depth-tested against planet/moon)
    denom = d @ RING_N
    tr = -(C @ RING_N) / np.where(np.abs(denom) < 1e-5, 1e-5, denom)
    Q = C + d * tr[..., None]
    r = np.linalg.norm(Q, axis=-1)
    inring = (tr > 0) & (r > R_IN) & (r < R_OUT) & (tr < tP)
    rcol, ra = ring_tex(np.clip(r, R_IN, R_OUT))
    # planet shadow on ring
    bq = (Q * LIGHT).sum(-1)
    cq = (Q * Q).sum(-1) - 1
    shadow = ((bq * bq - cq) > 0) & (bq < 0)
    rlight = np.where(shadow, 0.08, 1.0)
    a = (ra * inring)[..., None]
    img = img * (1 - a) + rcol * rlight[..., None] * a
    return np.clip(img, 0, None)

def to_frame(img):
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    f = np.asarray(im, np.float32) / 255
    bright = np.clip(f - 0.7, 0, 1)
    bloom = np.asarray(Image.fromarray((bright * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(25)), np.float32) / 255
    return (np.clip(f + bloom * 1.2, 0, 1) * 255).astype(np.uint8)

def lerp(a, b, x):
    return [ai + (bi - ai) * x for ai, bi in zip(a, b)]

def smooth(x):
    return x * x * (3 - 2 * x)

SHOTS = {
    # camera flies toward the planet while orbiting slightly
    "planetA": dict(dur=1.3, c0=(1.8, 1.1, 9.0), c1=(-0.6, 0.55, 5.2), t0=(0, -0.3, 0), t1=(0, -0.1, 0), spin=(0.0, 0.35), moon=(0.9, 1.3)),
    # low pass skimming over the rings, planet sweeping across frame
    "planetB": dict(dur=1.1, c0=(3.6, 0.75, 1.8), c1=(2.0, 0.45, 3.4), t0=(-0.6, -0.1, 0), t1=(0.3, 0.0, 0), spin=(1.2, 1.5), moon=(2.4, 2.7)),
}

for name, s in SHOTS.items():
    n = int(round(s["dur"] * FPS))
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p",
                            f"{out_dir}/{name}.mp4"], stdin=subprocess.PIPE)
    for i in range(n):
        x = smooth(i / (n - 1))
        img = render(lerp(s["c0"], s["c1"], x), lerp(s["t0"], s["t1"], x),
                     s["spin"][0] + (s["spin"][1] - s["spin"][0]) * i / n,
                     s["moon"][0] + (s["moon"][1] - s["moon"][0]) * i / n)
        enc.stdin.write(to_frame(img).tobytes())
    enc.stdin.close(); enc.wait()
    print(name, n, "frames")
