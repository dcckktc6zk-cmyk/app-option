"""시연용 가상 단지 '데모센트럴자이' 자료 — 실제 고객·현장 자료와 무관한 가짜 데이터
1차(10/20): 조합 유상옵션(형별계약내역 양식) + 가전 계약현황(세대별 양식) 두 파일
2차(11/20): 같은 두 파일의 갱신본 (변경계약, 신규 체결, 전매, 추가·해지 세대, 새 선택지, 색칠·메모 누락까지)
+ 앱이 보여 줘야 할 정답(expect.json)"""
import openpyxl, random, json, copy, collections, datetime, os, re
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
rng = random.Random(20261126)
CX = '데모센트럴자이'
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

# ── 조합 파일 옵션 (형별계약내역 양식: 계약미체결 / 계약체결 선택지별 1·0). ch[0]이 기본 ──
GA = [
 dict(k='bal', name='발코니 확장', types=None, ch=['1.비확장', '2.확장'], w=[5, 95]),
 dict(k='fridge', name='냉장고장', types=None, ch=['1.기본형', '2.오브제형'], w=[52, 48]),
 dict(k='space', name='공간옵션(84A 타입)', types={'84A'}, ch=['기본형(알파룸)', '선택형(침실4)'], w=[86, 14]),
 dict(k='style', name='인테리어 Style up', types=None, ch=['기본형', '선택형'], w=[80, 20]),
 dict(k='cook', name='쿡탑', types=None, ch=['가스쿡탑', '3구 하이브리드쿡탑', '4구 인덕션'], w=[26, 48, 26]),
 dict(k='elec', name='전기용량 증설', types=None, ch=['미신청', '신청(+3kW)'], w=None),
 dict(k='door', name='현관중문', types=None, ch=['미설치', '3연동 슬라이딩', '스윙도어'], w=[42, 44, 14]),
 dict(k='wall', name='거실 아트월', types=None, ch=['기본', '대리석', '세라믹 포세린'], w=[56, 26, 18]),
 dict(k='bath', name='욕실', types=None, ch=['기본형', '선택형(고급 수전·도기)'], w=[74, 26]),
 dict(k='closet', name='침실3 붙박이장(74·84B 타입)', types={'74', '84B'}, ch=['미설치', '설치'], w=[52, 48]),
]
GK = {g['k']: g for g in GA}
DOOR_NEW = '슬림 슬라이딩'          # 2차에 새로 생기는 선택지
# ── 가전 파일 (세대별 양식: 품목마다 선택값 글자, 없으면 빈칸) ──
AC_CODE = ['', '선택1', '선택2', '선택3']; AC_DET = ['', '2대:거실,안방', '3대:거실,안방,침실2', '5대:전실']
AC_W = {'59A': [32, 48, 20, 0], '59B': [32, 48, 20, 0], '74': [24, 44, 28, 4], '84A': [18, 36, 30, 16], '84B': [18, 36, 30, 16], '101': [12, 22, 30, 36]}
GB = [dict(k='erv', name='전열교환기', model='DM-ERV150', w=[80, 20]), dict(k='oven', name='광파오븐', model='DM-OV385', w=[72, 28]), dict(k='dish', name='식기세척기', model='DM-DW12', w=[62, 38])]
TYPE_ORDER = ['59A', '59B', '74', '84A', '84B', '101']
def applicable(g, t): return g['types'] is None or t in g['types']

# ── 단지: 7개 동 (101~104동 25층, 105·106동 20층, 107동 29층), 2층부터 ──
CFG = [(101, 25, {1: '84A', 2: '84B', 3: '84B', 4: '84A'}), (102, 25, {1: '84A', 2: '84B', 3: '84B', 4: '84A'}),
       (103, 25, {1: '59A', 2: '59B', 3: '74', 4: '74'}), (104, 25, {1: '59A', 2: '59B', 3: '74', 4: '74'}),
       (105, 20, {1: '84A', 2: '84A', 3: '101', 4: '101'}), (106, 20, {1: '84A', 2: '84A', 3: '101', 4: '101'}),
       (107, 29, {1: '101', 2: '84B'})]
def key(u): return f"{u['d']}-{u['h']}"
units, spare = [], []
for dn, top, lines in CFG:
    for fl in range(2, top + 1):
        for ln, t in lines.items():
            h = f'{fl}{ln:02d}'
            if not (dn == 101 and fl == 15) and not (dn == 102 and fl == 12) and rng.random() < 0.08: spare.append((dn, h, t)); continue   # 일반분양 세대 (조합 자료에 없음)
            units.append(dict(d=dn, h=h, t=t, n=nm(), cd=dt(2024, 3, 11), od='', con=False, a={}, b={}, pa={}, fill=None, memo=''))
