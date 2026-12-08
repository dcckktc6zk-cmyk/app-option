"""옵션 선택지 예시 이미지 (직접 그린 단순 일러스트, '예시 이미지' 표기)"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import random, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out', 'img'); os.makedirs(OUT, exist_ok=True)
FB = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'; FR = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
def font(p, s): return ImageFont.truetype(p, s, index=1)   # index 1 = KR
W, H = 1200, 900
def vgrad(d, box, c1, c2):
    x0, y0, x1, y1 = box
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0 - 1); d.line([(x0, y), (x1, y)], fill=tuple(round(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)))
def floor_wood(im, y0, tone=(176, 132, 92)):
    d = ImageDraw.Draw(im); rng = random.Random(3)
    vgrad(d, (0, y0, W, H), tuple(min(255, c + 18) for c in tone), tuple(max(0, c - 22) for c in tone))
    for x in range(-40, W, 150):
        d.line([(x, y0), (x - 60, H)], fill=tuple(max(0, c - 40) for c in tone), width=2)
    for _ in range(140):
        x = rng.randint(0, W); y = rng.randint(y0, H); d.line([(x, y), (x + rng.randint(30, 90), y + rng.randint(-2, 2))], fill=tuple(max(0, c - rng.randint(8, 26)) for c in tone), width=1)
def caption(im, title, sub):
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle([0, H - 96, W, H], fill=(18, 45, 67, 235))
    d.text((40, H - 82), title, font=font(FB, 38), fill=(255, 255, 255))
    d.text((40, H - 36), sub, font=font(FR, 22), fill=(190, 220, 236))
    tag = '예시 이미지 · 시연용'; f = font(FB, 22); tw = d.textlength(tag, font=f)
    d.rounded_rectangle([W - tw - 64, 24, W - 24, 70], radius=10, fill=(255, 255, 255, 225)); d.text((W - tw - 44, 32), tag, font=f, fill=(18, 45, 67))
def wall(im, y1, c=(236, 232, 224)):
    d = ImageDraw.Draw(im); vgrad(d, (0, 0, W, y1), tuple(min(255, x + 8) for x in c), tuple(max(0, x - 10) for x in c))
def shadow(im, box, r=18, off=(10, 14), a=90):
    sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).rectangle([box[0] + off[0], box[1] + off[1], box[2] + off[0], box[3] + off[1]], fill=a)
    sh = sh.filter(ImageFilter.GaussianBlur(r)); black = Image.new('RGB', im.size, (30, 26, 22)); im.paste(black, (0, 0), sh)
def save(im, name): im.convert('RGB').save(os.path.join(OUT, name), quality=86, optimize=True); print(name, os.path.getsize(os.path.join(OUT, name)))

# 1·2. 현관중문
def door_base():
    im = Image.new('RGB', (W, H)); wall(im, 640, (238, 235, 229)); floor_wood(im, 640, (164, 124, 88)); d = ImageDraw.Draw(im)
    d.rectangle([0, 632, W, 648], fill=(250, 250, 248)); return im, d
def glass(d, box, frame=(40, 44, 50), tint=(196, 222, 232)):
    x0, y0, x1, y1 = box; d.rectangle(box, fill=frame)
    d.rectangle([x0 + 14, y0 + 14, x1 - 14, y1 - 14], fill=tint)
    d.polygon([(x0 + 26, y0 + 30), (x0 + 70, y0 + 30), (x0 + 26, y0 + 160)], fill=(226, 242, 248))
    d.line([(x0 + 14, (y0 + y1) // 2), (x1 - 14, (y0 + y1) // 2)], fill=frame, width=6)
im, d = door_base(); shadow(im, (300, 120, 900, 640), a=60)
d = ImageDraw.Draw(im); d.rectangle([290, 110, 910, 640], fill=(52, 56, 62))
for i, x in enumerate((310, 500, 690)): glass(d, (x, 130, x + 210, 640))
for y in (300, 330): d.line([(560, y), (640, y)], fill=(18, 45, 67), width=5)
d.polygon([(640, 290), (668, 315), (640, 340)], fill=(18, 45, 67))
caption(im, '현관중문 · 3연동 슬라이딩', '유리 3장이 함께 열리는 미닫이형 · 통로 폭을 넓게 씀'); save(im, '현관중문_3연동슬라이딩.jpg')
im, d = door_base(); shadow(im, (400, 120, 800, 640), a=60)
d = ImageDraw.Draw(im); d.rectangle([390, 110, 810, 640], fill=(52, 56, 62)); glass(d, (410, 130, 790, 640))
d.ellipse([748, 380, 772, 404], fill=(200, 170, 90))
for a in range(0, 90, 6):
    r = 360; x = 410 + r * math.cos(math.radians(a)); y = 650 + r * math.sin(math.radians(a)) * 0.35
    d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(18, 45, 67))
caption(im, '현관중문 · 스윙도어', '여닫이형 1짝 문 · 단열·소음 차단에 유리'); save(im, '현관중문_스윙도어.jpg')

# 3·4·5. 거실 아트월
def living(wall_fn, title, sub, name):
    im = Image.new('RGB', (W, H)); wall(im, 660, (240, 238, 233)); floor_wood(im, 660, (186, 150, 112))
    d = ImageDraw.Draw(im); box = (200, 90, 1000, 640); wall_fn(im, box)
    d = ImageDraw.Draw(im); shadow(im, (400, 230, 800, 455), r=12, off=(0, 10), a=110)
    d = ImageDraw.Draw(im); d.rounded_rectangle([400, 230, 800, 455], radius=6, fill=(22, 24, 28)); d.rectangle([410, 240, 790, 445], fill=(38, 52, 66))
    vgrad(d, (410, 240, 790, 445), (44, 70, 92), (22, 30, 40))
    d.rectangle([300, 560, 900, 610], fill=(246, 244, 240)); d.rectangle([300, 606, 900, 616], fill=(200, 196, 190))
    d.rectangle([0, 648, W, 664], fill=(250, 250, 248))
    caption(im, title, sub); save(im, name)
def plain(im, box):
    d = ImageDraw.Draw(im); vgrad(d, box, (232, 229, 222), (222, 218, 210))
def marble(im, box):
    x0, y0, x1, y1 = box; m = Image.new('RGB', (x1 - x0, y1 - y0)); d = ImageDraw.Draw(m); vgrad(d, (0, 0, *m.size), (246, 245, 242), (236, 234, 230))
    rng = random.Random(7)
    for _ in range(16):                       # 부드럽게 휘는 결: 방향을 조금씩만 바꾸며 이어 그림
        x, y = rng.randint(-120, m.size[0]), rng.randint(-60, m.size[1]); ang = rng.uniform(-0.5, 0.7); pts = []
        for i in range(90): ang += rng.uniform(-0.12, 0.12); x += 9 * math.cos(ang); y += 9 * math.sin(ang); pts.append((x, y))
        g = rng.randint(168, 205); d.line(pts, fill=(g, g, g - 2), width=rng.choice((1, 2, 2, 3, 4)), joint='curve')
    m = m.filter(ImageFilter.GaussianBlur(1.6)); im.paste(m, (x0, y0)); d2 = ImageDraw.Draw(im)
    for x in range(x0, x1, 200): d2.line([(x, y0), (x, y1)], fill=(214, 212, 208), width=2)
    d2.line([(x0, (y0 + y1) // 2), (x1, (y0 + y1) // 2)], fill=(214, 212, 208), width=2)
def porcelain(im, box):
    x0, y0, x1, y1 = box; m = Image.new('RGB', (x1 - x0, y1 - y0)); d = ImageDraw.Draw(m); vgrad(d, (0, 0, *m.size), (190, 184, 176), (172, 166, 158))
    rng = random.Random(11)
    for _ in range(9000): x, y = rng.randrange(m.size[0]), rng.randrange(m.size[1]); c = rng.randint(150, 205); d.point((x, y), fill=(c, c - 4, c - 8))
    m = m.filter(ImageFilter.GaussianBlur(1.2)); im.paste(m, (x0, y0)); d2 = ImageDraw.Draw(im)
    for x in range(x0, x1 + 1, 400): d2.line([(x, y0), (x, y1)], fill=(140, 134, 126), width=3)
    for y in range(y0, y1, 275): d2.line([(x0, y), (x1, y)], fill=(140, 134, 126), width=3)
living(plain, '거실 아트월 · 기본', '기본 도배 마감', '거실아트월_기본.jpg')
living(marble, '거실 아트월 · 대리석', '천연석 느낌의 판재 · 줄눈 최소화', '거실아트월_대리석.jpg')
living(porcelain, '거실 아트월 · 세라믹 포세린', '대형 포세린 타일 (600×1200) · 오염에 강함', '거실아트월_세라믹포세린.jpg')

# 6·7. 냉장고장
def kitchen(panels, title, sub, name):
    im = Image.new('RGB', (W, H)); wall(im, 680, (242, 240, 236)); floor_wood(im, 680, (196, 168, 132)); d = ImageDraw.Draw(im)
    shadow(im, (240, 90, 960, 680), a=70); d = ImageDraw.Draw(im)
    d.rectangle([240, 90, 960, 680], fill=(250, 249, 246)); d.rectangle([240, 90, 960, 104], fill=(230, 228, 224))
    for i, (box, col) in enumerate(panels):
        d.rectangle(box, fill=col); x0, y0, x1, y1 = box; d.rectangle([x0, y0, x1, y1], outline=(210, 206, 200), width=2)
        hx = x1 - 22 if i % 2 == 0 else x0 + 16; d.rounded_rectangle([hx, y0 + 40, hx + 6, y0 + 200], radius=3, fill=(160, 156, 150))
    d.rectangle([0, 672, W, 688], fill=(250, 250, 248)); caption(im, title, sub); save(im, name)
kitchen([((260, 112, 420, 664), (238, 230, 214)), ((430, 112, 770, 380), (214, 214, 212)), ((430, 390, 770, 664), (214, 214, 212)), ((780, 112, 940, 664), (238, 230, 214))],
        '냉장고장 · 기본형', '냉장고 자리 + 양옆 수납장 (냉장고는 별도 구매)', '냉장고장_기본형.jpg')
kitchen([((260, 112, 420, 664), (232, 222, 204)), ((430, 112, 600, 664), (206, 222, 212)), ((604, 112, 770, 664), (226, 196, 178)), ((780, 112, 940, 664), (232, 222, 204))],
        '냉장고장 · 오브제형', '빌트인 냉장고 패널을 벽장과 한 면으로 맞춤', '냉장고장_오브제형.jpg')
for f in sorted(os.listdir(OUT)): print('  ', f)

# 8. 시공 체크에 붙일 '현장 사진' 예시 (천장 시스템에어컨 배관)
im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im); vgrad(d, (0, 0, W, H), (206, 204, 198), (176, 172, 164))
rng = random.Random(5)
for _ in range(5000): x, y = rng.randrange(W), rng.randrange(H); c = rng.randint(160, 214); d.point((x, y), fill=(c, c - 2, c - 6))
for x in range(0, W, 300): d.line([(x, 0), (x, H)], fill=(150, 148, 142), width=3)
for y in range(0, H, 300): d.line([(0, y), (W, y)], fill=(150, 148, 142), width=3)
shadow(im, (430, 300, 770, 520), r=10, off=(6, 8), a=100); d = ImageDraw.Draw(im)
d.rectangle([430, 300, 770, 520], fill=(236, 238, 240)); d.rectangle([470, 340, 730, 480], fill=(214, 218, 222))
for i in range(6): d.line([(480, 352 + i * 22), (720, 352 + i * 22)], fill=(190, 196, 202), width=3)
for dy, col in ((0, (196, 120, 60)), (18, (60, 90, 160))):
    d.line([(770, 380 + dy), (900, 380 + dy), (900, 120 + dy), (W, 120 + dy)], fill=col, width=12, joint='curve')
d.line([(430, 470), (300, 470), (300, 820)], fill=(240, 240, 240), width=10)
caption(im, '현장 사진 예시 · 시스템에어컨 배관', '천장 매립형 실내기 · 냉매·배수 배관 연결 확인'); im.convert('RGB').save(os.path.join(HERE, 'out', 'site_photo.jpg'), quality=84, optimize=True); print('site_photo.jpg')
