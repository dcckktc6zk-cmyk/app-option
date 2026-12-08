"""시공 체크 유지 시험용: A(처음 읽은 것) / B(같은 자료인데 에어컨 선택지 이름이 바뀜 + 진짜 변경 2세대)"""
import openpyxl, json, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))   # 이 폴더에 A.xlsx·B.xlsx·info.json을 씀
# A는 예전 방식으로 읽힌 이름(A형·B형·C형), B는 새 방식 이름. 현관중문은 같은 이름에 설명만 붙음
REN = {'A형': '선택1 (2대:거실,안방)', 'B형': '선택2 (3대:거실,안방,침실2)', 'C형': '선택3 (5대:전실)', '미선택': '미선택'}
DOOR = {'3연동 슬라이딩': '3연동 슬라이딩 (화이트)', '미설치': '미설치'}
NAMES = ['김민준', '이서연', '박도윤', '최하은', '정시우', '강지우', '조예준', '윤수아', '장주원', '임지민']
U = []
for d in (101, 102, 103):
    for fl in range(1, 11):
        for ln in (1, 2):
            i = len(U); ac = ['A형', 'A형', 'B형', 'C형', '미선택'][i % 5]
            U.append(dict(d=d, h=f'{fl}{ln:02d}', t='84A' if ln == 1 else '59B', n=NAMES[i % 10], ac=ac, door='3연동 슬라이딩' if i % 2 == 0 else '미설치'))
X = next(u for u in U if u['ac'] == 'A형'); Y = next(u for u in U if u['ac'] == 'B형')
def save(path, rows):
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = '가전 계약현황'
    ws.append(['동', '호', '타입', '계약자', '시스템에어컨', '현관중문'])
    for r in rows: ws.append(r)
    wb.save(path)
save('A.xlsx', [[u['d'], u['h'], u['t'], u['n'], u['ac'], u['door']] for u in U])
def bval(u):
    if u is X: return '선택3 (5대:전실)'
    if u is Y: return '선택4 (신규 모델)'
    return REN[u['ac']]
save('B.xlsx', [[u['d'], u['h'], u['t'], u['n'], bval(u), DOOR[u['door']]] for u in U])
json.dump({'X': f"{X['d']}-{X['h']}", 'Y': f"{Y['d']}-{Y['h']}", 'n': len(U), 'nonbase': sum(1 for u in U if u['ac'] != '미선택')}, open('info.json', 'w'), ensure_ascii=False)
print(open('info.json').read())
