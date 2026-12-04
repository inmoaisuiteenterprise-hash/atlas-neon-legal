// VESTIGIA · motor de documental (canvas 1920x1080 o 1080x1920).
// Identidad propia: película fotográfica. Fotos que se «revelan» (de negativo a positivo), marco de negativo
// con perforaciones, fugas de luz rojizas, polvo y grano; textos en Bebas (blanco roto) con palabras en rojo
// y rótulos de máquina de escribir. Todo se decide con window.PLAN (lo genera velado_pagina.py).
(function () {
  const BL = "#ebe6dc", RO = "#c0281f", GR = "#9a968e";
  let C, g, W, H, IM = {}, GRANO = [], VERT = false;
  const cl = (x, a, b) => Math.max(a, Math.min(b, x)), ease = x => x < 0 ? 0 : x > 1 ? 1 : x * x * (3 - 2 * x);
  const easeOut = x => 1 - Math.pow(1 - cl(x, 0, 1), 3);
  function rnd(s) { s = Math.sin(s * 127.1) * 43758.5453; return s - Math.floor(s); }

  function cargar(src) { return new Promise(r => { const i = new Image(); i.onload = () => r(i); i.onerror = () => { console.log("ERR img " + src); r(null); }; i.src = src; }); }

  function cover(img, x, y, w, h, zoom, fx, fy) {   // dibuja la imagen cubriendo el rectángulo, con zoom y centro (fx,fy) en fracción
    if (!img) return; const s = Math.max(w / img.width, h / img.height) * zoom, iw = img.width * s, ih = img.height * s;
    const ox = x + w / 2 - (fx * iw), oy = y + h / 2 - (fy * ih);
    g.drawImage(img, cl(ox, x + w - iw, x), cl(oy, y + h - ih, y), iw, ih);
  }
  function contain(img, cx, cy, mw, mh) { if (!img) return [0, 0]; const s = Math.min(mw / img.width, mh / img.height), w = img.width * s, h = img.height * s; g.drawImage(img, cx - w / 2, cy - h / 2, w, h); return [w, h]; }

  // ---------- tipos de plano ----------
  function kb(p, u) { const k = p.kb || [0.5, 0.5, 1.04, 0.5, 0.5, 1.14]; return [k[0] + (k[3] - k[0]) * u, k[1] + (k[4] - k[1]) * u, k[2] + (k[5] - k[2]) * u]; }
  function foto(p, lt, dur) {
    const u = cl(lt / Math.max(dur, 0.1), 0, 1), [fx, fy, z] = kb(p, ease(u)), img = IM[p.img];
    g.fillStyle = "#060606"; g.fillRect(0, 0, W, H);
    const marco = p.marco !== false && p.tipo === "foto";
    let x = 0, y = 0, w = W, h = H;
    if (marco) { const m = VERT ? 70 : 90; x = m; y = m * (VERT ? 3.2 : 0.9); w = W - 2 * m; h = H - 2 * y; }
    g.save();
    let f = p.bn ? "grayscale(1) sepia(0.25) contrast(1.15) brightness(0.92)" : "saturate(0.55) contrast(1.12) brightness(0.8)";
    const rev = p.revelar ? ease(cl((lt - 0.15) / 1.6, 0, 1)) : 1;                 // de negativo a positivo
    if (rev < 1) f = `invert(${(1 - rev).toFixed(3)}) ` + f + ` brightness(${(0.35 + 0.65 * rev).toFixed(3)})`;
    const vertical = img && img.height > img.width * 0.92 && !p.cubrir;
    if (vertical) {   // retrato o documento en vertical: fondo desenfocado y la imagen entera, sin cortar cabezas
      g.save(); g.filter = "grayscale(0.7) blur(18px) brightness(0.45)"; cover(img, x, y, w, h, 1.2, 0.5, 0.5); g.restore();
      g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); g.filter = f;
      const s = h * 0.94 / img.height * (0.96 + 0.08 * ease(u)) * (p.zv || 1), iw = img.width * s, ih = img.height * s;
      g.drawImage(img, x + w / 2 - iw / 2 + (fx - 0.5) * 60, y + h / 2 - ih / 2 + (p.dy || 0) * ih, iw, ih); g.restore();
    } else { g.filter = f; cover(img, x, y, w, h, z, fx, fy); }
    g.filter = "none"; g.restore();
    if (rev < 1) { g.fillStyle = `rgba(150,20,10,${(0.35 * (1 - rev)).toFixed(3)})`; g.globalCompositeOperation = "multiply"; g.fillRect(x, y, w, h); g.globalCompositeOperation = "source-over"; }
    if (marco) negativo(x, y, w, h, p.etiqueta);
    if (p.circulo) circulo(p.circulo, lt);
  }
  function negativo(x, y, w, h, etq) {   // marco de película: franjas negras con perforaciones y numeración
    g.fillStyle = "#0b0a09"; const b = VERT ? 70 : 90;
    g.fillRect(0, 0, W, y); g.fillRect(0, y + h, W, H - y - h); g.fillRect(0, y, x, h); g.fillRect(x + w, y, W - x - w, h);
    g.fillStyle = "#1c1a17"; const pw = 34, ph = 22, n = Math.floor(W / 62);
    for (let i = 0; i < n; i++) { const px = 14 + i * 62; g.fillRect(px, y - ph - 16, pw, ph); g.fillRect(px, y + h + 16, pw, ph); }
    g.font = "22px Mono"; g.fillStyle = "rgba(200,120,60,0.55)"; g.textBaseline = "alphabetic";
    if (etq) { g.fillText(etq, x + 10, y + h + 14 + ph + 30); }
    g.strokeStyle = "rgba(235,230,220,0.08)"; g.lineWidth = 2; g.strokeRect(x, y, w, h);
  }
  function circulo(c, lt) {   // anotación en rojo que se dibuja sola (como un círculo de rotulador sobre la foto)
    const u = easeOut((lt - (c.a || 0.8)) / 0.9); if (u <= 0) return;
    g.save(); g.strokeStyle = RO; g.lineWidth = 7; g.lineCap = "round"; g.globalAlpha = 0.92; g.beginPath();
    const n = 60, rx = c.rx, ry = c.ry || c.rx;
    for (let i = 0; i <= n * u * 1.08; i++) { const a = -1.9 + i / n * Math.PI * 2, j = 1 + 0.05 * Math.sin(i * 0.7); const px = c.x + Math.cos(a) * rx * j, py = c.y + Math.sin(a) * ry * j; i ? g.lineTo(px, py) : g.moveTo(px, py); }
    g.stroke(); g.restore();
    if (c.t && u > 0.6) etiqueta(c.t, c.tx ?? c.x + rx + 30, c.ty ?? c.y - ry - 10, (u - 0.6) / 0.4);
  }
  function etiqueta(t, x, y, a) { g.save(); g.globalAlpha = cl(a, 0, 1); g.font = "46px Bebas"; g.fillStyle = BL; g.shadowColor = "rgba(0,0,0,0.9)"; g.shadowBlur = 16; g.fillText(t, x, y); g.restore(); }

  function escena(p, lt, dur) {   // imagen realista oscura con zoom lento, niebla y nieve
    const u = cl(lt / Math.max(dur, 0.1), 0, 1), [fx, fy, z] = kb(p, ease(u));
    g.save(); g.filter = "saturate(0.6) contrast(1.15) brightness(0.72)"; cover(IM[p.img], 0, 0, W, H, z, fx, fy); g.restore();
    if (p.nieve !== false) nieve(lt, p.nieve || 1);
    if (p.circulo) circulo(p.circulo, lt);
  }
  function nieve(t, k) {
    g.save(); g.fillStyle = "rgba(230,236,245,0.75)";
    for (let i = 0; i < 160 * k; i++) {
      const s = rnd(i + 1) * 2.4 + 0.8, x = (rnd(i * 3.1) * W + t * (18 + 30 * rnd(i * 7.3)) + Math.sin(t * 0.8 + i) * 12) % W;
      const y = (rnd(i * 5.7) * H + t * (40 + 60 * s)) % H; g.globalAlpha = 0.25 + 0.5 * rnd(i * 9.1); g.fillRect(x, y, s, s);
    }
    g.restore();
  }
  function objetos(p, lt) {   // objetos recortados sobre negro, aparecen de uno en uno con brillo cálido
    g.fillStyle = "#050505"; g.fillRect(0, 0, W, H);
    const its = p.items, n = its.length, esp = VERT ? Math.min(W * 0.9 / Math.min(n, 2), 620) : Math.min(W * 0.84 / n, n === 1 ? 780 : n === 2 ? 640 : 520);
    its.forEach((o, i) => {
      const a = easeOut((lt - (o.a || i * 0.5)) / 0.7); if (a <= 0) return;
      let cx, cy; if (VERT) { const fila = Math.floor(i / 2), col = i % 2, cols = Math.min(n - fila * 2, 2); cx = W / 2 + (col - (cols - 1) / 2) * esp; cy = H / 2 + (fila - (Math.ceil(n / 2) - 1) / 2) * esp * 1.05; }
      else { cx = W / 2 + (i - (n - 1) / 2) * esp; cy = H / 2 + 20; }
      const gl = g.createRadialGradient(cx, cy, 10, cx, cy, esp * 0.6); gl.addColorStop(0, `rgba(190,120,60,${0.18 * a})`); gl.addColorStop(1, "rgba(0,0,0,0)");
      g.fillStyle = gl; g.fillRect(cx - esp, cy - esp, esp * 2, esp * 2);
      g.save(); g.globalAlpha = a; g.filter = "saturate(0.75) contrast(1.1)"; contain(IM[o.img], cx, cy + (1 - a) * 30, esp * 0.82, esp * 0.82); g.restore();
      if (o.t) { g.save(); g.globalAlpha = a; g.font = "26px Mono"; g.fillStyle = GR; g.textAlign = "center"; g.fillText(o.t, cx, cy + esp * 0.5); g.restore(); }
    });
  }
  function retratos(p, lt) {   // fichas con retrato de archivo, nombre y edad (máquina de escribir)
    g.fillStyle = "#070707"; g.fillRect(0, 0, W, H);
    if (p.fondo) { g.save(); g.globalAlpha = 0.25; g.filter = "grayscale(1) blur(6px)"; cover(IM[p.fondo], 0, 0, W, H, 1.1, 0.5, 0.5); g.restore(); }
    const its = p.items, n = its.length, cw = VERT ? 300 : (n === 1 ? 470 : n === 2 ? 420 : 360), ch = cw * 1.28, gap = VERT ? 40 : 70;
    its.forEach((o, i) => {
      const a = easeOut((lt - (o.a ?? i * 0.6)) / 0.6); if (a <= 0) return;
      let cx = W / 2 + (i - (n - 1) / 2) * (cw + gap), cy = H / 2 - 40;
      if (VERT) { cx = W / 2 + ((i % 2) - (Math.min(n, 2) - 1) / 2) * (cw + gap); cy = H / 2 - 120 + Math.floor(i / 2) * (ch + 120) - (Math.ceil(n / 2) - 1) * (ch + 120) / 2; }
      const rot = (i % 2 ? 1 : -1) * 0.025;
      g.save(); g.translate(cx, cy + (1 - a) * 40); g.rotate(rot); g.globalAlpha = a;
      g.fillStyle = "#d9d3c7"; g.shadowColor = "rgba(0,0,0,0.8)"; g.shadowBlur = 30; g.fillRect(-cw / 2 - 14, -ch / 2 - 14, cw + 28, ch + 28); g.shadowBlur = 0;
      g.save(); g.beginPath(); g.rect(-cw / 2, -ch / 2, cw, ch); g.clip(); g.filter = "grayscale(1) contrast(1.15) brightness(0.9)";
      const img = IM[o.img]; if (img) { const f = o.f || [0.5, 0.3]; const s = Math.max(cw / img.width, ch / img.height) * (o.z || 1), iw = img.width * s, ih = img.height * s; g.drawImage(img, cl(-iw * f[0], cw / 2 - iw, -cw / 2), cl(-ih * f[1], ch / 2 - ih, -ch / 2), iw, ih); }
      g.restore();
      g.font = "40px Bebas"; g.fillStyle = BL; g.textAlign = "center"; g.fillText(o.nombre || "", 0, ch / 2 + 74);
      if (o.sub) { g.font = "24px Mono"; g.fillStyle = GR; g.fillText(o.sub, 0, ch / 2 + 108); }
      if (o.cruz && lt > (o.cruz)) { const k = easeOut((lt - o.cruz) / 0.5); g.strokeStyle = RO; g.lineWidth = 8; g.globalAlpha = a * 0.9; g.beginPath(); g.moveTo(-cw / 2, ch / 2); g.lineTo(-cw / 2 + cw * k, ch / 2 - ch * k); g.stroke(); }
      g.restore();
    });
  }
  function fecha(p, lt) {   // cartela: fecha en máquina de escribir que se teclea, lugar debajo
    g.fillStyle = "#060606"; g.fillRect(0, 0, W, H);
    if (p.fondo) { g.save(); g.globalAlpha = 0.35; g.filter = "grayscale(0.6) brightness(0.6) blur(2px)"; cover(IM[p.fondo], 0, 0, W, H, 1.08 + lt * 0.01, 0.5, 0.5); g.restore(); }
    const n = Math.floor(cl((lt - 0.2) / 0.06, 0, p.t.length)), s = p.t.slice(0, n);
    g.save(); g.textAlign = "center"; g.font = (VERT ? 92 : 120) + "px Bebas"; g.fillStyle = BL; g.fillText(s, W / 2, H / 2);
    if (n < p.t.length && Math.floor(lt * 3) % 2 === 0) { const w = g.measureText(s).width; g.fillStyle = RO; g.fillRect(W / 2 + w / 2 + 8, H / 2 - 90, 8, 96); }
    const a = easeOut((lt - 0.3 - p.t.length * 0.06) / 0.6);
    if (p.sub && a > 0) { g.globalAlpha = a; g.font = (VERT ? 30 : 36) + "px Mono"; g.fillStyle = GR; g.fillText(p.sub, W / 2, H / 2 + 76); g.fillStyle = RO; g.fillRect(W / 2 - 120 * a, H / 2 + 30, 240 * a, 6); }
    g.restore();
  }
  function texto(p, lt) {   // frase sobre negro: las palabras aparecen cuando se dicen; las marcadas, en rojo
    g.fillStyle = "#050505"; g.fillRect(0, 0, W, H);
    if (p.fondo) { g.save(); g.globalAlpha = 0.22; g.filter = "grayscale(1) blur(3px)"; cover(IM[p.fondo], 0, 0, W, H, 1.1 + lt * 0.006, 0.5, 0.5); g.restore(); }
    renderPalabras(p.palabras, lt, W / 2, H / 2, VERT ? 96 : 110, VERT ? W * 0.86 : W * 0.78, true);
  }
  function renderPalabras(ps, lt, cx, cy, tam, maxw, centrado) {
    g.save(); g.font = tam + "px Bebas"; g.textBaseline = "alphabetic";
    const sp = g.measureText(" ").width, lineas = [[]]; let w = 0;
    ps.forEach(o => { const ww = g.measureText(o.w).width; if (w + ww > maxw && lineas[lineas.length - 1].length) { lineas.push([]); w = 0; } lineas[lineas.length - 1].push([o, ww]); w += ww + sp; });
    const lh = tam * 1.05, y0 = cy - (lineas.length - 1) * lh / 2 + tam * 0.35;
    lineas.forEach((L, j) => {
      const tw = L.reduce((s, [, ww]) => s + ww + sp, -sp); let x = cx - tw / 2;
      L.forEach(([o, ww]) => {
        const a = easeOut((lt - o.a) / 0.22);
        if (a > 0) { g.globalAlpha = a; g.fillStyle = o.r ? RO : BL; g.shadowColor = "rgba(0,0,0,0.85)"; g.shadowBlur = 18; g.fillText(o.w, x, y0 + j * lh + (1 - a) * 14); }
        x += ww + sp;
      });
    });
    g.restore();
  }
  function rotulo(o, lt) {   // texto encima de una foto/escena (abajo a la izquierda, con raya roja)
    const a = easeOut((lt - o.a) / 0.35), b = o.b != null ? 1 - easeOut((lt - o.b) / 0.4) : 1, k = Math.min(a, b); if (k <= 0) return;
    g.save(); g.globalAlpha = k; const tam = o.tam || (VERT ? 78 : 92); g.font = tam + "px Bebas"; g.textAlign = o.centro ? "center" : "left";
    const x = o.x ?? (o.centro ? W / 2 : (VERT ? 70 : 140)), y = o.y ?? (VERT ? H * 0.72 : H - 170);
    g.shadowColor = "rgba(0,0,0,0.95)"; g.shadowBlur = 24; let xx = o.centro ? x - g.measureText(o.t).width / 2 : x; g.textAlign = "left";
    o.t.split(" ").forEach(w => { const rojo = (o.rojo || []).includes(w); g.fillStyle = rojo ? RO : BL; g.fillText(w, xx, y); xx += g.measureText(w + " ").width; });
    g.shadowBlur = 0; if (!o.centro) { g.fillStyle = RO; g.fillRect(x, y + 18, 120 * a, 7); }
    if (o.sub) { g.font = (VERT ? 28 : 32) + "px Mono"; g.fillStyle = GR; g.fillText(o.sub, o.centro ? W / 2 - g.measureText(o.sub).width / 2 : x, y + 66); }
    g.restore();
  }
  function marca(p, lt, dur) {   // presentación «VESTIGIA»: un fotograma que se vela con luz y deja el nombre
    g.fillStyle = "#040404"; g.fillRect(0, 0, W, H);
    const u = cl(lt / dur, 0, 1), cx = W / 2, cy = H / 2, fw = VERT ? 900 : 1100, fh = VERT ? 520 : 600;
    g.fillStyle = "#0f0d0b"; g.fillRect(0, cy - fh / 2 - 60, W, fh + 120); g.fillStyle = "#040404";
    for (let i = 0; i < W / 62; i++) { const px = ((i * 62 - lt * 120) % W + W) % W; g.fillRect(px, cy - fh / 2 - 44, 34, 22); g.fillRect(px, cy + fh / 2 + 22, 34, 22); }
    const fl = easeOut((lt - 0.3) / 1.2), gl = g.createRadialGradient(cx + 220, cy, 20, cx + 220, cy, fw * 0.9);
    gl.addColorStop(0, `rgba(255,214,170,${0.55 * fl * (1 - 0.6 * ease((lt - 2) / 1.5))})`); gl.addColorStop(0.5, `rgba(200,70,30,${0.25 * fl})`); gl.addColorStop(1, "rgba(0,0,0,0)");
    g.fillStyle = gl; g.fillRect(0, cy - fh / 2, W, fh);
    const a = easeOut((lt - 0.9) / 0.8); g.save(); g.globalAlpha = a; g.textAlign = "center"; g.font = (VERT ? 120 : 170) + "px Bebas"; g.fillStyle = BL; g.shadowColor = "rgba(0,0,0,0.8)"; g.shadowBlur = 20;
    g.fillText(p.titulo || "OSCURNA", cx, cy + 40); g.shadowBlur = 0; g.fillStyle = RO; g.fillRect(cx - 200 * a, cy + 76, 400 * a, 10);
    g.font = (VERT ? 26 : 32) + "px Mono"; g.fillStyle = GR; g.globalAlpha = easeOut((lt - 1.6) / 0.7); g.fillText(p.sub || "CASOS REALES · LO ÚNICO QUE QUEDÓ", cx, cy + 140); g.restore();
    const out = ease((lt - dur + 0.6) / 0.6); if (out > 0) { g.fillStyle = `rgba(0,0,0,${out})`; g.fillRect(0, 0, W, H); }
  }

  // ---------- acabado de película (igual en todos los planos) ----------
  function acabado(t) {
    // fuga de luz roja/ámbar que entra por un lado de vez en cuando
    const ph = (t * 0.07) % 1, fuga = Math.max(0, Math.sin(ph * Math.PI * 2)) ** 6 * 0.5;
    if (fuga > 0.01) { const lx = (Math.floor(t * 0.07) % 2) ? W : 0, gr = g.createRadialGradient(lx, H * 0.4, 30, lx, H * 0.4, W * 0.55); gr.addColorStop(0, `rgba(255,120,50,${fuga})`); gr.addColorStop(0.4, `rgba(190,40,20,${fuga * 0.5})`); gr.addColorStop(1, "rgba(0,0,0,0)"); g.globalCompositeOperation = "screen"; g.fillStyle = gr; g.fillRect(0, 0, W, H); g.globalCompositeOperation = "source-over"; }
    // polvo y rayas finas
    const f = Math.floor(t * 24); g.fillStyle = "rgba(235,230,220,0.5)";
    for (let i = 0; i < 6; i++) { if (rnd(f * 13 + i) > 0.55) continue; const x = rnd(f * 7 + i * 3) * W, y = rnd(f * 11 + i * 5) * H, s = 1 + rnd(f + i) * 3; g.fillRect(x, y, s, s * (1 + rnd(i + f * 2) * 3)); }
    if (rnd(f * 0.37) > 0.82) { g.fillStyle = "rgba(235,230,220,0.10)"; g.fillRect(rnd(f * 1.3) * W, 0, 1.5, H); }
    // grano
    g.globalAlpha = 0.16; g.globalCompositeOperation = "overlay"; g.drawImage(GRANO[f % GRANO.length], 0, 0, W, H); g.globalCompositeOperation = "source-over"; g.globalAlpha = 1;
    // viñeta
    const v = g.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.35, W / 2, H / 2, Math.max(W, H) * 0.75); v.addColorStop(0, "rgba(0,0,0,0)"); v.addColorStop(1, "rgba(0,0,0,0.6)"); g.fillStyle = v; g.fillRect(0, 0, W, H);
  }
  function plano(p, lt, dur) {
    ({ foto, escena, objetos, retratos, fecha, texto, marca })[p.tipo](p, lt, dur);
    for (const o of p.rotulos || []) rotulo(o, lt);
  }
  window.frame = function (t) {
    const P = window.PLAN; let i = P.findIndex(p => t >= p.t0 && t < p.t1); if (i < 0) i = P.length - 1;
    const p = P[i], lt = t - p.t0, dur = p.t1 - p.t0, gw = Math.sin(t * 9) * 0.6;   // ligero baile de la película
    g.setTransform(1, 0, 0, 1, gw, 0); plano(p, lt, dur);
    const fd = p.fundido ?? 0.5; if (i > 0 && lt < fd && P[i - 1].tipo !== "marca") { g.globalAlpha = 1 - lt / fd; plano(P[i - 1], t - P[i - 1].t0, P[i - 1].t1 - P[i - 1].t0); g.globalAlpha = 1; }
    g.setTransform(1, 0, 0, 1, 0, 0); acabado(t);
    if (window.EXTRA) window.EXTRA(g, t, W, H);
  };
  window.iniciar = async function (w, h) {
    W = w; H = h; VERT = h > w; C = document.getElementById("c"); C.width = W; C.height = H; g = C.getContext("2d");
    for (let k = 0; k < 6; k++) { const c = document.createElement("canvas"); c.width = W / 2; c.height = H / 2; const q = c.getContext("2d"), d = q.createImageData(c.width, c.height); for (let i = 0; i < d.data.length; i += 4) { const v = 128 + (Math.random() - 0.5) * 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; } q.putImageData(d, 0, 0); GRANO.push(c); }
    const srcs = new Set(); for (const p of window.PLAN) { for (const k of ["img", "fondo"]) if (p[k]) srcs.add(p[k]); for (const o of p.items || []) if (o.img) srcs.add(o.img); }
    await Promise.all([...srcs].map(async s => { IM[s] = await cargar(window.BASE + s); }));
    await document.fonts.load("120px Bebas"); await document.fonts.load("30px Mono");
    window.frame(0); window.done = true;
  };
})();
