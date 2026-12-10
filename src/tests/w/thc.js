// 오래된 변경 이력 정리 시험 (설치형 웹앱 + 시험용 훅). 기준: "bad": []
// 준비: python pwa/build_pwa.py → python tests/w/mkhook.py → src/에서 python -m http.server 8099
// 시연 백업 복원 → 200일 전 이력 6건(새 자료 반영·시공 완료·직접 수정·되돌린 수정 등)과 5일 전 이력 2건을 넣고
// 「6개월보다 오래된」 정리 → 오래된 6건만 지워지고(저장소에서도), 「이 단지에서 지금까지」 숫자는 그대로, 다시 열어도 그대로
const { chromium } = require('playwright'); const fs = require('fs');
const URL0 = process.env.URL0 || 'http://localhost:8099/tests/w/hook/', DEMO = __dirname + '/../../demo/out/';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const R = {}, bad = [];
const ok = (name, cond, got) => { R[name] = cond ? 'ok' : got; if (!cond) bad.push([name, got]); };
(async () => {
  const b = await chromium.launch(), ctx = await b.newContext({viewport: {width: 1280, height: 900}, acceptDownloads: true}), p = await ctx.newPage(), errs = [];
  await ctx.addInitScript(() => { window.showSaveFilePicker = undefined; });
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push('console ' + m.text()); });
  const go = async h => { await p.evaluate(x => { location.hash = x; }, h); await sleep(500); };
  await p.goto(URL0 + '#manage'); await sleep(1200);
  await p.setInputFiles('#impFile', {name: 'b.json', mimeType: 'application/json', buffer: fs.readFileSync(DEMO + '시연_준비완료_백업.json')}); await sleep(3000);
  // 가짜 이력 넣기
  await p.evaluate(() => {
    const T = __T(), S = T.S, ago = d => new Date(Date.now() - d * 864e5).toISOString(), u = T.units().list[0], k = T.ukey(u);
    const L = {
      lo1: {at: ago(200), label: '새 자료 반영', src: 'file', items: [[k, '쿡탑', 'a', 'b'], [k, '욕실', 'a', 'b'], ['', '옵션', '', '']]},
      lo2: {at: ago(200), label: '새 자료 반영', src: 'file', part: 2, parts: 2, items: [[k, '현관중문', 'a', 'b']]},
      lo3: {at: ago(210), label: '시공 체크', src: 'work', items: [[k, '쿡탑', '남음', '완료'], [k, '욕실', '남음', '재시공'], [k, '욕실', '', '메모']]},
      lo4: {at: ago(220), label: '세대 수정', src: 'edit', items: [[k, '메모', '', 'x'], [k, '타입', '84A', '84B']]},
      lo5: {at: ago(230), label: '세대 수정', src: 'edit', undone: ago(229), items: [[k, '메모', '', 'y']]},
      lo6: {at: ago(240), label: '옵션 설정', src: 'config', items: [['', '쿡탑', 'a', 'b']]},
      ln1: {at: ago(5), label: '세대 수정', src: 'bulk', items: [[k, '메모', '', 'z']]},
      ln2: {at: ago(5), label: '시공 체크', src: 'work', items: [[k, '현관중문', '남음', '완료']]},
    };
    for (const [id, d] of Object.entries(L)) { S.logs[id] = d; S.B.sync('projects/' + S.pid + '/log/' + id, JSON.parse(JSON.stringify(d))); }
    T.render();
  });
  await sleep(500);
  const usage = () => p.evaluate(() => { const s = document.querySelector('main .stats'); return s ? s.innerText.replace(/\s+/g, ' ').trim() : ''; });
  const logKeys = () => p.evaluate(() => { const S = __T().S, out = []; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (k.startsWith('aptopt/projects/' + S.pid + '/log/')) out.push(k.split('/').pop()); } return out.sort(); });
  await go('#history'); await p.click('[data-act="hist-range"][data-v="all"]').catch(() => {}); await sleep(200);
  const before = await usage(), keys0 = await logKeys();
  R.before = before; R.keys0 = keys0.length;
  ok('panel', !!(await p.$('#histClean')), 'no panel');
  await p.click('[data-act="hc-pick"][data-v="m6"]'); await sleep(200);
  R.panelText = (await p.textContent('#histClean')).replace(/\s+/g, ' ').match(/\d+건 \(약 [^)]*\)/)?.[0];
  ok('count6', /^6건/.test(R.panelText || ''), R.panelText);
  // 먼저 엑셀
  const [dl] = await Promise.all([p.waitForEvent('download', {timeout: 30000}), p.click('[data-act="hc-x"]')]);
  await dl.saveAs(__dirname + '/hc_old.xlsx'); R.xlsx = fs.statSync(__dirname + '/hc_old.xlsx').size; fs.unlinkSync(__dirname + '/hc_old.xlsx');
  await p.click('[data-act="hc-go"]'); await sleep(200);
  ok('confirm', !!(await p.$('[data-act="hc-yes"]')), 'no confirm');
  await p.click('[data-act="hc-yes"]'); await sleep(600);
  const after = await usage(), keys1 = await logKeys();
  R.after = after;
  ok('usageSame', after === before, [before, after]);
  ok('oldGone', ['lo1', 'lo2', 'lo3', 'lo4', 'lo5', 'lo6'].every(id => !keys1.includes(id)), keys1);
  ok('newKept', ['ln1', 'ln2'].every(id => keys1.includes(id)), keys1);
  ok('cleanLogged', keys1.length === keys0.length - 6 + 1, [keys0.length, keys1.length]);
  const arc = await p.evaluate(() => __T().meta().usageArc);
  R.arc = arc;
  ok('arc', arc && arc.file === 1 && arc.chg === 3 && arc.work === 2 && arc.edit === 2 && arc.n === 6, arc);
  ok('undoCleared', await p.evaluate(() => __T().S.undo.length === 0), 'undo');
  ok('label', /정리한 이력 6건 포함/.test(await p.textContent('main')), 'label');
  ok('noOldNow', /오래된 이력이 없습니다/.test(await p.textContent('#histClean')), 'still old');
  // 다시 열기
  await p.reload(); await sleep(1500); await go('#history');
  ok('usageAfterReload', (await usage()) === before, await usage());
  // 저장 공간 안내 링크
  R.errors = errs;
  console.log(JSON.stringify(Object.assign(R, {bad}), null, 1));
  await b.close();
})();