UM = {key(u): u for u in units}
def pick_a(u):
    for g in GA:
        if applicable(g, u['t']) and g['w']: u['a'][g['k']] = choose(g['w'])
    u['a']['elec'] = 1 if u['a']['cook'] == 2 or (u['a']['cook'] == 1 and rng.random() < 0.08) else 0
def pick_b(u):
    u['b']['ac'] = choose(AC_W[u['t']])
    if u['b']['ac'] == 3 and u['a'].get('bal') == 0: u['b']['ac'] = 2      # 정상 세대: 5대(전실)는 확장 세대만
    for g in GB: u['b'][g['k']] = choose(g['w'])
def blank(u):
    u['a'] = {g['k']: 0 for g in GA if applicable(g, u['t'])}; u['b'] = {'ac': 0, 'erv': 0, 'oven': 0, 'dish': 0}
for u in units:
    u['con'] = rng.random() < 0.76
    if u['con']: u['od'] = dt(2025, 3, 12); pick_a(u); pick_b(u)
    else: blank(u)
# 시연용 고정 세대: 101동 15층 4세대 모두 에어컨 대상(완료 체크용), 102동 1201호는 유상 옵션이 많은 세대
for h, ac in (('1501', 2), ('1502', 1), ('1503', 1), ('1504', 2)):
    u = UM['101-' + h]; u['con'] = True; u['od'] = '2025/06/14'; u['a'] = {}; pick_a(u); u['a']['bal'] = 1; pick_b(u); u['b']['ac'] = ac
sh = UM['102-1201']; sh['con'] = True; sh['od'] = '2025/05/22'
sh['a'] = dict(bal=1, fridge=1, space=1, style=1, cook=2, elec=1, door=1, wall=1, bath=1); sh['b'] = dict(ac=2, erv=1, oven=1, dish=1)
PIN = {'101-1501', '101-1502', '101-1503', '101-1504', '102-1201'}
conU = [u for u in units if u['con'] and key(u) not in PIN]
# 연계 규칙 위반 세대 (일부러): 4구 인덕션인데 전기용량 미신청 4세대 / 에어컨 5대(전실)인데 비확장 3세대
for u in rng.sample([u for u in conU if u['a']['cook'] == 2], 4): u['a']['elec'] = 0; u['viol'] = '쿡탑 4구 인덕션인데 전기용량 증설 미신청'
for u in rng.sample([u for u in conU if u['b']['ac'] == 3 and not u.get('viol')], 3): u['a']['bal'] = 0; u['viol'] = '시스템에어컨 5대(전실)인데 발코니 비확장'
LATE = set(key(u) for u in rng.sample([u for u in conU if not u.get('viol')], 8))     # 현장편집본에만 있는 세대 (분양사무소 최초원본엔 없음)
def change_a(u):
    """조합 옵션 하나를 바꾼다 (변경계약). 이전 선택은 0으로 남김. 4구 인덕션으로 바꾸면 전기용량 증설도 같이 신청"""
    cands = [k for k in u['a'] if k != 'elec' and len(GK[k]['ch']) > 1]
    for _ in range(30):
        k = rng.choice(cands); old = u['a'][k]; new = rng.choice([c for c in range(len(GK[k]['ch'])) if c != old])
        if k == 'bal' and new == 0: continue
        if k == 'cook' and old == 2: continue                    # 4구에서 내려가면 전기용량 처리가 애매해져서 제외
        u['pa'][k] = old; u['a'][k] = new; out = [(k, old, new)]
        if k == 'cook' and new == 2 and u['a']['elec'] == 0: u['pa']['elec'] = 0; u['a']['elec'] = 1; out.append(('elec', 0, 1))
        return out
    return []
for u in rng.sample([u for u in conU if not u.get('viol') and key(u) not in LATE], 30): change_a(u); u['fill'] = 'Y'     # 1차까지 변경계약 30세대
for u in rng.sample([u for u in units if u['fill'] is None and not u.get('viol') and key(u) not in PIN], 3): u['fill'] = 'O'   # 원본 오류 수정 세대
ORIG = []
for u in units:
    if key(u) in LATE: continue
    o = copy.deepcopy(u); o['a'].update(o['pa']); o['pa'] = {}; o['fill'] = None; ORIG.append(o)
