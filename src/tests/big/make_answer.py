"""대형 더미 정답표 (사이트에서 확인할 순서·예상 결과·2차 바뀐 내용 전체 목록·연계 위반 세대)"""
import json, re, collections, openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

E = json.load(open('expect.json', encoding='utf-8'))
v1, v2, d1, d2 = E['v1'], E['v2'], E['dump1'], E['dump2']
FLAG = {'#FFFF00': '26년 10월까지 변경계약한 세대', '#FFC000': '분양사무소 원본 오류를 현장에서 수정한 세대', '': ''}
NC = lambda s: re.sub(r'^\d+\.\s*', '', s or '')
ND = lambda s: re.sub(r'^(\d{4})/(\d{2})/(\d{2})$', r'\1-\2-\3', s or '')
nkey = lambda k: tuple(int(x) for x in k.split('-'))
# 반영 후 사이트 상태 = 2차 세대 + 새 자료에 없는 2세대(1차 상태 그대로)
after = dict(d2); after.update({k: d1[k] for k in v2['removed']})
cnt = lambda d, f: sum(1 for u in d.values() if f(u))
fl1 = collections.Counter(u['f'] for u in d1.values()); fla = collections.Counter(u['f'] for u in after.values())

thin = Side(style='thin', color='FFB8C2D0'); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
HF = PatternFill('solid', fgColor='FF1F3A5F'); SF = PatternFill('solid', fgColor='FFEAF0F8'); YF = PatternFill('solid', fgColor='FFFFF6BF')
WR = Alignment(wrap_text=True, vertical='center'); CT = Alignment(horizontal='center', vertical='center', wrap_text=True)
def head(ws, r, vals, widths=None):
    for i, v in enumerate(vals, 1):
        c = ws.cell(r, i, v); c.font = Font(bold=True, color='FFFFFFFF'); c.fill = HF; c.alignment = CT; c.border = BOX
    if widths:
        for i, w in enumerate(widths, 1): ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w
def row(ws, r, vals, fill=None, bold=False, center=()):
    for i, v in enumerate(vals, 1):
        c = ws.cell(r, i, v); c.border = BOX; c.alignment = CT if i in center else WR
        if fill: c.fill = fill
        if bold: c.font = Font(bold=True)
import math
def est_lines(text, width):
    n = 0
    for ln in str(text).split('\n'):
        w = sum(1.75 if ord(ch) > 0x2E80 else 1.0 for ch in ln)
        n += max(1, math.ceil(w / (width * 0.98)))
    return n
def page(ws, landscape=True):
    ws.page_setup.orientation = 'landscape' if landscape else 'portrait'; ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_options.horizontalCentered = True; ws.page_margins.left = ws.page_margins.right = 0.4

