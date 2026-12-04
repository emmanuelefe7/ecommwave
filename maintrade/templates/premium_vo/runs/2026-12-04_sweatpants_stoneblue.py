import subprocess, os, sys, math, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageEnhance

W, H, FPS, DUR = 1080, 1920, 30, 17.0
rng = np.random.default_rng(3)
F = '/usr/share/fonts/truetype/google-fonts/ofl/'
def serif(sz, w='SemiBold'): return ImageFont.truetype(F + f'crimsontext/CrimsonText-{w}.ttf', sz)
def sans(sz, w=b'Medium'):
    f = ImageFont.truetype(F + 'montserrat/Montserrat[wght].ttf', sz); f.set_variation_by_name(w); return f
def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
def eout(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3

CREW = Image.open('crew.png')            # 888x1035 (2x of store photo)
LOGO = None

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
def _periodic(S):
    wx = np.sin(np.pi * np.arange(S.shape[1]) / S.shape[1]) ** 2
    return (S * wx[None, :] + np.roll(S, S.shape[1] // 2, axis=1) * (1 - wx[None, :])).astype(np.float32)
SM1 = _periodic(SM1); SM2 = _periodic(SM2)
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
    # (no sparkle/star marks: they look like an AI-tool watermark)

def to_img(arr): return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')

SCALE = 0.72
ANTON = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
def anton(sz): return ImageFont.truetype(ANTON, sz)
GOLD = (217, 192, 138)
VO = 0.35  # voice starts here
def slam(c, txt, y, t0, t, size=150, col=(245, 241, 233), dur=None):
    """word that slams in (scale down from big + fade) and stays"""
    if t < t0: return
    p = eout((t - t0) / 0.22)
    sz = int(size * (1.6 - 0.6 * p))
    d = ImageDraw.Draw(c)
    a = int(255 * min(1, (t - t0) / 0.12))
    d.text((W / 2 + 4, y + 6), txt, font=anton(sz), fill=(0, 0, 0, int(a * 0.45)), anchor='mm')
    d.text((W / 2, y), txt, font=anton(sz), fill=col + (a,), anchor='mm')
def rise(c, txt, y, t0, t, font, col=(236, 230, 220)):
    if t < t0: return
    p = eout((t - t0) / 0.35)
    d = ImageDraw.Draw(c)
    d.text((W / 2, y + (1 - p) * 40), txt, font=font, fill=col + (int(255 * p),), anchor='mm')
def punch(t, hits, amt=0.06):
    k = 0
    for h in hits:
        if h <= t < h + 0.35: k = max(k, (1 - (t - h) / 0.35) ** 2)
    return 1 + amt * k

# ---- voice phrase starts (video time = trimmed VO time + VO), from silencedetect
VO = 0.2
P = dict(hook=0.0, cant=1.0, comfort=2.106, goes=2.75, name=4.105, colour=6.03, fleece=7.225, pockets=8.655,
         cuffs=9.908, lounge=11.031, layer=11.817, repeat=12.484, cta=13.386)
T = {k: v + VO for k, v in P.items()}
NAME = 'Softstyle Pocket Sweatpants'
PRICE = 'FROM $64.75 CAD'
GY = 1010
def bob(t, a=8): return math.sin(t * 2) * a

def frame(t):
    # hook: "Who said sweatpants can't look sharp?"
    if t < T['comfort']:
        c = to_img(compose_base(t, 0.9, 0.8, 0))
        sc = SCALE * (1.0 if t < VO else punch(t, [VO, T['cant']], 0.08))
        paste_center(c, garment(sc, light=0.8, t=t), W / 2, GY + 40 + bob(t))
        slam(c, 'WHO SAID SWEATPANTS', 300, T['hook'], t, 104)
        slam(c, "CAN'T LOOK SHARP?", 440, T['cant'], t, 118, GOLD)
        if VO <= t < VO + 0.1:
            c.alpha_composite(Image.new('RGBA', (W, H), (255, 250, 240, int(170 * (1 - (t - VO) / 0.1)))))
        overlay_ui(c, t); return c
    # "Comfort that goes anywhere."
    if t < T['name']:
        p = (t - T['comfort']) / (T['name'] - T['comfort'])
        c = to_img(compose_base(t, 0.8, 1.0, 0))
        paste_center(c, garment(SCALE * (0.97 + 0.03 * p), light=1.0, t=t), W / 2, GY + 40 + bob(t, 10))
        rise(c, 'COMFORT THAT', 300, T['comfort'], t, anton(110))
        rise(c, 'GOES ANYWHERE.', 430, T['goes'], t, anton(124), GOLD)
        overlay_ui(c, t); return c
    # "The Softstyle Pocket Sweatpants, in Stone Blue." — pedestal hero + price
    if t < T['fleece']:
        fo = ease((t - T['name']) / 0.5)
        c = to_img(compose_base(t, 0.6, 0.7, fo))
        pedestal(c, W / 2, 1410, fo)
        g = garment(SCALE * 0.95 * punch(t, [T['name']], 0.05), light=0.7, t=t)
        paste_center(c, g, W / 2, 1425 - g.height / 2 + bob(t, 6) - 6)
        rise(c, 'SOFTSTYLE', 250, T['name'], t, anton(120))
        rise(c, 'POCKET SWEATPANTS', 360, T['name'] + 0.5, t, sans(48, b'SemiBold'))
        rise(c, 'STONE BLUE', 440, T['colour'], t, sans(44, b'SemiBold'), GOLD)
        if t > T['colour']:
            q = eout((t - T['colour']) / 0.4); d = ImageDraw.Draw(c)
            x = W - 60 - (1 - q) * 400
            d.rounded_rectangle((x - 330, 1600, x, 1700), 50, fill=(236, 230, 220, int(235 * q)))
            d.text((x - 165, 1650), PRICE, font=sans(32, b'Bold'), fill=(22, 21, 19, int(255 * q)), anchor='mm')
        overlay_ui(c, t); return c
    # PRODUCT VIEW: fleece / pockets / cuffs
    if t < T['lounge']:
        c = to_img(compose_base(t, 0.5, 0.7, 1))
        q0 = eout((t - T['fleece']) / 0.4)
        paste_center(c, garment(SCALE * 0.74, light=0.6, t=t), 290 - (1 - q0) * 300, 1130 + bob(t, 6), alpha=q0)
        d = ImageDraw.Draw(c)
        d.text((W / 2, 250), 'PRODUCT VIEW', font=sans(34, b'SemiBold'), fill=GOLD + (int(255 * q0),), anchor='mm')
        d.line([(W / 2 - 120, 292), (W / 2 + 120, 292)], fill=GOLD + (int(200 * q0),), width=2)
        heads = [('BRUSHED FLEECE INSIDE', T['fleece'], T['pockets']), ('SLANTED POCKETS', T['pockets'], T['cuffs']), ('TAPERED CUFFS', T['cuffs'], 99)]
        for txt, a0, a1 in heads:
            if a0 <= t < a1: slam(c, txt, 380, a0, t, 84)
        tiles = [((125, 105), 350, 'WAISTBAND', T['fleece']), ((110, 330), 350, 'SIDE POCKET', T['pockets']), ((236, 1180), 420, 'CUFFS', T['cuffs'])]
        for i, ((cx, cy), cs, lab, t0) in enumerate(tiles):
            if t < t0: continue
            q = eout((t - t0) / 0.3)
            ts = 260
            crop = CREW.crop((int(cx - cs / 2), int(cy - cs / 2), int(cx + cs / 2), int(cy + cs / 2)))
            tile = Image.new('RGBA', crop.size, (34, 31, 28, 255)); tile.alpha_composite(crop)
            tile = tile.resize((ts, ts), Image.LANCZOS)
            ty = 640 + i * 400
            x = 800 + (1 - q) * 300
            mask = Image.new('L', (ts, ts), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, ts - 1, ts - 1), 24, fill=int(255 * q))
            c.paste(tile, (int(x - ts / 2), int(ty - ts / 2)), mask)
            d.rounded_rectangle((x - ts / 2, ty - ts / 2, x + ts / 2, ty + ts / 2), 24, outline=GOLD + (int(200 * q),), width=3)
            d.text((x, ty + ts / 2 + 32), lab, font=anton(38), fill=(245, 241, 233, int(255 * q)), anchor='mm')
        overlay_ui(c, t); return c
    # LOUNGE. LAYER. REPEAT.
    if t < T['cta']:
        hits = [T['lounge'], T['layer'], T['repeat']]
        c = to_img(compose_base(t, 0.7, 1.0, 1) * (1 + 0.15 * (punch(t, hits, 1) - 1)))
        paste_center(c, garment(SCALE * 0.97 * punch(t, hits, 0.06), light=0.9, t=t), W / 2, GY + 60)
        for wd, t0, nxt in [('LOUNGE.', T['lounge'], T['layer']), ('LAYER.', T['layer'], T['repeat']), ('REPEAT.', T['repeat'], 99)]:
            if t0 <= t < nxt:
                slam(c, wd, 340, t0, t, 220, GOLD if wd == 'REPEAT.' else (245, 241, 233))
        overlay_ui(c, t); return c
    # end card: "Grab yours at maintrade apparel dot C A."
    p = ease((t - T['cta']) / 0.5)
    c = to_img(compose_base(t, 0.45, 0.6, 1) * (1 - 0.3 * p))
    g = garment(SCALE * (0.97 - 0.3 * p), light=0.6, t=t)
    paste_center(c, g, W / 2, GY + 40 - 120 * p)
    d = ImageDraw.Draw(c)
    A = int(255 * p)
    d.text((W / 2, 260), 'MAINTRADE', font=serif(96), fill=(236, 230, 220, A), anchor='mm')
    d.text((W / 2, 345), 'COMFORT, SHARPENED', font=serif(50), fill=(236, 230, 220, A), anchor='mm')
    q = eout((t - T['cta'] - 0.15) / 0.4)
    if q > 0:
        bw = 540; by = 1360
        d.rounded_rectangle((W / 2 - bw / 2, by, W / 2 + bw / 2, by + 110), 55, fill=GOLD + (int(255 * q),))
        d.text((W / 2, by + 55), 'GRAB YOURS', font=anton(64), fill=(22, 21, 19, int(255 * q)), anchor='mm')
        d.text((W / 2, by + 175), 'maintradeapparel.ca', font=sans(42, b'SemiBold'), fill=(240, 236, 228, int(255 * q)), anchor='mm')
        d.text((W / 2, by + 235), f'{NAME} · Stone Blue · from $64.75 CAD', font=sans(25, b'Regular'), fill=(200, 194, 184, int(255 * q)), anchor='mm')
        ig_icon(d, W / 2 - 110, by + 320, 22, (240, 236, 228, int(255 * q)))
        d.text((W / 2 - 75, by + 320), '@ANDYDEMAN59', font=sans(26, b'SemiBold'), fill=(240, 236, 228, int(255 * q)), anchor='lm')
    return c

def render():
    cuts = [0, T['comfort'], T['name'], T['fleece'], T['lounge'], T['cta'], DUR]
    fr = [int(round(x * FPS)) for x in cuts]
    procs = []
    for k in range(len(cuts) - 1):
        if True:
            pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                   '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', f'seg{k}.mp4'], stdin=subprocess.PIPE)
            for i in range(fr[k], fr[k + 1]):
                pr.stdin.write(frame(i / FPS).convert('RGB').tobytes())
            pr.stdin.close(); assert pr.wait() == 0
    open('list.txt', 'w').write(''.join(f"file 'seg{k}.mp4'\n" for k in range(len(cuts) - 1)))

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        ts = [0.5, 1.9, 3.8, 6.8, 9.0, 10.8, 11.5, 12.9, 15.5]
        for x in ts: frame(x).convert('RGB').save(f'still_{x:.1f}.png')
        ims = [frame(x).convert('RGB').resize((270, 480)) for x in ts]
        s = Image.new('RGB', (270 * len(ims), 480)); [s.paste(im, (i * 270, 0)) for i, im in enumerate(ims)]; s.save('stills.jpg')
    else:
        render()
