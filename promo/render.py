"""Render the 9:16 Cosmo 9D promo (video track only, raw frames -> ffmpeg)."""
import subprocess, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
SRC = sys.argv[1]          # uploads dir
FONT = sys.argv[2]         # Montserrat variable ttf
OUT = sys.argv[3]

def src(tag):
    import glob
    if tag.startswith("/"):
        return tag
    return glob.glob(f"{SRC}/*{tag}*")[0]

AI = "lv__"
GRADE = {  # per-source exposure fixes
    "8834": "eq=brightness=0.05:gamma=1.35:contrast=1.12:saturation=1.3",
    "8755": "eq=contrast=1.08:saturation=1.2",
    "8823": "eq=contrast=1.1:saturation=1.25:gamma=1.1",
    "8761": "eq=contrast=1.05:saturation=1.1",
    "8792": "eq=brightness=0.04:gamma=1.3:contrast=1.1:saturation=1.25",
    AI: "null",
}
P3D = sys.argv[4]  # dir with ray-traced 3D planet shots (render3d.py)
PA, PB = f"{P3D}/planetA.mp4", f"{P3D}/planetB.mp4"
GRADE[PA] = GRADE[PB] = "null"

# (kind, source, start-in-source, duration, options)
TIMELINE = [
    ("clip", AI, 0.0, 3.6, {"push": 0.0, "tag": "intro"}),
    # --- Кадр 2: announcement
    ("clip", "8834", 0.2, 1.3, {"dissolve": True}),
    ("clip", "8755", 0.0, 1.3, {}),
    ("clip", "8823", 0.3, 1.3, {}),
    ("clip", "8792", 0.9, 1.3, {}),
    ("clip", "8761", 0.3, 2.0, {}),
    # --- Кадр 3: emotions
    ("clip", "8834", 1.3, 1.3, {"dissolve": True}),
    ("clip", "8792", 4.6, 1.2, {}),
    ("clip", PA, 0.0, 1.3, {"dissolve": True}),
    ("clip", "8761", 2.3, 1.2, {"dissolve": True}),
    ("clip", "8834", 2.4, 1.2, {}),
    ("clip", PB, 0.0, 1.1, {"dissolve": True}),
    ("clip", "8823", 3.0, 1.6, {"dissolve": True}),
    # --- Кадр 4: finale
    ("clip", AI, 0.0, 4.0, {"push": 0.0, "dissolve": True, "tag": "outro"}),
    ("hold", AI, 3.95, 1.0, {"tag": "outro"}),
]

# ---------------------------------------------------------------- helpers
def font(size, wght=900):
    f = ImageFont.truetype(FONT, size)
    try:
        f.set_variation_by_axes([wght])
    except Exception:
        pass
    return f

def text_layer(lines, size, fill=(255, 255, 255), glow=(90, 200, 255), grad=None, spacing=10, stroke=0):
    f = font(size)
    dummy = ImageDraw.Draw(Image.new("L", (1, 1)))
    boxes = [dummy.textbbox((0, 0), l, font=f, stroke_width=stroke) for l in lines]
    tw = max(b[2] - b[0] for b in boxes)
    lh = [b[3] - b[1] for b in boxes]
    pad = 60
    cw, ch = tw + 2 * pad, sum(lh) + spacing * (len(lines) - 1) + 2 * pad
    mask = Image.new("L", (cw, ch), 0)
    d = ImageDraw.Draw(mask)
    y = pad
    for l, b, h in zip(lines, boxes, lh):
        x = (cw - (b[2] - b[0])) // 2 - b[0]
        d.text((x, y - b[1]), l, font=f, fill=255, stroke_width=stroke, stroke_fill=255)
        y += h + spacing
    if grad:
        top, bot = np.array(grad[0], float), np.array(grad[1], float)
        k = np.linspace(0, 1, ch)[:, None, None]
        col = (top * (1 - k) + bot * k) * np.ones((1, cw, 1))
    else:
        col = np.ones((ch, cw, 3)) * np.array(fill, float)
    g = np.asarray(mask.filter(ImageFilter.GaussianBlur(18)), float) / 255 * 1.6
    g2 = np.asarray(mask.filter(ImageFilter.GaussianBlur(5)), float) / 255
    a = np.asarray(mask, float) / 255
    glow_a = np.clip(g + g2 * 0.6, 0, 1) * 0.9
    out_a = np.clip(a + glow_a * (1 - a), 0, 1)
    rgb = (col * a[..., None] + np.array(glow, float) * (glow_a * (1 - a))[..., None]) / np.maximum(out_a, 1e-6)[..., None]
    # dark drop shadow for legibility on busy footage
    sh = np.asarray(mask.filter(ImageFilter.GaussianBlur(10)), float) / 255 * 0.7
    sh = np.roll(np.roll(sh, 6, 0), 4, 1)
    fa = np.clip(out_a + sh * (1 - out_a), 0, 1)
    frgb = (rgb * out_a[..., None]) / np.maximum(fa, 1e-6)[..., None]
    return np.dstack([frgb / 255, fa]).astype(np.float32)

