"""Render TaxMate short video: tax season 2570 reminder with Noor mascot. 1080x1920 @30fps."""
import math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
PF = '/mnt/project-files'
FONT_DIR = f'{PF}/brand/fonts'
MASCOT = f'{PF}/line/mascot'
F_HE = f'{FONT_DIR}/LINESeedSansTH_Bd.ttf'  # was Heavy; lightened
F_XB = f'{FONT_DIR}/LINESeedSansTH_Bd.ttf'  # was ExtraBold; lightened
F_BD = f'{FONT_DIR}/LINESeedSansTH_Rg.ttf'  # was Bold; lightened
F_RG = f'{FONT_DIR}/LINESeedSansTH_Rg.ttf'

NAVY = (0, 16, 31)
ORANGE = (255, 79, 24)
ORANGE2 = (255, 122, 34)
CREAM = (255, 241, 234)
WHITE = (255, 255, 255)
GRAY = (91, 101, 119)
GREEN = (6, 199, 85)

_fc = {}
def font(path, size):
    k = (path, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)
    return _fc[k]

# ---------- easing ----------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out_cubic(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_out_back(x, s=1.9):
    x = clamp(x); x -= 1
    return x * x * ((s + 1) * x + s) + 1

# ---------- drawing helpers ----------
def text_img(spans, size_path, max_w=None, shadow=None, pad=10):
    """spans: list of (text, color). Single line. Auto-shrinks to max_w."""
    path, size = size_path
    while True:
        f = font(path, size)
        widths = [f.getlength(t) for t, _ in spans]
        tw = sum(widths)
        if max_w is None or tw <= max_w or size < 20: break
        size -= 2
    asc, desc = f.getmetrics()
    h = asc + desc + 2 * pad + int(size * 0.25)
    im = Image.new('RGBA', (int(tw) + 2 * pad + 8, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = pad
    y = pad + int(size * 0.12)
    if shadow:
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
        xx = x
        for (t, c), w_ in zip(spans, widths):
            sd.text((xx, y + 6), t, font=f, fill=shadow); xx += w_
        sh = sh.filter(ImageFilter.GaussianBlur(5))
        im.alpha_composite(sh)
    for (t, c), w_ in zip(spans, widths):
        d.text((x, y), t, font=f, fill=c); x += w_
    return im

def rounded_card(w, h, r=48, fill=WHITE, shadow=True):
    pad = 40
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    if shadow:
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 14, pad + w, pad + h + 14), r, fill=(120, 30, 0, 90))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    ImageDraw.Draw(im).rounded_rectangle((pad, pad, pad + w, pad + h), r, fill=fill)
    return im, pad

