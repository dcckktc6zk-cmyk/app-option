// v1.4.7 시공 체크 유지 시험 (설치형 웹앱 + 시험용 훅). 기준: "bad": [] · 준비: python pwa/build_pwa.py → python tests/w/mkhook.py → 서버
// A로 단지를 만들고 에어컨 48세대 시공 체크 → B(선택지 이름만 바뀜 + 진짜 변경 X·Y)로
//  1) 새 자료 반영: 이름 바뀜 3개를 같은 것으로 보고 X·Y만 재시공
//  2) 되돌리기 → 원래대로, 3) 끄면 예전처럼 전부 바뀐 항목
//  4) B로 새 단지를 만든 뒤 시공 체크 옮기기(다른 단지에서 / 백업 파일에서)
//  5) 통째로 교체해도 완료 유지
const { chromium } = require('playwright'); const fs = require('fs');
const D = __dirname + '/', INFO = JSON.parse(fs.readFileSync(D + 'info.json', 'utf8'));
const URL0 = process.env.URL0 || 'http://localhost:8099/tests/w/hook/';   // 프로젝트 폴더에서 python -m http.server 8099
const F = f => ({name: f, mimeType: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', buffer: fs.readFileSync(D + f)});
const sleep = ms => new Promise(r => setTimeout(r, ms));
const R = {}, bad = [];
const ok = (name, cond, got) => { R[name] = cond ? 'ok' : got; if (!cond) bad.push([name, got]); };
(async () => {
  const b = await chromium.launch(), ctx = await b.newContext({viewport: {width: 1280, height: 900}}), p = await ctx.newPage(), errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push('console ' + m.text()); });
  const toManage = async () => { await p.evaluate(() => { location.hash = '#manage'; }); await sleep(400); };
  const load = async f => { await toManage(); await p.setInputFiles('#impFile', F(f)); await p.waitForSelector('input[name="impMode"]', {timeout: 60000}); await sleep(300); };
  const stats = () => p.evaluate(() => { const T = __T(), o = T.opts().find(x => x.name === '시스템에어컨'); const c = {done: 0, redo: 0, todo: 0, none: 0}; T.units().list.forEach(u => { c[T.wStat(u, o) || 'none']++; }); return c; });
  await p.goto(URL0 + '#manage'); await sleep(1200);

  // ── 0) relabelPairs 단위 시험 ──
  R.unit = await p.evaluate(() => {
    const f = __T().relabelPairs, rep = (a, b, n) => Array.from({length: n}, () => [a, b]), out = {};
    out.clean = JSON.stringify(f([...rep('n1', 'o1', 3), ...rep('n2', 'o2', 2)], new Set(['n1', 'n2']), new Set()));
    out.taken = JSON.stringify(f([...rep('k1', 'o1', 4), ['n9', 'o1']], new Set(['n9']), new Set(['o1'])));
    out.cover = JSON.stringify(f([...rep('n1', 'o1', 4), ['n9', 'o1']], new Set(['n1', 'n9']), new Set()));
    out.split = JSON.stringify(f([...rep('n1', 'o1', 5), ...rep('n2', 'o1', 5)], new Set(['n1', 'n2']), new Set()));
    out.pattern = JSON.stringify(f([...rep('n1', 'o1', 3), ['n2', 'o2']], new Set(['n1', 'n2']), new Set()));
    out.lone = JSON.stringify(f([['n2', 'o2']], new Set(['n2']), new Set()));
    return out;
  });
  ok('unit.clean', R.unit.clean === '[["n1","o1",3],["n2","o2",2]]', R.unit.clean);
  ok('unit.taken', R.unit.taken === '[]', R.unit.taken);            // 기존 이름이 새 자료에도 있으면 이름 바뀜 아님
  ok('unit.cover', R.unit.cover === '[]', R.unit.cover);            // 5세대 중 1세대가 진짜로 바뀌면(80%) 이름 바뀜으로 안 봄
  ok('unit.split', R.unit.split === '[]', R.unit.split);            // 하나가 둘로 나뉨
  ok('unit.pattern', R.unit.pattern === '[["n1","o1",3],["n2","o2",1]]', R.unit.pattern);
  ok('unit.lone', R.unit.lone === '[]', R.unit.lone);               // 한 세대뿐이고 다른 근거 없음

  // ── 1) A로 단지 만들기 + 시공 체크 ──
  await p.setInputFiles('#impFile', F('A.xlsx')); await p.waitForSelector('[data-act="imp-commit"]', {timeout: 60000}); await sleep(200);
  await p.click('[data-act="imp-commit"]'); await sleep(1200);
  const setup = await p.evaluate(async () => {
    const T = __T(), o = T.opts().find(x => x.name === '시스템에어컨'); if (!o) return {err: '시스템에어컨 없음', opts: T.opts().map(x => x.name)};
    const L = T.units().list, base = T.baseId(o), tg = L.filter(u => T.sel(u, o) && T.sel(u, o) !== base), key = u => T.ukey(u);
    tg.forEach(u => T.setWork(key(u), o.id, 'd'));
    const s3 = tg.filter(u => T.chName(o, T.sel(u, o)) === 'C형'), s1 = tg.filter(u => T.chName(o, T.sel(u, o)) === 'A형');
    const M = key(s3[1]), Q = key(s1[1]), K = key(s1[2]);
    T.setWork(M, o.id, 'r');
    // 현장 사진 1장 (작은 JPEG)
    const cv = document.createElement('canvas'); cv.width = 8; cv.height = 8; cv.getContext('2d').fillRect(0, 0, 8, 8);
    const blob = await new Promise(r => cv.toBlob(r, 'image/jpeg')), buf = await blob.arrayBuffer();
    await T.imgStore().put({id: 'imgT1', type: 'image/jpeg', buf, tbuf: buf, w: 8, h: 8, at: new Date().toISOString(), kind: 'w', pid: T.S.pid});
    T.setWork(Q, o.id, undefined, {m: '배관 위치 재확인', ph: ['imgT1']});
    return {pid: T.S.pid, oid: o.id, choices: o.choices.map(c => c.name), nTarget: tg.length, M, Q, K, base: T.chName(o, base)};
  });
  R.setup = setup; ok('setup.target', setup.nTarget === INFO.nonbase, setup);
  ok('setup.stats', JSON.stringify(await stats()) === JSON.stringify({done: 47, redo: 1, todo: 0, none: 12}), await stats());

  // ── 2) B로 새 자료 반영: 이름만 바뀐 선택지 3개 ──
  await load('B.xlsx');
  R.mode = await p.$eval('#impUpd', e => e.checked).catch(() => null); ok('upd.mode', R.mode === true, R.mode);
  const df = await p.evaluate(() => { const T = __T(), d = T.getDiff(T.S.mg.imp); return {ren: d.renames.map(r => r.from + '→' + r.to + ':' + r.n), newCh: d.newCh.map(x => x.c.name), changes: d.changes.map(c => c.key + ':' + c.items.map(i => i.lab + ' ' + i.fromName + '→' + i.toName).join('|'))}; });
  R.diff = df;
  ok('upd.renames', JSON.stringify(df.ren.slice().sort()) === JSON.stringify(['3연동 슬라이딩→3연동 슬라이딩 (화이트):30', 'A형→선택1 (2대:거실,안방):23', 'B형→선택2 (3대:거실,안방,침실2):11', 'C형→선택3 (5대:전실):12']), df.ren);
  ok('upd.newCh', JSON.stringify(df.newCh) === '["선택4 (신규 모델)"]', df.newCh);
  ok('upd.changes', df.changes.length === 2 && df.changes.some(c => c.startsWith(INFO.X + ':')) && df.changes.some(c => c.startsWith(INFO.Y + ':')), df.changes);
  R.ui = await p.evaluate(() => ({ren: !!document.querySelector('#diffRen:checked'), warn: (document.querySelector('.diffbox .warnbox') || {}).textContent || '', btn: (document.querySelector('[data-act="diff-apply"]') || {}).textContent || ''}));
  ok('upd.ui', R.ui.ren && R.ui.warn.includes('2건') && R.ui.btn.includes('선택지 이름 4개'), R.ui);
  await p.click('[data-act="diff-apply"]'); await sleep(900);
  const after = await p.evaluate(({X}) => { const T = __T(), o = T.opts().find(x => x.name === '시스템에어컨'), u = T.units().map.get(X); return {choices: o.choices.map(c => c.id + '=' + c.name), whyX: T.wWhy(u, o)}; }, {X: INFO.X});
  R.after = after; R.afterStats = await stats();
  ok('upd.choices', after.choices.length === 5 && after.choices.some(c => /=선택1 \(2대:거실,안방\)$/.test(c)) && !after.choices.some(c => /=A형$/.test(c)), after.choices);
  ok('upd.stats', JSON.stringify(R.afterStats) === JSON.stringify({done: 45, redo: 3, todo: 0, none: 12}), R.afterStats);
  ok('upd.whyX', after.whyX === '완료 당시 선택1 (2대:거실,안방) → 지금 선택3 (5대:전실)', after.whyX);
  R.hist = await p.evaluate(() => Object.values(__T().S.logs).filter(l => !l.undone).map(l => l.label).slice(-2));

  // ── 3) 되돌리기 ──
  await p.evaluate(() => __T().undo()); await sleep(400);
  R.undo = await p.evaluate(() => __T().opts().find(x => x.name === '시스템에어컨').choices.map(c => c.name));
  ok('undo.names', JSON.stringify(R.undo) === JSON.stringify(setup.choices), R.undo);
  ok('undo.stats', JSON.stringify(await stats()) === JSON.stringify({done: 47, redo: 1, todo: 0, none: 12}), await stats());

  // ── 4) 끄면 예전처럼 ──
  await load('B.xlsx'); await p.uncheck('#diffRen'); await sleep(300);
  R.noRen = await p.evaluate(() => { const T = __T(), d = T.getDiff(T.S.mg.imp); return {ren: d.renames.length, changes: d.changes.length, warn: ((document.querySelector('.diffbox .warnbox') || {}).textContent || '').match(/옵션 [\d,]+건/)?.[0]}; });
  ok('noRen', R.noRen.ren === 0 && R.noRen.changes === 48 && R.noRen.warn === '옵션 47건', R.noRen);
  await p.evaluate(() => { const T = __T(); T.S.mg.imp = null; T.render(); });

  // ── 5) B로 새 단지 → 시공 체크 옮기기 (이 기기의 다른 단지에서) ──
  await load('B.xlsx'); await p.click('#impNew'); await sleep(200); await p.fill('#impName', '새로 만든 단지'); await p.click('[data-act="imp-commit"]'); await sleep(1200);
  const p2 = await p.evaluate(({K}) => { const T = __T(), o = T.opts().find(x => x.name === '시스템에어컨'); T.setWork(K, o.id, 'd'); T.setWork(K, o.id, undefined, {m: '새 단지에서 먼저 체크'}); return {pid: T.S.pid, oid: o.id}; }, {K: setup.K});
  await toManage();
  R.panel = await p.evaluate(() => !!document.querySelector('#wtSrc') && [...document.querySelectorAll('.panel h2')].some(h => h.textContent === '시공 체크 옮기기'));
  ok('wt.panel', R.panel, R.panel);
  await p.selectOption('#wtSrc', setup.pid); await p.waitForSelector('[data-act="wt-apply"]', {timeout: 20000}); await sleep(200);
  R.plan = await p.evaluate(() => { const T = __T(), P = T.wtGetPlan(T.S.mg.wt), c = {done: 0, redo: 0, memo: 0}; P.todo.forEach(x => c[x.st]++); return {rows: P.rows.map(r => r.so.name + '→' + (r.to ? r.to.name : '')), ren: P.rows.flatMap(r => r.ren.map(x => x.join('→'))), todo: P.todo.length, c, kept: P.kept, noUnit: P.noUnit, nPh: P.nPh, btn: (document.querySelector('[data-act="wt-apply"]') || {}).textContent}; });
  ok('wt.plan', JSON.stringify(R.plan.rows) === '["시스템에어컨→시스템에어컨"]' && R.plan.ren.length === 3 && R.plan.todo === 47 && R.plan.kept === 1 && R.plan.noUnit === 0 && R.plan.nPh === 1 && R.plan.c.done === 44 && R.plan.c.redo === 3, R.plan);
  await p.click('[data-act="wt-apply"]'); await sleep(1200);
  const chk = async () => p.evaluate(async ({K, Q, P1}) => {
    const T = __T(), o = T.opts().find(x => x.name === '시스템에어컨'), m = T.units().map, wq = T.wGet(m.get(Q), o.id) || {}, wk = T.wGet(m.get(K), o.id) || {};
    const ph = (wq.ph || [])[0], rec = ph ? await T.imgStore().get(ph) : null;
    return {memoQ: wq.m || '', ph, phPid: rec ? rec.pid : null, phMine: rec ? rec.pid === T.S.pid : false, notOld: ph !== 'imgT1', memoK: wk.m || '', src: P1};
  }, {K: setup.K, Q: setup.Q, P1: setup.pid});
  R.wt1 = await stats(); R.wt1d = await chk();
  ok('wt.stats', JSON.stringify(R.wt1) === JSON.stringify({done: 45, redo: 3, todo: 0, none: 12}), R.wt1);
  ok('wt.detail', R.wt1d.memoQ === '배관 위치 재확인' && R.wt1d.phMine && R.wt1d.notOld && R.wt1d.memoK === '새 단지에서 먼저 체크', R.wt1d);
  await p.evaluate(() => __T().undo()); await sleep(400);
  ok('wt.undo', JSON.stringify(await stats()) === JSON.stringify({done: 1, redo: 0, todo: 47, none: 12}), await stats());

  // ── 6) 백업 파일에서 옮기기 (사진은 파일 안의 dataURL에서) ──
  R.wtFile = await p.evaluate(async ({P1}) => {
    const T = __T(), units = await T.S.B.readUnits(P1), r = await T.imgStore().get('imgT1');
    const data = await new Promise(res => { const fr = new FileReader(); fr.onload = () => res(fr.result); fr.readAsDataURL(new Blob([r.buf], {type: 'image/jpeg'})); });
    const j = {format: 'apt-options-bundle', version: 1, projects: [{format: 'apt-options-backup', version: 1, meta: {name: '엉뚱한 단지', options: []}, units: [{d: '999', h: '101', s: {}}]}, {format: 'apt-options-backup', version: 1, meta: T.S.projects[P1], units: units.map(u => Object.assign(T.stripUnit(u), {d: u.d})), images: {imgT1: {type: 'image/jpeg', w: 8, h: 8, kind: 'w', data}}}]};
    await T.imgStore().del('imgT1');   // 이 기기에는 없고 파일에만 있는 사진
    await T.wtLoadFile(new File([JSON.stringify(j)], 'backup.json'));
    const P = T.wtGetPlan(T.S.mg.wt); await T.wtApply();
    const o = T.opts().find(x => x.name === '시스템에어컨'); return {name: P && T.S.mg.wt === null ? 'applied' : 'not applied', todo: P.todo.length};
  }, {P1: setup.pid});
  await sleep(500); R.wt2 = await stats(); R.wt2d = await chk();
  ok('wtFile', R.wtFile.todo === 47 && JSON.stringify(R.wt2) === JSON.stringify({done: 45, redo: 3, todo: 0, none: 12}) && R.wt2d.phMine && R.wt2d.notOld, {f: R.wtFile, s: R.wt2, d: R.wt2d});

  // ── 7) 원래 단지를 B로 통째로 교체해도 완료 유지 ──
  await p.evaluate(({P1}) => { const T = __T(); T.switchProject(P1); T.render(); }, {P1: setup.pid}); await sleep(800);
  await load('B.xlsx'); await p.click('#impRep'); await sleep(200); await p.click('[data-act="imp-commit"]'); await sleep(1200);
  R.rep = await stats(); R.repWhy = await p.evaluate(({X, Q}) => { const T = __T(), o = T.opts().find(x => x.name === '시스템에어컨'), m = T.units().map; return {x: T.wWhy(m.get(X), o), q: (T.wGet(m.get(Q), o.id) || {}).m || ''}; }, {X: INFO.X, Q: setup.Q});
  ok('replace.stats', JSON.stringify(R.rep) === JSON.stringify({done: 45, redo: 3, todo: 0, none: 12}), R.rep);
  ok('replace.why', R.repWhy.x === '완료 당시 선택1 (2대:거실,안방) → 지금 선택3 (5대:전실)' && R.repWhy.q === '배관 위치 재확인', R.repWhy);

  // ── 8) 관리 화면 안내 ──
  await toManage();
  R.manage = await p.evaluate(() => ({work: !!document.querySelector('[data-act="x-work"]'), hint: [...document.querySelectorAll('.panel p.hint')].some(e => e.textContent.includes('시공 체크·현장 사진이 모두 들어가고')), upd: [...document.querySelectorAll('.panel p.hint')].some(e => e.textContent.startsWith('앱이 업데이트돼도 자료는 그대로입니다'))}));
  ok('manage', R.manage.work && R.manage.hint && R.manage.upd, R.manage);
  await p.screenshot({path: D + 'manage.png', fullPage: false});
  R.errors = errs; if (errs.length) bad.push(['errors', errs]);
  console.log(JSON.stringify({bad, R}, null, 1));
  await b.close();
})().catch(e => { console.error('FAIL', e.message.slice(0, 300)); console.log(JSON.stringify({bad, R}, null, 1).slice(0, 5000)); process.exit(1); });
