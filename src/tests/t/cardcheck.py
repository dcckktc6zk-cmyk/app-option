"""세대별 옵션 카드 검사: pcard.js가 받은 out_card/all.xlsx를 시연 백업과 맞춰 본다.
- 세대 수, 동별 시트, 세대마다 쪽 나누기
- 카드마다 옵션별 ● 위치가 백업의 선택과 같은지(해당 없음 포함)
- 계약자 이름이 어디에도 없는지
- sel.xlsx·one.xlsx(세대 비교에서 고른 세대만)에 고른 세대만 정확히 들어 있는지
실행: python tests/t/cardcheck.py  (src/에서)"""
import json, os, sys, collections
import openpyxl
HERE = os.path.dirname(os.path.abspath(__file__))
bk = json.load(open(os.path.join(HERE, '..', '..', 'demo', 'out', '시연_준비완료_백업.json'), encoding='utf-8'))
O = bk['meta']['options']
units = {(str(u['d']), str(u['h'])): u for u in bk['units']}
names = {u['n'] for u in bk['units'] if u.get('n')}
bad, txt = [], collections.Counter()
def check(fn):
  wb = openpyxl.load_workbook(os.path.join(HERE, 'out_card', fn))
  cards, seen = 0, []
  for ws in wb.worksheets:
      grid = {}
      for row in ws.iter_rows():
          for c in row:
              if c.value not in (None, ''):
                  grid[(c.row, c.column)] = c.value; txt[str(c.value)] += 1
      starts = sorted(r for (r, c), v in grid.items() if c == 1 and v == '동')
      brks = sorted(b.id for b in ws.row_breaks.brk)
      if len(brks) != len(starts) - 1: bad.append(f'{ws.title}: 쪽 나누기 {len(brks)}개, 카드 {len(starts)}장')
      for i, r0 in enumerate(starts):
          r1 = starts[i + 1] if i + 1 < len(starts) else ws.max_row + 1
          d, h = str(grid.get((r0 + 1, 1))), str(grid.get((r0 + 1, 4)))
          u = units.get((d, h)); cards += 1
          if not u: bad.append(f'{ws.title} {r0}행: 없는 세대 {d}-{h}'); continue
          seen.append((d, h))
          if ws.title != f'{d}동': bad.append(f'{d}-{h}: 시트 {ws.title}')
          if i and brks[i - 1] >= r0: bad.append(f'{d}-{h}: 쪽 나누기가 카드 시작보다 뒤')
          # 옵션 머리글 줄: 카드 안에서 옵션 이름이 있는 칸 → 그 아래 줄 선택지, 그다음 줄 ●
          found = {}
          for (r, c), v in grid.items():
              if r0 <= r < r1:
                  for o in O:
                      if v == o['name']: found[o['id']] = (r, c)
          for o in O:
              if o['id'] not in found: bad.append(f'{d}-{h}: 옵션 칸 없음 {o["name"]}'); continue
              r, c = found[o['id']]; k = max(2, len(o['choices']))
              marks = [j for j in range(len(o['choices'])) if grid.get((r + 2, c + j)) == '●']
              cur = (u.get('s') or {}).get(o['id'])
              if cur is None:
                  if marks or grid.get((r + 2, c)) != '해당 없음': bad.append(f'{d}-{h} {o["name"]}: 해당 없음인데 {marks}')
              else:
                  want = [j for j, ch in enumerate(o['choices']) if ch['id'] == cur]
                  if marks != want: bad.append(f'{d}-{h} {o["name"]}: ● {marks}, 백업 {want}')
  return wb, cards, seen

wb, cards, seen = check('all.xlsx')
seen = set(seen)
sk = json.load(open(os.path.join(HERE, 'out_card', 'sel_keys.json'), encoding='utf-8'))
sel_res = {}
for fn, key in (('sel.xlsx', 'sel'), ('one.xlsx', 'one')):
    _, n, got = check(fn); want = sorted(tuple(k.split('-', 1)) for k in sk[key])
    sel_res[fn] = n
    if sorted(got) != want: bad.append(f'{fn}: 카드 {sorted(got)}, 고른 세대 {want}')
leak = [n for n in names if n in txt]
print(json.dumps({'cards': cards, 'units_in_backup': len(units), 'missing': len(set(units) - seen), 'sheets': wb.sheetnames,
                  'selected': sel_res, 'name_leak': len(leak), 'bad': bad[:20], 'bad_n': len(bad)}, ensure_ascii=False, indent=1))
sys.exit(1 if bad or leak or cards != len(units) else 0)
