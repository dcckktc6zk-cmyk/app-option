const { chromium } = require('playwright'); const fs = require('fs');
const seed = fs.readFileSync('seed.json', 'utf8');
const R = {};
(async () => {
  const b = await chromium.launch(); const errs = [];
  const ctx = await b.newContext({viewport: {width: 1440, height: 900}}); await ctx.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error' && !/ERR_FAILED/.test(m.text())) errs.push(m.text()); }); page.on('pageerror', e => errs.push('PAGEERR ' + e.message));
  await page.addInitScript('window.__seed=' + seed + ';'); await page.addInitScript({path: 'mock.js'});
  const url = h => require('url').pathToFileURL(require('path').resolve('page.html')).href + '#' + h;
  const db = () => page.evaluate(() => JSON.parse(JSON.stringify(window.__mockdb)));
  const units = async () => { const d = await db(); const out = {}; for (const [cid, c] of Object.entries(d['projects/p_union2605/chunks'] || {})) for (const u of c.units) out[c.dong + '-' + u.h] = u; return out; };
  const logs = async () => Object.values((await db())['projects/p_union2605/log'] || {});
  const grab = async (name) => { try { await page.waitForFunction(() => window.__saved, null, {timeout: 8000}); } catch (e) {} const o = await page.evaluate(async () => { const o = window.__saved; window.__saved = null; if (!o) return null; const bl = o.data instanceof Blob ? o.data : new Blob([o.data]); const u8 = new Uint8Array(await bl.arrayBuffer()); let s = ''; for (let i = 0; i < u8.length; i += 0x8000) s += String.fromCharCode.apply(null, u8.subarray(i, i + 0x8000)); return {filename: o.filename, b64: btoa(s)}; }); if (!o) { R['grab_' + name] = 'MISSING'; return; } fs.writeFileSync('out/' + name + '.xlsx', Buffer.from(o.b64, 'base64')); R['file_' + name] = o.filename; };
  await page.goto(url('compare')); await page.waitForTimeout(500);
  // 1) conditions
  await page.click('[data-act="cmp-fd-all"]');
  await page.click('[data-act="cond-add"]'); await page.selectOption('#cdO0', 'o5'); await page.waitForTimeout(50);
  await page.click('[data-act="cond-c"][data-i="0"][data-v="c3"]');
  await page.click('[data-act="cond-add"]'); await page.selectOption('#cdO1', 'o6'); await page.waitForTimeout(50);
  R.condText = (await page.textContent('.cmp-top .panel .row .muted.num')).trim();
  await page.screenshot({path: 'v4_compare_cond.png', fullPage: false});
  if (await page.isEnabled('[data-act="cmp-clear"]')) await page.click('[data-act="cmp-clear"]');   // v1.4.17부터 처음엔 고른 세대가 없어 꺼져 있음
  await page.click('[data-act="cmp-addall"]');
  R.badge = await page.textContent('#cmpBadge');
  // 2) bulk flag
  await page.selectOption('#bkO', '__flag'); await page.selectOption('#bkV', 'f1'); await page.click('[data-act="bk-go"]');
  R.bkText = (await page.textContent('.bk-confirm')).replace(/\s+/g, ' ');
  await page.screenshot({path: 'v4_bulk.png', fullPage: false});
  const before = Object.values(await units()).filter(u => u.f === 'f1').length;
  await page.click('[data-act="bk-yes"]'); await page.waitForTimeout(150);
  R.flagBefore = before; R.flagAfter = Object.values(await units()).filter(u => u.f === 'f1').length;
  R.toastBulk = await page.textContent('#toast'); R.toastHasUndo = !!(await page.$('#toast .tbtn'));
  let L = await logs(); R.logs1 = L.map(l => [l.src, l.label, l.items.length, l.by]);
  await page.click('#toast .tbtn'); await page.waitForTimeout(150);
  R.flagAfterUndo = Object.values(await units()).filter(u => u.f === 'f1').length;
  L = await logs(); R.logs1undone = L.map(l => !!l.undone);
  // 3) units: cond coloring
  await page.click('[data-act="cond-elev"]'); await page.waitForTimeout(200);
  R.uvColor = await page.inputValue('#uvColor'); R.hitCells = await page.$$eval('.cell.hit', e => e.length); R.dongShown = (await page.textContent('.uv .panel-h h2')).trim();
  await page.screenshot({path: 'v4_units_cond.png', fullPage: false});
  // 4) edit + ctrl+z
  await page.fill('#gq', '101-1001'); await page.press('#gq', 'Enter'); await page.waitForTimeout(150);
  await page.click('[data-act="uv-edit"]'); await page.selectOption('#ue-o5', 'c2'); await page.waitForTimeout(100);
  R.edit_o5 = (await units())['101-1001'].s.o5; R.edit_p = (await units())['101-1001'].p;
  await page.click('[data-act="uv-edit"]'); await page.waitForTimeout(100);
  R.unitHist = (await page.textContent('.uhist')).replace(/\s+/g, ' ');
  await page.screenshot({path: 'v4_units_hist.png', fullPage: false});
  await page.click('h1'); await page.keyboard.press('Control+z'); await page.waitForTimeout(150);
  R.undo_o5 = (await units())['101-1001'].s.o5; R.undo_p = (await units())['101-1001'].p || null;
  R.undoBtnDisabled = await page.$eval('#undoBtn', e => e.disabled);
  // 5) history tab
  await page.click('a[data-tab="history"]'); await page.waitForTimeout(200);
  R.histHead = (await page.textContent('#main > section.panel .panel-h')).replace(/\s+/g, ' ');
  R.histCards = await page.$$eval('.hg', e => e.length);
  R.histWho = await page.$$eval('.hg header .faint', e => e.map(x => x.textContent));
  await page.screenshot({path: 'v4_history.png', fullPage: true});
  await page.fill('#hq', '101-1001'); await page.press('#hq', 'Enter'); await page.waitForTimeout(100); R.histFiltered = await page.$$eval('.hg', e => e.length);
  await page.click('[data-act="x-hist"]'); await page.waitForTimeout(150); await grab('hist');
  // 6) exports
  await page.click('a[data-tab="overview"]'); await page.waitForTimeout(150); await page.click('[data-act="x-pivot"]'); await page.waitForTimeout(150); await grab('pivot_type');
  await page.click('[data-act="ov-dim"][data-v="line"]'); await page.waitForTimeout(150); R.lineRows = await page.$$eval('#main table.grid tbody tr', e => e.length);
  await page.screenshot({path: 'v4_pivot_line.png', fullPage: false});
  await page.click('[data-act="drill"][data-dim="line"]'); await page.waitForTimeout(150); R.lineDrill = [await page.evaluate(() => location.hash), await page.textContent('#cmpBadge')];
  await page.click('[data-act="x-cmp"]'); await page.waitForTimeout(150); await grab('compare');
  await page.click('a[data-tab="overview"]'); await page.waitForTimeout(100); await page.click('[data-act="ov-dim"][data-v="type"]');
  await page.click('a[data-tab="units"]'); await page.waitForTimeout(150); await page.selectOption('#uvColor', 'o5'); await page.click('[data-act="x-elev"]'); await page.waitForTimeout(300); await grab('elev_o5');
  await page.selectOption('#uvColor', 'paid'); await page.click('[data-act="x-elev"]'); await page.waitForTimeout(300); await grab('elev_paid');
  await page.click('a[data-tab="manage"]'); await page.waitForTimeout(150); await page.click('[data-act="x-all"]'); await page.waitForTimeout(300); await grab('all');
  // 7) flags manage
  await page.fill('#nfName', '확인 필요'); await page.click('[data-act="nf-color"][data-v="#FF8787"]'); R.nfKept = await page.inputValue('#nfName');
  await page.click('[data-act="flag-add"]'); await page.waitForTimeout(100);
  R.flagsAfterAdd = (await db()).projects.p_union2605.flags.map(f => f.label + ':' + f.color);
  await page.screenshot({path: 'v4_manage.png', fullPage: true});
  await page.click('[data-act="flag-del"][data-v="f3"]'); await page.click('[data-act="flag-del-yes"][data-v="f3"]'); await page.waitForTimeout(100);
  R.flagsAfterDel = (await db()).projects.p_union2605.flags.map(f => f.label);
  // 8) file update
  await page.setInputFiles('#impFile', 'src_update.xlsx'); await page.waitForSelector('.diffbox', {timeout: 60000});
  R.impMode = await page.$eval('#impUpd', e => e.checked);
  R.diffText = (await page.textContent('.diffbox')).replace(/\s+/g, ' ').slice(0, 600);
  await page.screenshot({path: 'v4_diff.png', fullPage: false});
  await page.click('[data-act="diff-apply"]'); await page.waitForTimeout(300);
  let U = await units(); R.afterApply = {hash: await page.evaluate(() => location.hash), u1001: [U['101-1001'].s.o5, U['101-1001'].c, U['101-1001'].p], u1002: U['101-1002'].n, u112: U['112-301'] || null};
  L = await logs(); R.fileLog = L.filter(l => l.src === 'file').map(l => l.items);
  await page.click('h1'); await page.keyboard.press('Control+z'); await page.waitForTimeout(200);
  U = await units(); R.afterUndo = {u1001: [U['101-1001'].s.o5, U['101-1001'].c], u1002: U['101-1002'].n, u112: U['112-301'] || null, chunks: Object.keys((await db())['projects/p_union2605/chunks']).length};
  R.errors = errs;
  fs.writeFileSync('out/t7.json', JSON.stringify(R, null, 1));
  console.log(JSON.stringify(R, null, 1));
  await b.close();
})();
