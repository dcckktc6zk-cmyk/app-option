import re, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src=open(os.path.join(ROOT, 'index.html'),encoding='utf-8').read()
src=re.sub(r'<meta name="claude:viewport-fit-sides"[^>]*>\n','',src)
src=re.sub(r'<link rel="stylesheet" href="https://fonts[^>]*>\n','',src)
assert 'fonts.googleapis' not in src
seed=open(os.path.join(ROOT, 'private', 'seed_live.json'),encoding='utf-8').read().replace('</','<\\/')
local=open(os.path.join(ROOT, 'local.js'),encoding='utf-8').read()
i=src.index('<script>\n(() => {')
body=src[:i]+'<script id="seed" type="application/json">'+seed+'</script>\n<script>\n'+local+'</script>\n'+src[i:]
t=re.search(r'<title>.*?</title>\n',body).group(0); body=body.replace(t,'')
out='<!doctype html>\n<html lang="ko">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n'+t+'<style>body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style>\n</head>\n<body>\n'+body+'\n</body>\n</html>\n'
open(os.path.join(ROOT, 'private', '아파트_옵션_관리_독립실행.html'),'w',encoding='utf-8').write(out)
print(len(out.encode()))
