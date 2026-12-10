import math, subprocess, sys
import cv2
import numpy as np

SRC = "/root/.claude/uploads/3b0b1e32-b8d4-51c2-b530-460c5333e51c/6d2de439-image.png"
OUT = sys.argv[1]
W, H, FPS = 1080, 1920, 60
DUR = 16.0

img = cv2.imread(SRC)
ih, iw = img.shape[:2]  # 1672 x 941
# pre-upscale once with Lanczos so every crop is resampled from a smoother base
UP = 2
big = cv2.resize(img, (iw * UP, ih * UP), interpolation=cv2.INTER_LANCZOS4)

# (start_s, end_s, (cx0,cy0,zoom0,rot0), (cx1,cy1,zoom1,rot1), ease)
# coords in original image pixels; rot in degrees. Cut times follow the reference clip.
shots = [
    (0.00, 1.37, (470, 840, 1.10, 0.0), (470, 800, 1.30, 0.0), "out"),     # hero push-in
    (1.37, 2.27, (760, 720, 2.20, -3.0), (640, 740, 2.35, 0.0), "lin"),    # drill head close-up
    (2.27, 3.08, (130, 760, 2.20, 2.0), (340, 760, 2.20, 0.0), "lin"),     # pan over sockets
    (3.08, 3.57, (300, 890, 2.20, -4.0), (400, 960, 2.30, -1.0), "lin"),   # bits + function panel
    (3.57, 3.93, (150, 1160, 2.20, 3.0), (170, 1210, 2.30, 1.0), "lin"),   # batteries
    (3.93, 5.05, (390, 1110, 1.90, 5.0), (450, 1160, 1.55, 2.0), "out"),   # charger / case tilt
    (5.05, 7.82, (690, 1270, 1.80, 0.0), (700, 790, 1.55, 0.0), "io"),     # tilt-up reveal on drill
    (7.82, 9.37, (470, 540, 1.60, -2.0), (560, 520, 1.85, 1.0), "out"),    # handle / gloved hand
    (9.37, 10.53, (250, 640, 2.15, 2.0), (200, 800, 2.15, 0.0), "lin"),    # PWAX logo -> sockets
    (10.53, 11.70, (700, 930, 2.10, 4.0), (700, 1060, 2.30, 0.0), "out"),  # grip + trigger
    (11.70, 12.82, (670, 1240, 2.10, -2.0), (660, 1250, 2.35, 0.0), "out"),# AETHSTEEL battery push
    (12.82, 13.88, (470, 900, 1.35, 7.0), (470, 880, 1.25, -2.0), "io"),   # dutch-angle wide
    (13.88, 14.83, (640, 700, 2.30, 0.0), (600, 800, 1.50, 0.0), "io"),    # pull out from head
    (14.83, 16.01, (470, 880, 1.45, 0.0), (470, 836, 1.10, 0.0), "io"),    # final pull-back
]

rng = np.random.default_rng(7)
# smooth handheld noise: sum of a few sinusoids per channel
comps = [(rng.uniform(0.6, 2.8), rng.uniform(0, 6.28)) for _ in range(4)]
def shake(t, seed):
    s = 0.0
    for i, (f, p) in enumerate(comps):
        s += math.sin(2 * math.pi * f * t + p + seed * 1.7 + i) / (i + 1.5)
    return s / 2.2

def ease(u, kind):
    u = min(max(u, 0.0), 1.0)
    if kind == "out":
        return 1 - (1 - u) ** 2.2
    if kind == "io":
        return u * u * (3 - 2 * u)
    return u

# colour grade: gentle S-curve + saturation, then vignette
x = np.arange(256) / 255.0
curve = np.clip(x + 0.16 * np.sin((x - 0.5) * 2 * np.pi) * -0.5 * -1, 0, 1)  # mild contrast
curve = np.clip((x - 0.5) * 1.12 + 0.5 + 0.01, 0, 1)
lut = (curve * 255).astype(np.uint8)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
vig = np.clip(1.0 - 0.22 * np.clip(r - 0.55, 0, 1) ** 1.6, 0, 1)[..., None].astype(np.float32)

def grade(f):
    f = cv2.LUT(f, lut)
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.14, 0, 255)
    f = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
    f = (f.astype(np.float32) * vig).astype(np.uint8)
    return f

def view(cx, cy, zoom, rot):
    """Affine matrix mapping the (pre-upscaled) source to the 1080x1920 frame."""
    scale = (W / iw) * zoom * UP  # output px per big-image px... see below
    # one original px -> (W/iw)*zoom output px ; big image has UP x more px
    s = (W / iw) * zoom / UP
    M = cv2.getRotationMatrix2D((cx * UP, cy * UP), -rot, s)
    M[0, 2] += W / 2 - cx * UP
    M[1, 2] += H / 2 - cy * UP
    return M

ff = subprocess.Popen(
    ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
     "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
     "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-r", str(FPS), OUT],
    stdin=subprocess.PIPE)

n = int(DUR * FPS)
for i in range(n):
    t = i / FPS
    sh = next(s for s in shots if s[0] <= t < s[1]) if t < shots[-1][1] else shots[-1]
    t0, t1, a, b, kind = sh
    u = ease((t - t0) / (t1 - t0), kind)
    cx = a[0] + (b[0] - a[0]) * u
    cy = a[1] + (b[1] - a[1]) * u
    z = a[2] + (b[2] - a[2]) * u
    rot = a[3] + (b[3] - a[3]) * u
    # handheld jitter (amplitude in original px, shrinks with zoom so it looks constant on screen)
    amp = 5.0 / z
    cx += amp * shake(t, 0.0)
    cy += amp * shake(t, 3.1)
    rot += 0.35 * shake(t, 6.2)
    z *= 1.0 + 0.006 * shake(t, 9.3)
    # snappy settle at the start of each cut
    k = (t - t0) * FPS
    if k < 9:
        z *= 1.0 + 0.05 * (1 - k / 9) ** 2
    z = max(z, 1.08)
    # keep the view inside the picture
    hw, hh = iw / z / 2 * 1.04, ih / z / 2 * 1.04
    cx = min(max(cx, hw), iw - hw)
    cy = min(max(cy, hh), ih - hh)
    M = view(cx, cy, z, rot)
    frame = cv2.warpAffine(big, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT101)
    # light sharpen to recover the detail lost by cropping in
    blur = cv2.GaussianBlur(frame, (0, 0), 1.4)
    frame = cv2.addWeighted(frame, 1.35, blur, -0.35, 0)
    ff.stdin.write(grade(frame).tobytes())

ff.stdin.close()
ff.wait()
print("done", n, "frames")
