"""대형 더미 형별계약내역 (원본과 같은 서식) 1차·2차 + 정답 데이터 생성"""
import openpyxl, random, json, copy, collections, datetime
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L

rng = random.Random(20261122)
SUR = list('김이박최정강조윤장임한오서신권황안송류전홍고문양손배백허유남심노하곽성차주우구민진나지엄채원천방공현함변염여추도소석선설마길연위표명기반왕금옥육인맹제모탁국어은편용예봉경')
GIV = ['민준', '서연', '도윤', '하은', '시우', '지우', '예준', '수아', '주원', '지민', '하준', '서윤', '지호', '채원', '건우', '다은', '우진', '유나', '현우', '소율', '선우', '예린', '연우', '지안', '은우', '하린', '정우', '수빈', '승현', '가은', '태윤', '나연', '민재', '윤서', '준서', '서아', '동현', '지유', '재원', '예나', '영수', '정희', '미경', '성호', '순자', '영철', '경숙', '상훈', '은정', '종민', '혜진', '광수', '미숙', '재석', '현정', '동훈', '수정', '태호', '민정', '병철']
def nm(): return rng.choice(SUR) + rng.choice(GIV)
def dt(y, m1, m2): return datetime.date(y, rng.randint(m1, m2), rng.randint(1, 28)).strftime('%Y/%m/%d')
def choose(w):
    r = rng.random() * sum(w)
    for i, x in enumerate(w):
        r -= x
        if r <= 0: return i
    return len(w) - 1

# ── 옵션 14개 (원본과 전혀 다른 구성). ch[0]은 기본(계약미체결 칸과 병합) ──
G = [
 dict(name='발코니 확장', types=None, ch=['1.비확장', '2.확장'], w=[8, 92]),
 dict(name='시스템 에어컨', types=None, ch=['미설치', '거실+안방(2대)', '전실(5대)'], w=[28, 44, 28]),
 dict(name='거실 아트월', types=None, ch=['기본', '대리석', '세라믹 포세린'], w=[55, 26, 19]),
 dict(name='주방 특화(84A·84B 타입)', types={'84A', '84B'}, ch=['미선택', '아일랜드 식탁형', 'ㄷ자 확장형'], w=[50, 34, 16]),
 dict(name='주방 상판', types=None, ch=['엔지니어드스톤(기본)', '세라믹'], w=[60, 40]),
 dict(name='쿡탑', types=None, ch=['하이라이트(기본)', '3구 인덕션', '4구 인덕션(전기용량 증설 필요)'], w=[34, 46, 20]),
 dict(name='전기용량 증설', types=None, ch=['미신청', '신청(+3kW)'], w=[85, 15]),
 dict(name='현관 중문', types=None, ch=['미설치', '3연동 슬라이딩', '스윙 도어'], w=[44, 41, 15]),
 dict(name='드레스룸 시스템장(72·84C·101·125 타입)', types={'72', '84C', '101', '125'}, ch=['기본 선반', '시스템장'], w=[55, 45]),
 dict(name='침실 붙박이장(101·125·147P 타입)', types={'101', '125', '147P'}, ch=['미설치', '침실2 설치', '침실2+3 설치'], w=[38, 36, 26]),
 dict(name='욕실 특화', types=None, ch=['1.기본형', '2.고급형(욕조+샤워부스)'], w=[74, 26]),
 dict(name='바닥재', types=None, ch=['강마루(기본)', '원목마루', '포세린타일(거실)'], w=[60, 25, 15]),
 dict(name='스마트홈', types=None, ch=['기본', 'IoT 프리미엄'], w=[70, 30]),
 dict(name='펜트하우스 테라스(147P 타입)', types={'147P'}, ch=['미시공', '조경 시공', '조경+파고라'], w=[18, 50, 32]),
]
GI = {g['name']: i for i, g in enumerate(G)}
BAL, AIR, COOK, ELEC = GI['발코니 확장'], GI['시스템 에어컨'], GI['쿡탑'], GI['전기용량 증설']
col = 7
for g in G:
    g['unc'] = col; g['con'] = list(range(col + 1, col + 1 + len(g['ch']))); col += 1 + len(g['ch'])
