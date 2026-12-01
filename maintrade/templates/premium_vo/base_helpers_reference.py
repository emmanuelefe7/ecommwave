import subprocess, os, sys, math, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageEnhance

W, H, FPS, DUR = 1080, 1920, 30, 15.5
rng = np.random.default_rng(3)
F = '/usr/share/fonts/truetype/google-fonts/ofl/'
def serif(sz, w='SemiBold'): return ImageFont.truetype(F + f'crimsontext/CrimsonText-{w}.ttf', sz)
def sans(sz, w=b'Medium'):
    f = ImageFont.truetype(F + 'montserrat/Montserrat[wght].ttf', sz); f.set_variation_by_name(w); return f
def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
def eout(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3

CREW = Image.open('crew.png')            # 888x1035 (2x of store photo)
LOGO = Image.open('/home/claude/dl/sel/up/logo.png').convert('RGBA')

# ---------- background: warm dark studio, vignette, marble-ish floor
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def make_bg():
    base = np.zeros((H, W, 3), np.float32)
    g = np.exp(-(((xx - W * .5) / (W * .75)) ** 2 + ((yy - H * .30) / (H * .55)) ** 2))
    base += g[..., None] * np.array([52, 44, 34], np.float32)
    base += np.array([10, 9, 8], np.float32)
    return base
BG = make_bg()
FLOOR_Y = 1380
def floor_layer():
    f = np.zeros((H, W, 3), np.float32)
    n = rng.standard_normal((H // 8, W // 8)).astype(np.float32)
    n = np.array(Image.fromarray(((n - n.min()) / np.ptp(n) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(6)), np.float32) / 255
    veins = (np.abs(np.sin(xx / 90 + yy / 40 + n * 6)) < 0.04).astype(np.float32) * 18
    m = (yy > FLOOR_Y).astype(np.float32) * np.clip((yy - FLOOR_Y) / 200, 0, 1)
    f += (np.array([14, 13, 12], np.float32) + (n * 10)[..., None] + veins[..., None]) * m[..., None]
    return f, m
FLOOR, FLOOR_M = floor_layer()

# ---------- smoke: fractal noise fields, scrolled over time
def fbm(h, w, oct=5, seed=0):
    r = np.random.default_rng(seed); acc = np.zeros((h, w), np.float32); amp = 1
    for o in range(oct):
        s = 2 ** (o + 2)
        n = r.standard_normal((s, int(s * w / h) + 1)).astype(np.float32)
        n = np.array(Image.fromarray(n).resize((w, h), Image.BICUBIC), np.float32)
        acc += n * amp; amp *= 0.55
    acc = (acc - acc.min()) / (acc.max() - acc.min())
    return acc
SM1 = fbm(H // 2, W, seed=1); SM2 = fbm(H // 2, W, seed=2)
def smoke(t, strength, y0=0.55):
    o1 = int(t * 18) % W; o2 = int(-t * 11) % W
    a = np.roll(SM1, o1, axis=1); b = np.roll(SM2, o2, axis=1)
    s = np.clip((a * 0.6 + b * 0.6) - 0.55, 0, 1) * 2.2
    s = np.array(Image.fromarray((s * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    vert = np.clip((yy / H - y0 + 0.35) / 0.5, 0, 1)
    return s * vert * strength

def light_rays(t, strength):
    ang = -0.35 + 0.08 * math.sin(t * 0.6)
    d = (xx - W * 0.85) * math.cos(ang) + (yy + 200) * math.sin(ang)
    beams = sum(np.exp(-((d - c) / w) ** 2) for c, w in [(0, 60), (180, 30), (-160, 40), (320, 20)])
    fall = np.clip(1 - yy / (H * 0.9), 0, 1)
    return beams * fall * strength

def compose_base(t, smoke_s, ray_s, floor_on):
    img = BG.copy()
    if floor_on > 0:
        img = img * (1 - FLOOR_M[..., None] * floor_on) + FLOOR * floor_on
    img += light_rays(t, ray_s)[..., None] * np.array([90, 76, 58], np.float32)
    img += smoke(t, smoke_s)[..., None] * np.array([70, 66, 62], np.float32)
    return img

def garment(scale, yaw=0.0, light=0.0, t=0):
    g = CREW.resize((int(CREW.width * scale), int(CREW.height * scale)), Image.LANCZOS)
    # warm studio grade
    rgb = ImageEnhance.Brightness(g.convert('RGB')).enhance(0.86); rgb = ImageEnhance.Contrast(rgb).enhance(1.08)
    g = Image.merge('RGBA', (*rgb.split(), g.getchannel('A')))
    if light > 0:  # moving soft light band across the fabric
        arr = np.array(g, np.float32); h, w = arr.shape[:2]
        gy, gx = np.mgrid[0:h, 0:w]
        pos = (t * 0.25 % 1.6 - 0.3) * (w + h)
        band = np.exp(-(((gx + gy * 0.6) - pos) / (w * 0.22)) ** 2) * light
        arr[..., :3] = np.clip(arr[..., :3] * (1 + band[..., None] * 0.35), 0, 255)
        g = Image.fromarray(arr.astype(np.uint8))
    if abs(yaw) > 0.01:  # fake turn: horizontal squash + perspective shade
        k = max(0.35, math.cos(yaw))
        g = g.resize((max(2, int(g.width * k)), g.height), Image.LANCZOS)
        arr = np.array(g, np.float32); w = arr.shape[1]
        ramp = np.linspace(1 - 0.35 * max(0, math.sin(yaw)), 1 - 0.35 * max(0, -math.sin(yaw)), w)
        arr[..., :3] *= ramp[None, :, None]; g = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    return g

def paste_center(canvas, g, cx, cy, alpha=1.0):
    if alpha < 1: g = g.copy(); g.putalpha(g.getchannel('A').point(lambda v: int(v * alpha)))
    canvas.alpha_composite(g, (int(cx - g.width / 2), int(cy - g.height / 2)))

def reflection(canvas, g, cx, top_y, alpha):
    r = g.transpose(Image.FLIP_TOP_BOTTOM)
    r = r.crop((0, 0, r.width, int(r.height * 0.5)))
    a = np.array(r.getchannel('A'), np.float32) * np.linspace(alpha, 0, r.height)[:, None]
    r.putalpha(Image.fromarray(a.astype(np.uint8)))
    canvas.alpha_composite(r.filter(ImageFilter.GaussianBlur(2)), (int(cx - r.width / 2), int(top_y)))

def pedestal(canvas, cx, top, alpha):
    p = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
    w = 640; h = 70
    d.ellipse((cx - w / 2, top + 110, cx + w / 2, top + 110 + h * 1.2), fill=(24, 23, 22, int(255 * alpha)))
    d.rectangle((cx - w / 2, top + 30 + h / 2, cx + w / 2, top + 110 + h * 0.6), fill=(30, 29, 27, int(255 * alpha)))
    d.ellipse((cx - w / 2, top, cx + w / 2, top + h * 1.2), fill=(52, 50, 46, int(255 * alpha)))
    arr = np.array(p, np.float32); n = rng.standard_normal(arr.shape[:2]) * 10
    arr[..., :3] = np.clip(arr[..., :3] + n[..., None], 0, 255)
    canvas.alpha_composite(Image.fromarray(arr.astype(np.uint8)))

def box(canvas, cx, top, lid_open, alpha=1.0, part='all'):
    d = ImageDraw.Draw(canvas)
    w, h, dep = 620, 300, 120
    A = int(255 * alpha)
    if part == 'front':
        d.polygon([(cx - w / 2, top), (cx + w / 2, top), (cx + w / 2, top + h), (cx - w / 2, top + h)], fill=(16, 16, 16, A))
        d.line([(cx - w / 2, top), (cx + w / 2, top)], fill=(70, 66, 60, A), width=3)
        return
    if part == 'all':
        d.polygon([(cx - w / 2, top), (cx + w / 2, top), (cx + w / 2, top + h), (cx - w / 2, top + h)], fill=(16, 16, 16, A))
    d.polygon([(cx - w / 2, top), (cx + w / 2, top), (cx + w / 2 - 60, top - dep), (cx - w / 2 + 60, top - dep)], fill=(8, 8, 8, A))
    d.line([(cx - w / 2, top), (cx + w / 2, top)], fill=(70, 66, 60, A), width=3)
    # lid: rotates from open (standing behind) to closed (over the top)
    p = lid_open
    lid_h = dep + 20
    y_back = top - dep - p * 240
    d.polygon([(cx - w / 2 + 50, top - dep), (cx + w / 2 - 50, top - dep), (cx + w / 2 - 50 + (1 - p) * 40, y_back + (1 - p) * (dep - 10)), (cx - w / 2 + 50 - (1 - p) * 40, y_back + (1 - p) * (dep - 10))], fill=(26, 25, 24, A))
    if p < 0.05:
        d.polygon([(cx - w / 2 - 10, top + 4), (cx + w / 2 + 10, top + 4), (cx + w / 2 - 50, top - dep - 6), (cx - w / 2 + 50, top - dep - 6)], fill=(30, 29, 28, A))
        L = LOGO.resize((120, 120), Image.LANCZOS)
        Lr = Image.merge('RGBA', (*ImageChops.invert(L.convert('RGB')).split(), L.getchannel('A').point(lambda v: int(v * 0.55 * alpha))))
        canvas.alpha_composite(Lr, (int(cx - 60), int(top - dep / 2 - 60)))

def ig_icon(d, cx, cy, s, col):
    d.rounded_rectangle((cx - s, cy - s, cx + s, cy + s), radius=s * 0.55, outline=col, width=max(3, int(s / 7)))
    d.ellipse((cx - s * 0.45, cy - s * 0.45, cx + s * 0.45, cy + s * 0.45), outline=col, width=max(3, int(s / 7)))
    d.ellipse((cx + s * 0.5 - 6, cy - s * 0.62 - 6, cx + s * 0.5 + 6, cy - s * 0.62 + 6), fill=col)

def overlay_ui(c, t, a=1.0):
    d = ImageDraw.Draw(c)
    col = (230, 225, 215, int(200 * a))
    ig_icon(d, W - 120, 150, 20, col)
    d.text((W - 120, 196), '@ANDYDEMAN59', font=sans(16), fill=col, anchor='mm')
    # sparkle bottom-right
    sx, sy, r = W - 110, H - 140, 22
    d.polygon([(sx, sy - r), (sx + 5, sy - 5), (sx + r, sy), (sx + 5, sy + 5), (sx, sy + r), (sx - 5, sy + 5), (sx - r, sy), (sx - 5, sy - 5)], fill=(200, 196, 188, int(150 * a)))

def to_img(arr): return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')

SCALE = 0.70  # 888px*0.70 = 622px wide (≈1.4x store photo) – stays sharp
def frame(t):
    # 0–2.2 smoke opening, garment emerges
    if t < 2.2:
        p = ease(t / 2.2)
        c = to_img(compose_base(t, 1.0, 0.6 * p, 0) * (0.35 + 0.65 * p))
        g = garment(SCALE * (1.18 - 0.12 * p), light=0.6, t=t)
        paste_center(c, g, W / 2, 900 + (1 - p) * 80 + math.sin(t * 2) * 8, alpha=p ** 1.5)
        c.alpha_composite(to_img(np.zeros((H, W, 3))).point(lambda v: v), (0, 0)) if False else None
        sm = smoke(t + 3, 0.7 * (1 - p * 0.5), y0=0.3)
        arr = np.array(c, np.float32); arr[..., :3] += sm[..., None] * np.array([60, 57, 54]); c = to_img(arr[..., :3])
        overlay_ui(c, t, p); return c
    # 2.2–5.0 floating hero: light sweep, smoke drifts, gentle bob
    if t < 5.0:
        p = (t - 2.2) / 2.8
        c = to_img(compose_base(t, 0.85, 0.9, 0))
        g = garment(SCALE * (1.06 + 0.04 * p), light=1.0, t=t)
        paste_center(c, g, W / 2, 900 + math.sin(t * 2) * 10)
        overlay_ui(c, t); return c
    # 5.0–8.6 pedestal: slow turn left/right, reflection on glossy floor
    if t < 8.6:
        p = (t - 5.0) / 3.6
        fo = ease((t - 5.0) / 0.6)
        c = to_img(compose_base(t, 0.6, 0.7, fo))
        pedestal(c, W / 2, 1310, fo)
        yaw = math.sin(p * math.pi * 2) * 0.75
        g = garment(SCALE * 0.95, yaw=yaw, light=0.7, t=t)
        cy = 980 + math.sin(t * 2.2) * 8
        paste_center(c, g, W / 2, cy)
        overlay_ui(c, t); return c
    # 8.6–11.2 into the box, lid closes
    if t < 11.2:
        p = (t - 8.6) / 2.6
        c = to_img(compose_base(t, 0.5, 0.5, 1))
        drop = eout(min(1, p / 0.55))
        g = garment(SCALE * (0.95 - 0.55 * drop), light=0.4, t=t)
        btop = 1240
        lid = 1 - ease((p - 0.55) / 0.35)
        lo = 1.0 if p < 0.55 else lid
        box(c, W / 2, btop, lo, part='back')
        if p < 0.6:
            paste_center(c, g, W / 2, 980 + drop * (btop + 40 - 980))
        box(c, W / 2, btop, lo, part='front')
        if lo < 0.05: box(c, W / 2, btop, lo)
        overlay_ui(c, t); return c
    # 11.2–14 end card: dimmed box + brand title + IG handle
    p = ease((t - 11.2) / 0.8)
    c = to_img(compose_base(t, 0.45, 0.3, 1) * (1 - 0.45 * p))
    box(c, W / 2, 1240, 0, alpha=1 - 0.5 * p)
    d = ImageDraw.Draw(c)
    A = int(255 * p); col = (236, 230, 220, A)
    d.text((W / 2, 560), 'MAINTRADE', font=serif(96), fill=col, anchor='mm')
    d.text((W / 2, 660), 'BUILT TO LAST', font=serif(64), fill=col, anchor='mm')
    d.line([(W / 2 - 150, 720), (W / 2 + 150, 720)], fill=col, width=2)
    d.text((W / 2, 765), 'I Dig Canada Crewneck · Sand · from $42.95 CAD', font=sans(26, b'Regular'), fill=(200, 194, 184, A), anchor='mm')
    q = ease((t - 11.9) / 0.6)
    ig_icon(d, W / 2, 920, 52, (240, 236, 228, int(255 * q)))
    d.text((W / 2, 1015), '@ANDYDEMAN59', font=sans(26, b'SemiBold'), fill=(240, 236, 228, int(255 * q)), anchor='mm')
    d.text((W / 2, 1065), 'maintradeapparel.ca', font=sans(24, b'Regular'), fill=(200, 194, 184, int(255 * q)), anchor='mm')
    return c

def render():
    cuts = [0, 2.2, 5.0, 8.6, 11.2, 15.5]
    for k in range(len(cuts) - 1):
        tmp = f'seg{k}.tmp.mp4'
        pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
        for i in range(int(round(cuts[k] * FPS)), int(round(cuts[k + 1] * FPS))):
            pr.stdin.write(frame(i / FPS).convert('RGB').tobytes())
        pr.stdin.close(); assert pr.wait() == 0; os.replace(tmp, f'seg{k}.mp4')
    open('list.txt', 'w').write(''.join(f"file 'seg{k}.mp4'\n" for k in range(len(cuts) - 1)))

def audio():
    sr = 48000; N = int(sr * DUR); t = np.arange(N) / sr; out = np.zeros(N)
    def add(s, t0, g=1):
        i = int(t0 * sr); n = min(len(s), N - i); out[i:i + n] += s[:n] * g
    # dark cinematic drone (D minor), slow swell
    for f, a in [(73.4, .5), (110, .3), (146.8, .22), (174.6, .14), (220, .1)]:
        out += np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * 0.1 * t) * 2) * a
    out *= np.minimum(1, t / 2.0) * 0.35
    # airy noise bed
    n = np.convolve(rng.standard_normal(N), np.ones(300) / 300, 'same'); out += n / np.abs(n).max() * 0.08
    def boom():
        x = np.arange(int(sr * 2.2)) / sr
        return np.sin(2 * np.pi * (38 + 60 * np.exp(-x * 6)) * x) * np.exp(-x * 2.2)
    def whoosh(L=0.8):
        m = int(sr * L); w = rng.standard_normal(m); w = np.convolve(w, np.ones(60) / 60, 'same')
        return w * np.sin(np.linspace(0, np.pi, m)) ** 2 * 3
    def shimmer():
        x = np.arange(int(sr * 1.5)) / sr
        return sum(np.sin(2 * np.pi * f * x) * a for f, a in [(1760, .2), (2637, .12), (3520, .07)]) * np.exp(-x * 3)
    add(boom(), 0.0, 0.9); add(whoosh(), 2.0, 0.5); add(shimmer(), 2.3, 0.6)
    add(whoosh(1.0), 4.7, 0.6); add(boom(), 5.0, 0.8)
    add(whoosh(), 8.4, 0.5)
    x = np.arange(int(sr * .25)) / sr; thud = np.sin(2 * np.pi * (60 + 90 * np.exp(-x * 30)) * x) * np.exp(-x * 14)
    add(thud, 10.4, 1.0)
    add(boom(), 11.2, 1.0); add(shimmer(), 11.9, 0.8)
    out *= np.minimum(1, (DUR - t) / 1.2)
    out = out / np.abs(out).max() * 0.9
    with wave.open('audio.wav', 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.stack([out, out], 1) * 32767).astype(np.int16).tobytes())

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        ts = [1.2, 3.5, 6.0, 7.5, 9.4, 10.6, 13.5]
        ims = [frame(x).convert('RGB').resize((270, 480)) for x in ts]
        s = Image.new('RGB', (270 * len(ims), 480)); [s.paste(im, (i * 270, 0)) for i, im in enumerate(ims)]; s.save('stills.jpg')
        frame(3.5).convert('RGB').crop((200, 400, 880, 1400)).save('detail.jpg')
    else:
        render(); audio()
