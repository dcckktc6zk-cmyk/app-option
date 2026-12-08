"""다른 현장에 있을 법한 양식 점검용 가상 파일 — 같은 24세대·4옵션 자료를 양식만 바꿔 여러 벌로 씀 + 정답(expect.json)"""
import openpyxl, random, json, os, subprocess, shutil, html
from openpyxl.styles import PatternFill, Alignment, Font
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'v'); shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
rng = random.Random(7)
OPTS = [('발코니 확장', ['비확장', '확장']), ('쿡탑', ['가스쿡탑', '하이브리드', '인덕션']), ('시스템에어컨', ['미설치', '2대', '3대']), ('현관중문', ['미설치', '설치'])]
NAMES = ['김민준', '이서연', '박도윤', '최하은', '정시우', '강지우', '조예준', '윤수아', '장주원', '임지민', '한하준', '오서윤', '서지호', '신채원', '권건우', '황다은', '안우진', '송유나', '류현우', '전소율', '홍선우', '고예린', '문연우', '양지안']
U = []
for d in (101, 102):
    for fl in range(2, 8):
        for ln in (1, 2):
            s = {o: rng.choice(ch) for o, ch in OPTS}
            U.append(dict(d=d, fl=fl, ln=ln, h=f'{fl}{ln:02d}', t='84A' if ln == 1 else '59B', n=NAMES[len(U)], s=s))
YEL = {'101-301', '102-502', '102-701'}
key = lambda u: f"{u['d']}-{u['h']}"
YF = PatternFill('solid', fgColor='FFFFFF00')
def wb_rows(rows, path, merges=(), fills=None, sheet='옵션현황'):
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = sheet
    for r, row in enumerate(rows, 1):
        for c, v in enumerate(row, 1):
            if v is not None and v != '': ws.cell(r, c, v)
    for m in merges: ws.merge_cells(m)
    for r, (c1, c2) in (fills or {}).items():
        for c in range(c1, c2 + 1): ws.cell(r, c).fill = YF
    wb.save(path)
E = {}
def exp(name, units=None, rename=None, note=''):
    us = units or U; out = {}
    for u in us:
        s = {}
        for o, ch in OPTS:
            v = u['s'][o]
            if rename and o in rename: v = rename[o](v)
            s[o] = v
        out[key(u)] = {'t': u['t'], 'n': u['n'], 's': s}
    E[name] = {'units': out, 'note': note}

# V01 가로형, 칸에 선택값 글자
H = ['동', '호', '타입', '계약자'] + [o for o, _ in OPTS]
rows = [H] + [[str(u['d']), u['h'], u['t'], u['n']] + [u['s'][o] for o, _ in OPTS] for u in U]
wb_rows(rows, f'{OUT}/V01_가로형_글자.xlsx'); exp('V01_가로형_글자.xlsx', note='기준: 지금도 되는 양식')
# V02 가로형, 병합 머리글(옵션명/선택지) + O 표시 + 노란 행
def mark_rows(mark='O', blank=''):
    r1 = ['동', '호', '타입', '계약자']; r2 = ['', '', '', '']; merges = []; col = 5
    for o, ch in OPTS:
        r1 += [o] + [''] * (len(ch) - 1); r2 += ch
        if len(ch) > 1: merges.append(f'{openpyxl.utils.get_column_letter(col)}1:{openpyxl.utils.get_column_letter(col + len(ch) - 1)}1')
        col += len(ch)
    for c in range(1, 5): merges.append(f'{openpyxl.utils.get_column_letter(c)}1:{openpyxl.utils.get_column_letter(c)}2')
    rows = [r1, r2]
    for u in U:
        row = [str(u['d']), u['h'], u['t'], u['n']]
        for o, ch in OPTS: row += [mark if u['s'][o] == c else blank for c in ch]
        rows.append(row)
    return rows, merges
