"""xlsx → xls(엑셀 97~2003) 변환. LibreOffice(soffice)가 필요하다.
「불러올 때 항상 재계산」 설정을 넣은 전용 프로필(lo_prof/, 처음 실행할 때 만듦)로 변환한다.
기본 설정으로 바꿨을 때 수식의 글자 결과가 0으로 저장돼 다른 시트를 고른 적이 있다(실제 가전 파일).
이 프로필로 바꾸면 .xlsx와 결과가 같았다.
사용: python tests/formats/to_xls.py 입력.xlsx [출력폴더]   (출력폴더를 안 주면 입력 파일 옆)"""
import os, sys, subprocess, shutil, pathlib
HERE = os.path.dirname(os.path.abspath(__file__)); PROF = os.path.join(HERE, 'lo_prof')
XCU = '''<?xml version="1.0" encoding="UTF-8"?>
<oor:items xmlns:oor="http://openoffice.org/2001/registry" xmlns:xs="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
<item oor:path="/org.openoffice.Office.Calc/Formula/Load"><prop oor:name="ODFRecalcMode" oor:op="fuse"><value>0</value></prop></item>
<item oor:path="/org.openoffice.Office.Calc/Formula/Load"><prop oor:name="OOXMLRecalcMode" oor:op="fuse"><value>0</value></prop></item>
</oor:items>
'''
if len(sys.argv) < 2: sys.exit(__doc__)
src = os.path.abspath(sys.argv[1]); out = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.dirname(src)
xcu = os.path.join(PROF, 'user', 'registrymodifications.xcu')
if not os.path.exists(xcu): os.makedirs(os.path.dirname(xcu), exist_ok=True); open(xcu, 'w', encoding='utf-8').write(XCU)
exe = shutil.which('soffice') or shutil.which('libreoffice') or r'C:\Program Files\LibreOffice\program\soffice.exe'
os.makedirs(out, exist_ok=True)
subprocess.run([exe, '-env:UserInstallation=' + pathlib.Path(PROF).as_uri(), '--headless', '--convert-to', 'xls', '--outdir', out, src], check=True, timeout=300)
print(os.path.join(out, os.path.splitext(os.path.basename(src))[0] + '.xls'))