def paste(frame, layer, cx, cy, scale=1.0, alpha=1.0):
    if alpha <= 0.001 or scale <= 0.01:
        return
    lay = layer
    if abs(scale - 1) > 1e-3:
        h, w = layer.shape[:2]
        im = Image.fromarray((layer * 255).astype(np.uint8), "RGBA")
        im = im.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.BILINEAR)
        lay = np.asarray(im, np.float32) / 255
    h, w = lay.shape[:2]
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    fx0, fy0 = max(0, x0), max(0, y0)
    fx1, fy1 = min(W, x0 + w), min(H, y0 + h)
    if fx1 <= fx0 or fy1 <= fy0:
        return
    sub = lay[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0]
    a = sub[..., 3:4] * alpha
    frame[fy0:fy1, fx0:fx1] = frame[fy0:fy1, fx0:fx1] * (1 - a) + sub[..., :3] * a

def ease_out_back(x):
    x = min(max(x, 0), 1)
    c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

def ease_out(x):
    x = min(max(x, 0), 1)
    return 1 - (1 - x) ** 3

def zoom(img, z, cx=0.5, cy=0.5):
    if abs(z - 1) < 1e-3:
        return img
    h, w = img.shape[:2]
    cw, chh = w / z, h / z
    x0 = (w - cw) * cx; y0 = (h - chh) * cy
    im = Image.fromarray(img)
    return np.asarray(im.resize((w, h), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + chh)))

