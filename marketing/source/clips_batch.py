"""Clips 4–10, spec-driven, on the clip-1 engine (render.py)."""
import sys
import render as R
from render import *
from render_clip2 import check_card, TW, SH
from render_clip3 import cta

O, N, G = ORANGE, NAVY, GRAY
def H(t, c=N, s=100): return ('H', t, c, s)       # heavy-ish heading line (Bold)
def B(t, c=N, s=64): return ('B', t, c, s)        # body line
def S(t, c=G, s=40): return ('S', t, c, s)        # small note
FONTS = {'H': F_HE, 'B': F_XB, 'S': F_RG}
def mk(line):
    k, t, c, s = line
    if isinstance(t, list):
        return text_img(t, (FONTS[k], s), TW - 80)
    return text_img([(t, c)], (FONTS[k], s), TW - 80)

def build_spec(spec):
    els, sfx = [], []
    t0 = 0.0
    for sc in spec:
        kind, dur = sc['kind'], sc['dur']
        s0, s1 = t0, t0 + dur
        title = text_img([(sc['title'], WHITE)], (F_HE, sc.get('ts', 92)), TW, shadow=SH)
        poses = sc['poses']
        if kind == 'card':
            c = card_with_lines([mk(l) for l in sc['lines']], TW, padv=sc.get('padv', 46))
            (a, b), bot = layout([title, c], [GAP_TITLE])
            els += [El(title, W / 2, a, s0 + 0.05, s1, 'pop'), El(c, W / 2, b, s0 + 0.3, s1)]
            sfx += [s0 + 0.05]
        elif kind == 'check':
            note = mk(sc['note']) if sc.get('note') else None
            bot = check_card(els, sfx, sc['items'], [title], s0, s1, 0.6, step=sc.get('step', 0.6), sub=note)
        sz, my = mascot_room(bot)
        start = s0 if poses[0][1].startswith('seq:59') else s0 + 0.15
        els.append(Mascot(poses, sz, W / 2, my, start, s1, bob=not poses[0][1].startswith('seq:59'),
                          wobble=sc.get('wobble', False)))
        sfx += [start + p[0] for p in poses[1:]]
        t0 = s1
    cta(els, sfx, t0, t0 + 4.8)
    return els, sfx, round(t0 + 4.8, 2)

PEEK = 'seq:59-peek'; THINK = '15-puzzled.png'
def hook(title, l1, l2, pose, ts=92):
    return dict(kind='card', dur=3.6, title=title, ts=ts, lines=[l1, l2], poses=[(0, PEEK, False), (1.75, pose, False)])
def helpsc(title, l1, l2, pose='43-noor-tax-guide.png', ts=86):
    return dict(kind='card', dur=3.4, title=title, ts=ts, lines=[l1, l2], poses=[(0, THINK, False), (1.4, pose, False)])

