// Uji mesin baca versi web (web/omr.js) pada foto sintetis.
// Pemakaian: node tools/uji_web.js <folder>   (berisi s*.pgm + s*.txt dari tools/buat_ljk_sintetis.py)
const OMR = require('../web/omr.js'), fs = require('fs'), path = require('path');
function pgm(f) { const b = fs.readFileSync(f); let p = 0, tok = []; while (tok.length < 4) { while (/\s/.test(String.fromCharCode(b[p]))) p++; let s = ''; while (!/\s/.test(String.fromCharCode(b[p]))) s += String.fromCharCode(b[p++]); tok.push(s); } p++; const w = +tok[1], h = +tok[2]; return { w, h, g: new Uint8Array(b.buffer, b.byteOffset + p, w * h) }; }
const dir = process.argv[2] || '.';
let tot = 0, bad = 0;
for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.pgm')).sort()) {
  const T = fs.readFileSync(path.join(dir, f.replace('.pgm', '.txt')), 'utf8').trim().split('\n').map(l => l.split(' '));
  const r = OMR.readSheet(pgm(path.join(dir, f)), { n: T.length });
  if (!r.ok) { console.log(f, r.error); bad += T.length; tot += T.length; continue; }
  let e = 0;
  T.forEach(([a, s], i) => { tot++; const g = r.answers[i]; const gs = g.status === 'ragu' ? (g.choice ? 'ok' : 'kosong') : g.status; if ((g.choice || '-') !== a || gs !== s) e++; });
  bad += e; console.log(f, 'salah', e);
}
console.log('TOTAL salah', bad, 'dari', tot);