rows, merges = mark_rows(); W = len(rows[0])
fills = {i + 3: (1, W) for i, u in enumerate(U) if key(u) in YEL}
wb_rows(rows, f'{OUT}/V02_표시_병합머리글.xlsx', merges, fills); exp('V02_표시_병합머리글.xlsx', note='기준: 지금도 되는 양식 (노란 행 3개)')
# V03 동·타입 열을 세로로 병합 (동별로 한 칸, 같은 타입이 이어지면 한 칸)
U3 = sorted(U, key=lambda u: (u['d'], u['ln'], u['fl']))
rows = [H] + [[str(u['d']), u['h'], u['t'], u['n']] + [u['s'][o] for o, _ in OPTS] for u in U3]
merges = []; r = 2
for d in (101, 102):
    n = sum(1 for u in U3 if u['d'] == d); merges.append(f'A{r}:A{r + n - 1}')
    for ln in (1, 2):
        m = sum(1 for u in U3 if u['d'] == d and u['ln'] == ln); merges.append(f'C{r}:C{r + m - 1}'); r += m
for i, row in enumerate(rows[1:], 2):
    pass
wb = openpyxl.Workbook(); ws = wb.active; ws.title = '옵션현황'
for ri, row in enumerate(rows, 1):
    for ci, v in enumerate(row, 1): ws.cell(ri, ci, v)
for m in merges: ws.merge_cells(m)        # 병합하면 첫 칸만 값이 남음 (엑셀과 같음)
wb.save(f'{OUT}/V03_동타입_세로병합.xlsx'); exp('V03_동타입_세로병합.xlsx', note='동·타입 칸이 세로로 병합')
# V04 동은 각 동 첫 줄에만 (병합 없이 빈칸)
rows = [H]; last = None
for u in U3:
    rows.append([str(u['d']) if u['d'] != last else '', u['h'], u['t'], u['n']] + [u['s'][o] for o, _ in OPTS]); last = u['d']
wb_rows(rows, f'{OUT}/V04_동_첫줄만.xlsx'); exp('V04_동_첫줄만.xlsx', note='동이 첫 줄에만 적힘')
# V05 동호 합친 7자리 (1010201)
rows = [['동호수', '타입', '계약자'] + [o for o, _ in OPTS]] + [[f"{u['d']}{u['h'].zfill(4)}", u['t'], u['n']] + [u['s'][o] for o, _ in OPTS] for u in U]
wb_rows(rows, f'{OUT}/V05_동호_7자리.xlsx'); exp('V05_동호_7자리.xlsx', note='동호가 숫자 7자리로 붙어 있음')
# V06 동호 합친 '101.201'
rows = [['동호', '타입', '계약자'] + [o for o, _ in OPTS]] + [[f"{u['d']}.{u['h']}", u['t'], u['n']] + [u['s'][o] for o, _ in OPTS] for u in U]
wb_rows(rows, f'{OUT}/V06_동호_점.xlsx'); exp('V06_동호_점.xlsx', note='동호가 점으로 구분')
# V07 층·라인 분리 (호 칸에는 라인 번호만)
rows = [['동', '층', '호', '타입', '계약자'] + [o for o, _ in OPTS]] + [[str(u['d']), str(u['fl']), str(u['ln']), u['t'], u['n']] + [u['s'][o] for o, _ in OPTS] for u in U]
wb_rows(rows, f'{OUT}/V07_층라인_분리.xlsx'); exp('V07_층라인_분리.xlsx', note='층과 호(라인)가 따로')
# V08 표시가 '신청' 글자
rows, merges = mark_rows('신청'); wb_rows(rows, f'{OUT}/V08_표시_신청.xlsx', merges); exp('V08_표시_신청.xlsx', note="선택 표시가 '신청'")
# V09 표시가 ■ / □
rows, merges = mark_rows('■', '□'); wb_rows(rows, f'{OUT}/V09_표시_네모.xlsx', merges); exp('V09_표시_네모.xlsx', note='선택 ■, 미선택 □')
# V10 옵션마다 '선택여부·금액' 또는 '선택내용·금액' 두 칸
PRICE = {'발코니 확장': 9500000, '쿡탑': {'가스쿡탑': 0, '하이브리드': 350000, '인덕션': 450000}, '시스템에어컨': {'미설치': 0, '2대': 3200000, '3대': 4500000}, '현관중문': 1200000}
r1 = ['동', '호', '타입', '계약자']; r2 = ['', '', '', '']; merges = [f'{c}1:{c}2' for c in 'ABCD']; col = 5
for o, _ in OPTS:
    r1 += [o, '']; r2 += ['선택여부' if o in ('발코니 확장', '현관중문') else '선택내용', '금액(원)']
    merges.append(f'{openpyxl.utils.get_column_letter(col)}1:{openpyxl.utils.get_column_letter(col + 1)}1'); col += 2