for u in rng.sample([u for u in conU if u['b']['ac']], 4): u['memo'] = rng.choice(['실외기 위치 협의 필요', '입주 전 설치 희망', '배관 경로 사전 확인'])

# ── 엑셀 쓰기 ──
thin = Side(style='thin', color='FF9AA6B8'); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
HF = PatternFill('solid', fgColor='FFDCE3EC'); YF = PatternFill('solid', fgColor='FFFFFF00'); OF = PatternFill('solid', fgColor='FFFFC000')
C = Alignment(horizontal='center', vertical='center', wrap_text=True)
def tsort(ts): return [t for t in TYPE_ORDER if t in ts]
def a_layout(door_new):
    col = 7; lay = []
    for g in GA:
        ch = g['ch'] + ([DOOR_NEW] if g['k'] == 'door' and door_new else [])
        lay.append(dict(g=g, ch=ch, unc=col, con=list(range(col + 1, col + 1 + len(ch))))); col += 1 + len(ch)
    return lay, col - 1
def write_a_data(ws, rows, notes, door_new):
    lay, LAST = a_layout(door_new)
    ws['B1'] = notes[0]; ws['G1'] = notes[1]
    for a in ('B1', 'G1'): ws[a].font = Font(bold=True, color='FFC00000')
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=LAST); ws['A2'] = '형별계약실적조회(별도품목)'; ws['A2'].font = Font(bold=True, size=13); ws['A2'].alignment = C
    tcount = collections.Counter(u['t'] for u in rows)
    for x in lay:
        g = x['g']; n = len(rows) if g['types'] is None else sum(tcount[t] for t in g['types'])
        ws.cell(3, x['unc'], ('조합전체' if g['types'] is None else '·'.join(tsort(g['types'])) + '타입') + f': {n}세대')
        ws.merge_cells(start_row=3, start_column=x['unc'], end_row=3, end_column=x['con'][-1])
    for i, h in enumerate(['형', '동', '호', '계약일자', '계약자명', '옵션계약일자'], 1):
        ws.cell(4, i, h); ws.merge_cells(start_row=4, start_column=i, end_row=6, end_column=i)
    for x in lay:
        ws.cell(4, x['unc'], x['g']['name']); ws.merge_cells(start_row=4, start_column=x['unc'], end_row=4, end_column=x['con'][-1])
        ws.cell(5, x['unc'], '계약미체결'); ws.cell(5, x['con'][0], '계약체결')
        ws.merge_cells(start_row=5, start_column=x['con'][0], end_row=5, end_column=x['con'][-1])
        ws.cell(6, x['unc'], x['ch'][0]); ws.merge_cells(start_row=6, start_column=x['unc'], end_row=6, end_column=x['con'][0])   # 원본처럼 기본 선택지는 두 칸 병합
        for c, nmx in list(zip(x['con'], x['ch']))[1:]: ws.cell(6, c, nmx)
    for r in range(3, 7):
        for c in range(1, LAST + 1):
            cell = ws.cell(r, c); cell.alignment = C; cell.border = BOX
            if r >= 4: cell.fill = HF; cell.font = Font(bold=True, size=9)
    last = 7 + len(rows)
    ws.cell(7, 5, '합계').font = Font(bold=True)
    for c in range(7, LAST + 1): ws.cell(7, c, f'=SUM({L(c)}8:{L(c)}{last})').font = Font(bold=True)
    for c in range(1, LAST + 1): ws.cell(7, c).border = BOX; ws.cell(7, c).alignment = C
    for i, u in enumerate(rows):
        r = 8 + i; vals = {1: u['t'], 2: f"{u['d']:04d}", 3: u['h'].zfill(4), 4: u['cd'], 5: u['n'], 6: u['od']}
        for x in lay:
            k = x['g']['k']
            if k not in u['a']: continue
            if not u['con']: vals[x['unc']] = 1; continue
            vals[x['con'][u['a'][k]]] = 1
            if k in u['pa']: vals[x['con'][u['pa'][k]]] = 0
        fill = {'Y': YF, 'O': OF}.get(u['fill'])
        for c in range(1, LAST + 1):
            cell = ws.cell(r, c, vals.get(c)); cell.border = BOX; cell.alignment = C
            if fill: cell.fill = fill
    for a, w in zip('ABCDEF', (6, 6, 6, 11, 8, 11)): ws.column_dimensions[a].width = w
    for c in range(7, LAST + 1): ws.column_dimensions[L(c)].width = 7.5
    ws.row_dimensions[6].height = 62; ws.freeze_panes = 'G8'