wb = openpyxl.Workbook()
# ── 1. 확인 순서 ──
ws = wb.active; ws.title = '확인 순서'
ws['A1'] = '대형 더미 정답표 · 테스트 단지 K (가짜 자료)'; ws['A1'].font = Font(bold=True, size=15)
ws['A2'] = '원본 형별계약내역과 같은 서식(3줄 병합 머리글 · 계약미체결/계약체결 열 · 1/0 표시 · 노란/주황 행 · 합계 행 · 집계표/공구별/최초원본 시트)에 단지·타입·옵션만 새로 짠 자료입니다.'
ws['A3'] = f"단지: 12개 동(1공구 101~106동, 2공구 107~112동) · 9개 타입(59A·59B·72·84A·84B·84C·101·125·147P) · 옵션 14개(열 {v1['cols']}개, 타입 한정 옵션 4개 포함) · 1차 {v1['units']:,}세대 / 2차 {v2['units']:,}세대"
for a in ('A2', 'A3'): ws[a].font = Font(size=10, color='FF555555')
head(ws, 5, ['단계', '할 일', '사이트에서 보여야 할 결과'], [6, 46, 92])
steps = [
 ('1차', '관리 → 파일 가져오기에서 「더미_형별계약내역_테스트단지K_1차.xlsx」 올리기 (지금 다른 단지가 열려 있어도 됨)',
  f"인식 결과: {v1['units']:,}세대, 옵션 14개, 색상 표시 2종 · 시트는 「형별계약내역 (현장편집본)(전체) — {v1['units']:,}세대」가 자동 선택\n가져오기 방식 기본값: 「새 단지로 추가」 (동·호는 기존 단지와 57% 겹치지만 옵션 구성이 달라 다른 단지로 판단)"),
 ('', '단지 이름을 「테스트 단지 K」로 적고 「1,486세대 가져오기」',
  f"현황: 전체 {v1['units']:,}세대 · 옵션계약 체결 {v1['con']:,} (72.1%) · 미체결 {v1['units'] - v1['con']} · 옵션 항목 14\n색상 표시: {FLAG['#FFFF00']} {fl1['#FFFF00']}세대 / {FLAG['#FFC000']} {fl1['#FFC000']}세대 (엑셀 1행 안내문에서 이름을 가져옴)\n변경 전 선택(0 표시)이 남은 세대: {v1['prevUnits']}세대"),
 ('', '현황 → 유상옵션 집계표 (타입별 · 세대 수)', "엑셀 「집계표」 시트의 숫자와 모든 칸이 같아야 함 (예: 84A 발코니 확장 195, 125 침실2+3 설치 48, 147P 조경+파고라 3)"),
 ('', '세대 비교 → 동 「전체」 누르기 → 옵션 조건 추가: 발코니 확장 = 비확장, 시스템 에어컨 = 전실(5대)',
  '조건에 맞는 4세대: ' + ', '.join(k for k, t in v1['viol'] if '에어컨' in t) + '  ← 확장 세대만 가능한 옵션 (연계 위반)'),
 ('', '같은 방법으로: 쿡탑 = 4구 인덕션, 전기용량 증설 = 미신청',
  '조건에 맞는 3세대: ' + ', '.join(k for k, t in v1['viol'] if '인덕션' in t) + '  ← 4구 인덕션은 증설 필수 (연계 위반)'),
 ('2차', '테스트 단지 K가 열린 상태에서 「더미_형별계약내역_테스트단지K_2차.xlsx」 올리기',
  f"가져오기 방식 기본값: 「현재 단지(테스트 단지 K)에 바뀐 내용만 반영」\n바뀐 항목 {v2['nItems']}건 · {v2['nUnits']}세대 / 새 세대 {len(v2['adds'])} / 새 자료에 없는 세대 {len(v2['removed'])} · 그대로 둠\n내역: 변경계약 30세대 · 미체결→체결 20세대 · 전매(계약자 변경) 6세대 · 추가 계약 8세대 · 해지 2세대 (전체 목록은 「2차 바뀐 내용」 시트)"),
 ('', f"「바뀐 {v2['nItems']}건 · 새 세대 8 반영」 누르기",
  f"변경 이력 화면으로 이동, 작업 1건 기록\n세대 {len(after):,} (2차 {v2['units']:,} + 해지 2세대는 지우지 않고 남김) · 옵션계약 체결 {cnt(after, lambda u: u['c'] == 1):,}\n색상 표시: {FLAG['#FFFF00']} {fla['#FFFF00']}세대 / {FLAG['#FFC000']} {fla['#FFC000']}세대 (변경계약 세대와 추가 세대에 노란색이 자동으로 붙음)\n미체결→체결 세대에는 '변경 전 선택'이 남지 않고, 변경계약 세대에는 이전 선택이 남음"),
 ('', 'Ctrl+Z 또는 위쪽 「되돌리기」', f"반영 전(1차) 상태로 그대로 돌아감: {v1['units']:,}세대, 체결 {v1['con']:,}"),
]
r = 6
for s in steps:
    row(ws, r, list(s), fill=SF if s[0] else None, center=(1,)); ws.row_dimensions[r].height = 15.5 * max(2, est_lines(s[1], 46), est_lines(s[2], 92)) + 6; r += 1
r += 1
ws.cell(r, 1, '참고').font = Font(bold=True); r += 1
for t in ['이 자료로 확인한 결과(자동 시험): 1차 1,486세대 전부 타입·계약자·날짜·체결 여부·옵션 선택·변경 전 선택·색상까지 엑셀과 일치, 2차 반영 후 1,492세대 전부 2차 파일과 일치, 되돌리기 후 1차와 일치.',
          '계약자명·단지명은 모두 지어낸 이름입니다. 실제 고객 정보가 아닙니다.',
          '「분양사무소최초원본」 시트는 변경계약 전 상태(1,474세대)라 세대 수가 적어서 자동으로 선택되지 않습니다. 시트를 바꿔 고르면 최초원본 기준으로도 가져올 수 있습니다.']:
    ws.cell(r, 2, '• ' + t).alignment = WR; ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3); ws.row_dimensions[r].height = 15.5 * est_lines('• ' + t, 138) + 4; r += 1
ws.freeze_panes = 'A6'; page(ws)

# ── 2. 2차 바뀐 내용 ──
ws = wb.create_sheet('2차 바뀐 내용')
cat = {}
for k, *_ in v2['changes']: cat[k] = '변경계약'
for k in v2['newly']: cat[k] = '미체결→체결'
for k, *_ in v2['resale']: cat[k] = '전매(계약자 변경)'
rows = []
for k, kind, lab, a, b in v2['items']:
    if kind == 'flag': a, b = FLAG[a], FLAG[b]
    elif kind == 'opt': a, b = NC(a), NC(b)
    else: a, b = ND(a), ND(b)
    rows.append((k, cat.get(k, ''), lab, a or '—', b or '—'))
