"""대형 더미(테스트 단지 K)를 여러 가지로 나눈 시험 파일: 옵션별 2·3분할, 공구별, 동별 시트(동 열 없음), 타입별 시트(타입 열 없음)"""
import openpyxl, copy, csv, os
from openpyxl.utils import get_column_letter as L
B = '../big/'
SRC1 = B + '더미_형별계약내역_테스트단지K_1차.xlsx'; SRC2 = B + '더미_형별계약내역_테스트단지K_2차.xlsx'
ALL = '형별계약내역 (현장편집본)(전체)'

def opt_spans(ws):
    """4행에 병합된 옵션 머리글 → [(이름, 시작열, 끝열)]"""
    out = []
    for mr in ws.merged_cells.ranges:
        if mr.min_row == 4 and mr.max_row == 4 and mr.min_col >= 7: out.append((ws.cell(4, mr.min_col).value, mr.min_col, mr.max_col))
    return sorted(out, key=lambda x: x[1])

def copy_cols(ws, keep, out_path, title=None, rows=None):
    """ws에서 열 목록 keep(원래 열 번호, 순서대로)만 새 파일로. rows: 남길 데이터 행 번호(8행부터) 필터"""
    wb = openpyxl.Workbook(); w2 = wb.active; w2.title = title or ws.title
    cmap = {c: i + 1 for i, c in enumerate(keep)}; W = len(keep)
    data_rows = [r for r in range(8, ws.max_row + 1) if rows is None or r in rows]
    rmap = {r: r for r in range(1, 8)}; rmap.update({r: 8 + i for i, r in enumerate(data_rows)})
    last = 7 + len(data_rows)
    for r, r2 in rmap.items():
        for c, c2 in cmap.items():
            src = ws.cell(r, c); dst = w2.cell(r2, c2)
            v = src.value
            if isinstance(v, str) and v.startswith('=SUM('): v = f'=SUM({L(c2)}8:{L(c2)}{last})'
            dst.value = v
            if src.has_style: dst.fill = copy.copy(src.fill); dst.font = copy.copy(src.font); dst.alignment = copy.copy(src.alignment); dst.border = copy.copy(src.border)
    for mr in ws.merged_cells.ranges:
        if mr.max_row > 7: continue
        cols = [c for c in range(mr.min_col, mr.max_col + 1) if c in cmap]
        if mr.min_row == 2: w2.merge_cells(start_row=2, start_column=1, end_row=2, end_column=W); continue
        if len(cols) == mr.max_col - mr.min_col + 1 and len(cols) > 0 and (len(cols) > 1 or mr.max_row > mr.min_row):
            w2.merge_cells(start_row=mr.min_row, start_column=cmap[cols[0]], end_row=mr.max_row, end_column=cmap[cols[-1]])
    for c, c2 in cmap.items(): w2.column_dimensions[L(c2)].width = ws.column_dimensions[L(c)].width or 8
    w2.freeze_panes = 'G8' if W >= 7 else None
    wb.save(out_path)

def opt_cols(spans, idx): return [c for i in idx for c in range(spans[i][1], spans[i][2] + 1)]
ID = list(range(1, 7))   # 형 동 호 계약일자 계약자명 옵션계약일자
os.makedirs('opt2', exist_ok=True); os.makedirs('opt3', exist_ok=True); os.makedirs('gong', exist_ok=True); os.makedirs('sheets', exist_ok=True); os.makedirs('nodong', exist_ok=True)
for tag, src in (('1차', SRC1), ('2차', SRC2)):
    wb = openpyxl.load_workbook(src); ws = wb[ALL]; sp = opt_spans(ws); assert len(sp) == 14, sp
    copy_cols(ws, ID + opt_cols(sp, range(0, 7)), f'opt2/테스트단지K_옵션A(구조·설비)_{tag}.xlsx', '형별계약내역')
    copy_cols(ws, ID + opt_cols(sp, range(7, 14)), f'opt2/테스트단지K_옵션B(마감·특화)_{tag}.xlsx', '형별계약내역')
    if tag == '1차':
        for k, rg in enumerate((range(0, 5), range(5, 10), range(10, 14)), 1): copy_cols(ws, ID + opt_cols(sp, rg), f'opt3/테스트단지K_옵션{k}.xlsx', '형별계약내역')
        # 공구별: 동 열 그대로, 행만 나눔
        dong = {r: str(ws.cell(r, 2).value or '') for r in range(8, ws.max_row + 1)}
        copy_cols(ws, ID + opt_cols(sp, range(14)), 'gong/테스트단지K_1공구.xlsx', '1공구', {r for r, d in dong.items() if d and d <= '0106'})
        copy_cols(ws, ID + opt_cols(sp, range(14)), 'gong/테스트단지K_2공구.xlsx', '2공구', {r for r, d in dong.items() if d and d >= '0107'})
        # 동별 시트(동 열 없음) — 101동, 102동 두 장을 한 파일에
        tmp = []
        for dn in ('0101', '0102'):
            p = f'sheets/_tmp_{dn}.xlsx'; copy_cols(ws, [1] + list(range(3, 7)) + opt_cols(sp, range(0, 3)), p, f'{int(dn)}동', {r for r, d in dong.items() if d == dn}); tmp.append(p)
        out = openpyxl.load_workbook(tmp[0]); s2 = openpyxl.load_workbook(tmp[1]).active
        ns = out.create_sheet(s2.title)
        for row in s2.iter_rows():
            for cell in row:
                d = ns.cell(cell.row, cell.column, cell.value)
                if cell.has_style: d.fill = copy.copy(cell.fill); d.alignment = copy.copy(cell.alignment)
        for mr in s2.merged_cells.ranges: ns.merge_cells(str(mr))
        out.save('sheets/테스트단지K_동별시트.xlsx'); [os.remove(p) for p in tmp]
        # 같은 동별 자료를 파일 두 개로 (파일 이름에 동 번호), 그리고 이름에 동 번호가 없는 두 파일
        for dn in ('0101', '0102'):
            copy_cols(ws, [1] + list(range(3, 7)) + opt_cols(sp, range(0, 3)), f'nodong/테스트단지K_{int(dn)}동.xlsx', '내역', {r for r, d in dong.items() if d == dn})
        for k, dn in enumerate(('0101', '0102')):
            copy_cols(ws, [1] + list(range(3, 7)) + opt_cols(sp, range(0, 3)), f'nodong/자료_{"가나"[k]}.xlsx', '내역', {r for r, d in dong.items() if d == dn})
        # 타입별 시트(형 열 없음): 84A, 59B
        typ = {r: str(ws.cell(r, 1).value or '') for r in range(8, ws.max_row + 1)}
        tmp = []
        for t in ('84A', '59B'):
            p = f'sheets/_tmp_{t}.xlsx'; copy_cols(ws, list(range(2, 7)) + opt_cols(sp, (0, 5)), p, f'{t}타입', {r for r, x in typ.items() if x == t}); tmp.append(p)
        out = openpyxl.load_workbook(tmp[0]); s2 = openpyxl.load_workbook(tmp[1]).active; ns = out.create_sheet(s2.title)
        for row in s2.iter_rows():
            for cell in row: ns.cell(cell.row, cell.column, cell.value)
        for mr in s2.merged_cells.ranges: ns.merge_cells(str(mr))
        out.save('sheets/테스트단지K_타입별시트.xlsx'); [os.remove(p) for p in tmp]
print('ok')
for d in ('opt2', 'opt3', 'gong', 'sheets', 'nodong'): print(d, sorted(os.listdir(d)))
