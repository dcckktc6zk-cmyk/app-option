import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))   # 어디서 실행해도 이 폴더에 page 파일을 씀
import sys
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'index.html'),encoding='utf-8').read()
out='<!doctype html><html><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover"><style>:root{color-scheme:light;padding:env(safe-area-inset-top,0px) 0 env(safe-area-inset-bottom,0px)}body{margin:0;font:14px system-ui}img{max-width:100%}[hidden]{display:none!important}</style></head><body>'+src+'</body></html>'
open('page.html','w',encoding='utf-8').write(out)
