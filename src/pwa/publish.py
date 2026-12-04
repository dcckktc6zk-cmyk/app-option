"""빌드한 앱(pwa/upload/의 17개)을 저장소 맨 위로 복사한다. GitHub Pages는 맨 위 파일을 그대로 서비스하므로, 머지하면 바로 현장 앱에 반영된다.
먼저 build_pwa.py를 돌린다. 맨 위의 다른 파일(README.md, CLAUDE.md, .nojekyll, src/)은 건드리지 않는다."""
import os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
UP = os.path.join(HERE, 'upload')
TOP = os.path.dirname(os.path.dirname(HERE))   # src/pwa → src → 저장소 맨 위
EXPECT = ['apple-touch-icon.png', 'demo-1a.xlsx', 'demo-1b.xlsx', 'demo-2a.xlsx', 'demo-2b.xlsx', 'favicon.png', 'gs-logo.png',
          'icon-192.png', 'icon-512.png', 'icon-maskable.png', 'index.html', 'manifest.webmanifest', 'pdf.min.mjs',
          'pdf.worker.min.mjs', 'sw.js', 'xi-navy.png', 'xi-white.png']
files = sorted(os.listdir(UP)) if os.path.isdir(UP) else []
if files != EXPECT:
    sys.exit('pwa/upload/의 파일 목록이 예상과 다릅니다. build_pwa.py를 먼저 돌리고, 파일이 늘거나 줄었으면 EXPECT를 고치세요.\n있음: ' + ', '.join(files))
if not os.path.isdir(os.path.join(TOP, '.git')) and not os.path.exists(os.path.join(TOP, 'README.md')):
    sys.exit('저장소 맨 위를 찾지 못했습니다: ' + TOP)
for f in files:
    shutil.copy2(os.path.join(UP, f), os.path.join(TOP, f))
    print(f'{f:24s} {os.path.getsize(os.path.join(TOP, f)):>9,d}')
print(len(files), '개 파일을 저장소 맨 위로 복사함:', TOP)