def paid_a(door_new):
    lay, _ = a_layout(door_new); return [(x['g']['k'], ci, x['ch'][ci]) for x in lay for ci in range(1, len(x['ch']))]
def counts_a(rows, door_new):
    out = {}
    for t in tsort(set(u['t'] for u in rows)) + ['합계']:
        us = [u for u in rows if t == '합계' or u['t'] == t]
        rec = {'n': len(us), 'con': sum(1 for u in us if u['con'])}
        for k, ci, _ in paid_a(door_new): rec[(k, ci)] = sum(1 for u in us if u['con'] and u['a'].get(k) == ci)
        out[t] = rec
    return out
def write_a_summary(ws, rows, asof, door_new):
    S = counts_a(rows, door_new); P = paid_a(door_new)
    ws['A1'] = f'{CX} 조합 유상옵션 집계표 (시연용 가상 단지)'; ws['A1'].font = Font(bold=True, size=14)
    ws['A2'] = f'{asof} 기준 · 계약체결 세대의 유상 선택 수'; ws['A2'].font = Font(size=9, color='FF666666')
    ws.cell(4, 1, '형'); ws.cell(4, 2, '세대수'); ws.cell(4, 3, '옵션계약\n체결')
    for a in ('A4:A5', 'B4:B5', 'C4:C5'): ws.merge_cells(a)
    c = 4
    for k in [g['k'] for g in GA]:
        cs = [p for p in P if p[0] == k]; ws.cell(4, c, GK[k]['name'])
        if len(cs) > 1: ws.merge_cells(start_row=4, start_column=c, end_row=4, end_column=c + len(cs) - 1)
        for j, p in enumerate(cs): ws.cell(5, c + j, p[2].split('.', 1)[-1])
        c += len(cs)
    for rr, (t, rec) in enumerate(S.items(), 6):
        ws.cell(rr, 1, t); ws.cell(rr, 2, rec['n']); ws.cell(rr, 3, rec['con'])
        for j, p in enumerate(P): ws.cell(rr, 4 + j, rec[(p[0], p[1])] if (t == '합계' or applicable(GK[p[0]], t)) else '-')
    last = 5 + len(S)
    for r in range(4, last + 1):
        for cc in range(1, 4 + len(P)):
            cell = ws.cell(r, cc); cell.border = BOX; cell.alignment = C
            if r < 6: cell.fill = HF; cell.font = Font(bold=True, size=9)
            if r == last: cell.font = Font(bold=True); cell.fill = PatternFill('solid', fgColor='FFF1F3F5')
    ws.row_dimensions[4].height = 34; ws.row_dimensions[5].height = 48; ws.column_dimensions['A'].width = 7
    for cc in range(2, 4 + len(P)): ws.column_dimensions[L(cc)].width = 9.5
    ws.freeze_panes = 'D6'
def write_a_increase(ws, orig, rows, asof, door_new):
    A, B = counts_a(orig, False), counts_a(rows, door_new); types = tsort(set(B) - {'합계'}); P = paid_a(door_new)
    ws['A1'] = f'{CX} 조합 유상옵션 집계표 (분양사무소 최초원본 대비)'; ws['A1'].font = Font(bold=True, size=14)
    ws['A2'] = f'{asof} 기준'; ws['A2'].font = Font(size=9, color='FF666666')
    ws.cell(3, 1, '구 분'); ws.merge_cells('A3:A5'); ws.cell(3, 2, '평형'); ws.merge_cells(start_row=3, start_column=2, end_row=3, end_column=1 + 3 * len(types))
    for k, t in enumerate(types):
        c = 2 + 3 * k; ws.cell(4, c, t); ws.merge_cells(start_row=4, start_column=c, end_row=4, end_column=c + 2)
        for j, h in enumerate(['당초', '변경', '증감']): ws.cell(5, c + j, h)
    for rr, (kk, ci, cname) in enumerate(P, 6):
        ws.cell(rr, 1, f'{GK[kk]["name"].split("(")[0]} · {cname.split(".", 1)[-1]}')
        for k, t in enumerate(types):
            c = 2 + 3 * k
            if not applicable(GK[kk], t): ws.cell(rr, c, '-'); ws.cell(rr, c + 1, '-'); ws.cell(rr, c + 2, '-'); continue
            ws.cell(rr, c, A.get(t, {}).get((kk, ci), 0)); ws.cell(rr, c + 1, B[t][(kk, ci)]); ws.cell(rr, c + 2, f'={L(c + 1)}{rr}-{L(c)}{rr}')
    for r in range(3, 6 + len(P)):
        for cc in range(1, 2 + 3 * len(types)):
            cell = ws.cell(r, cc); cell.border = BOX; cell.alignment = C if cc > 1 else Alignment(vertical='center')
            if r < 6: cell.fill = HF; cell.font = Font(bold=True, size=9)
    ws.column_dimensions['A'].width = 30
    for cc in range(2, 2 + 3 * len(types)): ws.column_dimensions[L(cc)].width = 6.5
    ws.freeze_panes = 'B6'
