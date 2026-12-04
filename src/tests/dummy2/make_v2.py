import openpyxl, random, json, csv, datetime, collections
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
OUT = '.'
SUR = list('김이박최정강조윤장임한오서신권황안송류전홍고문양손배백허유남심노하곽성차주우구민진나')
GIV = ['민준','서연','도윤','하은','시우','지우','예준','수아','주원','지민','하준','서윤','지호','채원','건우','다은','우진','유나','현우','소율','선우','예린','연우','지안','은우','하린','정우','수빈','승현','가은','태윤','나연','민재','윤서','준서','서아','동현','지유','재원','예나']
thin = Side(style='thin', color='FFB8C2D0'); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
HEAD = PatternFill('solid', fgColor='FFDDE7F0'); CEN = Alignment(horizontal='center', vertical='center', wrap_text=True)
def nm(rng): return rng.choice(SUR) + rng.choice(GIV)
def dt(rng, y, m1, m2, sep='-'): return datetime.date(y, rng.randint(m1, m2), rng.randint(1, 28)).strftime(f'%Y{sep}%m{sep}%d')
def choose(rng, pairs):
    r = rng.random() * sum(w for _, w in pairs)
    for v, w in pairs:
        r -= w
        if r <= 0: return v
    return pairs[-1][0]
def sheet_head(ws, title, sub, head, row=4):
    ws['A1'] = title; ws['A1'].font = Font(bold=True, size=14)
    ws['A2'] = sub; ws['A2'].font = Font(size=9, color='FF666666')
    for i, h in enumerate(head, 1):
        c = ws.cell(row, i, h); c.font = Font(bold=True); c.fill = HEAD; c.alignment = CEN; c.border = BOX
def put(ws, r, vals, center_upto=99):
    for i, v in enumerate(vals, 1):
        c = ws.cell(r, i, v if v != '' else None); c.border = BOX; c.alignment = Alignment(horizontal='center' if i <= center_upto else 'left', vertical='center')
X = {}

# ─── 테스트5: 세로형(한 줄에 옵션 하나) · 주상복합 · 펜트하우스 ───
rng = random.Random(505)
wb = openpyxl.Workbook(); ws = wb.active; ws.title = '옵션계약상세'
head = ['동', '호', '주택형', '계약자', '옵션구분', '선택품목', '수량', '금액(원)', '계약일자']
sheet_head(ws, '테스트 단지 D (주상복합) 유상옵션 계약 상세내역', '한 줄에 선택품목 하나 · 같은 세대가 여러 줄 · 테스트용 가짜 자료', head)
PRICE = {'확장': 18500000, '비확장': 0, '원목마루': 6200000, '포세린타일': 7400000, '빌트인 냉장고': 4300000, '식기세척기': 1350000, '광파오븐': 980000, '와인셀러': 1650000, '시스템에어컨': 1450000, '테라스 조경': 9800000}
TYP5 = {1: '102A', 2: '84C', 3: '84D', 4: '102B'}
r = 5; units5 = []; viol5 = []
for dong in ('101', '102'):
    for fl in range(5, 25):
        for ln in (1, 2, 3, 4):
            t = '159P' if (fl == 24 and ln in (1, 4)) else TYP5[ln]
            ho = f'{fl}{ln:02d}'; who = nm(rng); cd = dt(rng, 2025, 4, 8, '.')
            items = []
            bal = choose(rng, [('확장', 90), ('비확장', 10)]); items.append(('발코니', bal, 1))
            if rng.random() < 0.42: items.append(('바닥재', choose(rng, [('원목마루', 55), ('포세린타일', 45)]), 1))
            for a, p in (('빌트인 냉장고', .30), ('식기세척기', .42), ('광파오븐', .25), ('와인셀러', .12)):
                if rng.random() < p: items.append(('주방가전', a, 1))
            aircon = bal == '확장' and rng.random() < 0.62
            if aircon: items.append(('시스템에어컨', '시스템에어컨', rng.choice([2, 3, 3, 4, 4, 5])))
            if t == '159P' and rng.random() < 0.8: items.append(('펜트하우스 전용', '테라스 조경', 1))
            units5.append(dict(key=f'{dong}-{ho}', t=t, items=items))
            for cat, it, q in items:
                put(ws, r, [int(dong), int(ho), t, who, cat, it, q, PRICE[it] * q, cd]); r += 1