rows = [r1, r2]
for u in U:
    row = [str(u['d']), u['h'], u['t'], u['n']]
    for o, ch in OPTS:
        v = u['s'][o]
        if o == '발코니 확장': row += ['O' if v == '확장' else 'X', f"{PRICE[o]:,}" if v == '확장' else '0']
        elif o == '현관중문': row += ['O' if v == '설치' else 'X', f"{PRICE[o]:,}" if v == '설치' else '0']
        else: row += [v, f"{PRICE[o][v]:,}"]
    rows.append(row)
wb_rows(rows, f'{OUT}/V10_선택_금액_두칸.xlsx', merges)
exp('V10_선택_금액_두칸.xlsx', rename={'발코니 확장': lambda v: '선택' if v == '확장' else '미선택', '현관중문': lambda v: '선택' if v == '설치' else '미선택'}, note="옵션마다 '선택여부(O/X)·금액' 두 칸")
# V11 한 시트에 동별 블록 (제목 '101동' + 머리글, 동 열 없음)
rows = [['데모단지 유상옵션 신청 현황']]
for d in (101, 102):
    rows += [[], [f'{d}동'], ['호', '타입', '계약자'] + [o for o, _ in OPTS]]
    rows += [[u['h'], u['t'], u['n']] + [u['s'][o] for o, _ in OPTS] for u in U if u['d'] == d]
wb_rows(rows, f'{OUT}/V11_동별_블록.xlsx'); exp('V11_동별_블록.xlsx', note="한 시트에 동마다 '101동' 제목과 표")
# V12 행·열 뒤바뀜 (세대가 가로로)
rows = [['구분'] + [key(u) for u in U], ['타입'] + [u['t'] for u in U], ['계약자'] + [u['n'] for u in U]] + [[o] + [u['s'][o] for u in U] for o, _ in OPTS]
wb_rows(rows, f'{OUT}/V12_행열_뒤바뀜.xlsx'); exp('V12_행열_뒤바뀜.xlsx', note='세대가 가로(열)로, 옵션이 세로(행)로')
# V13 웹 시스템에서 받은 '엑셀'(실제로는 HTML 표), 동 칸 rowspan, 노란 행
h = ['<html><head><meta charset="utf-8"></head><body><table border="1">', '<tr>' + ''.join(f'<th>{x}</th>' for x in H) + '</tr>']
for d in (101, 102):
    us = [u for u in U3 if u['d'] == d]
    for i, u in enumerate(us):
        bg = ' bgcolor="#FFFF00"' if key(u) in YEL else ''
        cells = (f'<td rowspan="{len(us)}">{d}</td>' if i == 0 else '') + ''.join(f'<td>{html.escape(str(x))}</td>' for x in [u['h'], u['t'], u['n']] + [u['s'][o] for o, _ in OPTS])
        h.append(f'<tr{bg}>{cells}</tr>')