def pill(text, size, fg, bg, path=F_XB, padx=44, pady=18, icon=None):
    t = text_img([(text, fg)], (path, size))
    iw = 0
    if icon == 'line':
        iw = int(t.height * 0.75) + 16
    w = t.width + 2 * padx + iw; h = t.height + 2 * pady - 20
    im, pad = rounded_card(w, h, r=h // 2, fill=bg)
    x0 = pad + padx
    if icon == 'line':
        s = int(t.height * 0.75)
        ic = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(ic)
        d.rounded_rectangle((0, 0, s - 1, s - 1), s // 4, fill=WHITE)
        ft = font(F_HE, int(s * 0.32))
        d.text((s / 2, s / 2), 'LINE', font=ft, fill=GREEN, anchor='mm')
        im.alpha_composite(ic, (x0, pad + (h - s) // 2))
        x0 += iw
    im.alpha_composite(t, (x0, pad + (h - t.height) // 2))
    return im

def check_icon(s):
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s - 1, s - 1), fill=ORANGE)
    d.line([(s * .27, s * .52), (s * .44, s * .68), (s * .74, s * .34)], fill=WHITE, width=max(4, s // 9), joint='curve')
    return im

def card_with_lines(lines, width=900, gap=6, padv=46, align='center'):
    """lines: list of PIL images. Returns card image with lines stacked."""
    hs = sum(l.height for l in lines) + gap * (len(lines) - 1) + 2 * padv
    card, pad = rounded_card(width, hs)
    y = pad + padv
    for l in lines:
        x = pad + (width - l.width) // 2 if align == 'center' else pad + 50
        card.alpha_composite(l, (x, y)); y += l.height + gap
    return card

def load_mascot(name, size):
    im = Image.open(f'{MASCOT}/{name}').convert('RGBA')
    im = im.crop(im.getchannel('A').getbbox())
    s = size / max(im.size)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(radius=1.4, percent=70, threshold=2))

# ---------- background ----------
def make_bg():
    y = np.linspace(0, 1, H)[:, None]
    top = np.array([255, 140, 60]); bot = np.array([255, 79, 24])
    g = (top * (1 - y) + bot * y)
    arr = np.repeat(g[:, None, :], W, axis=1).reshape(H, W, 3).astype(np.uint8)
    bg = Image.fromarray(arr, 'RGB').convert('RGBA')
    deco = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(deco)
    for cx, cy, r, a in [(-80, 260, 330, 40), (1130, 760, 300, 34), (980, 1750, 380, 30), (60, 1500, 200, 26)]:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, a))
    # dot grid
    for yy in range(40, H, 70):
        for xx in range(40, W, 70):
            d.ellipse((xx - 3, yy - 3, xx + 3, yy + 3), fill=(255, 255, 255, 22))
    bg.alpha_composite(deco)
    # brand tag top-left
    tag = pill('TaxMate', 44, ORANGE, WHITE, path=F_HE, padx=34, pady=14)
    bg.alpha_composite(tag, (40, 70))
    sub = text_img([('ผู้ช่วยเตรียมยื่นภาษี', WHITE)], (F_BD, 34))
    bg.alpha_composite(sub, (60 + tag.width - 40, 70 + (tag.height - sub.height) // 2))
    return bg

# ---------- scene elements ----------
class El:
    """An image placed with entrance / exit animation."""
    def __init__(self, img, cx, cy, t_in, t_out, kind='slide', bob=False, pulse=False, wobble=False):
        self.img, self.cx, self.cy = img, cx, cy
        self.t_in, self.t_out, self.kind = t_in, t_out, kind
        self.bob, self.pulse, self.wobble = bob, pulse, wobble
        self.cache = {}

    def get_img(self, t):
        return self.img, 1.0

    def draw(self, frame, t):
        if t < self.t_in or t > self.t_out: return
        k_in = (t - self.t_in)
        k_out = (self.t_out - t)
        alpha = clamp(k_in / 0.25) * clamp(k_out / 0.22)
        dy = 0; scale = 1.0; rot = 0.0
        if self.kind == 'slide':
            dy = (1 - ease_out_cubic(k_in / 0.45)) * 90
        elif self.kind == 'pop':
            scale = 0.2 + 0.8 * ease_out_back(k_in / 0.5)
            alpha = clamp(k_in / 0.12) * clamp(k_out / 0.22)
        if k_out < 0.22:
            dy -= (1 - k_out / 0.22) * 40
            scale *= 1 - (1 - k_out / 0.22) * 0.06
        if self.bob:
            dy += 14 * math.sin(2 * math.pi * (t - self.t_in) / 1.3)
        if self.wobble:
            rot = 3.5 * math.sin(2 * math.pi * (t - self.t_in) / 1.6)
        if self.pulse and k_in > 0.5:
            scale *= 1 + 0.045 * (0.5 + 0.5 * math.sin(2 * math.pi * (t - self.t_in) / 0.9))
        img, sc2 = self.get_img(t)
        scale *= sc2
        if abs(scale - 1) > 0.003 or abs(rot) > 0.05:
            img = img.resize((max(1, int(img.width * scale)), max(1, int(img.height * scale))), Image.LANCZOS)
            if abs(rot) > 0.05:
                img = img.rotate(rot, resample=Image.BICUBIC, expand=True)
        if alpha < 0.999:
            a = img.getchannel('A').point(lambda v: int(v * alpha))
            img = img.copy(); img.putalpha(a)
        x = int(self.cx - img.width / 2); y = int(self.cy - img.height / 2 + dy)
        frame.alpha_composite(img, (max(0, x), max(0, y)) if x >= 0 and y >= 0 else (0, 0)) if (x >= 0 and y >= 0) else paste_clip(frame, img, x, y)

def paste_clip(frame, img, x, y):
    sx = max(0, -x); sy = max(0, -y)
    img = img.crop((sx, sy, img.width, img.height))
    frame.alpha_composite(img, (max(0, x), max(0, y)))

def vbox(im):
    """visual bbox (ignores soft shadow)."""
    a = im.getchannel('A').point(lambda v: 255 if v > 140 else 0)
    return a.getbbox()

TOP = 262
GAP_TITLE = 34     # title -> card
GAP_CARD = 30      # card -> card
MASCOT_BOTTOM = 1680

def layout(imgs, gaps):
    """Place images so their VISUAL edges are separated by exact gaps. Returns centers + visual bottom."""
    cs = []; cur = TOP
    for i, im in enumerate(imgs):
        x0, y0, x1, y1 = vbox(im)
        top = cur - y0
        cs.append(top + im.height / 2)
        cur = top + y1 + (gaps[i] if i < len(gaps) else 0)
    return cs, cur

VID = '/mnt/project-files/marketing/mascot-video'
_seq_cache = {}
def load_pose(name, size):
    """Still png (in line/mascot or mascot-video) or a PNG sequence folder 'seq:<name>'. Returns frame list."""
    import os
    if name.startswith('seq:'):
        d = f'{VID}/PNG-Sequences/{name[4:]}'
        fs = [Image.open(f'{d}/{f}').convert('RGBA') for f in sorted(os.listdir(d)) if f.endswith('.png')]
        box = None
        for f in fs:
            b = f.getchannel('A').getbbox()
            if b: box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
        # scale by the body (last frame), center the crop on the body so the size matches the stills
        bb = fs[-1].getchannel('A').getbbox()
        cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
        hw = max(cx - box[0], box[2] - cx); hh = max(cy - box[1], box[3] - cy)
        crop = (int(cx - hw), int(cy - hh), int(cx + hw), int(cy + hh))
        fs = [f.crop(crop) for f in fs]
        s = size / max(bb[2] - bb[0], bb[3] - bb[1])
        return [f.resize((int(f.width * s), int(f.height * s)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.4, percent=70, threshold=2)) for f in fs]
    path = f'{MASCOT}/{name}' if os.path.exists(f'{MASCOT}/{name}') else f'{VID}/{name}'
    im = Image.open(path).convert('RGBA')
    im = im.crop(im.getchannel('A').getbbox())
    s = size / max(im.size)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    return [im.filter(ImageFilter.UnsharpMask(radius=1.4, percent=70, threshold=2))]

class Mascot(El):
    """segments: list of (start_offset_from_t_in, pose_name, loop). Pose switches pop in."""
    def __init__(self, segments, size, cx, cy, t_in, t_out, **kw):
        self.segs = [(self_t, load_pose(n, size), loop) for self_t, n, loop in segments]
        super().__init__(self.segs[0][1][0], cx, cy, t_in, t_out, 'pop', **kw)
    def switch_times(self):
        return [self.t_in + st for st, _, _ in self.segs[1:]]
    def get_img(self, t):
        lt = t - self.t_in
        cur = self.segs[0]
        for sg in self.segs:
            if lt >= sg[0]: cur = sg
        st, frames, loop = cur
        k = int((lt - st) * FPS)
        img = frames[k % len(frames)] if loop else frames[min(k, len(frames) - 1)]
        sc = 1.0
        if cur is not self.segs[0]:
            sc = 0.8 + 0.2 * ease_out_back((lt - st) / 0.35)
        return img, sc

def mascot_room(content_bottom, max_size=640):
    room = MASCOT_BOTTOM - (content_bottom + 50)
    return int(min(max_size, room)), content_bottom + 50 + room / 2

def mascot_for(name, content_bottom, max_size=640):
    room = MASCOT_BOTTOM - (content_bottom + 50)
    size = int(min(max_size, room))
    m = load_mascot(name, size)
    cy = content_bottom + 50 + room / 2
    return m, cy

def build():
    els = []
    sfx = []
    TW = 880
    SH = (150, 40, 0, 120)
    # ---- Scene 1: hook 0 - 3.6
    s0, s1 = 0.0, 3.6
    t1 = text_img([('รู้หรือยัง?', WHITE)], (F_HE, 104), shadow=SH)
    c1 = card_with_lines([
        text_img([('ใกล้ถึงฤดู', NAVY)], (F_HE, 100), TW - 80),
        text_img([('ยื่นภาษี ', NAVY), ('2570', ORANGE), (' แล้ว!', NAVY)], (F_HE, 116), TW - 80),
    ], TW)
    (a, b), bot = layout([t1, c1], [GAP_TITLE])
    sz, my = mascot_room(bot)
    M1 = Mascot([(0, 'seq:59-peek', False), (1.75, '13-startled.png', False)], sz, W / 2, my, s0 + 0.0, s1, bob=False)
    els += [El(t1, W / 2, a, s0 + 0.05, s1, 'pop'),
            El(c1, W / 2, b, s0 + 0.35, s1), M1]
    sfx += [0.05, 0.55]

    # ---- Scene 2: dates 3.6 - 8.6
    s0, s1 = 3.6, 8.6
    t2 = text_img([('ยื่นภาษีเงินได้ ปีภาษี 2569', WHITE)], (F_HE, 72), TW, shadow=SH)
    c2 = card_with_lines([
        text_img([('เริ่มยื่นได้', GRAY)], (F_RG, 54)),
        text_img([('1 ม.ค. - 31 มี.ค. 2570', ORANGE)], (F_HE, 104), TW - 80),
    ], TW, padv=40)
    c2b = card_with_lines([
        text_img([('ยื่นออนไลน์ ', NAVY), ('ปกติขยายถึงต้น เม.ย.', ORANGE)], (F_XB, 54), TW - 80),
        text_img([('*รอกรมสรรพากรประกาศวันที่แน่นอน', GRAY)], (F_RG, 36), TW - 80),
    ], TW, padv=36, gap=2)
    (a, b, c), bot = layout([t2, c2, c2b], [GAP_TITLE, GAP_CARD])
    sz, my = mascot_room(bot)
    M2 = Mascot([(0, '05-calendar.png', False), (1.3, '54-caution.png', False)], sz, W / 2, my, s0 + 0.5, s1, bob=True)
    els += [El(t2, W / 2, a, s0 + 0.05, s1, 'pop'),
            El(c2, W / 2, b, s0 + 0.3, s1),
            El(c2b, W / 2, c, s0 + 1.3, s1),
            M2]
    sfx += [s0 + 0.5, s0 + 1.8]

    # ---- Scene 3: checklist 8.6 - 13.4
    s0, s1 = 8.6, 13.4
    t3 = text_img([('เตรียมเอกสารไว้เลย', WHITE)], (F_HE, 96), TW, shadow=SH)
    items = ['ใบ 50 ทวิ ทุกใบ', 'รายได้อื่นทั้งปี', 'หลักฐานค่าลดหย่อน']
    ROW, PADV = 116, 40
    bgcard, pad = rounded_card(TW, 3 * ROW + 2 * PADV)
    (a, b), bot = layout([t3, bgcard], [GAP_TITLE])
    els.append(El(t3, W / 2, a, s0 + 0.05, s1, 'pop'))
    els.append(El(bgcard, W / 2, b, s0 + 0.2, s1))
    card_top = b - bgcard.height / 2 + pad
    ci = check_icon(76)
    rows = [text_img([(it, NAVY)], (F_XB, 66), TW - 220) for it in items]
    rw = max(r.width for r in rows) + 100  # left-aligned block, centered in card
    for i, row_t in enumerate(rows):
        row = Image.new('RGBA', (rw, ROW), (0, 0, 0, 0))
        row.alpha_composite(ci, (0, (ROW - 76) // 2))
        row.alpha_composite(row_t, (96, (ROW - row_t.height) // 2))
        ti = s0 + 0.7 + i * 0.75
        els.append(El(row, W / 2, card_top + PADV + ROW * i + ROW / 2, ti, s1))
        sfx.append(ti)
    sz, my = mascot_room(bot)
    els.append(Mascot([(0, '03-checklist.png', False), (2.9, '57-recap.png', False)], sz, W / 2, my, s0 + 0.4, s1, bob=True))
    sfx.append(s0 + 3.3)

    # ---- Scene 4a: problem 13.4 - 15.6
    s0, s1 = 13.4, 15.6
    t4a = text_img([('แต่ถ้า...', WHITE)], (F_HE, 96), TW, shadow=SH)
    c4 = card_with_lines([
        text_img([('มีรายได้หลายทาง', NAVY)], (F_HE, 92), TW - 80),
        text_img([('กรอกเองแล้วงง?', ORANGE)], (F_HE, 104), TW - 80),
    ], TW)
    (a, b), bot = layout([t4a, c4], [GAP_TITLE])
    sz, my = mascot_room(bot)
    els += [El(t4a, W / 2, a, s0 + 0.05, s1, 'pop'),
            El(c4, W / 2, b, s0 + 0.15, s1),
            Mascot([(0, '15-puzzled.png', False)], sz, W / 2, my, s0 + 0.2, s1)]
    sfx += [s0 + 0.2]

    # ---- Scene 4b: solution 15.6 - 18.4
    s0, s1 = 15.6, 18.4
    t4 = text_img([('ส่งเอกสารให้น้องนูร์', WHITE)], (F_HE, 90), TW, shadow=SH)
    c5 = card_with_lines([
        text_img([('สรุปรายได้ + เช็กลดหย่อน', NAVY)], (F_XB, 66), TW - 80),
        text_img([('ให้ฟรี!', ORANGE)], (F_HE, 140), TW - 80),
    ], TW)
    (a, b), bot = layout([t4, c5], [GAP_TITLE])
    sz, my = mascot_room(bot)
    els += [El(t4, W / 2, a, s0 + 0.05, s1, 'pop'),
            El(c5, W / 2, b, s0 + 0.3, s1),
            Mascot([(0, '53-tip.png', False), (1.3, '43-noor-tax-guide.png', False)], sz, W / 2, my, s0 + 0.1, s1, bob=True)]
    sfx += [s0 + 0.1, s0 + 0.3, s0 + 1.4]

    # ---- Scene 5: CTA 18.4 - 23.2
    s0, s1 = 18.4, 23.2
    t5 = text_img([('แอดไลน์น้องนูร์เลย', WHITE)], (F_HE, 96), TW, shadow=SH)
    qr = Image.open('/mnt/project-files/brand/line-qr/L_gainfriends_2dbarcodes_BW.png').convert('RGBA')
    qr = qr.resize((380, 380), Image.LANCZOS)
    cap = text_img([('สแกนเพื่อเพิ่มเพื่อน', GRAY)], (F_RG, 40))
    lid = text_img([('ไอดีไลน์ @486hurcg', NAVY)], (F_RG, 44))
    qcard = card_with_lines([qr, cap, lid], 520, padv=34, gap=0)
    web = card_with_lines([
        text_img([('สามารถดูรายละเอียดและทดลองคำนวณได้ที่', GRAY)], (F_RG, 40), TW - 80),
        text_img([('msukpirom.github.io/TaxMate', NAVY)], (F_XB, 52), TW - 80),
    ], TW, padv=26, gap=0)
    (a, b, d), bot = layout([t5, qcard, web], [GAP_TITLE, GAP_CARD])
    room = 1800 - (bot + 40); sz = int(min(520, room)); my = bot + 40 + room / 2
    els += [El(t5, W / 2, a, s0 + 0.05, s1 + 1, 'pop'),
            El(qcard, W / 2, b, s0 + 0.35, s1 + 1, 'pop'),
            El(web, W / 2, d, s0 + 1.0, s1 + 1),
            Mascot([(0, 'seq:66-idle', True), (3.0, '41-thai-wai.png', False)], sz, W / 2, my, s0 + 0.2, s1 + 1)]
    sfx += [s0 + 0.2, s0 + 0.35, s0 + 3.2]
    return els, sfx, 23.2

def main():
    out = sys.argv[1]
    only = [float(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else None
    bg = make_bg()
    els, sfx, dur = build()
    # floating sparkles (cheap)
    rng = np.random.default_rng(7)
    sparks = [(rng.uniform(60, W - 60), rng.uniform(0, H), rng.uniform(4, 9), rng.uniform(25, 60), rng.uniform(0, 6.28)) for _ in range(14)]
    def render(t):
        f = bg.copy()
        d = ImageDraw.Draw(f)
        for x, y0, r, sp, ph in sparks:
            y = (y0 - sp * t) % H
            xx = x + 18 * math.sin(t * 1.3 + ph)
            d.ellipse((xx - r, y - r, xx + r, y + r), fill=(255, 255, 255, 90))
        for e in els:
            e.draw(f, t)
        return f.convert('RGB')
    if only:
        for t in only:
            render(t).save(f'{out}_{t:.1f}.jpg', quality=85)
        return
    nfr = int(dur * FPS)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp', '-c:v', 'libx264', '-preset', 'slow', '-tune', 'animation', '-crf', '12', '-maxrate', '20M', '-bufsize', '40M', '-profile:v', 'high', '-level', '4.2', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-x264-params', 'colormatrix=bt709', out], stdin=subprocess.PIPE)
    for i in range(nfr):
        p.stdin.write(render(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    with open(out + '.sfx.txt', 'w') as fh:
        fh.write(','.join(f'{s:.2f}' for s in sfx))

if __name__ == '__main__':
    main()