LAST = col - 1
TYPE_ORDER = ['59A', '59B', '72', '84A', '84B', '84C', '101', '125', '147P']
def applicable(g, t): return g['types'] is None or t in g['types']
def fix_rules(u):
    """정상 세대는 연계 규칙을 지킴: 전실 에어컨=확장 세대만, 4구 인덕션=전기용량 증설 필수"""
    if u['sel'][BAL] == 0 and u['sel'][AIR] == 2: u['sel'][AIR] = 1
    k = u['sel'][COOK]; u['sel'][ELEC] = 1 if k == 2 or (k == 1 and rng.random() < 0.1) else 0
def pick_all(u):
    for i, g in enumerate(G):
        if applicable(g, u['t']): u['sel'][i] = choose(g['w'])
    fix_rules(u)

# ── 단지 구성: 12개 동(1공구 101~106, 2공구 107~112), 2층~최상층 ──
CFG = []
for dn in range(101, 105): CFG.append((dn, 25, {1: '84A', 2: '84B', 3: '59A', 4: '59B'}, None))
for dn in range(105, 109): CFG.append((dn, 30, {1: '72', 2: '84A', 3: '84C', 4: '84C', 5: '84A', 6: '72'}, None))
for dn in range(109, 113): CFG.append((dn, 35, {1: '101', 2: '125', 3: '125', 4: '101'}, {1: '147P', 2: '147P'}))
units, empty = [], []
for dn, top, lines, ph in CFG:
    for fl in range(2, top + 1):
        for ln, t in lines.items():
            if ph and fl == top:
                if ln not in ph: continue
                t = ph[ln]
            slot = (f'{dn:04d}', f'{fl}{ln:02d}', t)
            if t != '147P' and rng.random() > 0.93: empty.append(slot); continue      # 일반분양 세대(조합원 아님)
            units.append(dict(dong=slot[0], ho=slot[1], t=t, cd=dt(2024, 3, 9), n=nm(), od='', con=False, sel={}, prev={}, fill=None))
for u in units:
    u['con'] = rng.random() < 0.72
    if u['con']: u['od'] = dt(2025, 2, 10); pick_all(u)
    else: u['sel'] = {i: 0 for i, g in enumerate(G) if applicable(g, u['t'])}
units.sort(key=lambda u: (u['dong'], int(u['ho'])))
conU = [u for u in units if u['con']]
# 연계 규칙 위반 세대 일부러 넣기
for u in rng.sample([u for u in conU if u['sel'][BAL] == 1 and u['sel'][AIR] == 2], 4):
    u['sel'][BAL] = 0; u['viol'] = '발코니 비확장인데 시스템 에어컨 전실(5대)'
for u in rng.sample([u for u in conU if u['sel'][COOK] == 2 and not u.get('viol')], 3):
    u['sel'][ELEC] = 0; u['viol'] = '쿡탑 4구 인덕션인데 전기용량 증설 미신청'
# 최초원본에 없던 추가 계약 세대 (현장편집본에서 체결)
LATE = set(id(u) for u in rng.sample([u for u in conU if not u.get('viol')], 12))
# 분양사무소 최초원본 = 변경계약 이전 상태
def change_one(u, exclude_elec=True):
    cands = [i for i in u['sel'] if len(G[i]['ch']) > 1 and i != ELEC]
    for _ in range(20):
        i = rng.choice(cands); new = rng.choice([c for c in range(len(G[i]['ch'])) if c != u['sel'][i]])
        if i == AIR and new == 2 and u['sel'][BAL] == 0: new = 1
        if i == BAL and new == 0 and u['sel'][AIR] == 2: continue
        if new == u['sel'][i]: continue
        old = u['sel'][i]; u['prev'][i] = old; u['sel'][i] = new; out = [(i, old, new)]
        if i == COOK and new == 2 and u['sel'][ELEC] == 0: u['prev'][ELEC] = 0; u['sel'][ELEC] = 1; out.append((ELEC, 0, 1))
        return out
    return []
