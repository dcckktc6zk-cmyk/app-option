"""설치형 웹앱 빌드(pwa/upload)를 복사해 시험용 훅(window.__T)을 넣는다 → tests/w/hook/ (먼저 python pwa/build_pwa.py)"""
import shutil, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'pwa', 'upload'); DST = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hook')   # 서버는 프로젝트 폴더 기준 → /tests/w/hook/
shutil.rmtree(DST, ignore_errors=True); shutil.copytree(SRC, DST)
p = DST + '/index.html'; s = open(p, encoding='utf-8').read(); m = "(() => {\n'use strict';"; assert s.count(m) == 1
hook = m + "\nwindow.__T = () => ({S, opts, meta, units, sel, chName, baseId, ukey, getDiff, wStat, wGet, wWhy, setWork, wtGetPlan, wtApply, wtLoadProject, wtLoadFile, relabelPairs, render, switchProject, undo, imgStore, trackedOpts, stripUnit});"
open(p, 'w', encoding='utf-8').write(s.replace(m, hook, 1)); print('hook ok')
