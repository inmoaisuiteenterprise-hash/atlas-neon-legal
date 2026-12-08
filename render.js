// Uso: node render.js pagina.html carpeta inicio fin fps ancho alto  (fotogramas f%06d.jpg)
const { chromium } = require('playwright-core'); const path = require('path');
const [html, dir, a, b, fps, W, H] = [process.argv[2], process.argv[3], +process.argv[4], +process.argv[5], +process.argv[6], +process.argv[7], +process.argv[8]];
(async () => {
  const br = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--allow-file-access-from-files','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'] });
  const p = await br.newPage({ viewport: { width: W, height: H } }); p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto('file://' + path.resolve(html)); await p.waitForFunction('window.done', { timeout: 180000 }); await p.evaluate(() => document.fonts.ready);
  for (let i = Math.max(0, a - 2); i < a; i++) await p.evaluate(x => frame(x), i / fps);
  for (let i = a; i < b; i++) { await p.evaluate(x => frame(x), i / fps); await p.screenshot({ path: `${dir}/f${String(i).padStart(6, '0')}.jpg`, type: 'jpeg', quality: 90 }); }
  await br.close();
})();