# 연계 규칙 위반 2세대: 비확장인데 시스템에어컨 선택 (일부러 넣음)
cands = [u for u in units5 if any(i[1] == '비확장' for i in u['items']) and not any(i[0] == '시스템에어컨' for i in u['items'])][:2]
for u in cands:
    u['items'].append(('시스템에어컨', '시스템에어컨', 2)); viol5.append(u['key'])
    d, h = u['key'].split('-'); src = next(rr for rr in range(5, r) if str(ws.cell(rr, 1).value) == d and str(ws.cell(rr, 2).value) == h)
    put(ws, r, [int(d), int(h), u['t'], ws.cell(src, 4).value, '시스템에어컨', '시스템에어컨', 2, PRICE['시스템에어컨'] * 2, ws.cell(src, 9).value]); r += 1
for i, w in enumerate([7, 7, 9, 10, 14, 16, 7, 13, 12], 1): ws.column_dimensions[L(i)].width = w
ws.freeze_panes = 'A5'; ws.auto_filter.ref = f'A4:I{r - 1}'
wb.save(f'{OUT}/테스트5_세로형_옵션상세.xlsx')
cnt = collections.Counter()
for u in units5:
    for cat, it, q in u['items']: cnt[(cat, it if cat != '시스템에어컨' else f'{it} ×{q}')] += 1
X['테스트5'] = {'세대': len(units5), '행': r - 5, '선택 집계': {f'{k[0]} · {k[1]}': v for k, v in sorted(cnt.items())}, '규칙위반': viol5,
              '바닥재 없음': sum(1 for u in units5 if not any(i[0] == '바닥재' for i in u['items'])), '에어컨 없음': sum(1 for u in units5 if not any(i[0] == '시스템에어컨' for i in u['items'])),
              '테라스 없음': sum(1 for u in units5 if not any(i[0] == '펜트하우스 전용' for i in u['items'])), '159P': sum(1 for u in units5 if u['t'] == '159P')}

# ─── 테스트6: 수량(숫자) 옵션 · 영문 동(A동) · 금액 합계 · 타운하우스 ───
rng = random.Random(606)
wb = openpyxl.Workbook(); ws = wb.active; ws.title = '분양옵션 현황'
head = ['동', '호', '타입', '계약자', '세대내 엘리베이터', '시스템에어컨(대)', '추가 콘센트(개)', '다락방 마감', '옵션금액(원)', '비고']
sheet_head(ws, '테스트 단지 E (타운하우스) 분양옵션 현황', '숫자 칸 = 수량 · 엘리베이터는 복층(T1)만, 다락방은 3층만 해당 · 테스트용 가짜 자료', head)
TYP6 = {1: 'T1(복층)', 2: 'T1(복층)', 3: 'T2', 4: 'T2', 5: 'T3(테라스)', 6: 'T3(테라스)'}
NOTE6 = ['엘리베이터 위치 변경 요청', '콘센트 위치 현장 협의', '잔금 일정 조정', '']
r = 5; units6 = []
for dong in ('A동', 'B동', 'C동'):
    for fl in (1, 2, 3):
        for ln in range(1, 7):
            t = TYP6[ln]
            ev = choose(rng, [('설치', 55), ('미설치', 45)]) if t.startswith('T1') else ''
            ac = choose(rng, [(0, 15), (1, 10), (2, 25), (3, 25), (4, 15), (5, 10)])
            ou = choose(rng, [(0, 35), (1, 10), (2, 20), (3, 12), (4, 10), (6, 8), (8, 5)])
            at = choose(rng, [('기본', 50), ('원목', 30), ('히노키', 20)]) if fl == 3 else ''
            amt = (32000000 if ev == '설치' else 0) + ac * 1450000 + ou * 85000 + {'원목': 4800000, '히노키': 7900000}.get(at, 0)
            row = [dong, f'{fl}{ln:02d}', t, nm(rng), ev, ac, ou, at, amt, rng.choice(NOTE6) if rng.random() < 0.12 else '']
            put(ws, r, row, 9); units6.append(dict(zip(head, row))); r += 1
