// Uso: node render.js pagina.html carpeta inicio fin fps ancho alto  (fotogramas f%06d.jpg)
// Captura los píxeles del lienzo de la página (no una captura de pantalla): funciona también con WebGL por software.
const { chromium } = require('playwright-core'); const path = require('path'); const fs = require('fs');
const [html, dir, a, b, fps, W, H] = [process.argv[2], process.argv[3], +process.argv[4], +process.argv[5], +process.argv[6], +process.argv[7], +process.argv[8]];
(async () => {
  const br = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--allow-file-access-from-files', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await br.newPage({ viewport: { width: W, height: H } }); p.setDefaultTimeout(600000); p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => { if (/ERR/.test(m.text())) console.log(m.text()); });
  await p.goto('file://' + path.resolve(html)); await p.waitForFunction('window.done', { timeout: 300000 }); await p.evaluate(() => document.fonts.ready);
  for (let i = Math.max(0, a - 2); i < a; i++) await p.evaluate(x => frame(x), i / fps);
  for (let i = a; i < b; i++) {
    const d = await p.evaluate(async x => { await frame(x); return document.getElementById('c').toDataURL('image/jpeg', 0.92); }, i / fps);
    fs.writeFileSync(`${dir}/f${String(i).padStart(6, '0')}.jpg`, Buffer.from(d.slice(d.indexOf(',') + 1), 'base64'));
    if (i % 300 === 0) console.log('fotograma', i);
  }
  await br.close();
})();