def load(tag, ss, dur, extra_hold=False):
    vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},{GRADE[tag]}"
    cmd = ["ffmpeg", "-v", "error", "-ss", str(ss), "-i", src(tag), "-t", str(dur + 0.2),
           "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    n = int(round(dur * FPS))
    if len(fr) < n:
        fr = np.concatenate([fr, np.repeat(fr[-1:], n - len(fr), 0)])
    return fr[:n]

# vignette + sparkle particles (shared look for real footage)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.55 * np.clip(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2, 0, 1))[..., None]
TINT = np.array([0.96, 1.0, 1.08], np.float32)
rng = np.random.default_rng(4)
NP = 70
PX, PY = rng.uniform(0, W, NP), rng.uniform(0, H, NP)
PV, PS, PPH = rng.uniform(20, 90, NP), rng.uniform(2, 6, NP), rng.uniform(0, 6.28, NP)
PCOL = np.array([[0.6, 0.9, 1.0], [0.9, 0.6, 1.0], [1.0, 0.9, 0.6]])[rng.integers(0, 3, NP)]

def sparkles(t):
    layer = Image.new("RGB", (W // 2, H // 2))
    d = ImageDraw.Draw(layer)
    for i in range(NP):
        x = PX[i] / 2
        y = ((PY[i] - PV[i] * t * 1.5) % H) / 2
        a = 0.5 + 0.5 * math.sin(t * 4 + PPH[i])
        r = PS[i] / 2 * (0.6 + 0.4 * a)
        c = tuple(int(255 * v * a) for v in PCOL[i])
        d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    layer = layer.filter(ImageFilter.GaussianBlur(1.5)).resize((W, H), Image.BILINEAR)
    return np.asarray(layer, np.float32) / 255

def warp_frame(t, dur):
    """Procedural hyperspace jump."""
    im = Image.new("RGB", (W // 2, H // 2), (4, 2, 18))
    d = ImageDraw.Draw(im)
    r2 = np.random.default_rng(9)
    cx, cy = W / 4, H / 4
    speed = 0.4 + 3.0 * (t / dur) ** 2
    for i in range(260):
        ang = r2.uniform(0, 2 * math.pi)
        base = r2.uniform(0.02, 1.0)
        dist = ((base + speed * t * 0.9) % 1.2) ** 2 * 900
        ln = 30 + 400 * speed * (dist / 900)
        x1, y1 = cx + math.cos(ang) * dist, cy + math.sin(ang) * dist
        x2, y2 = cx + math.cos(ang) * (dist + ln), cy + math.sin(ang) * (dist + ln)
        col = [(150, 220, 255), (210, 150, 255), (255, 255, 255)][i % 3]
        d.line((x1, y1, x2, y2), fill=col, width=2)
    im = im.filter(ImageFilter.GaussianBlur(1.2)).resize((W, H), Image.BILINEAR)
    f = np.asarray(im, np.float32) / 255
    g = np.exp(-(((xx - W / 2) / 260) ** 2 + ((yy - H / 2) / 260) ** 2))[..., None]
    f += g * np.array([0.5, 0.7, 1.0]) * (0.4 + 0.8 * t / dur)
    return np.clip(f, 0, 1)

# ---------------------------------------------------------------- text
T_DAYS = text_layer(["ДҮЙСЕНБІ ЖӘНЕ", "СЕЙСЕНБІ"], 92, fill=(255, 255, 255), glow=(60, 190, 255))
T_ALL = text_layer(["БАРЛЫҚ БИЛЕТТЕР"], 84, fill=(255, 255, 255), glow=(200, 80, 255))
T_PRICE = text_layer(["2 000 ₸"], 230, grad=((255, 240, 150), (255, 170, 40)), glow=(255, 140, 30))
T_LOGO = text_layer(["COSMO 9D"], 170, grad=((255, 255, 255), (130, 220, 255)), glow=(70, 170, 255))
T_CTA = text_layer(["ДҮЙСЕНБІ • СЕЙСЕНБІ"], 64, fill=(255, 255, 255), glow=(200, 80, 255))

def overlays(frame, t, starts):
    k2a, k3 = starts[1], starts[6]
    # Кадр 2 text (k2a .. k3)
    if k2a <= t < k3:
        def pop(t0, layer, cy, base=1.0):
            p = (t - t0) / 0.35
            if p > 0:
                fade = min(1, (k3 - t) / 0.2)
                paste(frame, layer, W / 2, cy, base * ease_out_back(p), min(1, p * 2) * fade)
        pop(k2a + 0.9, T_DAYS, 470)
        pop(k2a + 3.0, T_ALL, 1180)
        pop(k2a + 3.8, T_PRICE, 1390)
    # finale: logo + CTA
    fs = starts[[s[4].get("tag") for s in TIMELINE].index("outro")]
    if t >= fs + 2.7:
        p = (t - (fs + 2.7)) / 0.5
        paste(frame, T_LOGO, W / 2, 380, 0.6 + 0.4 * ease_out_back(p), min(1, p * 2))
        # shine pulse
        if 0 < p < 1.2:
            g = np.exp(-(((xx - W / 2) / 500) ** 2 + ((yy - 380) / 140) ** 2))[..., None]
            frame += g * 0.5 * math.sin(math.pi * min(p / 1.2, 1))
    if t >= fs + 3.3:
        p = (t - (fs + 3.3)) / 0.4
        paste(frame, T_CTA, W / 2, 1480, ease_out_back(p), min(1, p * 2))

# ---------------------------------------------------------------- main
starts, acc = [], 0.0
for seg in TIMELINE:
    starts.append(acc); acc += seg[3]
TOTAL = acc
print("total", TOTAL, "starts", [round(s, 2) for s in starts])

enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                        "-crf", "17", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
gi = 0
prev = None
for si, (kind, tag, ss, dur, opt) in enumerate(TIMELINE):
    n = int(round(dur * FPS))
    if kind == "clip":
        frames = load(tag, ss, dur)
    elif kind == "hold":
        frames = np.repeat(load(tag, ss, 0.05)[-1:], n, 0)
    for i in range(n):
        t = gi / FPS
        lt = i / FPS
        is_ai = tag in (AI, PA, PB) or kind == "warp"
        if kind == "warp":
            f = warp_frame(lt, dur)
        else:
            img = frames[i]
            if kind == "hold":
                z = 1.0 + 0.04 * lt
            elif is_ai:
                z = opt.get("zoom", 1.0)
            else:
                z = 1.03 + 0.07 * lt / dur   # gentle push-in, clean cuts
            img = zoom(img, z)
            f = img.astype(np.float32) / 255
            if not is_ai:
                f = f * TINT * VIG + sparkles(t) * 0.55
        # soft dissolve at section changes / around the 3D shots (no flashes)
        ND = 8
        if opt.get("dissolve") and si > 0 and i < ND and prev is not None:
            k = (i + 1) / (ND + 1)
            k = k * k * (3 - 2 * k)
            f = prev * (1 - k) + f * k
        if i == n - 1:
            prev = f.copy()
        overlays(f, t, starts)
        if t > TOTAL - 0.35:
            f *= max(0, (TOTAL - t) / 0.35) * 0.7 + 0.3
        enc.stdin.write((np.clip(f, 0, 1) * 255).astype(np.uint8).tobytes())
        gi += 1
    print("seg", si, kind, tag, "done", flush=True)
enc.stdin.close(); enc.wait()
print("frames", gi)