h.append('</table></body></html>')
open(f'{OUT}/V13_웹시스템_HTML엑셀.xls', 'w', encoding='utf-8').write('\n'.join(h)); exp('V13_웹시스템_HTML엑셀.xls', note='확장자는 .xls인데 내용은 HTML 표 (동 rowspan, 노란 행)')
# V14 / V15 구형 엑셀(.xls) — LibreOffice로 변환 (V02: 병합 머리글·표시·노란 행 / V03: 동·타입 세로 병합)
tmp = os.path.join(HERE, 'xls_tmp'); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
for src, dst in (('V02_표시_병합머리글.xlsx', 'V14_구형엑셀_표시.xls'), ('V03_동타입_세로병합.xlsx', 'V15_구형엑셀_세로병합.xls'), ('V01_가로형_글자.xlsx', 'V15b_구형엑셀_글자.xls')):
    shutil.copy(f'{OUT}/{src}', f'{tmp}/in.xlsx')
    subprocess.run(['soffice', '--headless', '--convert-to', 'xls', '--outdir', tmp, f'{tmp}/in.xlsx'], check=True, capture_output=True, timeout=120)
    shutil.move(f'{tmp}/in.xls', f'{OUT}/{dst}')
    E[dst] = dict(E[src]); E[dst]['note'] = '구형 엑셀(.xls) — ' + E[src]['note']
shutil.rmtree(tmp)
# V16 인쇄용: 제목·출력일, 동마다 머리글 반복, 동별 소계 행
rows = [['데모단지 유상옵션 계약 현황'], ['출력일: 2026-11-27', '', '', '단위: 세대']]
for d in (101, 102):
    rows.append(H)
    us = [u for u in U if u['d'] == d]
    rows += [[str(d), u['h'], u['t'], u['n']] + [u['s'][o] for o, _ in OPTS] for u in us]
    rows.append([f'{d}동 소계', f'{len(us)}세대', '', ''] + [''] * len(OPTS))
rows.append(['합계', f'{len(U)}세대'])
wb_rows(rows, f'{OUT}/V16_인쇄용_머리글반복_소계.xlsx'); exp('V16_인쇄용_머리글반복_소계.xlsx', note='제목·출력일, 동마다 머리글 반복, 소계·합계 행')
# V17 영문 머리글
rows = [['Dong', 'Ho', 'Type', 'Name'] + [o for o, _ in OPTS]] + [[str(u['d']), u['h'], u['t'], u['n']] + [u['s'][o] for o, _ in OPTS] for u in U]
wb_rows(rows, f'{OUT}/V17_영문머리글.xlsx'); exp('V17_영문머리글.xlsx', note='Dong/Ho/Type/Name')
# V18 옵션마다 시트 하나 (시트 이름 = 옵션, 칸 이름은 '선택내용')
wb = openpyxl.Workbook(); wb.remove(wb.active)
for o, _ in OPTS:
    ws = wb.create_sheet(o.replace(' ', ''))
    for ri, row in enumerate([['동', '호', '타입', '계약자', '선택내용']] + [[str(u['d']), u['h'], u['t'], u['n'], u['s'][o]] for u in U], 1):
        for ci, v in enumerate(row, 1): ws.cell(ri, ci, v)
wb.save(f'{OUT}/V18_옵션별_시트.xlsx'); exp('V18_옵션별_시트.xlsx', note="시트마다 옵션 하나, 칸 이름이 '선택내용' (시트를 모두 합쳐야 함)")

# ── 2차 점검분 ──
# V19 동·호에 '동', '호' 글자가 붙음
rows = [H] + [[f"{u['d']}동", f"{u['h']}호", u['t'], u['n']] + [u['s'][o] for o, _ in OPTS] for u in U]
wb_rows(rows, f'{OUT}/V19_동호_글자붙음.xlsx'); exp('V19_동호_글자붙음.xlsx', note="'101동', '201호'처럼 글자가 붙음")
# V20 탭으로 구분된 텍스트인데 확장자가 .xls (오래된 시스템의 '엑셀 내려받기')
open(f'{OUT}/V20_텍스트인데_xls.xls', 'w', encoding='cp949').write('\r\n'.join('\t'.join(map(str, r)) for r in [H] + [[str(u['d']), u['h'], u['t'], u['n']] + [u['s'][o] for o, _ in OPTS] for u in U]))
exp('V20_텍스트인데_xls.xls', note='탭 구분 텍스트(CP949)인데 확장자가 .xls')
# V21 엑셀 '웹 페이지로 저장' 꼴: EUC-KR, 배경색이 CSS 클래스에
h = ['<html><head><meta http-equiv="Content-Type" content="text/html; charset=ks_c_5601-1987"><style>.xl65{mso-style-parent:style0;background:yellow;mso-pattern:auto none;} .xl66{border:.5pt solid windowtext;}</style></head><body><table>',
     '<tr>' + ''.join(f'<td class="xl66">{x}</td>' for x in H) + '</tr>']