for i, w in enumerate([7, 7, 12, 10, 14, 13, 13, 12, 14, 22], 1): ws.column_dimensions[L(i)].width = w
for rr in range(5, r): ws.cell(rr, 9).number_format = '#,##0'
ws.freeze_panes = 'A5'
wb.save(f'{OUT}/테스트6_수량금액형.xlsx')
X['테스트6'] = {'세대': len(units6), '옵션': {k: dict(sorted(collections.Counter(u[k] for u in units6 if u[k] != '').items(), key=lambda kv: str(kv[0]))) for k in head[4:8]}, '해당없음': {'세대내 엘리베이터': sum(1 for u in units6 if u['세대내 엘리베이터'] == ''), '다락방 마감': sum(1 for u in units6 if u['다락방 마감'] == '')}}

# ─── 테스트7: 호실만 있는 오피스텔 · 한 칸에 여러 선택 · 패키지 연계 ───
rng = random.Random(707)
wb = openpyxl.Workbook(); ws = wb.active; ws.title = '호실별 옵션'
head = ['호실', '타입', '계약자', '가구·가전 패키지', '개별 선택품목', '붙박이장', '인덕션', '비고']
sheet_head(ws, '테스트 단지 F (오피스텔) 호실별 옵션 선택', '동 구분 없음(1개 동) · 개별 선택품목은 한 칸에 여러 개 · 프리미엄 패키지는 붙박이장·인덕션 포함 · 테스트용 가짜 자료', head)
ITEMS7 = [('전동커튼', .30), ('비데', .45), ('음식물처리기', .25), ('현관 중문', .20), ('무드조명', .15)]
TYP7 = {1: 'OT-26', 2: 'OT-26', 3: 'OT-33', 4: 'OT-33', 5: 'OT-26', 6: 'OT-26', 7: 'OT-42', 8: 'OT-42'}
r = 5; units7 = []; viol7 = []
for fl in range(3, 18):
    for ln in range(1, 9):
        t = TYP7[ln]
        pk = choose(rng, [('미선택', 35), ('스탠다드', 40), ('프리미엄', 25)])
        picks = [a for a, p in ITEMS7 if rng.random() < p]
        if pk == '프리미엄': bi, ind = '패키지 포함', '패키지 포함'
        else: bi = choose(rng, [('미설치', 55), ('설치', 45)]); ind = choose(rng, [('기본(하이라이트)', 50), ('인덕션', 50)])
        row = [f'{fl}{ln:02d}호', t, nm(rng), pk, ', '.join(picks), bi, ind, '']
        units7.append(dict(zip(head, row))); put(ws, r, row, 4); r += 1
# 연계 위반 2호실: 프리미엄인데 붙박이장을 따로 '설치'로 적음 (중복 청구 의심)
for u in [u for u in units7 if u['가구·가전 패키지'] == '프리미엄'][3:5]:
    u['붙박이장'] = '설치'; u['비고'] = '패키지와 중복 확인 필요'; viol7.append(u['호실'])
    rr = next(x for x in range(5, r) if ws.cell(x, 1).value == u['호실']); ws.cell(rr, 6).value = '설치'; ws.cell(rr, 8).value = u['비고']
for i, w in enumerate([9, 8, 10, 15, 34, 12, 16, 22], 1): ws.column_dimensions[L(i)].width = w
ws.freeze_panes = 'A5'
wb.save(f'{OUT}/테스트7_다중선택_패키지형.xlsx')
X['테스트7'] = {'세대': len(units7), '패키지': dict(collections.Counter(u['가구·가전 패키지'] for u in units7)), '개별 선택품목': {a: sum(1 for u in units7 if a in u['개별 선택품목'].split(', ')) for a, _ in ITEMS7},
              '붙박이장': dict(collections.Counter(u['붙박이장'] for u in units7)), '인덕션': dict(collections.Counter(u['인덕션'] for u in units7)), '규칙위반': viol7, '선택품목 없음': sum(1 for u in units7 if not u['개별 선택품목'])}

# ─── 테스트8: 옵션코드 한 칸 + 별도 코드표 시트 · 재건축 · 평형 ───
rng = random.Random(808)
wb = openpyxl.Workbook(); ws = wb.active; ws.title = '세대별 옵션'
CODES = [('KT-01', '주방', '기본 상판', 0), ('KT-02', '주방', '세라믹 상판', 2900000), ('KT-03', '주방', '아일랜드 식탁 확장', 4100000),
         ('BT-01', '욕실', '욕조→샤워부스 변경', 1200000), ('BT-02', '욕실', '비데 일체형 양변기', 890000),
         ('LT-01', '조명', '거실 우물천장 간접조명', 760000), ('LT-02', '조명', '침실 다운라이트', 540000), ('LT-03', '조명', '스마트 조명 제어', 1300000),
         ('FL-01', '바닥', '강마루', 0), ('FL-02', '바닥', '거실 포세린 타일', 3600000)]
