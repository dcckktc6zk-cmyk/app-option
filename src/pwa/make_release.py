"""GitHub에 올릴 zip 만들기: upload/ → release/옵션관리_GitHub_올릴파일_v버전.zip (「올릴파일」 폴더 + 올리는방법.txt, 한글 파일명 UTF-8 표시)
먼저 build_pwa.py로 upload/를 만들고, 올리는방법.txt 맨 위에 이번 버전 변경점을 적은 뒤 실행"""
import os, re, zipfile
HERE = os.path.dirname(os.path.abspath(__file__))
ver = re.search(r"VERSION, BUILT = '([^']+)'", open(os.path.join(HERE, 'build_pwa.py'), encoding='utf-8').read()).group(1)
up = os.path.join(HERE, 'upload'); files = sorted(os.listdir(up))
REL = os.path.join(os.path.dirname(HERE), 'release'); os.makedirs(REL, exist_ok=True)
for old in os.listdir(REL):   # 이전 버전 zip은 지운다 (git 기록에는 남음)
    if old.startswith('옵션관리_GitHub_올릴파일_v') and old.endswith('.zip'): os.remove(os.path.join(REL, old))
out = os.path.join(REL, f'옵션관리_GitHub_올릴파일_v{ver}.zip')
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    z.write(os.path.join(HERE, '올리는방법.txt'), '올리는방법.txt')
    for f in files: z.write(os.path.join(up, f), '올릴파일/' + f)
print(out, len(files), '개 파일')
