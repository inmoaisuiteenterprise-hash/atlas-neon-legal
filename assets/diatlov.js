// Oscurna · Diátlov: tipos de plano propios del episodio (se cargan como módulo externo sobre velado5.js; usan window.VC).
// secuencia: vuelo 3D sobre el relieve real (fotogramas JPG cargados a demanda) con pines proyectados, niebla, nieve y rótulo de reconstrucción.
// tabla: hechos frente a hipótesis (✓ / ✗ / ?) · barras: valores medidos · placa: corte de la ladera y placa de nieve (reconstrucción hipotética).
(function () {
  const V = window.VC; const T = window.TIPOS = window.TIPOS || {};
  const SEQ = {}, ORDEN = [];   // caché LRU de fotogramas
  const L = (es, en) => (window.LANG === "en" ? en : es);
  function idx(p, lt) { return Math.max(0, Math.min(p.n - 1, Math.floor((p.of || 0) + lt * (p.fps || 30) * (p.vel || 1)))); }
  function src(p, i) { return `${window.BASE}${p.seq}/${String(i).padStart(4, "0")}.jpg`; }
  async function asegurar(p, i) {
    const k = src(p, i); if (SEQ[k]) return SEQ[k];
    SEQ[k] = await V.cargar(k); ORDEN.push(k); while (ORDEN.length > 120) delete SEQ[ORDEN.shift()]; return SEQ[k];
  }
  window.PRE = async function (t) {   // antes de dibujar: cargar el fotograma que toca (y el plano anterior, por los fundidos)
    const P = window.PLAN; let i = P.findIndex(p => t >= p.t0 && t < p.t1); if (i < 0) i = P.length - 1;
    for (const q of [P[i], P[i - 1]]) if (q && q.tipo === "secuencia") { const j = idx(q, t - q.t0); await asegurar(q, j); }
  };
  const f0 = window.frame; window.frame = async function (t) { await window.PRE(t); f0(t); };

  function niebla(g, W, H, lt, fuerza) {
    for (let k = 0; k < 4; k++) {
      const y = H * (0.45 + 0.13 * k), x = ((lt * (18 + 9 * k) + k * 400) % (W + 800)) - 400;
      const gr = g.createRadialGradient(x, y, 0, x, y, W * 0.55); gr.addColorStop(0, `rgba(190,198,210,${0.10 * fuerza})`); gr.addColorStop(1, "rgba(190,198,210,0)");
      g.save(); g.scale(1, 0.32); g.fillStyle = gr; g.fillRect(0, 0, W, H / 0.32); g.restore();
    }
  }
  function nieve(g, W, H, lt, n, viento) {
    g.save(); g.fillStyle = "rgba(235,240,248,0.75)";
    for (let i = 0; i < n; i++) {
      const r = Math.sin(i * 12.9898) * 43758.5453, u = r - Math.floor(r), v = (Math.sin(i * 78.233) * 12345.678) % 1;
      const x = ((u * W + lt * viento * (0.6 + u)) % W + W) % W, y = ((Math.abs(v) * H + lt * (40 + 60 * u)) % H);
      g.globalAlpha = 0.25 + 0.5 * u; g.fillRect(x, y, 1.5 + 2 * u, 1.5 + 2 * u);
    }
    g.restore();
  }
  T.secuencia = function (p, lt, dur) {
    const g = V.g, W = V.W, H = V.H, i = idx(p, lt), im = SEQ[src(p, i)];
    g.fillStyle = "#0b0d11"; g.fillRect(0, 0, W, H);
    if (im) {
      g.save(); if (p.noche) g.filter = "brightness(0.85) saturate(0.55) contrast(1.12)"; V.cover(im, 0, 0, W, H, 1.0 + 0.01 * lt / Math.max(1, dur), 0.5, 0.5); g.restore();
      if (p.noche) { g.save(); g.globalCompositeOperation = "multiply"; g.fillStyle = "rgb(175,188,222)"; g.fillRect(0, 0, W, H); g.restore(); }
    }
    niebla(g, W, H, lt, p.niebla ?? 1); if (p.nieve) nieve(g, W, H, lt, p.nieve, p.viento || 140);
    const pr = (p.proy || [])[Math.min(i, (p.proy || []).length - 1)] || {};
    for (const o of p.puntos || []) {   // pin sobre el relieve, en su posición proyectada en este fotograma
      if (lt < (o.a || 0)) continue; const q = pr[o.k]; if (!q) continue;
      const x = q[0] * W, y = q[1] * H; if (x < -50 || x > W + 50 || y < -50 || y > H + 50) continue; const k = V.easeOut((lt - (o.a || 0)) / 0.4);
      g.save(); g.globalAlpha = k; g.strokeStyle = V.ROV; g.lineWidth = 3; g.beginPath(); g.moveTo(x, y); g.lineTo(x, y - 90); g.stroke();
      g.fillStyle = V.ROV; g.shadowColor = V.ROV; g.shadowBlur = 16; g.beginPath(); g.arc(x, y, 8, 0, 7); g.fill(); g.shadowBlur = 0;
      g.font = V.SANS(V.VERT ? 40 : 34, 900); g.fillStyle = V.BL; g.shadowColor = "#000"; g.shadowBlur = 14; g.textAlign = "center"; g.fillText(V.teclear(o.t, lt, (o.a || 0) + 0.15, 30), x, y - 108);
      if (o.sub) { g.font = V.MAQ(V.VERT ? 30 : 26); g.fillStyle = "#ffcfc8"; g.fillText(V.teclear(o.sub, lt, (o.a || 0) + 0.5, 30), x, y - 74 + 0); }
      g.restore();
    }
    const vg = g.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.3, W / 2, H / 2, Math.max(W, H) * 0.72); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(0,0,0,0.55)"); g.fillStyle = vg; g.fillRect(0, 0, W, H);
    g.save(); g.font = V.MAQ(V.VERT ? 26 : 22); g.fillStyle = "rgba(236,230,218,0.75)"; g.textAlign = "left";
    g.fillText(L("RECONSTRUCCIÓN 3D", "3D RECONSTRUCTION"), V.VERT ? 50 : 60, H - (V.VERT ? 300 : 46)); g.restore();
  };


  // ---------- editorial: el dato integrado en la imagen (paisaje 3D, foto de archivo, retrato o documento), sin fichas ni chinchetas ----------
  function envolver(g, t, mw) { const ws = String(t).split(" "), out = []; let l = ""; for (const w of ws) { const k = l ? l + " " + w : w; if (g.measureText(k).width > mw && l) { out.push(l); l = w; } else l = k; } if (l) out.push(l); return out; }
  T.editorial = function (p, lt, dur) {
    const g = V.g, W = V.W, H = V.H, img = V.IM[p.fondo], ret = V.IM[p.img], u = V.eio(V.cl(lt / Math.max(1, dur), 0, 1)), VT = V.VERT, BAJO = p.lado === "bajo" && !ret && !VT;   // «bajo»: la imagen manda, el dato va en un rótulo inferior
    g.fillStyle = "#07080a"; g.fillRect(0, 0, W, H);
    if (img) { const z = V.lerp(1.04, 1.13, u), fx = V.lerp(p.fx ?? 0.5, (p.fx ?? 0.5) + (p.dx ?? 0.03), u); g.save(); g.translate(W * fx, H / 2); g.scale(z, z); g.translate(-W * fx, -H / 2);
      g.filter = (p.bn ? "grayscale(1) " : "saturate(0.6) ") + (ret ? "blur(6px) brightness(0.32)" : BAJO ? "brightness(0.9) contrast(1.05)" : "brightness(0.62) contrast(1.08)"); V.cover(img, 0, 0, W, H, 1, 0.5, 0.5); g.restore(); g.filter = "none"; }
    // degradado de lectura (lado del texto) y viñeta
    let gr = VT || BAJO ? g.createLinearGradient(0, H, 0, H * (BAJO ? 0.42 : 0.35)) : g.createLinearGradient(0, 0, W * 0.72, 0); gr.addColorStop(0, "rgba(5,6,8,0.92)"); gr.addColorStop(0.55, "rgba(5,6,8,0.6)"); gr.addColorStop(1, "rgba(5,6,8,0)"); g.fillStyle = gr; g.fillRect(0, 0, W, H);
    const vg = g.createRadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, H * 0.95); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(0,0,0,0.6)"); g.fillStyle = vg; g.fillRect(0, 0, W, H);
    if (ret) {   // retrato de archivo a la derecha, con profundidad (sombra, leve deriva)
      const a = V.easeOut(lt / 0.9), rh = VT ? H * 0.21 : H * 0.72, rw = rh * ret.width / ret.height, rx = VT ? W / 2 - rw / 2 : W * 0.66 - rw / 2, ry = (VT ? H * 0.29 : (H - rh) / 2) + (1 - a) * 30 - u * 14;   // vertical: entre el titular y los subtítulos
      g.save(); g.globalAlpha = a; g.shadowColor = "rgba(0,0,0,0.7)"; g.shadowBlur = 50; g.shadowOffsetY = 18; g.fillStyle = "#000"; g.fillRect(rx, ry, rw, rh); g.shadowColor = "transparent";
      g.filter = "grayscale(1) contrast(1.1) brightness(0.92)"; g.drawImage(ret, rx, ry, rw, rh); g.filter = "none"; g.restore(); }
    const x = VT ? W * 0.08 : W * 0.075, mw = VT ? W * 0.84 : BAJO ? W * 0.62 : (ret ? W * 0.4 : W * 0.5); let y = VT ? H * (ret ? 0.52 : 0.33) : BAJO ? H * (0.74 - 0.05 * Math.min(4, (p.lineas || []).length)) : H * (ret ? 0.3 : 0.34);
    g.save(); g.textAlign = "left"; g.textBaseline = "alphabetic";
    const fc = Math.round(H * (VT ? 0.017 : 0.024)); g.font = V.MAQ(fc); g.fillStyle = "rgba(236,230,218,0.72)"; g.fillText(V.teclear(p.cab || "", lt, 0.15, 40), x, y);
    g.fillStyle = V.ROV; g.fillRect(x, y + fc * 0.7, 90 * V.easeOut((lt - 0.2) / 0.6), 3); y += fc * 0.7 + 18;
    let ft = Math.round(H * (VT ? 0.05 : BAJO ? 0.062 : 0.085)); g.font = V.TIT(ft); const tl = envolver(g, p.nombre || "", mw); const at = V.easeOut((lt - 0.35) / 0.7);
    g.fillStyle = V.BL; g.globalAlpha = at; for (const l of tl) { y += ft * 0.98; g.fillText(l, x + (1 - at) * -18, y); } g.globalAlpha = 1; y += ft * 0.42;
    const fl = Math.round(H * (VT ? 0.022 : BAJO ? 0.027 : 0.031)); g.font = V.MAQ(fl);
    for (const o of p.lineas || []) { const a0 = o.a ?? 0.8; if (lt < a0) { y += fl * 1.75; continue; } const k = V.easeOut((lt - a0) / 0.45); const ls = envolver(g, o.t, mw - 30);
      g.globalAlpha = k; if (o.rojo) { g.fillStyle = V.ROV; g.fillRect(x, y + fl * 0.45, 4, fl * (1.1 + 1.25 * (ls.length - 1)) * k); }
      g.fillStyle = o.rojo ? "#ff6b5e" : "rgba(236,230,218,0.92)"; ls.forEach((l, i) => g.fillText(l, x + 22 + (1 - k) * 14, y + fl * (1.35 + 1.25 * i))); y += fl * (1.75 + 1.25 * (ls.length - 1)); g.globalAlpha = 1; }
    if (p.sello && lt > p.sello.a) { const k = V.easeOut((lt - p.sello.a) / 0.35); g.globalAlpha = k; g.font = V.TIT(Math.round(H * 0.034)); const tw = g.measureText(p.sello.t).width + 30; y += fl * 0.6;
      g.strokeStyle = V.ROV; g.lineWidth = 3; g.strokeRect(x, y, tw, H * 0.052); g.fillStyle = V.ROV; g.fillText(p.sello.t, x + 15, y + H * 0.04); g.globalAlpha = 1; }
    g.restore();
  };

  // ---------- tiempo: línea temporal limpia sobre la imagen del lugar ----------
  T.tiempo = function (p, lt, dur) {
    const g = V.g, W = V.W, H = V.H, img = V.IM[p.fondo], u = V.eio(V.cl(lt / Math.max(1, dur), 0, 1)), VT = V.VERT, hs = p.hitos || [];
    g.fillStyle = "#07080a"; g.fillRect(0, 0, W, H);
    if (img) { const z = V.lerp(1.06, 1.12, u); g.save(); g.translate(W / 2, H / 2); g.scale(z, z); g.translate(-W / 2, -H / 2); g.filter = "grayscale(0.7) blur(6px) brightness(0.2)"; V.cover(img, 0, 0, W, H, 1, 0.5, 0.5); g.restore(); g.filter = "none"; }
    g.save(); const x0 = W * 0.1, x1 = W * 0.9, yl = VT ? H * 0.5 : H * 0.56, n = Math.max(1, hs.length);
    const fc = Math.round(H * (VT ? 0.017 : 0.024)); g.font = V.MAQ(fc); g.fillStyle = "rgba(236,230,218,0.72)"; g.textAlign = "left"; g.fillText(V.teclear(p.titulo || "", lt, 0.1, 40), x0, H * (VT ? 0.3 : 0.2));
    g.fillStyle = V.ROV; g.fillRect(x0, H * (VT ? 0.3 : 0.2) + fc * 0.7, 90 * V.easeOut(lt / 0.6), 3);
    const X = i => n === 1 ? (x0 + x1) / 2 : x0 + (x1 - x0) * (0.08 + 0.84 * i / (n - 1));
    g.strokeStyle = "rgba(236,230,218,0.25)"; g.lineWidth = 2; g.beginPath(); g.moveTo(x0, yl); g.lineTo(x0 + (x1 - x0) * V.easeOut(lt / 1.2), yl); g.stroke();
    let lim = x0; hs.forEach((h, i) => { if (lt >= h.a) lim = Math.max(lim, X(i) - (x0) * 0 ); });
    const prev = hs.filter(h => lt >= h.a).length; if (prev) { const i = prev - 1, k = V.easeOut((lt - hs[i].a) / 0.8), xa = i ? X(i - 1) : x0; g.strokeStyle = V.ROV; g.lineWidth = 4; g.beginPath(); g.moveTo(x0, yl); g.lineTo(V.lerp(xa, X(i), k), yl); g.stroke(); }
    hs.forEach((h, i) => { if (lt < h.a) return; const k = V.easeOut((lt - h.a) / 0.5), x = X(i); g.globalAlpha = k;
      g.fillStyle = V.ROV; g.beginPath(); g.arc(x, yl, 9 * k + 3, 0, 7); g.fill(); g.strokeStyle = "rgba(255,90,80,0.35)"; g.lineWidth = 2; g.beginPath(); g.arc(x, yl, 18 + 10 * k, 0, 7); g.stroke();
      g.textAlign = "center"; g.font = V.TIT(Math.round(H * (VT ? 0.036 : 0.058))); g.fillStyle = V.BL; g.fillText(h.fecha, x, yl - H * 0.045 - (1 - k) * 12);
      g.font = V.MAQ(Math.round(H * (VT ? 0.019 : 0.026))); g.fillStyle = "rgba(236,230,218,0.9)"; String(h.t).split("|").forEach((l, j) => g.fillText(l, x, yl + H * 0.07 + j * H * 0.038 + (1 - k) * 12)); g.globalAlpha = 1; });
    g.restore();
  };

  T.tabla = function (p, lt) {   // filas = hechos, columnas = hipótesis; cada celda aparece cuando la voz la menciona
    const g = V.g, W = V.W, H = V.H; V.fondoOscuro(); const F = p.filas, C = p.cols, it = p.items || [];
    const x0 = W * 0.06, cw0 = W * 0.42, cw = (W * 0.88 - cw0) / C.length, y0 = H * 0.2, rh = Math.min(H * 0.12, H * 0.66 / F.length);
    g.save(); g.font = V.MAQ(Math.round(H * 0.026)); g.fillStyle = V.GR; g.fillText(V.teclear(p.titulo || "", lt, 0.1, 40), x0, H * 0.1); g.fillStyle = V.ROV; g.fillRect(x0, H * 0.115, 120 * V.easeOut(lt / 0.6), 4);
    C.forEach((c, j) => { const a = (it.find(o => o.col === j && o.fila == null) || {}).a ?? 0.3; if (lt < a) return; g.globalAlpha = V.easeOut((lt - a) / 0.35);
      g.font = V.SANS(Math.round(H * 0.028), 900); g.fillStyle = V.BL; g.textAlign = "center"; g.fillText(c, x0 + cw0 + cw * (j + 0.5), y0 - 18); g.globalAlpha = 1; });
    F.forEach((f, r) => { const a = (it.find(o => o.fila === r && o.col == null) || {}).a ?? 0.3; const y = y0 + r * rh; if (lt < a) return;
      g.globalAlpha = V.easeOut((lt - a) / 0.35); g.fillStyle = r % 2 ? "rgba(255,255,255,0.03)" : "rgba(255,255,255,0.06)"; g.fillRect(x0, y, W * 0.88, rh - 6);
      g.font = V.MAQ(Math.round(Math.min(rh * 0.36, H * 0.03))); g.fillStyle = V.BL; g.textAlign = "left"; g.fillText(f, x0 + 18, y + rh * 0.6); g.globalAlpha = 1; });
    for (const o of it) { if (o.fila == null || o.col == null || lt < o.a) continue; const k = V.easeOut((lt - o.a) / 0.3), cx = x0 + cw0 + cw * (o.col + 0.5), cy = y0 + o.fila * rh + rh * 0.48;
      g.globalAlpha = k; g.textAlign = "center"; g.font = V.SANS(Math.round(rh * 0.5), 900); g.fillStyle = o.v === "✓" ? "#8fd18a" : o.v === "✗" ? V.ROV : "#e8c766"; g.fillText(o.v, cx, cy + rh * 0.17); g.globalAlpha = 1; }
    g.restore();
  };

  T.barras = function (p, lt) {   // valores medidos (p. ej. cuentas por minuto del peritaje radiológico)
    const g = V.g, W = V.W, H = V.H; V.fondoOscuro(); const it = p.items, mx = Math.max(...it.map(o => o.v)), x0 = W * 0.12, bw = W * 0.7, y0 = H * 0.3, bh = H * 0.11;
    g.save(); g.font = V.MAQ(Math.round(H * 0.026)); g.fillStyle = V.GR; g.fillText(V.teclear(p.titulo || "", lt, 0.1, 40), x0, H * 0.16); g.fillStyle = V.ROV; g.fillRect(x0, H * 0.175, 120 * V.easeOut(lt / 0.6), 4);
    it.forEach((o, i) => { const a = o.a ?? 0.4 + i * 0.5; if (lt < a) return; const k = V.easeOut((lt - a) / 1.1), y = y0 + i * bh * 1.5;
      g.font = V.MAQ(Math.round(H * 0.028)); g.fillStyle = V.BL; g.textAlign = "left"; g.fillText(o.t, x0, y - 12);
      g.fillStyle = i === 0 ? V.ROV : "rgba(236,230,218,0.55)"; g.fillRect(x0, y, bw * o.v / mx * k, bh * 0.55);
      g.font = V.SANS(Math.round(H * 0.032), 900); g.fillStyle = V.BL; g.fillText(Math.round(o.v * k).toLocaleString(window.LANG === "en" ? "en-US" : "es-ES") + (p.unidad ? " " + p.unidad : ""), x0 + bw * o.v / mx * k + 20, y + bh * 0.45); });
    if (p.nota) { g.font = V.MAQ(Math.round(H * 0.022)); g.fillStyle = V.GR; g.fillText(p.nota, x0, H * 0.9); }
    g.restore();
  };

  T.placa = function (p, lt) {   // corte transversal de la ladera: plataforma excavada, nieve que trae el viento, grieta y placa que se desliza
    const g = V.g, W = V.W, H = V.H; g.fillStyle = "#0c0f14"; g.fillRect(0, 0, W, H);
    const it = p.items || [], fase = k => (it[k] || {}).a ?? 99, u = (k, d) => V.easeOut((lt - fase(k)) / (d || 1.2));
    const sx = x => W * (0.08 + 0.84 * x), sy = y => H * (0.86 - 0.62 * y), suelo = x => 0.05 + 0.62 * x;   // ladera de ~20° en pantalla
    g.save(); g.lineJoin = "round";
    // roca/tierra
    g.beginPath(); g.moveTo(sx(0), sy(suelo(0))); for (let x = 0; x <= 1.0001; x += 0.02) g.lineTo(sx(x), sy(suelo(x))); g.lineTo(sx(1), H); g.lineTo(sx(0), H); g.closePath(); g.fillStyle = "#1d1f22"; g.fill();
    // manto de nieve (con la plataforma excavada junto a la tienda en x≈0.35)
    const capa = x => { let e = 0.075; const c = u(0, 1.0); if (Math.abs(x - 0.35) < 0.06) e -= 0.06 * c * (1 - Math.abs(x - 0.35) / 0.06 * 0.4); if (x > 0.41 && x < 0.62) e += 0.05 * u(1, 3.0) * Math.sin((x - 0.41) / 0.21 * Math.PI); return e; };
    const desl = 0.06 * u(3, 1.4);   // la placa se desliza ladera abajo
    g.beginPath(); for (let x = 0; x <= 1.0001; x += 0.01) { const xx = (x > 0.41 && x < 0.62) ? x - desl : x; g[x ? "lineTo" : "moveTo"](sx(xx), sy(suelo(x) + capa(x))); }
    for (let x = 1; x >= -0.0001; x -= 0.01) g.lineTo(sx(x), sy(suelo(x))); g.closePath(); g.fillStyle = "#d7dde6"; g.fill();
    // tienda
    const tx = 0.35, ty = suelo(tx) + 0.015, aplast = u(3, 0.8);
    g.beginPath(); g.moveTo(sx(tx - 0.05), sy(ty)); g.lineTo(sx(tx), sy(ty + 0.06 * (1 - 0.6 * aplast))); g.lineTo(sx(tx + 0.05), sy(ty)); g.closePath(); g.fillStyle = "#3a3f44"; g.fill(); g.strokeStyle = "#8a8f96"; g.lineWidth = 2; g.stroke();
    // viento catabático que baja por la ladera
    if (lt > fase(1)) { g.strokeStyle = "rgba(170,200,235,0.7)"; g.lineWidth = 3; for (let k = 0; k < 6; k++) { const ph = ((lt - fase(1)) * 0.35 + k / 6) % 1, x = 0.95 - ph * 0.5; g.globalAlpha = Math.sin(ph * Math.PI);
      g.beginPath(); g.moveTo(sx(x), sy(suelo(x) + 0.16)); g.lineTo(sx(x - 0.08), sy(suelo(x - 0.08) + 0.15)); g.lineTo(sx(x - 0.065), sy(suelo(x - 0.065) + 0.17)); g.stroke(); } g.globalAlpha = 1; }
    // grieta
    if (lt > fase(2)) { const k = u(2, 0.5); g.strokeStyle = V.ROV; g.lineWidth = 4; g.beginPath(); g.moveTo(sx(0.62), sy(suelo(0.62) + capa(0.62))); g.lineTo(sx(0.62 - 0.01 * k), sy(suelo(0.62) + capa(0.62) * (1 - k))); g.stroke(); }
    // rótulos de cada fase
    const R = [[0, L("1 · CORTE PARA LA PLATAFORMA DE LA TIENDA", "1 · CUT FOR THE TENT PLATFORM")], [1, L("2 · EL VIENTO DEPOSITA NIEVE LADERA ARRIBA", "2 · WIND DEPOSITS SNOW UPSLOPE")], [2, L("3 · SE ABRE UNA GRIETA", "3 · A CRACK OPENS")], [3, L("4 · UNA PLACA PEQUEÑA SE DESLIZA", "4 · A SMALL SLAB SLIDES")]];
    R.forEach(([k, t], j) => { if (lt < fase(k)) return; g.globalAlpha = V.easeOut((lt - fase(k)) / 0.4); g.font = V.SANS(Math.round(V.VERT ? W * 0.034 : H * 0.03), 900); g.fillStyle = j === 3 ? V.ROV : V.BL; g.textAlign = "left"; g.fillText(t, W * 0.06, V.VERT ? H * (0.25 + 0.03 * j) : H * (0.12 + 0.055 * j));   /* en vertical, por debajo del titular */ g.globalAlpha = 1; });
    g.font = V.MAQ(Math.round(H * 0.022)); g.fillStyle = "rgba(236,230,218,0.75)"; g.fillText(L("RECONSTRUCCIÓN HIPOTÉTICA", "HYPOTHETICAL RECONSTRUCTION"), W * 0.06, H - 40);
    g.restore();
  };

  T.ruta = function (p, lt, dur) {   // mapa de relieve con un recorrido que se dibuja por tramos (línea discontinua = aproximado)
    const g = V.g, W = V.W, H = V.H, img = V.IM[p.img]; V.fondoOscuro(); if (!img) return;
    const v = p.vista || [0.5, 0.5, 1], v2 = p.vista2 || v, u = V.eio(V.cl(lt / Math.max(1, dur), 0, 1));
    const cx = V.lerp(v[0], v2[0], u), cy = V.lerp(v[1], v2[1], u), z = V.lerp(v[2], v2[2], u);
    const s = Math.max(W / img.width, H / img.height) * z, iw = img.width * s, ih = img.height * s, ox = W / 2 - cx * iw, oy = H / 2 - cy * ih, P = (x, y) => [ox + x * iw, oy + y * ih];
    g.save(); g.filter = "contrast(1.04) brightness(0.95) saturate(0.92)"; g.drawImage(img, ox, oy, iw, ih); g.restore();
    const vg = g.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.35, W / 2, H / 2, Math.max(W, H) * 0.75); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(0,0,0,0.42)"); g.fillStyle = vg; g.fillRect(0, 0, W, H);
    for (const r of p.tramos || []) {   // {pts:[[x,y]...], a, d, aprox, t}
      const k = V.eio(V.cl((lt - r.a) / (r.d || 2), 0, 1)); if (k <= 0) continue; const pts = r.pts.map(q => P(q[0], q[1]));
      let tot = 0; const seg = []; for (let i = 1; i < pts.length; i++) { const l = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); seg.push(l); tot += l; }
      g.save(); g.strokeStyle = V.ROV; g.lineWidth = V.VERT ? 7 : 6; g.lineCap = "round"; g.shadowColor = "rgba(0,0,0,0.8)"; g.shadowBlur = 8; if (r.aprox) g.setLineDash([16, 12]);
      g.beginPath(); g.moveTo(...pts[0]); let left = tot * k, last = pts[0];
      for (let i = 1; i < pts.length && left > 0; i++) { const f = Math.min(1, left / seg[i - 1]); last = [V.lerp(pts[i - 1][0], pts[i][0], f), V.lerp(pts[i - 1][1], pts[i][1], f)]; g.lineTo(...last); left -= seg[i - 1]; }
      g.stroke(); g.setLineDash([]); g.fillStyle = V.ROV; g.beginPath(); g.arc(last[0], last[1], 9, 0, 7); g.fill(); g.restore();
      if (r.t && k > 0.5) { const m = pts[Math.floor(pts.length / 2)]; g.save(); g.font = V.MAQ(V.VERT ? 32 : 28); g.fillStyle = "#ffcfc8"; g.shadowColor = "#000"; g.shadowBlur = 12; g.fillText(V.teclear(r.t, lt, r.a + (r.d || 2) * 0.5, 30), m[0] + 46, m[1] + 64); g.restore(); }
    }
    for (const e of p.puntos || []) {
      if (lt < e.a) continue; const [x, y] = P(e.x, e.y), k = V.easeOut((lt - e.a) / 0.35);
      g.save(); g.globalAlpha = k; g.fillStyle = e.gris ? "#c9c3b6" : V.ROV; g.shadowColor = e.gris ? "#000" : V.ROV; g.shadowBlur = 16; g.beginPath(); g.arc(x, y, e.gris ? 7 : 10, 0, 7); g.fill(); g.shadowBlur = 0;
      if (!e.gris) { g.strokeStyle = V.ROV; g.lineWidth = 3; g.beginPath(); g.arc(x, y, 24 + 6 * Math.max(0, Math.sin((lt - e.a) * 4)) * (lt - e.a < 1.5 ? 1 : 0), 0, 7); g.stroke(); }
      const fs = e.gris ? (V.VERT ? 32 : 28) : (V.VERT ? 42 : 38); g.font = e.gris ? V.MAQ(fs) : V.SANS(fs, 900); g.textAlign = e.izq ? "right" : "left"; g.fillStyle = V.BL; g.shadowColor = "#000"; g.shadowBlur = 14;
      g.fillText(V.teclear(e.t, lt, e.a + 0.1, 30), x + (e.izq ? -36 : 36), y - 2);
      if (e.sub) { g.font = V.MAQ(V.VERT ? 30 : 26); g.fillStyle = "#ffcfc8"; g.fillText(V.teclear(e.sub, lt, e.a + 0.45, 30), x + (e.izq ? -36 : 36), y + fs * 0.9); }
      g.restore();
    }
    g.save(); g.font = V.MAQ(V.VERT ? 26 : 22); g.fillStyle = "rgba(236,230,218,0.8)"; g.textAlign = "left";
    if (p.titulo) { g.font = V.MAQ(V.VERT ? 34 : 32); g.fillStyle = V.GR; g.fillText(V.teclear(p.titulo, lt, 0.1, 30), V.VERT ? 60 : 80, V.VERT ? 210 : 80); g.fillStyle = V.ROV; g.fillRect(V.VERT ? 60 : 80, V.VERT ? 226 : 94, 90 * V.easeOut(lt / 0.6), 4); }
    if (p.km) {   // escala gráfica real (km por ancho de imagen, a la escala de cámara de este fotograma)
      const kmpx = p.km / iw, ops = [0.5, 1, 2, 5, 10, 20, 50, 100]; let v = ops[0]; for (const o of ops) if (o / kmpx < W * 0.16) v = o;
      const bw = v / kmpx, bx = W - (V.VERT ? 60 : 80) - bw, by = H - (V.VERT ? 330 : 70);
      g.fillStyle = "rgba(10,12,14,0.55)"; g.fillRect(bx - 16, by - 44, bw + 32, 62); g.fillStyle = V.BL; g.fillRect(bx, by, bw, 6); g.fillRect(bx, by - 10, 3, 16); g.fillRect(bx + bw - 3, by - 10, 3, 16);
      g.font = V.SANS(V.VERT ? 30 : 26, 800); g.textAlign = "center"; g.fillText((v < 1 ? v * 1000 + " m" : v + " km"), bx + bw / 2, by - 14); g.textAlign = "left";
    }
    g.font = V.MAQ(V.VERT ? 26 : 22); g.fillStyle = "rgba(236,230,218,0.75)";

    g.restore();
  };

  T.pantallafin = function (p, lt) {   // pantalla final de YouTube: hueco para el vídeo sugerido (caso anterior) y para suscribirse
    const g = V.g, W = V.W, H = V.H; V.fondoOscuro(); const img = V.IM[p.img], k = V.easeOut(lt / 0.8);
    const vw = W * 0.42, vh = vw * 9 / 16, vx = W * 0.08, vy = H * 0.3;
    g.save(); g.globalAlpha = k;
    g.font = V.TIT(Math.round(H * 0.075), 800); g.fillStyle = V.BL; g.textAlign = "left"; g.fillText("OSCURNA", vx, H * 0.17);
    g.font = V.MAQ(Math.round(H * 0.03)); g.fillStyle = V.GR; g.fillText(V.teclear(p.sub || "", lt, 0.5, 30), vx, H * 0.23);
    if (img) { g.save(); g.filter = "brightness(0.9)"; V.cover(img, vx, vy, vw, vh, 1.0 + 0.02 * Math.sin(lt * 0.5), 0.5, 0.5); g.restore(); }
    g.strokeStyle = V.ROV; g.lineWidth = 4; g.strokeRect(vx - 6, vy - 6, vw + 12, vh + 12);
    g.font = V.SANS(Math.round(H * 0.034), 900); g.fillStyle = V.BL; g.fillText(p.t || "", vx, vy + vh + 64);
    const r = H * 0.12, cx = W * 0.75, cy = vy + vh / 2;   // círculo para el elemento «suscribirse»
    g.strokeStyle = "rgba(236,230,218,0.6)"; g.lineWidth = 3; g.beginPath(); g.arc(cx, cy, r * (1 + 0.03 * Math.sin(lt * 2)), 0, 7); g.stroke();
    g.font = V.MAQ(Math.round(H * 0.026)); g.fillStyle = V.GR; g.textAlign = "center"; g.fillText(p.sus || "", cx, cy + r + 50);
    g.restore();
  };

  // ---------- recreaciones nocturnas por código (siempre rotuladas RECREACIÓN; sin personas reconocibles) ----------
  const rnd = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
  function cielo(g, W, H) { const gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, "#05070c"); gr.addColorStop(0.55, "#0e1420"); gr.addColorStop(1, "#1a2231"); g.fillStyle = gr; g.fillRect(0, 0, W, H); }
  function pino(g, x, y, h, c) { g.fillStyle = c; g.beginPath(); g.moveTo(x, y - h); for (let k = 0; k < 5; k++) { const yy = y - h + h * (k + 1) / 5, w = h * 0.12 * (k + 1) / 1.4; g.lineTo(x + w, yy); g.lineTo(x + w * 0.35, yy); } g.lineTo(x + h * 0.03, y); g.lineTo(x - h * 0.03, y); for (let k = 4; k >= 0; k--) { const yy = y - h + h * (k + 1) / 5, w = h * 0.12 * (k + 1) / 1.4; g.lineTo(x - w * 0.35, yy); g.lineTo(x - w, yy); } g.closePath(); g.fill(); }
  // tienda sobre un fondo 3D real: misma forma (lona larga y baja, dos bastones, hundida por el centro), a escala por distancia
  function tienda3d(g, tx, ty, tw, th, ang, p, lt) {
    g.save(); g.translate(tx, ty); g.rotate(ang); g.translate(-tx, -ty);
    const rid = f => ty - th * (1 - 0.55 * Math.sin(Math.PI * f) ** 1.5), x_ = f => tx - tw / 2 + tw * f;
    g.strokeStyle = "#15171a"; g.lineWidth = Math.max(1.5, tw * 0.012); [0.04, 0.96].forEach(f => { g.beginPath(); g.moveTo(x_(f), ty + th * 0.1); g.lineTo(x_(f), rid(f) - th * 0.15); g.stroke(); });
    g.beginPath(); g.moveTo(x_(-0.07), ty + th * 0.1); for (let k = 0; k <= 20; k++) { const f = k / 20; g.lineTo(x_(f), rid(f)); } g.lineTo(x_(1.07), ty + th * 0.1); g.closePath();
    const lg = g.createLinearGradient(0, ty - th, 0, ty + th * 0.1); lg.addColorStop(0, "#3a3f45"); lg.addColorStop(1, "#1b1e22"); g.fillStyle = lg; g.fill();
    g.fillStyle = "rgba(214,222,232,0.9)"; g.beginPath(); for (let k = 0; k <= 20; k++) { const f = k / 20; g[k ? "lineTo" : "moveTo"](x_(f), rid(f) - 1); } for (let k = 20; k >= 0; k--) { const f = k / 20; g.lineTo(x_(f), rid(f) + th * (0.05 + 0.05 * Math.sin(f * 9) ** 2)); } g.fill();
    const dg = g.createLinearGradient(0, ty - th * 0.2, 0, ty + th * 0.3); dg.addColorStop(0, "rgba(150,160,176,0.0)"); dg.addColorStop(0.35, "rgba(150,160,176,0.85)"); dg.addColorStop(1, "rgba(130,140,156,0.95)");
    g.fillStyle = dg; g.beginPath(); g.moveTo(x_(-0.15), ty + th * 0.3); for (let k = 0; k <= 30; k++) { const f = -0.15 + 1.3 * k / 30, e = Math.min(1, Math.min(f + 0.15, 1.15 - f) / 0.2); g.lineTo(x_(f), ty - th * e * (0.08 + 0.07 * Math.sin(f * 13 + 1) ** 2)); } g.lineTo(x_(1.15), ty + th * 0.3); g.fill();
    if (lt > (p.cortes ?? 99)) { const k = V.easeOut((lt - p.cortes) / 1.4); g.strokeStyle = V.ROV; g.lineWidth = Math.max(2, tw * 0.012); g.shadowColor = V.ROV; g.shadowBlur = 12;
      [[0.3, 0.75], [0.48, 0.5], [0.66, 0.7]].forEach(([fx, hh], i) => { const kk = V.cl(k * 3 - i, 0, 1); if (kk <= 0) return; g.beginPath(); g.moveTo(x_(fx), ty); g.lineTo(x_(fx) + 3, ty - th * hh * kk); g.stroke(); }); g.shadowBlur = 0; }
    if (lt > (p.linterna ?? 99)) { const k = V.easeOut((lt - p.linterna) / 0.6), x = x_(0.42), y = rid(0.42) - 3; const gl = g.createRadialGradient(x, y, 1, x, y, tw * 0.5 * k); gl.addColorStop(0, "rgba(255,240,200,0.9)"); gl.addColorStop(1, "rgba(255,240,200,0)"); g.fillStyle = gl; g.fillRect(x - tw, y - tw, 2 * tw, 2 * tw); g.fillStyle = "#cfc6b0"; g.fillRect(x - tw * 0.03, y - tw * 0.01, tw * 0.06, tw * 0.02); }
    g.restore();
  }
  T.evasion = function (p, lt, dur) {   // recreación de cerca: la lona se corta desde dentro y salen nueve siluetas sin rasgos que bajan hacia el bosque (sin gestos ni posiciones individuales)
    const g = V.g, W = V.W, H = V.H, u = V.eio(V.cl(lt / Math.max(1, dur), 0, 1)), c = p.cam || [0.5, 0.52, 1.0, 0.47, 0.54, 1.12];
    const z = V.lerp(c[2], c[5], u), fx = V.lerp(c[0], c[3], u), fy = V.lerp(c[1], c[4], u);
    cielo(g, W, H); g.save(); g.translate(W / 2, H / 2); g.scale(z, z); g.translate(-W * fx, -H * fy);
    // cámara ladera abajo mirando hacia arriba: la cresta arriba a la derecha, la tienda en la pendiente, el bosque queda a nuestra espalda
    const cr = x => H * (0.34 - 0.1 * (x / W) + 0.015 * Math.sin(x / 180) + 0.008 * Math.sin(x / 55));
    g.fillStyle = "#141a26"; g.beginPath(); g.moveTo(0, H * 0.3); for (let x = 0; x <= W; x += 40) g.lineTo(x, H * (0.27 + 0.03 * Math.sin(x / 300 + 2)) - H * 0.05 * (x / W)); g.lineTo(W, H * 0.4); g.lineTo(0, H * 0.4); g.fill();   // cumbres lejanas
    const sn = g.createLinearGradient(0, H * 0.25, 0, H); sn.addColorStop(0, "#5d6878"); sn.addColorStop(0.45, "#7e8999"); sn.addColorStop(1, "#9aa5b4");
    g.fillStyle = sn; g.beginPath(); g.moveTo(0, cr(0)); for (let x = 0; x <= W; x += 20) g.lineTo(x, cr(x)); g.lineTo(W, H * 1.2); g.lineTo(0, H * 1.2); g.fill();
    g.fillStyle = "rgba(255,255,255,0.06)"; for (let i = 0; i < 46; i++) { const x = rnd(i + 70) * W, y = H * (0.38 + 0.62 * rnd(i + 71)), k = (y - H * 0.3) / H; g.beginPath(); g.ellipse(x, y, (40 + 120 * rnd(i)) * (0.5 + k), 3 + 4 * k, -0.12, 0, 7); g.fill(); }   // ondas de nieve barrida
    for (let i = 0; i < 26; i++) { const x = rnd(i + 30) * W, y = H * (0.4 + 0.6 * rnd(i + 31)), k = 0.4 + (y - H * 0.4) / H * 2; g.fillStyle = "rgba(30,36,46,0.35)"; g.beginPath(); g.ellipse(x, y, 9 * k, 2.5 * k, 0, 0, 7); g.fill(); }   // piedras que asoman
    // tienda: lona en A, larga y baja, vista en tres cuartos; el lateral largo da ladera abajo (hacia nosotros)
    const tx = W * 0.6, ty = H * 0.53, tw = W * 0.36, th = H * 0.12, dx = tw * 0.05, x_ = f => tx - tw / 2 + tw * f, sag = f => th * 0.22 * Math.sin(Math.PI * f) ** 1.4;
    const top = f => [x_(f) + dx, ty - th + sag(f)];
    g.fillStyle = "rgba(10,14,20,0.4)"; g.beginPath(); g.ellipse(tx + tw * 0.04, ty + th * 0.08, tw * 0.6, th * 0.22, 0, 0, 7); g.fill();
    g.fillStyle = "#1b1e22"; g.beginPath(); g.moveTo(x_(1), ty); g.lineTo(...top(1)); g.lineTo(x_(1) + tw * 0.1, ty - th * 0.16); g.closePath(); g.fill();   // hastial (extremo en A)
    g.beginPath(); g.moveTo(x_(0), ty); for (let k = 0; k <= 40; k++) g.lineTo(...top(k / 40)); g.lineTo(x_(1), ty); g.closePath();
    const lg = g.createLinearGradient(0, ty - th, 0, ty); lg.addColorStop(0, "#4a4f56"); lg.addColorStop(1, "#2a2d32"); g.fillStyle = lg; g.fill();
    g.save(); g.clip(); g.strokeStyle = "rgba(0,0,0,0.3)"; g.lineWidth = 2.5; for (let k = 1; k < 9; k++) { const f = k / 9, [a, b] = top(f); g.beginPath(); g.moveTo(a, b); g.quadraticCurveTo(x_(f) + dx * 0.6, ty - th * 0.45, x_(f) - 2, ty); g.stroke(); } g.restore();
    g.fillStyle = "rgba(222,228,238,0.95)"; g.beginPath(); for (let k = 0; k <= 40; k++) { const [a, b] = top(k / 40); g[k ? "lineTo" : "moveTo"](a, b - 3); } for (let k = 40; k >= 0; k--) { const f = k / 40, [a, b] = top(f); g.lineTo(a - dx * 0.15, b + th * (0.08 + 0.06 * Math.sin(f * 11) ** 2)); } g.fill();   // nieve sobre la lona
    g.strokeStyle = "#141619"; g.lineWidth = 5; [0, 1].forEach(f => { const [a, b] = top(f); g.beginPath(); g.moveTo(x_(f) + dx * 0.5, ty + 2); g.lineTo(a, b - th * 0.2); g.stroke(); });   // bastones de esquí
    g.strokeStyle = "rgba(25,25,25,0.6)"; g.lineWidth = 1.5; [[0, -0.1], [1, 1.14]].forEach(([f, e]) => { const [a, b] = top(f); g.beginPath(); g.moveTo(a, b - th * 0.15); g.lineTo(x_(e), ty + th * 0.05); g.stroke(); });   // vientos
    g.fillStyle = "#a3adbb"; g.beginPath(); g.moveTo(x_(-0.06), ty + th * 0.1); for (let k = 0; k <= 40; k++) { const f = -0.06 + 1.18 * k / 40; g.lineTo(x_(f), ty - th * (0.05 + 0.05 * Math.sin(f * 17) ** 2)); } g.lineTo(x_(1.12), ty + th * 0.1); g.fill();   // nieve acumulada en la base
    // cortes: tres, en el lateral que da a la ladera; se abren de arriba abajo desde dentro (asoma la punta del cuchillo)
    const CO = [[0.3, 0.8], [0.47, 0.66], [0.63, 0.76]], c0 = p.cortes ?? 99, boca = [];
    CO.forEach(([f, hh], i) => { const a = c0 + i * 0.9; if (lt < a) return; const k = V.easeOut(V.cl((lt - a) / 0.8, 0, 1)), x = x_(f) + dx * 0.7, y0 = top(f)[1] + th * 0.14, y1 = y0 + (ty - y0 - th * 0.08) * hh * k;
      const ab = V.cl((lt - a - 0.8) / 1.2, 0, 1) * (9 + 3 * Math.sin(lt * 6 + i)), sw = 2 * Math.sin(lt * 4 + i);
      g.fillStyle = "#020305"; g.beginPath(); g.moveTo(x, y0); g.quadraticCurveTo(x - ab + sw, (y0 + y1) / 2, x, y1); g.quadraticCurveTo(x + ab + sw, (y0 + y1) / 2, x, y0); g.fill();
      g.strokeStyle = "rgba(170,178,190,0.6)"; g.lineWidth = 1.5; g.beginPath(); g.moveTo(x, y0); g.quadraticCurveTo(x + ab + sw, (y0 + y1) / 2, x, y1); g.stroke();
      if (k < 1) { g.strokeStyle = "#dfe4ea"; g.lineWidth = 2.5; g.beginPath(); g.moveTo(x, y1 - 10); g.lineTo(x + 1.5, y1 + 4); g.stroke(); g.fillStyle = "rgba(255,255,255,0.75)"; g.beginPath(); g.arc(x + 1, y1, 2.5, 0, 7); g.fill(); }
      boca.push([x, (y0 + y1) / 2]); });
    if (p.flecha != null && lt > p.flecha && boca.length) { const k = V.easeOut((lt - p.flecha) / 0.6), [x, y] = boca[1] || boca[0];
      g.save(); g.globalAlpha = k; g.strokeStyle = V.ROV; g.lineWidth = 4; g.beginPath(); g.moveTo(x + 8, y); g.lineTo(x + 8 + 150 * k, y + 120 * k); g.stroke();
      g.font = V.SANS(36, 900); g.fillStyle = V.BL; g.shadowColor = "#000"; g.shadowBlur = 12; g.fillText(L("CORTADA DESDE DENTRO", "CUT FROM INSIDE"), x + 40, y + 170); g.restore(); }
    // salida: nueve figuras oscuras, sin rasgos ni gestos individuales; salen por la abertura y bajan en fila hacia nosotros (el bosque queda ladera abajo, detrás de la cámara)
    if (p.salen != null && lt > p.salen) {
      const sx = x_(0.47) + dx * 0.7, sy = ty + th * 0.04, ex = -W * 0.12, ey = H * 1.2, n = p.n || 9, gap = p.gap ?? 0.55, ve = p.ve ?? 0.12;
      const ruta = f => [V.lerp(sx, ex, f) + Math.sin(f * 2.6) * W * 0.06, V.lerp(sy, ey, Math.pow(f, 1.5))], esc = f => V.lerp(1, 3.2, Math.pow(f, 1.6));
      for (let i = 0; i < n; i++) { const t = lt - p.salen - i * gap; if (t <= 0.6) continue; const f = V.cl((t - 0.6) * ve, 0, 1);
        for (let j = 0; j < 60; j++) { const fj = j / 60; if (fj > f) break; const [hx, hy] = ruta(fj), s = esc(fj) * H * 0.006, o = (j % 2 ? 1 : -1) * s * 1.6;
          g.fillStyle = "rgba(20,26,36,0.45)"; g.beginPath(); g.ellipse(hx + o + s * 0.5, hy + s * 0.4, s * 1.3, s * 0.5, 0, 0, 7); g.fill(); g.fillStyle = "rgba(226,232,240,0.85)"; g.beginPath(); g.ellipse(hx + o, hy, s, s * 0.45, 0, 0, 7); g.fill(); } }
      for (let i = n - 1; i >= 0; i--) { const t = lt - p.salen - i * gap; if (t <= 0) continue; const sale = V.cl(t / 0.6, 0, 1), f = V.cl((t - 0.6) * ve, 0, 1); if (f >= 1) continue;
        const [x, y] = ruta(f), s = esc(f) * H * 0.13, ag = (1 - sale) * 0.45, pa = Math.sin(t * 5.5 + i) * (f > 0 ? 1 : 0), bal = 0.6 + 0.4 * sale;
        g.save(); g.globalAlpha = V.cl(sale * 1.4, 0, 1); g.translate(x, y); g.fillStyle = "#07090c"; g.strokeStyle = "#07090c"; g.lineCap = "round";
        const hb = s * (0.62 - ag * 0.25) * bal, lw = s * 0.11; g.lineWidth = lw;
        g.fillStyle = "rgba(10,14,20,0.35)"; g.beginPath(); g.ellipse(s * 0.05, 0, s * 0.22, s * 0.04, 0, 0, 7); g.fill(); g.fillStyle = "#07090c";
        g.beginPath(); g.moveTo(0, -s * 0.47); g.lineTo(-s * 0.08 * pa, 0); g.stroke(); g.beginPath(); g.moveTo(0, -s * 0.47); g.lineTo(s * 0.08 * pa, 0); g.stroke();
        g.beginPath(); g.moveTo(-s * 0.1, -s * 0.47); g.quadraticCurveTo(-s * 0.14 - ag * s * 0.2, -s * 0.47 - hb * 0.5, -s * 0.05 - ag * s * 0.3, -s * 0.47 - hb); g.lineTo(s * 0.07 - ag * s * 0.3, -s * 0.47 - hb); g.quadraticCurveTo(s * 0.13, -s * 0.47 - hb * 0.5, s * 0.1, -s * 0.47); g.closePath(); g.fill();
        g.lineWidth = lw * 0.8; g.beginPath(); g.moveTo(-s * 0.08 - ag * s * 0.3, -s * 0.47 - hb * 0.85); g.lineTo(-s * 0.02 - ag * s * 0.2, -s * 0.47 - hb * 0.45); g.lineTo(s * 0.05, -s * 0.47 - hb * 0.55); g.stroke();   // brazos recogidos por el frío
        g.beginPath(); g.arc(s * 0.01 - ag * s * 0.32, -s * 0.47 - hb - s * 0.08, s * 0.075, 0, 7); g.fill(); g.restore(); }
    }
    g.restore();
    niebla(g, W, H, lt, p.niebla ?? 0.7);
    g.save(); g.fillStyle = "rgba(235,240,248,0.8)"; const nv = p.nieve ?? 260, vt = p.viento ?? 300;
    for (let i = 0; i < nv; i++) { const r = rnd(i), x = ((r * W - lt * vt * (0.5 + rnd(i + 3))) % W + W) % W, y = ((rnd(i + 11) * H + lt * (30 + 50 * r)) % H); g.globalAlpha = 0.2 + 0.5 * r; g.fillRect(x, y, 1.5 + 2.5 * r, 1.2 + 1.5 * r); } g.restore();
    const vg = g.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.3, W / 2, H / 2, Math.max(W, H) * 0.72); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(0,0,0,0.62)"); g.fillStyle = vg; g.fillRect(0, 0, W, H);
    g.save(); g.font = V.MAQ(V.VERT ? 26 : 22); g.fillStyle = "rgba(236,230,218,0.8)"; g.fillText(p.hip ? L("RECONSTRUCCIÓN HIPOTÉTICA", "HYPOTHETICAL RECONSTRUCTION") : L("RECREACIÓN · SIN DETALLES INDIVIDUALES", "RECREATION · NO INDIVIDUAL DETAIL"), V.VERT ? 50 : 60, H - (V.VERT ? 300 : 46));
    if (p.rotulo) { g.font = V.SANS(V.VERT ? 36 : 34, 800); g.fillStyle = V.BL; g.globalAlpha = V.easeOut(V.cl(lt / 0.35, 0, 1)); g.fillText(p.rotulo, V.VERT ? 60 : 80, V.VERT ? 210 : 84); g.globalAlpha = 1; g.fillStyle = V.ROV; g.fillRect(V.VERT ? 60 : 80, V.VERT ? 226 : 100, 90 * V.easeOut(lt / 0.6), 4); }
    g.restore();
  };
  T.noche3d = function (p, lt, dur) {   // recreación sobre relieve REAL renderizado (fondo fijo con movimiento de cámara 2.5D) + elementos dibujados a escala
    const g = V.g, W = V.W, H = V.H, img = V.IM[p.fondo], I = p.info || {}, u = V.eio(V.cl(lt / Math.max(1, dur), 0, 1)), c = p.cam || [0.5, 0.5, 1.04, 0.5, 0.5, 1.12];
    const z = V.lerp(c[2], c[5], u), fx = V.lerp(c[0], c[3], u), fy = V.lerp(c[1], c[4], u), F = 1732 * W / 1920;
    g.fillStyle = "#06080b"; g.fillRect(0, 0, W, H);
    g.save(); g.translate(W / 2, H / 2); g.scale(z, z); g.translate(-W * fx, -H * fy);
    if (img) { g.save(); g.filter = p.dia ? "brightness(0.95) contrast(1.1) saturate(0.7)" : "brightness(0.8) contrast(1.15) saturate(0.55)"; g.drawImage(img, 0, 0, W, H); g.restore();
      if (!p.dia) { g.save(); g.globalCompositeOperation = "multiply"; g.fillStyle = "rgb(178,190,222)"; g.fillRect(0, 0, W, H); g.restore(); } }
    const P = k => I.puntos && I.puntos[k] ? [I.puntos[k][0] * W, I.puntos[k][1] * H] : null, Dm = k => (I.dist || {})[k] || 300;
    const cam = I.camino || [], dcam = I.dcamino || [];
    const pie = (i, s) => { const q = cam[i]; if (!q) return null; return [q[0] * W, q[1] * H, Math.max(1.6, F * 0.6 / Math.max(5, dcam[i]))]; };
    if (p.huellas != null) {   // huellas en relieve («pedestales») a lo largo de los primeros ≈ 500 m, como describieron los buscadores
      const hasta = p.hasta ?? 0.34, n = Math.floor(cam.length * hasta);
      for (let i = 0; i < n; i++) { const ap = p.huellas + (p.dh ?? 4) * i / n; if (lt < ap) continue; const q = pie(i); if (!q) continue;
        for (let s = -1; s <= 1; s += 2) { const x = q[0] + s * q[2] * 1.6, y = q[1]; g.globalAlpha = V.easeOut((lt - ap) / 0.4); g.fillStyle = "rgba(10,14,20,0.5)"; g.beginPath(); g.ellipse(x + q[2] * 0.4, y + q[2] * 0.3, q[2] * 1.2, q[2] * 0.5, 0, 0, 7); g.fill(); g.fillStyle = "#cfd6e0"; g.beginPath(); g.ellipse(x, y, q[2], q[2] * 0.45, 0, 0, 7); g.fill(); } }
      g.globalAlpha = 1; }
    if (p.figuras != null) for (let i = 0; i < 9; i++) {   // nueve siluetas lejanas, sin rasgos, bajando en fila
      const f = V.cl((lt - p.figuras) / Math.max(4, dur - p.figuras) * (p.hasta ?? 0.5) - i * 0.01, 0, 1); if (f <= 0) continue; const j = Math.floor(f * (cam.length - 1)), q = pie(j); if (!q) continue;
      const s = Math.max(3, q[2] * 1.5); g.fillStyle = "#0a0c10"; g.beginPath(); g.arc(q[0], q[1] - s * 3.1, s * 0.5, 0, 7); g.fill(); g.fillRect(q[0] - s * 0.45, q[1] - s * 2.6, s * 0.9, s * 1.9); g.fillRect(q[0] - s * 0.4 + s * 0.2 * Math.sin(lt * 5 + i), q[1] - s * 0.8, s * 0.35, s * 0.8); }
    const pt = P("tienda");
    if (pt && p.tienda) { const d = Dm("tienda"), tw = F * 4.5 / d, th = F * 1.3 / d; tienda3d(g, pt[0], pt[1], tw, th, p.ang || 0, p, lt); }
    const pc = P("cedro");
    if (pc && p.fuego != null && lt > p.fuego) { const fl = 0.75 + 0.25 * Math.sin(lt * 13) * Math.sin(lt * 7.3), r = F * 6 / Dm("cedro") * fl, gl = g.createRadialGradient(pc[0], pc[1], 2, pc[0], pc[1], r * 3); gl.addColorStop(0, "rgba(255,170,80,0.9)"); gl.addColorStop(0.3, "rgba(220,90,30,0.35)"); gl.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gl; g.fillRect(pc[0] - r * 3, pc[1] - r * 3, r * 6, r * 6); }
    for (const o of p.marcas || []) { const q = P(o.k); if (!q || lt < o.a) continue; const k = V.easeOut((lt - o.a) / 0.4);
      g.save(); g.globalAlpha = k; g.strokeStyle = V.ROV; g.lineWidth = 3; g.beginPath(); g.moveTo(q[0], q[1]); g.lineTo(q[0], q[1] - 80); g.stroke(); g.fillStyle = V.ROV; g.beginPath(); g.arc(q[0], q[1], 7, 0, 7); g.fill();
      g.font = V.SANS(32, 900); g.fillStyle = V.BL; g.textAlign = "center"; g.shadowColor = "#000"; g.shadowBlur = 12; g.fillText(V.teclear(o.t, lt, o.a + 0.1, 30), q[0], q[1] - 96); if (o.sub) { g.font = V.MAQ(24); g.fillStyle = "#ffcfc8"; g.fillText(V.teclear(o.sub, lt, o.a + 0.4, 30), q[0], q[1] - 62); } g.restore(); }
    g.restore();
    niebla(g, W, H, lt, p.niebla ?? 0.9);
    g.save(); g.fillStyle = "rgba(235,240,248,0.8)"; const nv = p.nieve ?? 240, vt = p.viento ?? 280;
    for (let i = 0; i < nv; i++) { const r = rnd(i), x = ((r * W - lt * vt * (0.5 + rnd(i + 3))) % W + W) % W, y = ((rnd(i + 11) * H + lt * (30 + 50 * r)) % H); g.globalAlpha = 0.2 + 0.5 * r; g.fillRect(x, y, 1.5 + 2.5 * r, 1.2 + 1.5 * r); } g.restore();
    const vg = g.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.3, W / 2, H / 2, Math.max(W, H) * 0.72); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(0,0,0,0.6)"); g.fillStyle = vg; g.fillRect(0, 0, W, H);
    g.save(); g.font = V.MAQ(V.VERT ? 26 : 22); g.fillStyle = "rgba(236,230,218,0.8)"; g.fillText(L("RECREACIÓN", "RECREATION"), V.VERT ? 50 : 60, H - (V.VERT ? 300 : 46));
    if (p.rotulo) { g.font = V.MAQ(V.VERT ? 34 : 32); g.fillStyle = V.GR; g.fillText(V.teclear(p.rotulo, lt, 0.2, 30), V.VERT ? 60 : 80, V.VERT ? 210 : 80); g.fillStyle = V.ROV; g.fillRect(V.VERT ? 60 : 80, V.VERT ? 226 : 94, 90 * V.easeOut(lt / 0.6), 4); }
    g.restore();
  };
  T.noche = function (p, lt, dur) {
    const g = V.g, W = V.W, H = V.H, m = p.modo, u = V.eio(V.cl(lt / Math.max(1, dur), 0, 1)), c = p.cam || [0.5, 0.5, 1, 0.5, 0.5, 1.08];
    const z = V.lerp(c[2], c[5], u), fx = V.lerp(c[0], c[3], u), fy = V.lerp(c[1], c[4], u);
    cielo(g, W, H); g.save(); g.translate(W / 2, H / 2); g.scale(z, z); g.translate(-W * fx, -H * fy);
    const lad = x => H * (0.78 - 0.28 * (x / W));   // línea de la ladera (sube hacia la derecha)
    // estrellas tenues y relieve lejano
    g.fillStyle = "rgba(220,228,240,0.5)"; for (let i = 0; i < 70; i++) { const x = rnd(i) * W, y = rnd(i + 99) * H * 0.35; g.globalAlpha = 0.2 + 0.4 * rnd(i + 7) * (0.7 + 0.3 * Math.sin(lt * 2 + i)); g.fillRect(x, y, 2, 2); } g.globalAlpha = 1;
    g.fillStyle = "#151b26"; g.beginPath(); g.moveTo(0, H * 0.5); for (let x = 0; x <= W; x += 40) g.lineTo(x, H * (0.42 + 0.06 * Math.sin(x / 260) + 0.03 * Math.sin(x / 90))); g.lineTo(W, H); g.lineTo(0, H); g.fill();
    if (m === "cedro" || m === "salida" || m === "barranco") for (let i = 0; i < 46; i++) { const x = rnd(i + 3) * W * (m === "salida" ? 0.35 : 1), b = m === "salida" ? lad(x) + 30 : H * (0.62 + 0.08 * rnd(i + 9)); pino(g, x, b, H * (0.12 + 0.14 * rnd(i + 5)), `rgb(${12 + 10 * rnd(i)},${16 + 10 * rnd(i)},${20 + 12 * rnd(i)})`); }
    // nieve de la ladera
    const sn = g.createLinearGradient(0, H * 0.4, 0, H); sn.addColorStop(0, "#7d8796"); sn.addColorStop(1, "#3c4552");
    if (m === "barranco") {   // corte del barranco: dos orillas de nieve y el arroyo al fondo
      g.fillStyle = sn; g.beginPath(); g.moveTo(0, H * 0.55); g.quadraticCurveTo(W * 0.3, H * 0.6, W * 0.42, H * 0.9); g.lineTo(0, H); g.fill();
      g.beginPath(); g.moveTo(W, H * 0.5); g.quadraticCurveTo(W * 0.7, H * 0.58, W * 0.58, H * 0.9); g.lineTo(W, H); g.fill();
      g.fillStyle = "#0b1118"; g.fillRect(W * 0.42, H * 0.9, W * 0.16, H * 0.1); g.strokeStyle = "rgba(140,170,200,0.35)"; g.lineWidth = 2; for (let k = 0; k < 6; k++) { const y = H * (0.92 + 0.012 * k), o = (lt * 40 + k * 70) % 200; g.beginPath(); g.moveTo(W * 0.42 + o, y); g.lineTo(W * 0.42 + o + 50, y); g.stroke(); }
      if (lt > (p.suelo ?? 99)) { const k = V.easeOut((lt - p.suelo) / 1.2); g.strokeStyle = "#5a4630"; g.lineWidth = 6; for (let i = 0; i < 16; i++) { if (i / 16 > k) break; const y = H * 0.86 - 4 * (i % 3), x = W * 0.43 + W * 0.14 * rnd(i + 40); g.beginPath(); g.moveTo(x - 60, y + 10 * rnd(i)); g.lineTo(x + 60, y - 10 * rnd(i + 1)); g.stroke(); } }
      if (lt > (p.regla ?? 99)) { const k = V.easeOut((lt - p.regla) / 0.8), x = W * 0.64; g.strokeStyle = V.ROV; g.lineWidth = 4; g.beginPath(); g.moveTo(x, H * 0.88); g.lineTo(x, H * 0.88 - H * 0.36 * k); g.stroke(); g.font = V.SANS(Math.round(H * 0.04), 900); g.fillStyle = V.BL; g.fillText(L("≈ 4 m DE NIEVE", "≈ 4 m OF SNOW"), x + 20, H * 0.7); }
    } else {
      g.fillStyle = sn; g.beginPath(); g.moveTo(0, lad(0)); for (let x = 0; x <= W; x += 30) g.lineTo(x, lad(x) + 6 * Math.sin(x / 70)); g.lineTo(W, H); g.lineTo(0, H); g.fill();
    }
    if (m === "tienda" || m === "salida") {   // tienda: lona oscura, larga y baja, medio hundida
      const tx = m === "tienda" ? W * 0.55 : W * 0.86, ty = lad(tx) - 4, tw = m === "tienda" ? W * 0.3 : W * 0.07, th = m === "tienda" ? H * 0.11 : H * 0.025;
      // tienda de lona larga y baja, sujeta por dos bastones, hundida por el centro y medio enterrada
      g.save(); g.translate(tx, ty); g.rotate(Math.atan2(-0.28 * H, W)); g.translate(-tx, -ty);
      const rid = f => ty - th * (1 - 0.55 * Math.sin(Math.PI * f) ** 1.5 * (m === "tienda" ? 1 : 0.6)), x_ = f => tx - tw / 2 + tw * f;
      g.strokeStyle = "#1a1c1f"; g.lineWidth = Math.max(2, tw * 0.008); [0.04, 0.96].forEach(f => { g.beginPath(); g.moveTo(x_(f), ty + th * 0.1); g.lineTo(x_(f), rid(f) - th * 0.12); g.stroke(); });
      g.beginPath(); g.moveTo(x_(-0.07), ty + th * 0.1); for (let k = 0; k <= 20; k++) { const f = k / 20; g.lineTo(x_(f), rid(f)); } g.lineTo(x_(1.07), ty + th * 0.1); g.closePath();
      const lg = g.createLinearGradient(0, ty - th, 0, ty + th * 0.1); lg.addColorStop(0, "#3b4046"); lg.addColorStop(1, "#1d2024"); g.fillStyle = lg; g.fill();
      g.strokeStyle = "rgba(0,0,0,0.35)"; g.lineWidth = 2; for (let k = 1; k < 8; k++) { const f = k / 8; g.beginPath(); g.moveTo(x_(f), rid(f)); g.lineTo(x_(f) + tw * 0.01, ty + th * 0.05); g.stroke(); }   // pliegues
      g.fillStyle = "rgba(214,222,232,0.92)"; g.beginPath(); for (let k = 0; k <= 20; k++) { const f = k / 20; g[k ? "lineTo" : "moveTo"](x_(f), rid(f) - 2); } for (let k = 20; k >= 0; k--) { const f = k / 20; g.lineTo(x_(f), rid(f) + th * (0.12 + 0.1 * Math.sin(f * 9) ** 2)); } g.fill();   // nieve sobre la lona
      const sg = g.createLinearGradient(0, ty - th * 0.4, 0, ty + th * 0.2); sg.addColorStop(0, "#8a94a3"); sg.addColorStop(1, "#6f7988");
      g.fillStyle = sg; g.beginPath(); g.moveTo(x_(-0.12), ty + th * 0.25); for (let k = 0; k <= 30; k++) { const f = -0.12 + 1.24 * k / 30, e = Math.min(1, Math.min(f + 0.12, 1.12 - f) / 0.12); g.lineTo(x_(f), ty - th * e * (0.16 + 0.1 * Math.sin(f * 13 + 1) ** 2)); } g.lineTo(x_(1.12), ty + th * 0.25); g.fill();   // nieve acumulada en la base
      if (m === "tienda" && lt > (p.cortes ?? 99)) { const k = V.easeOut((lt - p.cortes) / 1.4); g.strokeStyle = V.ROV; g.lineWidth = 5; g.shadowColor = V.ROV; g.shadowBlur = 14;
        [[-0.2, 0.75], [-0.02, 0.5], [0.16, 0.7]].forEach(([dx, hh], i) => { const kk = V.cl(k * 3 - i, 0, 1); if (kk <= 0) return; const x = tx + tw * dx; g.beginPath(); g.moveTo(x, ty - th * 0.1); g.lineTo(x + 6, ty - th * 0.1 - th * hh * kk); g.stroke(); }); g.shadowBlur = 0;
      }
      if (m === "tienda" && lt > (p.linterna ?? 99)) { const k = V.easeOut((lt - p.linterna) / 0.6), x = tx - tw * 0.1, y = ty - th * 0.95; const gl = g.createRadialGradient(x, y, 2, x, y, 160 * k); gl.addColorStop(0, "rgba(255,240,200,0.9)"); gl.addColorStop(1, "rgba(255,240,200,0)"); g.fillStyle = gl; g.fillRect(x - 200, y - 200, 400, 400); g.fillStyle = "#cfc6b0"; g.fillRect(x - 14, y - 5, 28, 10); }
      if (m === "tienda" || m === "salida") g.restore();
    }
    if (m === "huellas" || m === "salida") {   // huellas en relieve («pedestales») que bajan hacia el bosque
      const n = m === "huellas" ? 3 : 1, A = p.a ?? 0.3, Dd = p.d ?? Math.max(2, dur - 1);
      for (let fila = 0; fila < n; fila++) for (let i = 0; i < 26; i++) {
        const f = i / 26, aparece = A + Dd * f; if (lt < aparece) continue; const x0 = m === "huellas" ? W * (0.95 - f * 0.9) : W * (0.84 - f * 0.6), x = x0 + (i % 2 ? 10 : -10), y = (m === "huellas" ? H * (0.55 + 0.1 * fila + 0.25 * f) : lad(x0) + 10) + (i % 2 ? 6 : -6);
        const s = m === "huellas" ? (0.6 + 0.8 * f) : 0.5; g.globalAlpha = V.easeOut((lt - aparece) / 0.4);
        g.fillStyle = "rgba(20,26,36,0.55)"; g.beginPath(); g.ellipse(x + 8 * s, y + 6 * s, 20 * s, 9 * s, 0, 0, 7); g.fill();
        g.fillStyle = "#c9d1dc"; g.beginPath(); g.ellipse(x, y, 17 * s, 8 * s, -0.2, 0, 7); g.fill(); g.globalAlpha = 1; }
      if (m === "salida" && lt > (p.figuras ?? 99)) for (let i = 0; i < 9; i++) {   // nueve siluetas lejanas, sin rasgos
        const f = V.cl((lt - p.figuras) / Math.max(4, dur - p.figuras) - i * 0.012, 0, 1), x = W * (0.84 - 0.58 * f) - i * 26, y = lad(x) + 4; if (f <= 0) continue;
        g.fillStyle = "#0b0d11"; g.beginPath(); g.arc(x, y - 30, 6, 0, 7); g.fill(); g.fillRect(x - 5, y - 24, 10, 22); g.fillRect(x - 5 + 3 * Math.sin(lt * 5 + i), y - 3, 4, 8); }
    }
    if (m === "cedro") {   // el gran cedro en el borde del bosque, una hoguera pequeña al pie, ramas rotas hasta ≈5 m
      const x = W * 0.52, b = H * 0.86, h = H * 0.72; g.fillStyle = "#0b0e12"; g.fillRect(x - 14, b - h * 0.85, 28, h * 0.85);
      for (let k = 0; k < 9; k++) { const y = b - h * (0.3 + 0.07 * k), w = W * (0.16 - 0.012 * k); g.beginPath(); g.moveTo(x, y - 40); g.quadraticCurveTo(x - w * 0.6, y - 10, x - w, y + 18); g.lineTo(x + w, y + 18); g.quadraticCurveTo(x + w * 0.6, y - 10, x, y - 40); g.fill(); }
      if (lt > (p.fuego ?? 99)) { const fl = 0.75 + 0.25 * Math.sin(lt * 13) * Math.sin(lt * 7.3), gl = g.createRadialGradient(x - 70, b, 4, x - 70, b, 260 * fl); gl.addColorStop(0, "rgba(255,170,80,0.85)"); gl.addColorStop(0.3, "rgba(220,90,30,0.35)"); gl.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gl; g.fillRect(x - 400, b - 300, 700, 400); }
      if (lt > (p.ramas ?? 99)) { const k = V.easeOut((lt - p.ramas) / 1.0); g.strokeStyle = V.ROV; g.lineWidth = 4; const top = b - h * 0.5; for (let i = 0; i < 5; i++) { const y = b - (b - top) * (i + 1) / 5.5; if ((i + 1) / 5 > k + 0.05) break; g.beginPath(); g.moveTo(x + 14, y); g.lineTo(x + 60, y - 14); g.stroke(); }
        g.beginPath(); g.moveTo(x + 120, b); g.lineTo(x + 120, b - (b - top) * k); g.stroke(); g.font = V.SANS(Math.round(H * 0.04), 900); g.fillStyle = V.BL; g.fillText(L("≈ 5 m", "≈ 5 m"), x + 140, top + 20); }
    }
    g.restore();
    // nieve que vuela con el viento y viñeta
    g.save(); g.fillStyle = "rgba(235,240,248,0.8)"; const nv = p.nieve ?? 220, vt = p.viento ?? 260;
    for (let i = 0; i < nv; i++) { const r = rnd(i), x = ((r * W - lt * vt * (0.5 + rnd(i + 3))) % W + W) % W, y = ((rnd(i + 11) * H + lt * (30 + 50 * r)) % H); g.globalAlpha = 0.2 + 0.5 * r; g.fillRect(x, y, 1.5 + 2.5 * r, 1.2 + 1.5 * r); } g.restore();
    const vg = g.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.3, W / 2, H / 2, Math.max(W, H) * 0.72); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(0,0,0,0.6)"); g.fillStyle = vg; g.fillRect(0, 0, W, H);
    g.save(); g.font = V.MAQ(V.VERT ? 26 : 22); g.fillStyle = "rgba(236,230,218,0.8)"; g.fillText(L("RECREACIÓN", "RECREATION"), V.VERT ? 50 : 60, H - (V.VERT ? 300 : 46));
    if (p.rotulo) { g.font = V.MAQ(V.VERT ? 34 : 32); g.fillStyle = V.GR; g.fillText(V.teclear(p.rotulo, lt, 0.2, 30), V.VERT ? 60 : 80, V.VERT ? 210 : 80); g.fillStyle = V.ROV; g.fillRect(V.VERT ? 60 : 80, V.VERT ? 226 : 94, 90 * V.easeOut(lt / 0.6), 4); }
    g.restore();
  };

  T.situacion = function (p, lt, dur) {   // globo ortográfico: de Europa a los Urales (contornos de Natural Earth)
    const g = V.g, W = V.W, H = V.H, u = V.eio(V.cl((lt - 0.3) / Math.max(1, (p.dz || dur) - 0.6), 0, 1)), a = p.v0, b = p.v1;
    const lon0 = V.lerp(a[0], b[0], u), lat0 = V.lerp(a[1], b[1], u), R = Math.exp(V.lerp(Math.log(a[2]), Math.log(b[2]), u)) * (V.VERT ? 0.75 : 1);
    const r = x => x * Math.PI / 180, f0 = r(lat0), cf0 = Math.cos(f0), sf0 = Math.sin(f0);
    const P = (lo, la) => { const f = r(la), dl = r(lo - lon0), c = sf0 * Math.sin(f) + cf0 * Math.cos(f) * Math.cos(dl); return [W / 2 + R * Math.cos(f) * Math.sin(dl), H / 2 - R * (cf0 * Math.sin(f) - sf0 * Math.cos(f) * Math.cos(dl)), c > 0]; };
    g.fillStyle = "#0b0f15"; g.fillRect(0, 0, W, H);
    const oc = g.createRadialGradient(W / 2, H / 2, 0, W / 2, H / 2, R); oc.addColorStop(0, "#16202c"); oc.addColorStop(1, "#0f161f"); g.fillStyle = oc; g.beginPath(); g.arc(W / 2, H / 2, R, 0, 7); g.fill();
    for (const pol of p.polis || []) {
      g.beginPath(); let vis = false; pol.c.forEach(([lo, la], i) => { const q = P(lo, la); if (q[2]) vis = true; g[i ? "lineTo" : "moveTo"](q[0], q[1]); }); if (!vis) continue; g.closePath();
      g.fillStyle = pol.r ? "#3a4a42" : "#252c2f"; g.fill(); g.strokeStyle = pol.r ? "rgba(236,230,218,0.55)" : "rgba(236,230,218,0.22)"; g.lineWidth = pol.r ? 2 : 1; g.stroke();
    }
    if (p.urales) { g.save(); g.strokeStyle = "rgba(236,240,246,0.65)"; g.lineWidth = Math.max(3, R / 300); g.setLineDash([2, 7]); g.beginPath(); p.urales.forEach(([lo, la], i) => { const q = P(lo, la); g[i ? "lineTo" : "moveTo"](q[0], q[1]); }); g.stroke(); g.restore(); }
    for (const e of p.puntos || []) {
      if (lt < e.a) continue; const q = P(e.lon, e.lat); if (!q[2]) continue; const k = V.easeOut((lt - e.a) / 0.4);
      g.save(); g.globalAlpha = k; g.fillStyle = e.gris ? "#d9d2c2" : V.ROV; if (!e.gris) { g.shadowColor = V.ROV; g.shadowBlur = 16; } g.beginPath(); g.arc(q[0], q[1], e.gris ? 6 : 10, 0, 7); g.fill(); g.shadowBlur = 0;
      g.font = e.gris ? V.MAQ(V.VERT ? 32 : 28) : V.SANS(V.VERT ? 42 : 38, 900); g.fillStyle = V.BL; g.textAlign = e.izq ? "right" : "left"; g.shadowColor = "#000"; g.shadowBlur = 12;
      g.fillText(V.teclear(e.t, lt, e.a + 0.1, 30), q[0] + (e.izq ? -24 : 24), q[1] + 10); g.restore();
    }
    if (p.marco && lt > p.marco.a) { const [x0, y0] = P(p.marco.c[0], p.marco.c[1]), [x1, y1] = P(p.marco.c[2], p.marco.c[3]), k = V.easeOut((lt - p.marco.a) / 0.6);
      g.save(); g.globalAlpha = k; g.strokeStyle = V.ROV; g.lineWidth = 3; g.strokeRect(Math.min(x0, x1), Math.min(y0, y1), Math.abs(x1 - x0), Math.abs(y1 - y0)); g.restore(); }
    const vg = g.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.35, W / 2, H / 2, Math.max(W, H) * 0.75); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(0,0,0,0.5)"); g.fillStyle = vg; g.fillRect(0, 0, W, H);
    g.save(); g.font = V.MAQ(V.VERT ? 26 : 22); g.fillStyle = "rgba(236,230,218,0.75)"; 
    if (p.titulo) { g.font = V.MAQ(V.VERT ? 34 : 32); g.fillStyle = V.GR; g.fillText(V.teclear(p.titulo, lt, 0.1, 30), V.VERT ? 60 : 80, V.VERT ? 210 : 80); g.fillStyle = V.ROV; g.fillRect(V.VERT ? 60 : 80, V.VERT ? 226 : 94, 90 * V.easeOut(lt / 0.6), 4); }
    g.restore();
  };
})();