def write_a_book(path, rows, asof, ynote, door_new):
    wb = openpyxl.Workbook(); s0 = wb.active; s0.title = '집계표'
    write_a_summary(s0, rows, asof, door_new)
    write_a_increase(wb.create_sheet('기존대비증가량집계표'), ORIG, rows, asof, door_new)
    notes = ('주황색은 분양사무소 원본 오류를 현장에서 수정한 세대', ynote)
    write_a_data(wb.create_sheet('형별계약내역 (현장편집본)(전체)'), rows, notes, door_new)
    write_a_data(wb.create_sheet('형별계약내역(현장편집본)(1공구)'), [u for u in rows if u['d'] <= 104], notes, door_new)
    write_a_data(wb.create_sheet('형별계약내역(현장편집본)(2공구)'), [u for u in rows if u['d'] >= 105], notes, door_new)
    write_a_data(wb.create_sheet('형별계약내역(분양사무소최초원본)'), ORIG, ('분양사무소에서 처음 받은 원본(현장 수정 전)', ''), False)
    wb['형별계약내역 (현장편집본)(전체)'].sheet_properties.tabColor = 'FF2F6FED'
    wb.calculation.fullCalcOnLoad = True
    wb.save(path)

def b_vals(u):
    ac = u['b'].get('ac', 0)
    return [AC_CODE[ac], AC_DET[ac]] + [g['model'] if u['b'].get(g['k']) else '' for g in GB]
def write_b_book(path, rows, asof, changes_note):
    wb = openpyxl.Workbook(); s = wb.active; s.title = '집계'
    s['A1'] = f'{CX} 가전 유상옵션 집계 (시연용 가상 단지)'; s['A1'].font = Font(bold=True, size=14)
    s['A2'] = asof; s['A2'].font = Font(size=9, color='FF666666')
    hdr = ['타입', '시스템에어컨', '', '', '전열교환기', '광파오븐', '식기세척기']; sub = ['', '2대', '3대', '5대', GB[0]['model'], GB[1]['model'], GB[2]['model']]
    for c, (h, x) in enumerate(zip(hdr, sub), 1): s.cell(3, c, h or None); s.cell(4, c, x or None)
    s.merge_cells('B3:D3'); s.merge_cells('A3:A4')
    types = tsort(set(u['t'] for u in rows))
    for r, t in enumerate(types + ['합계'], 5):
        us = [u for u in rows if t == '합계' or u['t'] == t]
        s.cell(r, 1, t)
        for j, ac in enumerate((1, 2, 3)): s.cell(r, 2 + j, sum(u['b'].get('ac') == ac for u in us))
        for j, g in enumerate(GB): s.cell(r, 5 + j, sum(bool(u['b'].get(g['k'])) for u in us))
    for r in range(3, 6 + len(types)):
        for c in range(1, 8):
            cell = s.cell(r, c); cell.border = BOX; cell.alignment = C
            if r < 5: cell.fill = HF; cell.font = Font(bold=True, size=9)
    s.cell(3, 9, '※ 변경사항').font = Font(bold=True, color='FFC00000')
    for c, h in enumerate(['동', '호', '품목', '비고'], 9): s.cell(4, c, h).font = Font(bold=True)
    for r, row in enumerate(changes_note, 5):
        for c, v in enumerate(row, 9): s.cell(r, c, v)
    for c, w in zip('ABCDEFGHIJKL', (8, 7, 7, 7, 12, 11, 11, 3, 6, 7, 12, 26)): s.column_dimensions[c].width = w
    w = wb.create_sheet('세대별')
    w.merge_cells('A1:K1'); w['A1'] = '세대별 계약현황 (시스템에어컨 · 전열교환기 · 광파오븐 · 식기세척기)'; w['A1'].font = Font(bold=True, size=13); w['A1'].alignment = C
    H = ['', 'NO', '동', '호', '타입', '시스템에어컨', '시스템에어컨 설치위치', '전열교환기', '광파오븐', '식기세척기', '비고']
    for c, h in enumerate(H, 1): x = w.cell(2, c, h or None); x.fill = HF; x.font = Font(bold=True, size=10); x.alignment = C; x.border = BOX
    w.cell(3, 2, '품목별 합계').font = Font(bold=True)
    for c, f in ((6, lambda u: u['b'].get('ac')), (8, lambda u: u['b'].get('erv')), (9, lambda u: u['b'].get('oven')), (10, lambda u: u['b'].get('dish'))): w.cell(3, c, sum(1 for u in rows if f(u))).font = Font(bold=True)
    for c in range(1, 12): w.cell(3, c).border = BOX; w.cell(3, c).alignment = C
    for i, u in enumerate(rows):
        r = 4 + i; vals = [f"{u['d']}{u['h']}", i + 1, u['d'], int(u['h']), u['t']] + b_vals(u) + [u['memo']]
        for c, v in enumerate(vals, 1): x = w.cell(r, c, v if v != '' else None); x.border = BOX; x.alignment = C
    for c, wd in zip('ABCDEFGHIJK', (9, 5, 6, 6, 6, 11, 20, 12, 11, 11, 22)): w.column_dimensions[c].width = wd
    w.freeze_panes = 'F4'
    wb.save(path)

