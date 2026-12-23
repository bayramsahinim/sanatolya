// render.mjs — world frames for the Make Up Short.  node render.mjs --stills=t1,t2 | --workers=4 --worker=k   -> build/sleep/world/
import fs from 'node:fs'; import path from 'node:path'; import http from 'node:http'; import { createRequire } from 'node:module'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.resolve(here, '../../..'), puppeteer = (await import(path.join(ROOT, 'yumurta/engine/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js'))).default;
const A = Object.fromEntries(process.argv.slice(2).map(a => a.replace(/^--/, '').split('='))), OUT = path.join(ROOT, 'build/sleep', A.stills ? 'stills' : 'world'); fs.mkdirSync(OUT, { recursive: true });
const TY = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.gif': 'image/gif' };
const srv = http.createServer((q, s) => { const p = path.join(ROOT, decodeURIComponent(new URL(q.url, 'http://x').pathname)); if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { s.writeHead(404); return s.end(); } s.writeHead(200, { 'Content-Type': TY[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(s); });
await new Promise(r => srv.listen(0, '127.0.0.1', r));
const br = await puppeteer.launch({ executablePath: process.env.CHROME_PATH || '/opt/pw-browsers/chromium', headless: 'new', protocolTimeout: 0, args: ['--no-sandbox', '--ignore-gpu-blocklist', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const pg = await br.newPage(); pg.on('pageerror', e => { console.log('PAGEERROR', e.message, e.stack); process.exit(1); }); pg.on('console', m => { if (m.type() === 'error' || m.type() === 'warn') console.log(m.text()); });
let T0 = Date.now(); await pg.goto(`http://127.0.0.1:${srv.address().port}/episodes/sleep/world/index.html`); await pg.waitForFunction(() => window.__ready, { timeout: 60000 });
const meta = await pg.evaluate(() => window.__meta); console.log('ready', Date.now() - T0, 'ms'); T0 = Date.now(); let n = 0;
const shot = async (t, f) => { const u = await pg.evaluate(t => { window.render(t); return document.getElementById('out').toDataURL('image/jpeg', .95); }, t); fs.writeFileSync(f + '.tmp', Buffer.from(u.slice(u.indexOf(',') + 1), 'base64')); fs.renameSync(f + '.tmp', f); n++; };
const W = +(A.workers || 1), K = +(A.worker || 0);
if (A.cover) for (const k of A.cover) { const u = await pg.evaluate((k, hi) => window.cover(k, hi), k, !A.lo); fs.writeFileSync(path.join(OUT, `../cover_${k}.jpg`), Buffer.from(u.slice(u.indexOf(',') + 1), 'base64')); }
else if (A.stills) { const ts = A.stills === 'mid' ? meta.shots.flatMap((s, i) => { const e = meta.shots[i + 1] ?? meta.DUR; return [s + (e - s) * .25, s + (e - s) * .8]; }) : A.stills.split(',').map(Number); for (let i = K; i < ts.length; i += W) await shot(ts[i], path.join(OUT, `s${String(Math.round(ts[i] * 100)).padStart(5, '0')}.jpg`)); }
else { const N = Math.ceil(meta.DUR * 30); for (let i = K; i < N; i += W) { const f = path.join(OUT, `f${String(i).padStart(5, '0')}.jpg`); if (!fs.existsSync(f)) { await shot(i / 30, f); if (n % 40 === 0) console.log(`w${K} ${i}/${N} ${((Date.now() - T0) / n).toFixed(0)} ms/frame`); } } }
console.log(`w${K} done ${n} frames, ${((Date.now() - T0) / Math.max(1, n)).toFixed(0)} ms/frame`); await br.close(); srv.close();