for u in U:
    c = 'xl65' if key(u) in YEL else 'xl66'
    h.append('<tr>' + ''.join(f'<td class="{c}">{html.escape(str(x))}</td>' for x in [u['d'], u['h'], u['t'], u['n']] + [u['s'][o] for o, _ in OPTS]) + '</tr>')
h.append('</table></body></html>')
open(f'{OUT}/V21_웹페이지저장_EUCKR.xls', 'wb').write('\n'.join(h).encode('cp949'))
exp('V21_웹페이지저장_EUCKR.xls', note='엑셀 웹 페이지 저장 꼴 (EUC-KR, CSS 클래스 배경색)')
# V22 .xlsx 파일인데 이름만 .xls
shutil.copy(f'{OUT}/V01_가로형_글자.xlsx', f'{OUT}/V22_이름만_xls.xls'); exp('V22_이름만_xls.xls', note='내용은 .xlsx인데 확장자만 .xls')
# V23 블록 제목에 기호: '■ 101동 (84A·59B)'
rows = [['데모단지 유상옵션 신청 현황']]
for d in (101, 102):
    rows += [[], [f'■ {d}동 (84A·59B)'], ['호', '타입', '계약자'] + [o for o, _ in OPTS]]
    rows += [[u['h'], u['t'], u['n']] + [u['s'][o] for o, _ in OPTS] for u in U if u['d'] == d]
    rows.append([f'{d}동 소계', '12세대'])
wb_rows(rows, f'{OUT}/V23_블록제목_기호.xlsx'); exp('V23_블록제목_기호.xlsx', note="블록 제목 '■ 101동 (84A·59B)', 블록마다 소계")
# V24 동마다 시트 하나, 시트 이름은 Sheet1·Sheet2, 동은 시트 제목 줄에만
wb = openpyxl.Workbook(); wb.remove(wb.active)
for i, d in enumerate((101, 102), 1):
    ws = wb.create_sheet(f'Sheet{i}')
    for ri, row in enumerate([[f'{d}동 유상옵션 현황'], [], ['호', '타입', '계약자'] + [o for o, _ in OPTS]] + [[u['h'], u['t'], u['n']] + [u['s'][o] for o, _ in OPTS] for u in U if u['d'] == d], 1):
        for ci, v in enumerate(row, 1): ws.cell(ri, ci, v)
wb.save(f'{OUT}/V24_동별시트_제목에만동.xlsx'); exp('V24_동별시트_제목에만동.xlsx', note='동마다 시트(Sheet1·2), 동은 각 시트 제목에만')

# ── V25·V26 층 × 라인 배치도형 ('동별 옵션 정리표'): 층이 행, 호 라인이 열 묶음(타입 + 옵션 칸), 고른 옵션 이름을 칸에 적음 ──
LR = random.Random(25)
GF, RF2 = PatternFill('solid', fgColor='FF92D050'), Font(color='FFFF0000')
LCODE = {'84A': ['1-1', '4', '4+1'], '84E': ['1', '2'], '59A': ['1-2', '4'], '59AT': ['4'], '59B': ['1', '4'], '84AT': ['4']}
ROOM = {'84A': '알파룸', '84E': '알파룸', '84AT': '알파룸', '59A': '파우더', '59AT': '파우더', '59B': '파우더'}
def lay_unit(t, multi=False):
    ch = {'room': LR.random() < 0.6, 'int': LR.random() < 0.7, 'kit': LR.random() < 0.6, 'k4': LR.choice(['전동커튼', '붙박이장', '']), 'door': LR.random() < 0.8, 'sis': LR.choice(LCODE[t] + [''])}
    if multi: ch['k4'] = 'both'
    return ch
