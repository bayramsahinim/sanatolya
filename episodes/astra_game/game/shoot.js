// usage: node shoot.js <scene> <out_dir> <t0> <t1> <fps>   -> PNG frames via headless Chromium (WebGL)
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const [scene, out, t0, t1, fps] = [process.argv[2], process.argv[3], +process.argv[4], +process.argv[5], +process.argv[6]];
const VW = +(process.argv[7] || 1080), VH = +(process.argv[8] || 1920);
const root = __dirname;
const srv = http.createServer((q, r) => {
  const f = path.join(root, decodeURIComponent(q.url.split('?')[0]));
  if (!f.startsWith(root) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'Content-Type': f.endsWith('.js') ? 'text/javascript' : 'text/html' });
  fs.createReadStream(f).pipe(r);
}).listen(0, async () => {
  const port = srv.address().port;
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: VW, height: VH } });
  p.on('console', m => m.type() === 'error' && console.log('console:', m.text()));
  p.on('pageerror', e => console.log('pageerror:', e.message));
  await p.goto(`http://127.0.0.1:${port}/index.html?scene=${scene}&w=${VW}&h=${VH}`);
  await p.waitForFunction('window.ready === true', null, { timeout: 60000 });
  fs.mkdirSync(out, { recursive: true });
  const n = Math.round((t1 - t0) * fps);
  for (let i = 0; i < n; i++) {
    await p.evaluate(t => window.renderAt(t), t0 + i / fps);
    await p.screenshot({ path: path.join(out, `f${String(i).padStart(4, '0')}.png`) });
  }
  await b.close(); srv.close();
});