# 1차 변경계약(노란색) 100세대: 이전 선택은 0으로 남김
for u in rng.sample([u for u in conU if not u.get('viol') and id(u) not in LATE], 100):
    change_one(u); u['fill'] = 'Y'
for u in rng.sample([u for u in units if u['fill'] is None and not u.get('viol')], 4): u['fill'] = 'O'   # 원본 오류 수정 세대
ORIG = []
for u in units:
    if id(u) in LATE: continue
    o = copy.deepcopy(u); o['sel'].update(u['prev']); o['prev'] = {}; o['fill'] = None
    ORIG.append(o)

thin = Side(style='thin', color='FF9AA6B8'); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
HF = PatternFill('solid', fgColor='FFDCE3EC'); YF = PatternFill('solid', fgColor='FFFFFF00'); OF = PatternFill('solid', fgColor='FFFFC000')
C = Alignment(horizontal='center', vertical='center', wrap_text=True)
def tsort(ts): return [t for t in TYPE_ORDER if t in ts]
def write_data(ws, rows, notes):
    ws['B1'] = notes[0]; ws['G1'] = notes[1]
    for a in ('B1', 'G1'): ws[a].font = Font(bold=True, color='FFC00000')
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=LAST); ws['A2'] = '형별계약실적조회(별도품목)'; ws['A2'].font = Font(bold=True, size=13); ws['A2'].alignment = C
    tcount = collections.Counter(u['t'] for u in rows)
    for g in G:
        n = len(rows) if g['types'] is None else sum(tcount[t] for t in g['types'])
        ws.cell(3, g['unc'], ('조합전체' if g['types'] is None else '·'.join(tsort(g['types'])) + '타입') + f': {n}세대')
        ws.merge_cells(start_row=3, start_column=g['unc'], end_row=3, end_column=g['con'][-1])
    for i, h in enumerate(['형', '동', '호', '계약일자', '계약자명', '옵션계약일자'], 1):
        ws.cell(4, i, h); ws.merge_cells(start_row=4, start_column=i, end_row=6, end_column=i)
    for g in G:
        ws.cell(4, g['unc'], g['name']); ws.merge_cells(start_row=4, start_column=g['unc'], end_row=4, end_column=g['con'][-1])
        ws.cell(5, g['unc'], '계약미체결'); ws.cell(5, g['con'][0], '계약체결')
        if len(g['con']) > 1: ws.merge_cells(start_row=5, start_column=g['con'][0], end_row=5, end_column=g['con'][-1])
        ws.cell(6, g['unc'], g['ch'][0]); ws.merge_cells(start_row=6, start_column=g['unc'], end_row=6, end_column=g['con'][0])   # 원본처럼 기본 선택지 2칸 병합
        for c, nmx in list(zip(g['con'], g['ch']))[1:]: ws.cell(6, c, nmx)
    for r in range(3, 7):
        for c in range(1, LAST + 1):
            cell = ws.cell(r, c); cell.alignment = C; cell.border = BOX
            if r >= 4: cell.fill = HF; cell.font = Font(bold=True, size=9)
    last = 7 + len(rows)
    ws.cell(7, 5, '합계').font = Font(bold=True)
    for c in range(7, LAST + 1): ws.cell(7, c, f'=SUM({L(c)}8:{L(c)}{last})').font = Font(bold=True)
    for c in range(1, LAST + 1): ws.cell(7, c).border = BOX; ws.cell(7, c).alignment = C
    for k, u in enumerate(rows):
        r = 8 + k; vals = {1: u['t'], 2: u['dong'], 3: u['ho'].zfill(4), 4: u['cd'], 5: u['n'], 6: u['od']}
        for i, g in enumerate(G):
            if i not in u['sel']: continue
            if not u['con']: vals[g['unc']] = 1; continue
            vals[g['con'][u['sel'][i]]] = 1
            if i in u['prev']: vals[g['con'][u['prev'][i]]] = 0
        fill = {'Y': YF, 'O': OF}.get(u['fill'])
        for c in range(1, LAST + 1):
            cell = ws.cell(r, c, vals.get(c, None)); cell.border = BOX; cell.alignment = C
            if fill: cell.fill = fill
    for a, w in zip('ABCDEF', (6, 6, 6, 11, 8, 11)): ws.column_dimensions[a].width = w
    for c in range(7, LAST + 1): ws.column_dimensions[L(c)].width = 7.5
    ws.row_dimensions[6].height = 62; ws.freeze_panes = 'G8'