F1A = f'{CX} 조합 유상옵션 계약현황_261020.xlsx'; F1B = f'{CX} 가전 계약현황_261020.xlsx'
F2A = f'{CX} 조합 유상옵션 계약현황_261120.xlsx'; F2B = f'{CX} 가전 계약현황_261120.xlsx'
units.sort(key=lambda u: (u['d'], int(u['h'])))

# ── 2차 (한 달 뒤 갱신본) ──
units1 = copy.deepcopy(units); units2 = copy.deepcopy(units); M2 = {key(u): u for u in units2}
touched = set(PIN)
free = lambda u: u['con'] and key(u) not in touched and not u.get('viol') and not u['pa'] and u['fill'] is None
chgA = []
pool = rng.sample([u for u in units2 if free(u)], 18)
for i, u in enumerate(pool):                     # 변경계약 18세대. 그중 2세대는 분양사무소가 노란색 칠을 빠뜨림
    for k, old, new in change_a(u): chgA.append([key(u), GK[k]['name'], GK[k]['ch'][old], GK[k]['ch'][new]])
    if i >= 2: u['fill'] = 'Y'
    touched.add(key(u))
NOCOLOR = [key(u) for u in pool[:2]]
DOORNEW = []
for u in rng.sample([u for u in units2 if free(u)], 3):      # 새 선택지 '슬림 슬라이딩'
    u['pa']['door'] = u['a']['door']; chgA.append([key(u), '현관중문', GK['door']['ch'][u['a']['door']], DOOR_NEW]); u['a']['door'] = 3; u['fill'] = 'Y'; touched.add(key(u)); DOORNEW.append(key(u))
fixed = next(u for u in units2 if u.get('viol', '').startswith('쿡탑'))   # 위반 1세대가 2차에서 바로잡힘
fixed['pa']['elec'] = 0; fixed['a']['elec'] = 1; fixed['fill'] = 'Y'; touched.add(key(fixed)); chgA.append([key(fixed), '전기용량 증설', '미신청', '신청(+3kW)'])
newly = rng.sample([u for u in units2 if not u['con'] and key(u) not in touched], 12)   # 미체결 → 체결 12세대
for i, u in enumerate(newly):
    u['con'] = True; u['od'] = dt(2026, 11, 11); u['a'] = {}; pick_a(u)
    if i < 5: pick_b(u)
    touched.add(key(u))
RES_NAMES = ['한도윤', '오세린', '윤태준', '장하율']
resale = []
for u, n2 in zip(rng.sample([u for u in units2 if free(u)], 4), RES_NAMES):   # 전매 4세대 (계약자 변경)
    if n2[0] == u['n'][0]: n2 = '변' + n2[1:]
    resale.append([key(u), u['n'], n2]); u['n'] = n2; touched.add(key(u))
