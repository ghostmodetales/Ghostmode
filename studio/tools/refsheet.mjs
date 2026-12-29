// Model sheet straight from the rig code (so it can never drift from what renders): node tools/refsheet.mjs -> ../docs/model-sheet.png
import { createRequire } from 'module'; import fs from 'fs'; import path from 'path';
const require = createRequire(import.meta.url); const { chromium } = require('playwright');
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const html = `<!doctype html><html><head><style>@font-face{font-family:GMDisplay;src:url("file://${ROOT}/fonts/Oswald-Bold.ttf")}html,body{width:2400px}svg{overflow:hidden;display:block;margin:0 auto}body{margin:0;background:#f6f1ff;font-family:GMDisplay,sans-serif}
.h{font-size:64px;color:#2b2240;padding:30px 50px 0}.s{font-size:30px;color:#5a3aa8;padding:0 50px 10px}.row{display:flex;flex-wrap:wrap;gap:10px;padding:0 40px}
.c{background:#fff;border-radius:22px;box-shadow:0 4px 0 #d8ccf4;text-align:center;font-size:26px;color:#2b2240;padding-bottom:10px}</style>
<script src="file://${ROOT}/vendor/gsap.min.js"></script><script src="file://${ROOT}/lib/ghostmode.js"></script><script src="file://${ROOT}/lib/actors.js"></script><script src="file://${ROOT}/lib/sets.js"></script></head><body>
<div class="h">GHOSTMODE · MODEL SHEET v1</div><div class="s">Generated from lib/actors.js. Ghost: same silhouette, eyes, glints, blush as GM.ghost. Kid: blue hoodie, brown hair with tuft, blue eyes.</div>
<div class="s">GHOST · expressions (GM.GFACE)</div><div class="row" id="g"></div>
<div class="s">KID · expressions (GM.KFACE)</div><div class="row" id="k"></div>
<div class="s">KID · poses (GM.KPOSE, IK hands)</div><div class="row" id="p"></div>
<div class="s">PALETTE</div><div class="row" id="pal"></div></body></html>`;
fs.writeFileSync('/tmp/claude-0/refsheet.html', html);
const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 2400, height: 1000 }, deviceScaleFactor: 1 });
pg.on('pageerror', (e) => { console.error(e.message); process.exitCode = 2; });
await pg.goto('file:///tmp/claude-0/refsheet.html'); await pg.evaluate(() => document.fonts.ready);
await pg.evaluate(() => {
  const cell = (row, label, w, h, vb, inner) => { const d = document.createElement('div'); d.className = 'c'; d.innerHTML = `<svg width="${w}" height="${h}" viewBox="${vb}">${inner}</svg><div>${label}</div>`; document.getElementById(row).appendChild(d); };
  Object.keys(GM.GFACE).forEach((n, i) => { const p = 'g' + i; cell('g', n, 220, 240, '-280 -360 560 620', GM.ghostPro(p, { shadow: .18, groundY: 240 })); GM.now((t) => GM.ghostFace(t, p, 0, n, { quick: 1 })); });
  Object.keys(GM.KFACE).forEach((n, i) => { const p = 'k' + i; cell('k', n, 210, 230, '-150 -590 300 330', GM.kidPro(p)); GM.now((t) => GM.kidFace2(t, p, 0, n, { quick: 1 })); });
  ['stand', 'relaxed', 'cheer', 'shrug', 'pointR', 'facepalm', 'cower', 'phone', 'hug', 'handsHips', 'shock', 'think', 'wave'].forEach((n, i) => { const p = 'p' + i; cell('p', n, 170, 300, '-260 -640 520 680', GM.kidPro(p)); GM.kidPoseNow(p, n); });
  [['#ffffff', 'ghost'], ['#dcefff', 'ghost shade'], ['#29406a', 'ghost line'], ['#ff8fb1', 'blush'], ['#3a8bff', 'hoodie'], ['#1747b8', 'hoodie shade'], ['#b06d36', 'hair'], ['#ffe6d2', 'skin'], ['#ffd23f', 'accent yellow'], ['#ff3d5a', 'accent red'], ['#3fe0ff', 'accent cyan'], ['#b08cff', 'room purple'], ['#8fd8cf', 'kitchen teal'], ['#2b2240', 'ink']].forEach(([c, n]) => { const d = document.createElement('div'); d.className = 'c'; d.innerHTML = `<div style="width:150px;height:90px;background:${c};border-radius:16px 16px 0 0;border-bottom:3px solid #2b2240"></div><div>${n}<br><small>${c}</small></div>`; document.getElementById('pal').appendChild(d); });
});
await pg.screenshot({ path: path.join(ROOT, '..', 'docs', 'model-sheet.png'), fullPage: true }); await b.close(); console.log('docs/model-sheet.png');