PAID = [(i, ci) for i, g in enumerate(G) for ci in range(1, len(g['ch']))]
def counts(rows):
    out = {}
    for t in tsort(set(u['t'] for u in rows)) + ['합계']:
        us = [u for u in rows if t == '합계' or u['t'] == t]
        rec = {'n': len(us), 'con': sum(1 for u in us if u['con'])}
        for i, ci in PAID: rec[(i, ci)] = sum(1 for u in us if u['con'] and u['sel'].get(i) == ci)
        out[t] = rec
    return out
def short(i, ci): return G[i]['ch'][ci].split('.', 1)[-1]
def write_summary(ws, rows, asof):
    S = counts(rows)
    ws['A1'] = '테스트 단지 K 조합 유상옵션 집계표'; ws['A1'].font = Font(bold=True, size=14)
    ws['A2'] = f'{asof} 기준 · 계약체결 세대의 유상 선택 수'; ws['A2'].font = Font(size=9, color='FF666666')
    ws.cell(4, 1, '형'); ws.cell(4, 2, '세대수'); ws.cell(4, 3, '옵션계약\n체결')
    for a in ('A4:A5', 'B4:B5', 'C4:C5'): ws.merge_cells(a)
    c = 4
    for i, g in enumerate(G):
        n = len(g['ch']) - 1; ws.cell(4, c, g['name'])
        if n > 1: ws.merge_cells(start_row=4, start_column=c, end_row=4, end_column=c + n - 1)
        for ci in range(1, len(g['ch'])): ws.cell(5, c + ci - 1, short(i, ci))
        c += n
    for rr, (t, rec) in enumerate(S.items(), 6):
        ws.cell(rr, 1, t); ws.cell(rr, 2, rec['n']); ws.cell(rr, 3, rec['con'])
        for j, key in enumerate(PAID): ws.cell(rr, 4 + j, rec[key] if (t == '합계' or applicable(G[key[0]], t)) else '-')
    last = 5 + len(S)
    for r in range(4, last + 1):
        for cc in range(1, 4 + len(PAID)):
            cell = ws.cell(r, cc); cell.border = BOX; cell.alignment = C
            if r < 6: cell.fill = HF; cell.font = Font(bold=True, size=9)
            if r == last: cell.font = Font(bold=True); cell.fill = PatternFill('solid', fgColor='FFF1F3F5')
    ws.row_dimensions[4].height = 34; ws.row_dimensions[5].height = 48; ws.column_dimensions['A'].width = 7
    for cc in range(2, 4 + len(PAID)): ws.column_dimensions[L(cc)].width = 9.5
    ws.freeze_panes = 'D6'
    return S
def write_increase(ws, orig, rows, asof):
    A, B = counts(orig), counts(rows); types = tsort(set(B) - {'합계'})
    ws['A1'] = '테스트 단지 K 조합 유상옵션 집계표 (분양사무소 최초원본 대비)'; ws['A1'].font = Font(bold=True, size=14)
    ws['A2'] = f'{asof} 기준'; ws['A2'].font = Font(size=9, color='FF666666')
    ws.cell(3, 1, '구 분'); ws.merge_cells('A3:A5'); ws.cell(3, 2, '평형'); ws.merge_cells(start_row=3, start_column=2, end_row=3, end_column=1 + 3 * len(types))
    for k, t in enumerate(types):
        c = 2 + 3 * k; ws.cell(4, c, t); ws.merge_cells(start_row=4, start_column=c, end_row=4, end_column=c + 2)
        for j, h in enumerate(['당초', '변경', '증감']): ws.cell(5, c + j, h)
    for rr, (i, ci) in enumerate(PAID, 6):
        ws.cell(rr, 1, f'{G[i]["name"].split("(")[0]} · {short(i, ci)}')
        for k, t in enumerate(types):
            c = 2 + 3 * k
            if not applicable(G[i], t): ws.cell(rr, c, '-'); ws.cell(rr, c + 1, '-'); ws.cell(rr, c + 2, '-'); continue
            ws.cell(rr, c, A.get(t, {}).get((i, ci), 0)); ws.cell(rr, c + 1, B[t][(i, ci)]); ws.cell(rr, c + 2, f'={L(c + 1)}{rr}-{L(c)}{rr}')
    for r in range(3, 6 + len(PAID)):
        for cc in range(1, 2 + 3 * len(types)):
            cell = ws.cell(r, cc); cell.border = BOX; cell.alignment = C if cc > 1 else Alignment(vertical='center')
            if r < 6: cell.fill = HF; cell.font = Font(bold=True, size=9)
    ws.column_dimensions['A'].width = 30
    for cc in range(2, 2 + 3 * len(types)): ws.column_dimensions[L(cc)].width = 6.5
    ws.freeze_panes = 'B6'