def lay_cells(t, ch):
    k4 = '전동커튼\n붙박이장' if ch['k4'] == 'both' else ch['k4']
    return [t, ROOM[t] if ch['room'] else '', '인테리어\nUP' if ch['int'] else '', '주방\nUP' if ch['kit'] else '', k4, '중문' if ch['door'] else '', ('시스\n' + ch['sis']) if ch['sis'] else '']
def lay_expect(units, legend):   # units: [(key, type, ch, block)] — 앱 규칙: 이 시트에서 아무도 안 고른 타입은 (1-pr)^n < 1% 이면 해당 없음
    opts = ['알파룸', '파우더', '인테리어 UP', '주방 UP', '전동커튼', '붙박이장', '중문', '시스템에어컨']
    def val(o, t, ch, b):
        if o in ('알파룸', '파우더'): return '선택' if ROOM[t] == o and ch['room'] else None
        if o == '인테리어 UP': return '선택' if ch['int'] else None
        if o == '주방 UP': return '선택' if ch['kit'] else None
        if o == '전동커튼': return '선택' if ch['k4'] in ('전동커튼', 'both') else None
        if o == '붙박이장': return '선택' if ch['k4'] in ('붙박이장', 'both') else None
        if o == '중문': return '선택' if ch['door'] else None
        if ch['sis']: d = legend.get((b, ch['sis'])); return f"{ch['sis']} ({d})" if d else ch['sis']
        return None
    raw = {(k, o): val(o, t, ch, b) for k, t, ch, b in units for o in opts}
    out = {}
    for o in opts:
        picked = [(k, t) for k, t, ch, b in units if raw[(k, o)] is not None]
        tw = {t for _, t in picked}; inw = [k for k, t, ch, b in units if t in tw]; pr = len(picked) / len(inw) if inw else 0
        tn = {}; [tn.__setitem__(t, tn.get(t, 0) + 1) for _, t, _, _ in units]
        for k, t, ch, b in units:
            v = raw[(k, o)]
            if v is None and picked: v = '미선택' if (t in tw or (1 - pr) ** tn[t] >= 0.01) else None
            out.setdefault(k, {'t': t, 'n': '', 's': {}})['s'][o] = v
    return out
def lay_sheet(wb, title, dong, top, lines, nums, legend, with_ho=True, sheet=None):
    ws = wb.create_sheet(sheet or title); ws.cell(1, 1, f'{dong}동 옵션 정리표'); ws.merge_cells('A1:F3'); ws.cell(3, 10, '2026-01-12')
    R0 = 6; frow = {f: R0 + (top - f) for f in range(top, 0, -1)}
    for f, r in frow.items(): ws.cell(r, 1, f'{f}F')
    units = []
    for bi, plan in enumerate(lines):
        c0 = 2 + bi * 7
        for item in plan:   # ('u', floor, type, multi) / ('club', floor) / ('pair', upper, lower, type, merged)
            if item[0] == 'club': ws.cell(frow[item[1]], c0, 'CLUB'); continue
            if item[0] == 'u':
                _, f, t, multi = item; ch = lay_unit(t, multi); cells = lay_cells(t, ch)
                for j, v in enumerate(cells):
                    if v: ws.cell(frow[f], c0 + j, v)
                units.append((f'{dong}-{f * 100 + nums[bi]}', t, ch, bi)); continue
            _, up, lo, t, merged = item; ch = lay_unit(t); cells = lay_cells(t, ch)
            ws.cell(frow[up], c0, t)
            if merged: ws.merge_cells(start_row=frow[up], start_column=c0, end_row=frow[lo], end_column=c0)
            for j, v in enumerate(cells[1:], 1):
                if v: ws.cell(frow[lo], c0 + j, v)
            units.append((f'{dong}-{lo * 100 + nums[bi]}', t, ch, bi))
    for r in frow.values():   # 꾸밈 색 (앱은 읽지 않음)
        for bi in range(len(lines)):
            c0 = 2 + bi * 7
            if ws.cell(r, c0).value: ws.cell(r, c0).fill = YF
            if ws.cell(r, c0 + 2).value: ws.cell(r, c0 + 2).fill = GF; ws.cell(r, c0 + 2).font = RF2
    fb = R0 + top + 1
    for (b, code), d in legend.items():   # 범례: 묶음마다 '시스코드 | 설명'
        k = [kk for (bb, kk) in legend if bb == b].index(code); ws.cell(fb + k, 2 + b * 7 + 2 * (k % 3), '시스' + code); ws.cell(fb + k, 3 + b * 7 + 2 * (k % 3), d)
    ws.cell(fb + 3, 1, '동'); ws.cell(fb + 3, 2, f'{dong}동')
    if with_ho:
        ws.cell(fb + 4, 1, '호수')
        for bi, n in enumerate(nums): ws.cell(fb + 4, 2 + bi * 7 + 3, str(n))
    ws.cell(fb + 5, 1, '타입')
    for bi in range(len(lines)): ws.cell(fb + 5, 2 + bi * 7, '84AT'); ws.cell(fb + 5, 3 + bi * 7, '대형\n드레스룸'); ws.cell(fb + 5, 4 + bi * 7, '인테리어\nUP')
    ws.cell(fb + 6, 1, '세대수')
    for bi in range(len(lines)): ws.cell(fb + 6, 2 + bi * 7, sum(1 for u in units if u[3] == bi))
    ws.cell(fb + 7, 2 + (len(lines) - 1) * 7, len(units))
    return units