# 가전 변경 (분양사무소 '※ 변경사항' 메모에는 일부만 적혀 옴)
chgB, note2 = [], []
def bset(u, k, v, memo):
    old = u['b'].get(k, 0); u['b'][k] = v; touched.add(key(u))
    chgB.append([key(u), k, old, v])
    if memo: note2.append((u['d'], int(u['h']), {'ac': '시스템에어컨', 'erv': '전열교환기', 'oven': '광파오븐', 'dish': '식기세척기'}[k], memo))
bset(M2['101-1502'], 'ac', 3, '선택1->선택3 변경')                                       # ★ 시연: 시공 완료 뒤 바뀌는 세대
for i, u in enumerate(rng.sample([u for u in units2 if free(u) and not u['b']['dish']], 4)): bset(u, 'dish', 1, '추가' if i < 2 else '')
for i, u in enumerate(rng.sample([u for u in units2 if free(u) and u['b']['ac'] == 1], 2)): bset(u, 'ac', 2, '선택1->선택2 변경' if i == 0 else '')
bset(rng.choice([u for u in units2 if free(u) and u['b']['oven']]), 'oven', 0, '취소')
bset(rng.choice([u for u in units2 if free(u) and not u['b']['erv']]), 'erv', 1, '')
adds = []
for dn, h, t in rng.sample(spare, 3):                                                         # 새 세대 3 (조합 자료에 추가)
    u = dict(d=dn, h=h, t=t, n=nm(), cd='2026/11/03', od='2026/11/10', con=True, a={}, b={}, pa={}, fill=None, memo=''); pick_a(u); pick_b(u)
    if u['b']['ac'] == 3 and u['a']['bal'] == 0: u['b']['ac'] = 2
    adds.append(u)
removed = rng.sample([u for u in units2 if free(u)], 2)                                      # 해지 2세대 (새 자료에서 빠짐)
units2 = sorted([u for u in units2 if u not in removed] + adds, key=lambda u: (u['d'], int(u['h'])))
# 1차 '※ 변경사항' 메모: 실제 자료와 맞는 세대로 (2차에서 건드리지 않은 세대 중 앞에서부터, 난수 안 씀 → 2차 자료는 그대로)
keep = lambda u: u['con'] and key(u) not in touched and key(u) not in PIN and key(u) in M2
n1a = next(u for u in units if keep(u) and u['b']['dish'] == 1 and u['d'] == 103)
n1b = next(u for u in units if keep(u) and u['b']['ac'] == 2 and u['d'] == 105)
note1 = [(n1a['d'], int(n1a['h']), '식기세척기', '추가'), (n1b['d'], int(n1b['h']), '시스템에어컨', '선택1->선택2 변경')]
write_a_book(os.path.join(OUT, F1A), units, '2026년 10월 20일', '노란색은 26년 10월까지 변경계약한 세대(기존 옵션은 0으로 표기)', False)
write_b_book(os.path.join(OUT, F1B), units, '2026-10-20 기준', note1)
write_a_book(os.path.join(OUT, F2A), units2, '2026년 11월 20일', '노란색은 26년 11월까지 변경계약한 세대(기존 옵션은 0으로 표기)', True)
write_b_book(os.path.join(OUT, F2B), units2, '2026-11-20 기준', note1 + note2)

# ── 앱이 보여 줘야 할 결과 (앱 화면 기준 이름) ──
def a_choice(u, k, door_new=True):
    if k not in u['a']: return None
    ch = GK[k]['ch'] + [DOOR_NEW]
    return re.sub(r'^\d+\.', '', ch[u['a'][k] if u['con'] else 0])    # 앱은 '1.비확장'의 번호를 떼고 보여 줌
def b_choice(u, k):
    v = u['b'].get(k, 0)
    if k == 'ac': return f'{AC_CODE[v]} ({AC_DET[v]})' if v else '미선택'
    return next(g['model'] for g in GB if g['k'] == k) if v else '미선택'
BN = {'ac': '시스템에어컨', 'erv': '전열교환기', 'oven': '광파오븐', 'dish': '식기세척기'}
def state(u):
    s = {GK[k]['name']: a_choice(u, k) for k in u['a']}
    s.update({BN[k]: b_choice(u, k) for k in BN})
    return s