def write_book(path, rows, asof, ynote):
    wb = openpyxl.Workbook(); s0 = wb.active; s0.title = '집계표'
    S = write_summary(s0, rows, asof)
    write_increase(wb.create_sheet('기존대비증가량집계표'), ORIG, rows, asof)
    notes = ('주황색은 분양사무소 원본 오류를 현장에서 수정한 세대', ynote)
    write_data(wb.create_sheet('형별계약내역 (현장편집본)(전체)'), rows, notes)
    write_data(wb.create_sheet('형별계약내역(현장편집본)(1공구)'), [u for u in rows if u['dong'] <= '0106'], notes)
    write_data(wb.create_sheet('형별계약내역(현장편집본)(2공구)'), [u for u in rows if u['dong'] >= '0107'], notes)
    write_data(wb.create_sheet('형별계약내역(분양사무소최초원본)'), ORIG, ('분양사무소에서 처음 받은 원본(현장 수정 전)', ''))
    wb['형별계약내역 (현장편집본)(전체)'].sheet_properties.tabColor = 'FF2F6FED'
    wb.calculation.fullCalcOnLoad = True
    wb.save(path); return S

S1 = write_book('더미_형별계약내역_테스트단지K_1차.xlsx', units, '2026년 10월 20일', '노란색은 26년 10월까지 변경계약한 세대(기존 옵션은 0으로 표기)')

# ── 2차: 한 달 뒤 받은 갱신본 ──
units1 = copy.deepcopy(units)          # 1차 상태 보관 (비교용)
units2 = copy.deepcopy(units)
def key(u): return f"{int(u['dong'])}-{int(u['ho'])}"
chg = []
for u in rng.sample([u for u in units2 if u['con'] and not u.get('viol') and not u['prev']], 30):   # 변경계약 30세대
    for i, old, new in change_one(u): chg.append([key(u), G[i]['name'], G[i]['ch'][old], G[i]['ch'][new]])
    u['fill'] = 'Y'
newly = rng.sample([u for u in units2 if not u['con']], 20)                                      # 미체결 → 체결 20세대
for u in newly:
    u['con'] = True; u['od'] = dt(2026, 10, 11); pick_all(u)
resale = rng.sample([u for u in units2 if u not in newly and not u['prev'] and u['fill'] is None], 6)   # 전매 6세대
for u, n2 in zip(resale, ['한도윤', '오세린', '윤태준', '장하율', '서지환', '임나래']): u['old_n'] = u['n']; u['n'] = n2
adds = []
for slot in rng.sample(empty, 8):                                                                  # 추가 계약 8세대
    u = dict(dong=slot[0], ho=slot[1], t=slot[2], cd='2026/11/03', n=nm(), od='2026/11/10', con=True, sel={}, prev={}, fill='Y')
    pick_all(u); adds.append(u)