for k, t in v2['adds']: rows.append((k, '추가 계약', '세대', '—', f'새로 추가 ({t}타입)'))
for k in v2['removed']: rows.append((k, '해지', '세대', '있음', '새 자료에 없음 → 그대로 둠'))
order = {}
rows.sort(key=lambda x: (nkey(x[0]), order.setdefault(x, len(order))))
ws['A1'] = f"2차 파일을 「바뀐 내용만 반영」으로 올렸을 때 나와야 할 목록 · 바뀐 항목 {v2['nItems']}건 · {v2['nUnits']}세대 + 새 세대 8 + 새 자료에 없는 세대 2"; ws['A1'].font = Font(bold=True, size=12)
head(ws, 3, ['세대', '구분', '항목', '1차(지금)', '2차(새 자료)'], [11, 16, 34, 30, 34])
for i, x in enumerate(rows, 4): row(ws, i, list(x), fill=YF if x[1] in ('추가 계약', '해지') else None, center=(1, 2)); ws.row_dimensions[i].height = 15.5 * max(1, est_lines(x[2], 34), est_lines(x[3], 30), est_lines(x[4], 34)) + 3
ws.auto_filter.ref = f'A3:E{3 + len(rows)}'; ws.freeze_panes = 'A4'; page(ws, landscape=False)
tot = collections.Counter(x[1] for x in rows)

# ── 3. 연계 위반 세대 ──
ws = wb.create_sheet('연계 위반 세대')
ws['A1'] = '일부러 넣은 연계 옵션 위반 7세대 (나머지 세대는 규칙을 지킴)'; ws['A1'].font = Font(bold=True, size=12)
head(ws, 3, ['세대', '타입', '위반 내용', '현재 선택', '찾는 조건 (세대 비교 → 동 전체 → 옵션 조건)'], [11, 8, 34, 44, 52])
for i, (k, t) in enumerate(v1['viol'], 4):
    u = d1[k]
    if '에어컨' in t: now, how = f"발코니 확장: {NC(u['s']['발코니 확장'])} / 시스템 에어컨: {u['s']['시스템 에어컨']}", '발코니 확장 = 비확장 + 시스템 에어컨 = 전실(5대)'
    else: now, how = f"쿡탑: {u['s']['쿡탑']} / 전기용량 증설: {u['s']['전기용량 증설']}", '쿡탑 = 4구 인덕션 + 전기용량 증설 = 미신청'
    row(ws, i, [k, u['t'], t, now, how], center=(1, 2)); ws.row_dimensions[i].height = 15.5 * max(1, est_lines(now, 44), est_lines(t, 34)) + 4
ws.cell(12, 1, '규칙: ① 시스템 에어컨 전실(5대)은 발코니 확장 세대만 선택 가능  ② 쿡탑 4구 인덕션은 전기용량 증설(+3kW) 신청 필수').font = Font(size=10, color='FF555555')
page(ws)

# ── 4. 파일 구성 ──
ws = wb.create_sheet('파일 구성')
head(ws, 1, ['시트', '내용'], [36, 90])
for i, (a, b) in enumerate([
    ('집계표', '타입별 세대수 · 옵션계약 체결 수 · 유상 선택지별 세대 수 (사이트의 타입별 집계표와 맞춰 볼 기준)'),
    ('기존대비증가량집계표', '분양사무소 최초원본 대비 타입별 당초 · 변경 · 증감 (증감은 수식)'),
    ('형별계약내역 (현장편집본)(전체)', f"사이트가 읽는 본 자료. 1차 {v1['units']:,}세대 / 2차 {v2['units']:,}세대, 7행 합계는 SUM 수식"),
    ('형별계약내역(현장편집본)(1공구)·(2공구)', '전체 시트를 101~106동 / 107~112동으로 나눈 것'),
    ('형별계약내역(분양사무소최초원본)', f"변경계약 전 원본 {v1['orig']:,}세대 (현장에서 나중에 추가된 12세대 없음, 노란색·0 표시 없음)"),
    ('표시 방법', '계약미체결 세대는 각 옵션의 「계약미체결」 열에 1, 체결 세대는 고른 선택지 열에 1. 변경계약 세대는 이전 선택지 열에 0을 남기고 행 전체를 노란색으로 칠함. 타입에 해당하지 않는 옵션은 빈칸.'),
], 2): row(ws, i, [a, b]); ws.row_dimensions[i].height = 15.5 * max(1, est_lines(b, 90), est_lines(a, 36)) + 4
page(ws)
wb.save('대형더미_정답표.xlsx')
print('rows', len(rows), tot, 'after', len(after), cnt(after, lambda u: u['c'] == 1), fla)
