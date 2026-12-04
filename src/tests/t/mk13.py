import subprocess, sys, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
subprocess.run([sys.executable, 'wrap.py'], check=True)
p = open('page.html', encoding='utf-8').read()
hook = "(() => {\n'use strict';\nwindow.__T = () => ({S, opts, meta, units, sel, chName, baseId, overlapRatio, optMatchRate, getDiff, diffItems, ukey});"
assert p.count("(() => {\n'use strict';") == 1
open('page13.html', 'w', encoding='utf-8').write(p.replace("(() => {\n'use strict';", hook, 1))