removed = rng.sample([u for u in units2 if u not in newly and u not in resale and not u['prev'] and not u.get('viol') and u['fill'] is None], 2)   # 해지 2세대
units2 = sorted([u for u in units2 if u not in removed] + adds, key=lambda u: (u['dong'], int(u['ho'])))
S2 = write_book('더미_형별계약내역_테스트단지K_2차.xlsx', units2, '2026년 11월 20일', '노란색은 26년 11월까지 변경계약한 세대(기존 옵션은 0으로 표기)')

# ── 사이트가 보여줘야 할 비교 결과 계산 ──
FILL = {None: '', 'Y': '#FFFF00', 'O': '#FFC000'}
def site_state(u):
    s = {G[i]['name']: G[i]['ch'][c if u['con'] else 0] for i, c in u['sel'].items()}
    return s
m1 = {key(u): u for u in units1}; m2 = {key(u): u for u in units2}
exp_items = []
for k2, b in m2.items():
    a = m1.get(k2)
    if not a: continue
    sa, sb = site_state(a), site_state(b)
    for g in G:
        if g['name'] in sb and sa.get(g['name']) != sb[g['name']]: exp_items.append([k2, 'opt', g['name'], sa.get(g['name'], ''), sb[g['name']]])
    if FILL[a['fill']] != FILL[b['fill']]: exp_items.append([k2, 'flag', '색상 표시', FILL[a['fill']], FILL[b['fill']]])
    for f, lab in (('t', '타입'), ('n', '계약자'), ('cd', '계약일'), ('od', '옵션계약일')):
        if b[f] and a[f] != b[f]: exp_items.append([k2, 'field', lab, a[f], b[f]])
    if a['con'] != b['con']: exp_items.append([k2, 'field', '옵션계약', '체결' if a['con'] else '미체결', '체결' if b['con'] else '미체결'])
def site_counts(rows):
    out = {}
    for t, rec in counts(rows).items():
        out[t] = {'세대': rec['n'], '체결': rec['con'], **{f'{G[i]["name"]}|{G[i]["ch"][ci]}': rec[(i, ci)] for i, ci in PAID}}
    return out
def unit_dump(u):
    return {'t': u['t'], 'n': u['n'], 'cd': u['cd'], 'od': u['od'], 'c': 1 if u['con'] else 0, 's': site_state(u),
            'p': {G[i]['name']: G[i]['ch'][c] for i, c in u['prev'].items()}, 'f': FILL[u['fill']]}
info = {
 'v1': {'units': len(units1), 'con': sum(u['con'] for u in units1), 'types': {t: sum(u['t'] == t for u in units1) for t in TYPE_ORDER},
        'yellow': sum(u['fill'] == 'Y' for u in units1), 'orange': sum(u['fill'] == 'O' for u in units1), 'prevUnits': sum(bool(u['prev']) for u in units1),
        'cols': LAST, 'orig': len(ORIG), 'viol': [[key(u), u['viol']] for u in units1 if u.get('viol')], 'counts': site_counts(units1)},
 'v2': {'units': len(units2), 'con': sum(u['con'] for u in units2), 'changes': chg, 'newly': [key(u) for u in newly],
        'resale': [[key(u), u['old_n'], u['n']] for u in resale], 'adds': [[key(u), u['t']] for u in adds], 'removed': [key(u) for u in removed],
        'items': exp_items, 'nItems': len(exp_items), 'nUnits': len(set(x[0] for x in exp_items)), 'counts': site_counts(units2)},
 'dump1': {key(u): unit_dump(u) for u in units1}, 'dump2': {key(u): unit_dump(u) for u in units2},
}
json.dump(info, open('expect.json', 'w'), ensure_ascii=False)
v1, v2 = info['v1'], info['v2']
print('1차', {k: v for k, v in v1.items() if k not in ('counts',)})
print('2차 세대', v2['units'], '체결', v2['con'], '변경계약 항목', len(chg), '세대', len(set(c[0] for c in chg)), '신규체결', len(newly), '전매', len(resale), '추가', len(adds), '해지', len(removed))
print('2차 예상 비교: 바뀐 항목', v2['nItems'], '건 ·', v2['nUnits'], '세대 / 새 세대', len(adds), '/ 없는 세대', len(removed))
print(collections.Counter(x[1] if x[1] != 'field' else x[2] for x in exp_items))
