"""Clip 2: ลดหย่อนภาษีต้องจ่ายก่อน 31 ธ.ค. 2569 — reuses the clip-1 engine in render.py."""
import sys
import render as R
from render import *

TW = 880
SH = (150, 40, 0, 120)

def check_card(els, sfx, items, top_imgs, s0, s1, t_first, step=0.7, ROW=112, PADV=36, sub=None):
    """Title + card with check rows appearing one by one (+ optional small note line)."""
    extra = sub.height if sub is not None else 0
    bgcard, pad = rounded_card(TW, len(items) * ROW + 2 * PADV + extra)
    centers, bot = layout(top_imgs + [bgcard], [GAP_TITLE] * len(top_imgs))
    for im, c in zip(top_imgs, centers[:-1]):
        els.append(El(im, W / 2, c, s0 + 0.05, s1, 'pop'))
    b = centers[-1]
    els.append(El(bgcard, W / 2, b, s0 + 0.2, s1))
    card_top = b - bgcard.height / 2 + pad
    ci = check_icon(72)
    rows = [text_img([(it, NAVY)], (F_XB, 60), TW - 200) for it in items]
    rw = max(r.width for r in rows) + 96
    for i, row_t in enumerate(rows):
        row = Image.new('RGBA', (rw, ROW), (0, 0, 0, 0))
        row.alpha_composite(ci, (0, (ROW - 72) // 2))
        row.alpha_composite(row_t, (92, (ROW - row_t.height) // 2))
        ti = s0 + t_first + i * step
        els.append(El(row, W / 2, card_top + PADV + ROW * i + ROW / 2, ti, s1))
        sfx.append(ti)
    if sub is not None:
        ti = s0 + t_first + len(items) * step
        els.append(El(sub, W / 2, card_top + PADV + ROW * len(items) + sub.height / 2 - 6, ti, s1))
    return bot

def build2():
    els, sfx = [], []
    # 1) hook 0 - 3.6
    s0, s1 = 0.0, 3.6
    t1 = text_img([('รีบเช็กเลย!', WHITE)], (F_HE, 104), shadow=SH)
    c1 = card_with_lines([
        text_img([('ลดหย่อนภาษีปีนี้', NAVY)], (F_HE, 100), TW - 80),
        text_img([('เหลือถึง ', NAVY), ('31 ธ.ค. 69', ORANGE)], (F_HE, 112), TW - 80),
    ], TW)
    (a, b), bot = layout([t1, c1], [GAP_TITLE])
    sz, my = mascot_room(bot)
    els += [El(t1, W / 2, a, s0 + 0.05, s1, 'pop'), El(c1, W / 2, b, s0 + 0.35, s1),
            Mascot([(0, 'seq:59-peek', False), (1.75, '05-calendar.png', False)], sz, W / 2, my, s0, s1)]
    sfx += [0.05, 0.35, 1.75]

    # 2) what must be paid within the year 3.6 - 9.4
    s0, s1 = 3.6, 9.4
    t2 = text_img([('ต้องจ่ายภายใน 31 ธ.ค. 2569', WHITE)], (F_HE, 80), TW, shadow=SH)
    note = text_img([('*แต่ละรายการมีเพดานและเงื่อนไขต่างกัน', GRAY)], (F_RG, 36), TW - 80)
    bot = check_card(els, sfx, ['ประกันชีวิต / ประกันสุขภาพ', 'กองทุน RMF / ThaiESG', 'เงินบริจาค'], [t2], s0, s1, 0.6, sub=note)
    sz, my = mascot_room(bot)
    els.append(Mascot([(0, '52-compare-choices.png', False), (3.4, '53-tip.png', False)], sz, W / 2, my, s0 + 0.4, s1, bob=True))
    sfx += [s0 + 0.4, s0 + 3.8]

    # 3) pay after -> next year 9.4 - 13.2
    s0, s1 = 9.4, 13.2
    t3 = text_img([('ถ้าจ่ายหลัง 31 ธ.ค.', WHITE)], (F_HE, 92), TW, shadow=SH)
    c3 = card_with_lines([
        text_img([('ใช้ลดหย่อนปีนี้ไม่ได้', NAVY)], (F_HE, 88), TW - 80),
        text_img([('ต้องรอใช้ปีหน้าแทน', ORANGE)], (F_HE, 92), TW - 80),
    ], TW)
    (a, b), bot = layout([t3, c3], [GAP_TITLE])
    sz, my = mascot_room(bot)
    els += [El(t3, W / 2, a, s0 + 0.05, s1, 'pop'), El(c3, W / 2, b, s0 + 0.3, s1),
            Mascot([(0, '54-caution.png', False)], sz, W / 2, my, s0 + 0.2, s1, bob=True, wobble=True)]
    sfx += [s0 + 0.2]

    # 4) keep receipts 13.2 - 17.2
    s0, s1 = 13.2, 17.2
    t4 = text_img([('เก็บหลักฐานไว้ให้ครบ', WHITE)], (F_HE, 92), TW, shadow=SH)
    bot = check_card(els, sfx, ['ใบเสร็จค่าเบี้ยประกัน', 'หนังสือรับรองการซื้อกองทุน', 'ใบอนุโมทนาบัตร / e-Donation'], [t4], s0, s1, 0.6, step=0.6)
    sz, my = mascot_room(bot)
    els.append(Mascot([(0, '32-archive.png', False), (2.6, '57-recap.png', False)], sz, W / 2, my, s0 + 0.4, s1, bob=True))
    sfx += [s0 + 3.0]

    # 5) not sure -> free check 17.2 - 20.6
    s0, s1 = 17.2, 20.6
    t5 = text_img([('ไม่แน่ใจว่าใช้สิทธิ์อะไรไปแล้ว?', WHITE)], (F_HE, 80), TW, shadow=SH)
    c5 = card_with_lines([
        text_img([('ให้นูร์ช่วยเช็กค่าลดหย่อน', NAVY)], (F_XB, 66), TW - 80),
        text_img([('ฟรี!', ORANGE)], (F_HE, 150), TW - 80),
    ], TW)
    (a, b), bot = layout([t5, c5], [GAP_TITLE])
    sz, my = mascot_room(bot)
    els += [El(t5, W / 2, a, s0 + 0.05, s1, 'pop'), El(c5, W / 2, b, s0 + 0.3, s1),
            Mascot([(0, '15-puzzled.png', False), (1.5, '43-noor-tax-guide.png', False)], sz, W / 2, my, s0 + 0.1, s1)]
    sfx += [s0 + 0.1, s0 + 1.6]

    # 6) CTA 20.6 - 25.4
    s0, s1 = 20.6, 25.4
    t6 = text_img([('แอดไลน์น้องนูร์เลย', WHITE)], (F_HE, 96), TW, shadow=SH)
    qr = Image.open('/mnt/project-files/brand/line-qr/L_gainfriends_2dbarcodes_BW.png').convert('RGBA').resize((380, 380), Image.LANCZOS)
    cap = text_img([('สแกนเพื่อเพิ่มเพื่อน', GRAY)], (F_RG, 40))
    lid = text_img([('ไอดีไลน์ @486hurcg', NAVY)], (F_RG, 44))
    qcard = card_with_lines([qr, cap, lid], 520, padv=34, gap=0)
    web = card_with_lines([
        text_img([('สามารถดูรายละเอียดและทดลองคำนวณได้ที่', GRAY)], (F_RG, 40), TW - 80),
        text_img([('msukpirom.github.io/TaxMate', NAVY)], (F_XB, 52), TW - 80),
    ], TW, padv=26, gap=0)
    (a, b, d), bot = layout([t6, qcard, web], [GAP_TITLE, GAP_CARD])
    room = 1800 - (bot + 40); sz = int(min(520, room)); my = bot + 40 + room / 2
    els += [El(t6, W / 2, a, s0 + 0.05, s1 + 1, 'pop'), El(qcard, W / 2, b, s0 + 0.35, s1 + 1, 'pop'),
            El(web, W / 2, d, s0 + 1.0, s1 + 1),
            Mascot([(0, 'seq:66-idle', True), (3.0, '41-thai-wai.png', False)], sz, W / 2, my, s0 + 0.2, s1 + 1)]
    sfx += [s0 + 0.2, s0 + 0.35, s0 + 3.2]
    return els, sfx, 25.4

R.build = build2
if __name__ == '__main__':
    R.main()