wb = openpyxl.Workbook(); wb.remove(wb.active); exp25 = {}
for dong, nums in ((701, [1, 2, 3]), (702, [1, 2, 4])):   # 702동은 3라인이 없음(1·2·4)
    L1 = [('club', 12)] + [('u', f, '84A', dong == 701 and f == 5) for f in range(11, 1, -1)]
    L2 = [('u', f, '84A', False) for f in range(12, 1, -1)]
    L3 = [('pair', 12, 11, '59AT', True)] + [('u', f, '59A', False) for f in range(10, 1, -1)]
    leg = {(0, '1-1'): '거,주', (0, '4'): '거,주,침1~2', (1, '1-1'): '거,주', (1, '4'): '거,주 침1~2', (2, '1-2'): '거,침1'}
    us = lay_sheet(wb, f'동별 옵션 정리표({dong}동)', dong, 12, [L1, L2, L3], nums, leg)
    exp25.update(lay_expect(us, {(b, c): (d.replace(' ', ',') if ',' in d else d) for (b, c), d in leg.items()}))
wb.save(f'{OUT}/V25_배치도_동별시트.xlsx'); E['V25_배치도_동별시트.xlsx'] = {'units': exp25, 'note': '층 × 라인 배치도형, 동마다 시트(701·702동, 702동은 1·2·4라인), 맨 위 복층 병합, CLUB 칸, 범례, 세대수 줄, 한 칸에 두 옵션, 꾸밈 색'}
wb = openpyxl.Workbook(); wb.remove(wb.active)
L1 = [('pair', 8, 7, '84E', True), ('pair', 6, 5, '84E', True), ('pair', 4, 3, '84E', False), ('u', 2, '84E', False)]   # 두 층 세대(병합 / 병합 없이 위 줄에 타입만)
L2 = [('u', f, '59B', False) for f in range(8, 1, -1)]
us = lay_sheet(wb, '배치도', 703, 8, [L1, L2], [1, 2], {}, with_ho=False, sheet='배치도')
wb.save(f'{OUT}/V26_배치도_호수줄없음.xlsx'); E['V26_배치도_호수줄없음.xlsx'] = {'units': lay_expect(us, {}), 'note': '배치도형, 호수 줄 없음(왼쪽부터 1·2라인), 동은 제목에만, 두 층 세대(병합·병합 없음)'}
for k in E: E[k]['yellow'] = sorted(YEL) if k.startswith(('V02', 'V13', 'V14', 'V21')) else []
json.dump(E, open(os.path.join(HERE, 'expect.json'), 'w'), ensure_ascii=False, indent=0)
print(len(E), 'files:', sorted(os.listdir(OUT)))
