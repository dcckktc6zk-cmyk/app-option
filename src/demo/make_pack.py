"""시연 자료 zip 만들기: out/의 엑셀·사진·백업 + shots/의 화면 미리보기 + 대본(있으면)
화면 미리보기는 walk.js, walk_m.js를 먼저 돌려야 생김 (없으면 빼고 만듦)"""
import os, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(HERE, 'out'); S = os.path.join(HERE, 'shots')
items = []
for f in sorted(os.listdir(O)):
    p = os.path.join(O, f)
    if f.endswith('_261020.xlsx'): items.append((p, '1차 자료 (10월 20일)/' + f))
    elif f.endswith('_261120.xlsx'): items.append((p, '2차 자료 (11월 20일)/' + f))
    elif f.startswith('시연_') and f.endswith('.json'): items.append((p, '비상용 백업/' + f))
for f in sorted(os.listdir(os.path.join(O, 'img'))): items.append((os.path.join(O, 'img', f), '옵션 사진 (예시)/' + f))
items.append((os.path.join(O, 'site_photo.jpg'), '현장 사진 (예시)/현장사진_시스템에어컨배관.jpg'))
SHOTS = [('d0_welcome', 'PC_0_첫화면'), ('d1_import', 'PC_1_두파일_가져오기'), ('d2_overview', 'PC_1b_현황'), ('d3_unit', 'PC_2_세대보기_102-1201'),
         ('d5_overview_rules', 'PC_3_연계규칙_위반세대'), ('d7_work', 'PC_4_시공체크_101동15층'), ('d8_diff', 'PC_5_2차_대조결과'),
         ('d10_redo', 'PC_5b_재시공_자동표시'), ('d9_history', 'PC_6_변경이력_활용실적'), ('m0_iphone_welcome', '폰_첫화면_예시버튼'),
         ('m3_iphone_unit', '폰_세대보기'), ('m4_iphone_diff', '폰_2차_대조결과')]
for a, b in SHOTS:
    p = os.path.join(S, a + '.png')
    if os.path.exists(p): items.append((p, '화면 미리보기/' + b + '.png'))
SCRIPT = os.path.join(HERE, '시연_순서와_예상질문.txt')   # 시연 대본은 공개 저장소에 두지 않는다. 사용자가 가진 사본을 여기에 두면 함께 묶는다
if os.path.exists(SCRIPT): items.append((SCRIPT, '시연_순서와_예상질문.txt'))
out = os.path.join(HERE, '옵션관리_시연자료.zip')
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p, arc in items: z.write(p, arc)
print(out, len(items), '개 파일')