head = ['동', '호', '평형', '계약자', '선택옵션코드', '옵션계약일']
sheet_head(ws, '테스트 단지 G (재건축) 세대별 선택 옵션', '옵션은 코드로 기재 · 코드 뜻은 "옵션코드표" 시트 참고 · 테스트용 가짜 자료', head)
TYP8 = {1: '33평형', 2: '25평형', 3: '42평형'}
r = 5; units8 = []
for dong in (701, 702, 703):
    for fl in range(1, 13):
        for ln in (1, 2, 3):
            t = TYP8[ln]; codes = []
            codes.append(choose(rng, [('KT-01', 45), ('KT-02', 35), ('KT-03', 20)]) if t != '25평형' else choose(rng, [('KT-01', 60), ('KT-02', 40)]))
            for c, p in (('BT-01', .35), ('BT-02', .40)):
                if rng.random() < p: codes.append(c)
            for c, p in (('LT-01', .30), ('LT-02', .25), ('LT-03', .18)):
                if rng.random() < p: codes.append(c)
            codes.append(choose(rng, [('FL-01', 65), ('FL-02', 35)]))
            row = [dong, fl * 100 + ln, t, nm(rng), ', '.join(codes), dt(rng, 2025, 9, 11)]
            put(ws, r, row, 4); units8.append(dict(zip(head, row))); r += 1
for i, w in enumerate([7, 7, 9, 10, 38, 12], 1): ws.column_dimensions[L(i)].width = w
ws.freeze_panes = 'A5'
lg = wb.create_sheet('옵션코드표')
lg['A1'] = '옵션코드표'; lg['A1'].font = Font(bold=True, size=13)
for i, h in enumerate(['코드', '구분', '옵션명', '금액(원)'], 1):
    c = lg.cell(3, i, h); c.font = Font(bold=True); c.fill = HEAD; c.border = BOX; c.alignment = CEN
for j, (code, cat, name, price) in enumerate(CODES):
    for i, v in enumerate([code, cat, name, price], 1): c = lg.cell(4 + j, i, v); c.border = BOX
for i, w in enumerate([9, 8, 24, 12], 1): lg.column_dimensions[L(i)].width = w
wb.save(f'{OUT}/테스트8_옵션코드형.xlsx')
cc = collections.Counter(c for u in units8 for c in u['선택옵션코드'].split(', '))
X['테스트8'] = {'세대': len(units8), '코드별 세대 수': {f'{code} {name}': cc[code] for code, cat, name, price in CODES}}

# ─── 테스트9: CSV (엑셀에서 저장한 한글 CSV, CP949) ───
rng = random.Random(909)
head = ['동', '호', '주택형', '계약자', '스마트 도어락', '거실 아트월', '욕실 천장', '주방 후드']
rows9 = []
for dong in ('1동', '2동'):
    for fl in range(1, 16):
        for ln in (1, 2, 3):
            t = {1: '39A', 2: '49B', 3: '59C'}[ln]
            rows9.append([dong, f'{fl}{ln:02d}', t, nm(rng), choose(rng, [('미설치', 40), ('지문인식', 35), ('안면인식', 25)]), choose(rng, [('기본(벽지)', 50), ('대리석', 30), ('세라믹', 20)]),
                          choose(rng, [('기본', 70), ('돔형 천장', 30)]) if t != '39A' else '', choose(rng, [('기본', 60), ('침니형 후드', 40)])])
with open(f'{OUT}/테스트9_CSV_한글.csv', 'w', encoding='cp949', newline='') as f:
    w = csv.writer(f); w.writerow(head); w.writerows(rows9)
X['테스트9'] = {'세대': len(rows9), '옵션': {head[i]: dict(collections.Counter(r[i] for r in rows9 if r[i])) for i in range(4, 8)}, '해당없음': {'욕실 천장': sum(1 for r in rows9 if not r[6])}}
json.dump(X, open(f'{OUT}/expect2.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(X, ensure_ascii=False)[:2500])
