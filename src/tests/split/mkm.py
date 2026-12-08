import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))   # 어디서 실행해도 이 폴더에 page 파일을 씀
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'index.html'), encoding='utf-8').read()
out = '<!doctype html><html><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover"><style>:root{color-scheme:light}body{margin:0;font:14px system-ui}img{max-width:100%}[hidden]{display:none!important}</style></head><body>' + src + '</body></html>'
hook = "(() => {\n'use strict';\nwindow.__T = () => ({S, opts, meta, units, sel, chName, baseId, overlapRatio, optMatchRate, getDiff, diffItems, ukey, mergeResults, remerge});"
assert out.count("(() => {\n'use strict';") == 1
open('pagem.html', 'w', encoding='utf-8').write(out.replace("(() => {\n'use strict';", hook, 1))
print('pagem ok')
