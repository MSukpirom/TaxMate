"""Clip 3: รายได้เสริมต้องยื่นภาษีไหม? — reuses the clip-1 engine."""
import render as R
from render import *
from render_clip2 import check_card, TW, SH

def cta(els, sfx, s0, s1):
    t6 = text_img([('แอดไลน์น้องนูร์เลย', WHITE)], (F_HE, 96), TW, shadow=SH)
    qr = Image.open('/mnt/project-files/brand/line-qr/L_gainfriends_2dbarcodes_BW.png').convert('RGBA').resize((380, 380), Image.LANCZOS)
    qcard = card_with_lines([qr, text_img([('สแกนเพื่อเพิ่มเพื่อน', GRAY)], (F_RG, 40)),
                             text_img([('ไอดีไลน์ @486hurcg', NAVY)], (F_RG, 44))], 520, padv=34, gap=0)
    web = card_with_lines([
        text_img([('สามารถดูรายละเอียดและทดลองคำนวณได้ที่', GRAY)], (F_RG, 40), TW - 80),
        text_img([('msukpirom.github.io/TaxMate', NAVY)], (F_XB, 52), TW - 80)], TW, padv=26, gap=0)
    (a, b, d), bot = layout([t6, qcard, web], [GAP_TITLE, GAP_CARD])
    room = 1800 - (bot + 40); sz = int(min(520, room)); my = bot + 40 + room / 2
    els += [El(t6, W / 2, a, s0 + 0.05, s1 + 1, 'pop'), El(qcard, W / 2, b, s0 + 0.35, s1 + 1, 'pop'),
            El(web, W / 2, d, s0 + 1.0, s1 + 1),
            Mascot([(0, 'seq:66-idle', True), (3.0, '41-thai-wai.png', False)], sz, W / 2, my, s0 + 0.2, s1 + 1)]
    sfx += [s0 + 0.2, s0 + 0.35, s0 + 3.2]

def title_card(els, sfx, s0, s1, title, lines, poses, title_size=92, wobble=False, padv=46):
    t = text_img([(title, WHITE)], (F_HE, title_size), TW, shadow=SH)
    c = card_with_lines(lines, TW, padv=padv)
    (a, b), bot = layout([t, c], [GAP_TITLE])
    sz, my = mascot_room(bot)
    els += [El(t, W / 2, a, s0 + 0.05, s1, 'pop'), El(c, W / 2, b, s0 + 0.3, s1),
            Mascot(poses, sz, W / 2, my, s0 + 0.15, s1, bob=True, wobble=wobble)]
    sfx += [s0 + 0.15] + [s0 + 0.15 + p[0] for p in poses[1:]]

def build3():
    els, sfx = [], []
    # 1 hook
    t = text_img([('ทำงานประจำ + รายได้เสริม', WHITE)], (F_HE, 84), TW, shadow=SH)
    c = card_with_lines([text_img([('ต้องยื่นภาษี', NAVY)], (F_HE, 104), TW - 80),
                         text_img([('เพิ่มไหม?', ORANGE)], (F_HE, 120), TW - 80)], TW)
    (a, b), bot = layout([t, c], [GAP_TITLE]); sz, my = mascot_room(bot)
    els += [El(t, W / 2, a, 0.05, 3.6, 'pop'), El(c, W / 2, b, 0.35, 3.6),
            Mascot([(0, 'seq:59-peek', False), (1.75, '16-ask-question.png', False)], sz, W / 2, my, 0.0, 3.6)]
    sfx += [0.05, 0.35, 1.75]
    # 2 answer
    title_card(els, sfx, 3.6, 8.2, 'คำตอบคือ...', [
        text_img([('ต้องรวมยื่นด้วยค่ะ', ORANGE)], (F_HE, 104), TW - 80),
        text_img([('ถึงบริษัทจะหักภาษีเงินเดือนไปแล้วก็ตาม', GRAY)], (F_RG, 44), TW - 80)],
        [(0, '55-correct-or-incorrect.png', False), (2.2, '17-answer-question.png', False)])
    # 3 which income
    t3 = text_img([('รายได้เสริมที่ต้องรวมยื่น', WHITE)], (F_HE, 88), TW, shadow=SH)
    bot = check_card(els, sfx, ['รับจ็อบ / ฟรีแลนซ์', 'ขายของออนไลน์', 'ค่าคอม / Affiliate'], [t3], 8.2, 13.2, 0.6)
    sz, my = mascot_room(bot)
    els.append(Mascot([(0, '18-explain-work.png', False), (3.0, '57-recap.png', False)], sz, W / 2, my, 8.6, 13.2, bob=True))
    sfx += [8.6, 11.6]
    # 4 one form
    title_card(els, sfx, 13.2, 17.2, 'ยื่นรวมในแบบเดียว', [
        text_img([('ภ.ง.ด.90', ORANGE)], (F_HE, 140), TW - 80),
        text_img([('รวมเงินเดือนกับรายได้เสริมทั้งปี', NAVY)], (F_XB, 56), TW - 80)],
        [(0, '19-talk-tax.png', False)])
    # 5 help
    title_card(els, sfx, 17.2, 20.6, 'รวมยอดเองไม่ถูก?', [
        text_img([('ส่งรายการรายได้มา', NAVY)], (F_XB, 72), TW - 80),
        text_img([('นูร์รวมให้ฟรี!', ORANGE)], (F_HE, 130), TW - 80)],
        [(0, '15-puzzled.png', False), (1.4, '30-document-received.png', False)])
    # 6 CTA
    cta(els, sfx, 20.6, 25.4)
    return els, sfx, 25.4

R.build = build3
if __name__ == '__main__':
    R.main()