CLIPS = {
 4: ('ลดหย่อนที่มีอยู่แล้ว', [
    hook('ไม่ต้องซื้ออะไรเพิ่ม', H('ลดหย่อนที่คุณ'), H('อาจมีอยู่แล้ว!', O, 110), '67-point-up.png'),
    dict(kind='check', dur=5.6, title='เช็ก 3 อย่างนี้', items=['ประกันสังคม สูงสุด 10,500', 'ดอกเบี้ยบ้าน สูงสุด 100,000', 'เลี้ยงดูพ่อแม่ คนละ 30,000'],
         note=S('*หน่วยเป็นบาทต่อปี ตามเงื่อนไขกรมสรรพากร', s=36), poses=[(0, '03-checklist.png', False), (3.2, '53-tip.png', False)]),
    dict(kind='card', dur=4.2, title='ลดหย่อนพ่อแม่', lines=[B('พ่อแม่อายุ 60 ปีขึ้นไป', s=68), B('รายได้ไม่เกิน 30,000 บาทต่อปี', O, 60)], poses=[(0, '73-family-photo.png', False)]),
    dict(kind='card', dur=4.0, title='ดอกเบี้ยบ้าน', lines=[B('ขอหนังสือรับรองดอกเบี้ย', s=68), B('จากธนาคารที่กู้', O, 68)], poses=[(0, '72-hug-house.png', False)]),
    helpsc('ไม่แน่ใจว่าใช้ได้ไหม?', B('ให้นูร์ช่วยเช็กให้', s=72), H('ฟรี!', O, 140)),
 ]),
 5: ('นับถอยหลังลดหย่อน', [
    hook('นับถอยหลัง!', H('เหลือ 7 วัน', O, 130), B('ก่อนหมดสิทธิ์ลดหย่อนปี 69', s=62), '69-hourglass.png', ts=100),
    dict(kind='check', dur=5.4, title='ยังทัน ถ้าทำภายในปีนี้', ts=84, items=['ประกันชีวิต / ประกันสุขภาพ', 'กองทุน RMF / ThaiESG', 'บริจาคผ่าน e-Donation'],
         poses=[(0, '52-compare-choices.png', False), (3.0, '53-tip.png', False)]),
    dict(kind='card', dur=4.4, title='ระวัง!', ts=100, lines=[B('กองทุนบางแห่งปิดรับคำสั่งซื้อ', s=60), B('ก่อน 31 ธ.ค.', O, 84), S('เช็กวันตัดรอบกับ บลจ. หรือธนาคาร')], poses=[(0, '54-caution.png', False)], wobble=True),
    dict(kind='card', dur=3.8, title='ซื้อแล้วอย่าลืม', lines=[B('เก็บหลักฐานไว้', s=72), B('ใช้ตอนยื่นภาษี', O, 72)], poses=[(0, '32-archive.png', False)]),
    helpsc('ไม่แน่ใจว่าใช้สิทธิ์ไปเท่าไร?', B('ให้นูร์ช่วยเช็กให้', s=72), H('ฟรี!', O, 140), ts=78),
 ]),
 6: ('ยื่นภาษีครั้งแรก', [
    hook('ยื่นภาษีครั้งแรก', H('เตรียมแค่'), H('4 อย่าง', O, 130), '20-welcome.png'),
    dict(kind='check', dur=6.4, title='เตรียมให้พร้อม', items=['ใบ 50 ทวิ ทุกใบ', 'รายได้อื่นทั้งปี', 'หลักฐานค่าลดหย่อน', 'บัญชีเข้าระบบ e-Filing'],
         poses=[(0, '03-checklist.png', False), (3.6, '57-recap.png', False)]),
    dict(kind='card', dur=4.2, title='ยื่นได้ที่ไหน?', lines=[B('efiling.rd.go.th', O, 76), B('หรือแอป RD Smart Tax', s=64)], poses=[(0, '70-e-filing.png', False)]),
    helpsc('ขาดอะไร หรือไม่แน่ใจ?', B('ทักนูร์ได้เลย', s=80), H('ช่วยฟรี!', O, 130), '44-noor-support.png'),
 ]),
 7: ('เปิดให้ยื่นแล้ว', [
    hook('สวัสดีปีใหม่ 2570!', H('เปิดให้ยื่นภาษี'), H('แล้ววันนี้!', O, 120), '74-new-year-2570.png'),
    dict(kind='check', dur=5.2, title='ยื่นเร็ว ได้อะไร?', items=['ได้เงินคืนเร็วขึ้น', 'มีเวลาแก้ถ้ากรอกผิด', 'ไม่ต้องรีบช่วงท้าย'],
         poses=[(0, '53-tip.png', False), (3.0, '71-tax-refund.png', False)]),
    dict(kind='card', dur=4.6, title='กำหนดยื่น', lines=[B([('แบบกระดาษ ', N), ('ภายใน 31 มี.ค. 70', O)], s=60), B([('ออนไลน์ ', N), ('ปกติขยายถึงต้น เม.ย.', O)], s=60), S('*รอกรมสรรพากรประกาศวันที่แน่นอน', s=36)],
         poses=[(0, '05-calendar.png', False)]),
    helpsc('ให้นูร์สรุปรายได้ก่อนยื่น', B('ส่งเอกสารมาได้เลย', s=72), H('ฟรี!', O, 140), '30-document-received.png', ts=80),
 ]),
 8: ('ใบ50ทวิคืออะไร', [
    hook('ใบ 50 ทวิ', H('คืออะไร?'), H('ขอได้จากใคร?', O, 110), '15-puzzled.png', ts=104),
    dict(kind='card', dur=4.6, title='ใบ 50 ทวิ คือ', lines=[B('หนังสือรับรอง', s=76), B('การหักภาษี ณ ที่จ่าย', O, 76), S('หลักฐานว่าเราถูกหักภาษีไปแล้วเท่าไร')], poses=[(0, '68-withholding-certificate.png', False)]),
    dict(kind='check', dur=5.0, title='ขอได้จากใคร?', items=['บริษัทที่จ่ายเงินเดือน', 'ผู้จ้างงานฟรีแลนซ์', 'ทุกที่ที่หักภาษีเราไว้'], poses=[(0, '48-talking.png', False), (2.8, '17-answer-question.png', False)]),
    dict(kind='card', dur=4.4, title='ได้เมื่อไร?', lines=[B([('เงินเดือน: ', N), ('ภายใน 15 ก.พ.', O)], s=66), B([('งานจ้าง: ', N), ('ทุกครั้งที่จ่ายเงิน', O)], s=66)], poses=[(0, '05-calendar.png', False)]),
    helpsc('ได้ใบ 50 ทวิ หลายใบ?', B('ส่งมาให้นูร์', s=76), H('รวมให้ฟรี!', O, 130), '30-document-received.png'),
 ]),
 9: ('ไม่ได้ใบ50ทวิ', [
    hook('ยังไม่ได้ใบ 50 ทวิ?', H('ทำยังไงดี?', O, 120), S('ไม่ต้องตกใจนะคะ', s=48), '12-sad.png', ts=88),
    dict(kind='check', dur=5.4, title='ทำแบบนี้', ts=100, items=['ทวงจากผู้จ่ายเงิน', 'เก็บสลิปเงินเดือน / หลักฐานรับเงิน', 'แจ้งสรรพากรถ้าไม่ได้จริง ๆ'], poses=[(0, '53-tip.png', False), (3.0, '67-point-up.png', False)]),
    dict(kind='card', dur=4.6, title='สำหรับเงินเดือน', lines=[B('บริษัทต้องให้ภายใน 15 ก.พ.', s=64), B('ลาออกระหว่างปี', O, 64), B('ต้องได้ภายใน 1 เดือน', O, 64)], poses=[(0, '68-withholding-certificate.png', False)]),
    helpsc('ไม่แน่ใจตัวเลข?', B('ให้นูร์ช่วยเช็กให้', s=72), H('ฟรี!', O, 140)),
 ]),
 10: ('ฟรีแลนซ์ยื่นภาษี', [
    hook('ฟรีแลนซ์', H('ยื่นภาษี'), H('ยังไง?', O, 130), '75-freelance.png', ts=104),
    dict(kind='check', dur=5.2, title='ขั้นตอนง่าย ๆ', items=['รวมรายได้ทั้งปี', 'รวบรวมใบ 50 ทวิ', 'ยื่นแบบ ภ.ง.ด.90'], poses=[(0, '03-checklist.png', False), (3.0, '57-recap.png', False)]),
    dict(kind='card', dur=4.8, title='หักค่าใช้จ่ายแบบเหมา', ts=86, lines=[B('งานจ้างทั่วไป 40(2)', s=66), B('หักได้ 50% ไม่เกิน 100,000', O, 64), S('*รวมกับเงินเดือนแล้วไม่เกิน 100,000 บาท', s=36)], poses=[(0, '26-calculating.png', False)]),
    dict(kind='card', dur=4.4, title='ภาษีที่ถูกหัก 3%', lines=[B('เป็นภาษีจ่ายล่วงหน้า', s=70), B('หักไว้เกิน ขอคืนได้', O, 72)], poses=[(0, '71-tax-refund.png', False)]),
    helpsc('รับงานหลายที่ รวมยอดไม่ถูก?', B('ส่งรายการมาให้นูร์', s=72), H('รวมให้ฟรี!', O, 130), '30-document-received.png', ts=76),
 ]),
}

if __name__ == '__main__':
    n = int(sys.argv[1])
    name, spec = CLIPS[n]
    R.build = lambda: build_spec(spec)
    sys.argv = [sys.argv[0]] + sys.argv[2:]
    R.main()