FILL = {None: '', 'Y': '#FFFF00', 'O': '#FFC000'}
def mask(n): return n[0] + '*' + n[2:] if len(n) > 2 else n[0] + '*'
m1 = {key(u): u for u in units1}; m2 = {key(u): u for u in units2}
exp_items = []
for k2, b in m2.items():
    a = m1.get(k2)
    if not a: continue
    sa, sb = state(a), state(b)
    for o in sb:
        if sa.get(o) != sb[o]: exp_items.append([k2, o, sa.get(o) or '', sb[o]])
    if FILL[a['fill']] != FILL[b['fill']]: exp_items.append([k2, '색상 표시', FILL[a['fill']], FILL[b['fill']]])
    if mask(a['n']) != mask(b['n']): exp_items.append([k2, '계약자', mask(a['n']), mask(b['n'])])
    if b['od'] and a['od'] != b['od']: exp_items.append([k2, '옵션계약일', a['od'].replace('/', '-'), b['od'].replace('/', '-')])   # 앱은 날짜를 2026-11-17 꼴로 보여 줌
    if a['con'] != b['con']: exp_items.append([k2, '옵션계약', '체결' if a['con'] else '미체결', '체결' if b['con'] else '미체결'])
BASES = {g['name']: re.sub(r'^\d+\.', '', g['ch'][0]) for g in GA}
def paidN(u): return sum(1 for o, c in state(u).items() if c is not None and c != BASES.get(o, '미선택'))
def viol(rows):
    r1 = [key(u) for u in rows if u['con'] and u['a'].get('cook') == 2 and u['a'].get('elec') != 1]
    r2 = [key(u) for u in rows if u['b'].get('ac') == 3 and (u['a'].get('bal') == 0 or not u['con'])]
    return r1, r2
def pcounts(rows):
    out = collections.Counter()
    for u in rows:
        for o, c in state(u).items(): out[o + '|' + c] += 1
    return dict(out)
v1, v2 = viol(units1), viol(units2)
info = {
 'files': {'1a': F1A, '1b': F1B, '2a': F2A, '2b': F2B},
 'v1': {'units': len(units1), 'con': sum(u['con'] for u in units1), 'types': {t: sum(u['t'] == t for u in units1) for t in TYPE_ORDER},
        'yellow': sum(u['fill'] == 'Y' for u in units1), 'orange': sum(u['fill'] == 'O' for u in units1), 'viol_cook': v1[0], 'viol_ac': v1[1],
        'paid_units': sum(1 for u in units1 if paidN(u)),
        'counts': pcounts(units1), 'dongs': sorted(set(u['d'] for u in units1))},
 'v2': {'units': len(units2), 'con': sum(u['con'] for u in units2), 'chgA': chgA, 'chgB': chgB, 'nocolor': NOCOLOR, 'doornew': DOORNEW, 'fixed': key(fixed),
        'newly': [key(u) for u in newly], 'resale': resale, 'adds': [[key(u), u['t']] for u in adds], 'removed': [key(u) for u in removed],
        'note1': note1, 'note2': note2, 'items': exp_items, 'nItems': len(exp_items), 'nUnits': len(set(x[0] for x in exp_items)), 'viol_cook': v2[0], 'viol_ac': v2[1], 'counts': pcounts(units2)},
 'dump1': {key(u): {'t': u['t'], 'c': 1 if u['con'] else 0, 'f': FILL[u['fill']], 's': state(u)} for u in units1},
 'dump2': {key(u): {'t': u['t'], 'c': 1 if u['con'] else 0, 'f': FILL[u['fill']], 's': state(u)} for u in units2},
 'pin': {k: state(m1[k]) for k in sorted(PIN)},
}
json.dump(info, open(os.path.join(HERE, 'expect.json'), 'w'), ensure_ascii=False, indent=0)
print('1차 세대', info['v1']['units'], '체결', info['v1']['con'], '타입', info['v1']['types'], '노랑', info['v1']['yellow'], '주황', info['v1']['orange'])
print('1차 위반: 쿡탑', v1[0], '/ 에어컨', v1[1])
print('2차 세대', info['v2']['units'], '체결', info['v2']['con'], '| 조합 변경', len(chgA), '건 | 가전 변경', len(chgB), '건 | 신규체결', len(newly), '| 전매', len(resale), '| 추가', len(adds), '| 해지', len(removed))
print('2차 예상: 바뀐 항목', info['v2']['nItems'], '건 ·', info['v2']['nUnits'], '세대 / 색칠 누락', NOCOLOR, '/ 메모 적힌 가전 변경', len(note2), 'of', len(chgB))
print('2차 위반: 쿡탑', v2[0], '/ 에어컨', v2[1])
print(collections.Counter(x[1] for x in exp_items))
print('파일', os.listdir(OUT))
