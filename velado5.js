window.LX = (a, b) => (window.LANG === "en" ? b : a); const LX = window.LX;
// @@RECREA-INICIO
// OSCURNA · Escenas recreadas dibujadas por código (no IA, no fotos). Siempre rotuladas «RECREACIÓN».
// Se dibujan en un espacio virtual de 1920x1080 y se encuadran en el lienzo real (en vertical, recorte centrado en p.fx).
// Uso desde velado5.js: window.RECREA(g, W, H, p, lt, dur, util)
(function () {
  const VW = 1920, VH = 1080;
  let rnd = 1; const R = s => { rnd = s; return () => (rnd = (rnd * 16807) % 2147483647) / 2147483647; };
  const cl = (x, a, b) => Math.max(a, Math.min(b, x)), lerp = (a, b, t) => a + (b - a) * t;
  const eio = x => x <= 0 ? 0 : x >= 1 ? 1 : (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
  const ventana = (lt, a, b) => lt >= a && (b == null || lt < b);

  function cielo(g, tipo, lt) {
    const gr = g.createLinearGradient(0, 0, 0, VH * 0.62);
    if (tipo === "atardecer") { gr.addColorStop(0, "#1b1a2a"); gr.addColorStop(0.55, "#3c2c33"); gr.addColorStop(1, "#7a4a36"); }
    else if (tipo === "ciudad") { gr.addColorStop(0, "#07090f"); gr.addColorStop(1, "#1d2230"); }
    else { gr.addColorStop(0, "#04060b"); gr.addColorStop(1, "#151b26"); }
    g.fillStyle = gr; g.fillRect(0, 0, VW, VH);
    if (tipo !== "atardecer" && tipo !== "ciudad") { const r = R(7); g.fillStyle = "#cfd6e6"; for (let i = 0; i < 140; i++) { const x = r() * VW, y = r() * VH * 0.5, s = r() * 1.6 + 0.3, tw = 0.5 + 0.5 * Math.sin(lt * 2 + i); g.globalAlpha = 0.25 + 0.5 * r() * tw; g.fillRect(x, y, s, s); } g.globalAlpha = 1; }
  }
  function colinas(g, y0, col, amp, seed) {
    const r = R(seed); g.fillStyle = col; g.beginPath(); g.moveTo(0, VH); let y = y0;
    for (let x = 0; x <= VW + 40; x += 40) { y = y0 - amp * (0.5 + 0.5 * Math.sin(x * 0.004 + seed) * Math.cos(x * 0.0017 + seed * 2)) - r() * amp * 0.15; g.lineTo(x, y); }
    g.lineTo(VW, VH); g.closePath(); g.fill();
  }
  function niebla(g, y, a) { const gr = g.createLinearGradient(0, y - 120, 0, y + 160); gr.addColorStop(0, "rgba(150,160,180,0)"); gr.addColorStop(0.5, `rgba(150,160,180,${a})`); gr.addColorStop(1, "rgba(150,160,180,0)"); g.fillStyle = gr; g.fillRect(0, y - 120, VW, 280); }
  function arbol(g, x, y, s, col) {   // roble/encina en silueta
    g.fillStyle = col; g.fillRect(x - 6 * s, y - 70 * s, 12 * s, 70 * s);
    const r = R(Math.round(x)); for (let i = 0; i < 9; i++) { g.beginPath(); g.ellipse(x + (r() - 0.5) * 120 * s, y - 90 * s - r() * 70 * s, 50 * s + r() * 30 * s, 34 * s + r() * 18 * s, 0, 0, 7); g.fill(); }
  }
  function luz(g, x, y, r, col, a) { const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, col.replace("A", a)); gr.addColorStop(1, col.replace("A", 0)); g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r); }
  // coche de los años 60 de perfil (familiar, sedán, compacto o taxi), mirando a la derecha si dir=1
  function coche(g, x, y, s, tipo, dir, o) {
    o = o || {}; g.save(); g.translate(x, y); g.scale(s * (dir < 0 ? -1 : 1), s);
    const L = tipo === "compacto" ? 300 : 360, alto = tipo === "compacto" ? 62 : 58, techo = tipo === "familiar" ? [70, 300] : tipo === "compacto" ? [90, 220] : [100, 250];
    g.fillStyle = o.color || "#20242c";
    g.beginPath(); g.moveTo(-L / 2, -18); g.lineTo(-L / 2 + 10, -alto); g.lineTo(L / 2 - 30, -alto); g.lineTo(L / 2, -36); g.lineTo(L / 2, -12); g.lineTo(-L / 2, -12); g.closePath(); g.fill();
    const t0 = -L / 2 + techo[0], t1 = -L / 2 + techo[1]; g.beginPath(); g.moveTo(t0, -alto); g.lineTo(t0 + 30, -alto - 52); g.lineTo(t1 - (tipo === "familiar" ? 4 : 34), -alto - 52); g.lineTo(t1, -alto); g.closePath(); g.fill();
    g.fillStyle = o.cristal || "rgba(120,140,170,0.25)"; g.beginPath(); g.moveTo(t0 + 10, -alto - 4); g.lineTo(t0 + 34, -alto - 46); g.lineTo(t1 - (tipo === "familiar" ? 10 : 38), -alto - 46); g.lineTo(t1 - 8, -alto - 4); g.closePath(); g.fill();
    g.strokeStyle = "rgba(200,205,215,0.35)"; g.lineWidth = 2; g.beginPath(); g.moveTo(-L / 2 + 8, -34); g.lineTo(L / 2 - 6, -34); g.stroke();   // moldura cromada
    for (const wx of [-L / 2 + 70, L / 2 - 70]) { g.fillStyle = "#0b0c0f"; g.beginPath(); g.arc(wx, -12, 26, 0, 7); g.fill(); g.fillStyle = "#3a3e46"; g.beginPath(); g.arc(wx, -12, 11, 0, 7); g.fill(); }
    if (tipo === "taxi") { g.fillStyle = o.techo ? "#f2d27a" : "#6b5a2e"; g.fillRect((t0 + t1) / 2 - 26, -alto - 70, 52, 18); }
    if (o.patrulla) { g.fillStyle = Math.floor(o.lt * 3) % 2 ? "#d22" : "#511"; g.fillRect((t0 + t1) / 2 - 12, -alto - 66, 24, 14); }
    g.restore();
    if (o.faros) { const fx = x + dir * L / 2 * s, fy = y - 30 * s; luz(g, fx, fy, 60 * s, "rgba(255,240,210,A)", 0.9 * o.faros); g.save(); g.globalAlpha = 0.35 * o.faros; const gr = g.createLinearGradient(fx, fy, fx + dir * 700 * s, fy); gr.addColorStop(0, "rgba(255,240,210,0.8)"); gr.addColorStop(1, "rgba(255,240,210,0)"); g.fillStyle = gr; g.beginPath(); g.moveTo(fx, fy - 8 * s); g.lineTo(fx + dir * 700 * s, fy - 80 * s); g.lineTo(fx + dir * 700 * s, fy + 60 * s); g.closePath(); g.fill(); g.restore(); }
    if (o.pilotos) { const px = x - dir * L / 2 * s, py = y - 34 * s; luz(g, px, py, 40 * s, "rgba(255,40,30,A)", 0.8 * o.pilotos); }
  }
  // faros que se acercan desde el fondo de una carretera en perspectiva
  function farosLejos(g, u, hx, hy, bx, by, frenar) {
    const x = lerp(hx, bx, u), y = lerp(hy, by, u), sep = lerp(6, 90, u), r = lerp(14, 160, u);
    for (const d of [-1, 1]) luz(g, x + d * sep / 2, y, r, "rgba(255,238,205,A)", 0.95);
    g.save(); g.globalAlpha = 0.18 * u; g.fillStyle = "#fff6e0"; g.fillRect(0, 0, VW, VH); g.restore();
  }
  let MARCHA = 0;
  function carreteraPersp(g, hy, col) {
    g.fillStyle = col || "#16181d"; g.beginPath(); g.moveTo(VW * 0.47, hy); g.lineTo(VW * 0.53, hy); g.lineTo(VW * 1.05, VH); g.lineTo(VW * -0.05, VH); g.closePath(); g.fill();
    g.strokeStyle = "rgba(220,210,170,0.35)"; g.lineWidth = 3; g.setLineDash([24, 30]); g.lineDashOffset = -MARCHA; g.beginPath(); g.moveTo(VW * 0.5, hy + 4); g.lineTo(VW * 0.5, VH); g.stroke(); g.setLineDash([]);
  }
  function cabina(g, x, y, s, lt, descolgado) {
    luz(g, x, y - 200 * s, 380 * s, "rgba(255,230,170,A)", 0.28);
    g.fillStyle = "#2c3038"; g.fillRect(x - 70 * s, y - 330 * s, 140 * s, 330 * s);
    g.fillStyle = "rgba(255,236,190,0.55)"; g.fillRect(x - 58 * s, y - 300 * s, 116 * s, 250 * s);
    g.fillStyle = "#e7dcc0"; g.fillRect(x - 64 * s, y - 326 * s, 128 * s, 22 * s); g.fillStyle = "#2a2a2a"; g.font = `700 ${16 * s}px Sans`; g.textAlign = "center"; g.fillText("TELEPHONE", x, y - 309 * s);
    g.fillStyle = "#1b1d22"; g.fillRect(x - 22 * s, y - 230 * s, 44 * s, 60 * s);
    if (descolgado) { const sw = Math.sin(lt * 1.6) * 0.25; g.save(); g.translate(x - 10 * s, y - 175 * s); g.rotate(sw); g.strokeStyle = "#111"; g.lineWidth = 3 * s; g.beginPath(); g.moveTo(0, 0); g.bezierCurveTo(6 * s, 40 * s, -6 * s, 70 * s, 0, 100 * s); g.stroke(); g.fillStyle = "#111"; g.fillRect(-8 * s, 100 * s, 16 * s, 42 * s); g.restore(); }
    else { g.fillStyle = "#111"; g.fillRect(x + 12 * s, y - 228 * s, 10 * s, 44 * s); }
    g.strokeStyle = "rgba(0,0,0,0.6)"; g.lineWidth = 4 * s; g.strokeRect(x - 70 * s, y - 330 * s, 140 * s, 330 * s);
  }
  function farola(g, x, y, h, on) { g.fillStyle = "#15171b"; g.fillRect(x - 4, y - h, 8, h); g.fillRect(x - 4, y - h, 60, 6); if (on) { luz(g, x + 56, y - h + 10, 260, "rgba(255,214,150,A)", 0.45); g.save(); g.globalAlpha = 0.12; g.fillStyle = "#ffd9a0"; g.beginPath(); g.moveTo(x + 46, y - h + 10); g.lineTo(x + 66, y - h + 10); g.lineTo(x + 200, y); g.lineTo(x - 80, y); g.closePath(); g.fill(); g.restore(); } }
  function casasVictorianas(g, y, lt) {
    const r = R(19); for (let i = 0; i < 9; i++) { const x = i * 230 - 40, w = 210, h = 300 + r() * 120; g.fillStyle = i % 2 ? "#151821" : "#1a1d27"; g.fillRect(x, y - h, w, h); g.beginPath(); g.moveTo(x - 6, y - h); g.lineTo(x + w / 2, y - h - 70); g.lineTo(x + w + 6, y - h); g.fill();
      for (let k = 0; k < 6; k++) { const wx = x + 24 + (k % 2) * 100, wy = y - h + 40 + Math.floor(k / 2) * 90, on = r() < 0.38; g.fillStyle = on ? `rgba(255,205,130,${0.5 + 0.1 * Math.sin(lt + k)})` : "#0b0d12"; g.fillRect(wx, wy, 60, 64); } }
  }
  function silueta(g, x, y, s, capucha) {   // figura humana en contraluz, sin rasgos
    g.fillStyle = "#050507"; g.beginPath(); if (capucha) { g.moveTo(x - 22 * s, y - 170 * s); g.lineTo(x + 22 * s, y - 170 * s); g.lineTo(x + 24 * s, y - 128 * s); g.lineTo(x - 24 * s, y - 128 * s); g.closePath(); } else g.arc(x, y - 150 * s, 20 * s, 0, 7); g.fill();
    g.beginPath(); g.moveTo(x - 38 * s, y - 128 * s); g.lineTo(x + 38 * s, y - 128 * s); g.lineTo(x + 30 * s, y - 40 * s); g.lineTo(x + 22 * s, y); g.lineTo(x - 22 * s, y); g.lineTo(x - 30 * s, y - 40 * s); g.closePath(); g.fill();
  }

  const ESCENAS = {
    // Lake Herman Road: carretera de colinas, ensanche de grava junto a la verja de la estación de bombeo, coche aparcado
    lakeherman(g, p, lt) {
      cielo(g, "noche", lt); colinas(g, 560, "#0c0f15", 120, 3); colinas(g, 640, "#0a0c11", 80, 9); niebla(g, 640, 0.10);
      g.fillStyle = "#0e1014"; g.fillRect(0, 640, VW, VH); carreteraPersp(g, 640, "#15171c");
      g.fillStyle = "#1c1d1f"; g.beginPath(); g.ellipse(1430, 860, 420, 90, 0, 0, 7); g.fill();   // ensanche de grava
      g.strokeStyle = "#2a2d33"; g.lineWidth = 5; for (let i = 0; i < 9; i++) { g.beginPath(); g.moveTo(1180 + i * 70, 700); g.lineTo(1180 + i * 70, 800); g.stroke(); } g.beginPath(); g.moveTo(1180, 720); g.lineTo(1740, 720); g.moveTo(1180, 760); g.lineTo(1740, 760); g.stroke();   // verja
      coche(g, 1420, 880, 1.05, "familiar", -1, { color: "#262a30" });
      for (const e of p.faros || []) if (ventana(lt, e.a, e.b)) farosLejos(g, eio(cl((lt - e.a) / (e.d || 4), 0, 1)) * (e.hasta || 0.55), VW * 0.5, 648, e.lado < 0 ? VW * 0.25 : VW * 0.7, 980);
    },
    // aparcamiento de Blue Rock Springs: explanada, árboles, coche compacto aparcado; otro coche con faros detrás; linterna
    bluerock(g, p, lt) {
      cielo(g, "noche", lt); colinas(g, 600, "#0b0d12", 90, 5);
      for (const [x, s] of [[150, 1.3], [380, 1.0], [1650, 1.2], [1860, 1.5]]) arbol(g, x, 640, s, "#07080b");
      g.fillStyle = "#121418"; g.fillRect(0, 640, VW, VH); g.strokeStyle = "rgba(200,200,190,0.12)"; g.lineWidth = 4; for (let i = 0; i < 7; i++) { g.beginPath(); g.moveTo(420 + i * 190, 760); g.lineTo(380 + i * 190, 900); g.stroke(); }
      coche(g, 980, 900, 1.15, "compacto", 1, { color: "#2a2e36" });
      for (const e of p.otro || []) if (ventana(lt, e.a, e.b)) { const u = eio(cl((lt - e.a) / (e.d || 3), 0, 1)), sale = e.sale ? eio(cl((lt - e.sale) / 2.5, 0, 1)) : 0; const x = lerp(-300, 520, u) - sale * 900; coche(g, x, 930, 1.2, "sedan", 1, { color: "#3a3c40", faros: 1 - sale * 0.8 }); }
      for (const e of p.linterna || []) if (ventana(lt, e.a, e.b)) { const u = cl((lt - e.a) / 6, 0, 1), tx = lerp(700, 1000, eio(u)) + Math.sin(lt * 1.3) * 25, ty = 840 + Math.sin(lt * 0.9) * 15; g.save(); g.globalCompositeOperation = "lighter"; g.filter = "blur(10px)";
        const gr = g.createLinearGradient(600, 880, tx, ty); gr.addColorStop(0, "rgba(255,250,235,0.75)"); gr.addColorStop(1, "rgba(255,250,235,0.12)"); g.fillStyle = gr; g.beginPath(); g.moveTo(600, 880); g.lineTo(tx + 40, ty - 70); g.lineTo(tx + 40, ty + 70); g.closePath(); g.fill();
        g.filter = "blur(18px)"; luz(g, tx + 40, ty, 120, "rgba(255,250,235,A)", 0.6); g.restore(); luz(g, 600, 880, 30, "rgba(255,250,235,A)", 1); }
    },
    // seguimiento: vista trasera de un coche por una carretera de noche; faros de otro coche detrás
    seguimiento(g, p, lt) {
      cielo(g, "noche", lt); colinas(g, 560, "#0b0d12", 70, 11); g.fillStyle = "#0d0f13"; g.fillRect(0, 560, VW, VH); carreteraPersp(g, 560, "#14161b");
      const bam = Math.sin(lt * 2.2) * 4; coche(g, VW * 0.5 + 0, 720 + bam, 0.6, "compacto", 1, { color: "#262a30", pilotos: 1 });
      for (const e of p.faros || []) if (ventana(lt, e.a, e.b)) { const u = 0.75 + 0.06 * Math.sin(lt * 0.7); for (const d of [-1, 1]) luz(g, VW * 0.5 + d * 140, 1020, 260 * u, "rgba(255,238,205,A)", e.parpadeo ? (Math.floor(lt * 3) % 2 ? 0.95 : 0.25) : 0.85); }
    },
    // orilla del lago Berryessa al atardecer, árboles; figura lejana entre los árboles (sin violencia)
    lago(g, p, lt) {
      cielo(g, "atardecer", lt); colinas(g, 520, "#2a2230", 140, 4); colinas(g, 580, "#1d1824", 90, 8);
      const gr = g.createLinearGradient(0, 600, 0, 820); gr.addColorStop(0, "#5a3f3a"); gr.addColorStop(1, "#1c1a22"); g.fillStyle = gr; g.fillRect(0, 600, VW, 220);
      g.strokeStyle = "rgba(255,190,140,0.18)"; for (let i = 0; i < 26; i++) { const y = 610 + i * 8, w = 300 - i * 9 + 30 * Math.sin(lt + i); g.beginPath(); g.moveTo(VW * 0.62 - w / 2, y); g.lineTo(VW * 0.62 + w / 2, y); g.stroke(); }
      g.fillStyle = "#15131a"; g.beginPath(); g.moveTo(0, 820); g.quadraticCurveTo(VW * 0.5, 780, VW, 840); g.lineTo(VW, VH); g.lineTo(0, VH); g.fill();
      for (const [x, s] of [[140, 1.8], [420, 1.4], [1500, 1.6], [1790, 2.0]]) arbol(g, x, 880, s, "#0b0a0e");
      for (const e of p.figura || []) if (ventana(lt, e.a, e.b)) { const u = eio(cl((lt - e.a) / (e.d || 5), 0, 1)); g.save(); g.globalAlpha = Math.min(1, (lt - e.a) / 1.5) * (e.b ? Math.min(1, (e.b - lt) / 1) : 1); silueta(g, lerp(e.x0 || 1420, e.x1 || 1180, u), 880, lerp(e.s0 || 0.7, e.s1 || 1.1, u), true); g.restore(); }
      niebla(g, 820, 0.08);
    },
    // cabina telefónica de noche (Vallejo / Napa), con el auricular descolgado si se pide
    cabina(g, p, lt) {
      cielo(g, "ciudad", lt); g.fillStyle = "#0c0e13"; g.fillRect(0, 300, VW, 520); casasVictorianas(g, 820, lt);
      g.fillStyle = "#101216"; g.fillRect(0, 820, VW, VH); const gr = g.createLinearGradient(0, 820, 0, VH); gr.addColorStop(0, "rgba(255,210,150,0.10)"); gr.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gr; g.fillRect(0, 820, VW, 260);
      farola(g, 1260, 830, 420, true); cabina(g, 980, 850, 1.25, lt, p.descolgado);
      if (p.lluvia) { g.strokeStyle = "rgba(200,210,230,0.18)"; g.lineWidth = 1.5; const r = R(Math.floor(lt * 12)); for (let i = 0; i < 160; i++) { const x = r() * VW, y = r() * VH; g.beginPath(); g.moveTo(x, y); g.lineTo(x - 6, y + 26); g.stroke(); } }
    },
    // calle residencial de San Francisco, taxi junto a la acera (Presidio Heights); opción ventana de los testigos
    taxi(g, p, lt) {
      cielo(g, "ciudad", lt); casasVictorianas(g, 800, lt); g.fillStyle = "#101216"; g.fillRect(0, 800, VW, VH);
      g.fillStyle = "#1a1c21"; g.fillRect(0, 800, VW, 36); farola(g, 480, 820, 440, true);
      if (p.esquina) { g.fillStyle = "#1d4a2e"; g.fillRect(1500, 420, 230, 34); g.fillRect(1530, 462, 200, 34); g.fillStyle = "#e9eee6"; g.font = "700 22px Sans"; g.textAlign = "left"; g.fillText("WASHINGTON ST", 1510, 445); g.fillText("CHERRY ST", 1545, 487); g.fillStyle = "#15171b"; g.fillRect(1612, 420, 8, 400); }
      const llega = p.llega != null ? eio(cl((lt - p.llega) / 3, 0, 1)) : 1; if (!p.sintaxi) coche(g, lerp(-300, 1120, llega), 960, 1.25, "taxi", 1, { color: "#7d6a2c", techo: true, faros: 0.8 });
      if (p.patrulla != null && lt > p.patrulla) { const u = cl((lt - p.patrulla) / 7, 0, 1); coche(g, lerp(VW + 300, -400, u), 1010, 1.2, "sedan", -1, { color: "#1b1e26", patrulla: true, lt, faros: 0.9 }); }
      if (p.peaton != null && lt > p.peaton) { const u = cl((lt - p.peaton) / 9, 0, 1); silueta(g, lerp(1700, 1350, u), 830, 0.95, false); }
      if (p.ventana) { g.fillStyle = "#050506"; g.fillRect(0, 0, VW, 120); g.fillRect(0, VH - 110, VW, 110); g.fillRect(0, 0, 150, VH); g.fillRect(VW - 150, 0, 150, VH); g.fillRect(VW / 2 - 12, 0, 24, VH); g.fillStyle = "rgba(120,130,150,0.06)"; g.fillRect(150, 120, VW - 300, VH - 230); }
    },
    // árboles del Presidio de noche, niebla
    presidio(g, p, lt) {
      cielo(g, "ciudad", lt); for (let i = 0; i < 14; i++) arbol(g, i * 150 + 40 + (i % 3) * 20, 900 + (i % 2) * 30, 1.6 + (i % 4) * 0.25, i % 2 ? "#08090c" : "#0b0c10");
      g.fillStyle = "#0b0c0f"; g.fillRect(0, 900, VW, VH); niebla(g, 760, 0.16 + 0.04 * Math.sin(lt * 0.5)); niebla(g, 900, 0.12); farola(g, 300, 930, 400, true);
    },
    // carretera 132 de noche: coche de Kathleen visto desde detrás, faros del otro coche que le hace luces; rueda suelta
    carretera132(g, p, lt) {
      cielo(g, "noche", lt); g.fillStyle = "#0c0d11"; g.fillRect(0, 560, VW, VH); carreteraPersp(g, 560, "#16181c");
      g.fillStyle = "rgba(60,55,40,0.35)"; for (let i = 0; i < 12; i++) g.fillRect(i * 170, 600 + (i % 3) * 8, 6, 40 + (i % 4) * 10);   // postes del campo
      const tamb = p.rueda != null && lt > p.rueda ? Math.sin(lt * 18) * 5 * cl((lt - p.rueda) / 1, 0, 1) : 0, para = p.para != null && lt > p.para ? eio(cl((lt - p.para) / 3, 0, 1)) : 0;
      g.save(); g.translate(VW * 0.5, 760 - para * 30); g.rotate(tamb * 0.004); coche(g, 0, 0, 0.75, "sedan", 1, { color: "#2b2f37", pilotos: 1 }); g.restore();
      if (p.gasolinera != null && lt > p.gasolinera) { const u = ((lt - p.gasolinera) % 6) / 6; const x = lerp(VW * 0.62, VW * 1.3, u), s = lerp(0.3, 1.6, u); g.fillStyle = "#d8d1b8"; g.fillRect(x, 560 - 160 * s, 120 * s, 60 * s); luz(g, x + 60 * s, 560 - 130 * s, 200 * s, "rgba(255,240,200,A)", 0.5); }
      const fo = p.faros != null && lt > p.faros ? 1 : 0; if (fo) for (const d of [-1, 1]) luz(g, VW * 0.5 + d * 170, 1030, 280, "rgba(255,238,205,A)", p.parpadeo != null && lt > p.parpadeo && lt < p.parpadeo + 4 ? (Math.floor(lt * 3) % 2 ? 0.95 : 0.2) : 0.75);
    },
    // campo de noche junto a un cruce: el coche parado, sus luces; zanja en primer plano (sin personas)
    campo(g, p, lt) {
      cielo(g, "noche", lt); colinas(g, 600, "#0b0d11", 50, 21); g.fillStyle = "#0b0c0f"; g.fillRect(0, 600, VW, VH);
      g.strokeStyle = "rgba(80,90,60,0.25)"; for (let i = 0; i < 90; i++) { const x = (i * 37) % VW, y = 640 + (i * 53) % 400; g.beginPath(); g.moveTo(x, y); g.lineTo(x + 4, y - 30); g.stroke(); }
      coche(g, 1300, 700, 0.55, "sedan", -1, { color: "#22252c", faros: 0.8, pilotos: 0.6 });
      g.fillStyle = "#050607"; g.beginPath(); g.moveTo(0, 960); g.quadraticCurveTo(VW / 2, 900, VW, 980); g.lineTo(VW, VH); g.lineTo(0, VH); g.fill();
    },
  };

  window.RECREA = function (g, W, H, p, lt, dur, U) {
    const f = ESCENAS[p.escena]; if (!f) return;
    const s0 = Math.max(W / VW, H / VH), u = eio(cl(lt / Math.max(dur, 1), 0, 1)), z = 1.03 + 0.11 * u * (p.zoom ?? 1);
    const fx = p.fx ?? 0.5, px = (p.pan ?? 1) * (u - 0.5) * 140 + Math.sin(lt * 0.4) * 10;
    MARCHA = ["seguimiento", "carretera132"].includes(p.escena) && !(p.para != null && lt > p.para + 2) ? lt * 260 : 0;
    g.save(); g.fillStyle = "#000"; g.fillRect(0, 0, W, H);
    const vis = W / (s0 * z), visH = H / (s0 * z), cxv = cl(VW * fx + px, vis / 2, VW - vis / 2), cyv = cl(VH / 2, visH / 2, VH - visH / 2);   // el encuadre nunca sale del decorado
    g.translate(W / 2, H / 2); g.scale(s0 * z, s0 * z); g.translate(-cxv, -cyv);
    f(g, p, lt);
    for (let k = 0; k < 2; k++) { const y = VH * (0.55 + 0.18 * k), dx = ((lt * (14 + 9 * k)) % VW); g.save(); g.globalAlpha = 0.07 + 0.03 * Math.sin(lt * 0.6 + k);
      for (const off of [-VW, 0]) { const r = VW * 0.45; g.save(); g.translate(dx + off + VW * 0.5, y); g.scale(1, 0.22); const gr = g.createRadialGradient(0, 0, 10, 0, 0, r); gr.addColorStop(0, "rgba(170,180,200,1)"); gr.addColorStop(1, "rgba(170,180,200,0)"); g.fillStyle = gr; g.fillRect(-r, -r, 2 * r, 2 * r); g.restore(); } g.restore(); }   // bancos de niebla que pasan
    g.restore();
    g.save(); g.globalCompositeOperation = "screen"; g.fillStyle = "rgba(46,54,72,0.30)"; g.fillRect(0, 0, W, H); g.restore();   // luz de luna: la noche se lee, nunca es negro
    // tono de la casa: frío, contraste, grano lo pone el acabado general
    g.save(); g.globalCompositeOperation = "soft-light"; g.fillStyle = "rgba(30,50,90,0.35)"; g.fillRect(0, 0, W, H); g.restore();
    const vg = g.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.3, W / 2, H / 2, Math.max(W, H) * 0.75); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(0,0,0,0.65)"); g.fillStyle = vg; g.fillRect(0, 0, W, H);
    // rótulos: lugar/hora (si se pide) y la marca RECREACIÓN siempre
    const V = H > W; g.save();
    if (p.rotulo && lt > 0.3) { g.font = U.MAQ(V ? 34 : 30); g.fillStyle = "rgba(236,230,218,0.92)"; g.shadowColor = "#000"; g.shadowBlur = 10; g.fillText(U.teclear(p.rotulo, lt, 0.3, 30), V ? 60 : 80, V ? H * 0.16 : 90); }
    for (const r of p.horas || []) if (lt >= r.a && (r.b == null || lt < r.b)) { g.font = U.SANS(V ? 74 : 64, 900); g.fillStyle = "#fff"; g.shadowColor = "#000"; g.shadowBlur = 16; g.fillText(U.teclear(r.t, lt, r.a, 20), V ? 60 : 80, V ? H * 0.16 + 100 : 170); }
    g.shadowBlur = 0; g.font = U.MAQ(V ? 26 : 22); g.fillStyle = "rgba(236,230,218,0.75)"; g.fillStyle = "#ff2a1f"; g.beginPath(); g.arc(V ? 64 : 84, H - (V ? 300 : 52), 6, 0, 7); g.fill();
    g.fillStyle = "rgba(236,230,218,0.8)"; g.fillText(LX("RECREACIÓN", "RECREATION"), V ? 80 : 100, H - (V ? 292 : 45)); g.restore();
  };
})();

// @@RECREA-FIN
// OSCURNA · motor v5 (edición «pro»: entradas rápidas, transiciones de empuje/barrido/círculo, texto cinético sincronizado, sin zooms lentos)
// Basado en el motor v2 (canvas 1920x1080 o 1080x1920).
// Película: fotos que se revelan, marco de negativo, fugas de luz, grano. Tipografía de documental:
// «Tit» (Playfair Display) para titulares y frases, «Maq» (Special Elite, máquina de escribir) para fechas y notas.
// v3: sin zoom de entrada; copias de papel; foco en la foto; documentos con lupa. Novedades v2: texto que se escribe letra a letra al ritmo de la voz, documentos con zoom a lo importante y
// marcas en rojo, mapa animado con la ruta, y datos de tiempos de corte para los efectos de sonido.
(function () {
  const BL = "#ece6da", RO = "#c3261c", GR = "#a8a397", PAPEL = "#d9d0bd";
  let C, g, W, H, IM = {}, GRANO = [], VERT = false, OFF, og, B1, B2, B3;
  const cl = (x, a, b) => Math.max(a, Math.min(b, x)), ease = x => x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x);
  const easeOut = x => 1 - Math.pow(1 - cl(x, 0, 1), 3), lerp = (a, b, u) => a + (b - a) * u;
  function rnd(s) { s = Math.sin(s * 127.1) * 43758.5453; return s - Math.floor(s); }
  function cargar(src) { return new Promise(r => { const i = new Image(); i.onload = () => r(i); i.onerror = () => { console.log("ERR img " + src); r(null); }; i.src = src; }); }
  const TIT = (t, w) => `${w || 700} ${t}px Tit`, MAQ = t => `${t}px Maq`, SANS = (t, w) => `${w || 900} ${t}px Sans`;
  const expo = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 - Math.pow(2, -10 * x);

  function cover(img, x, y, w, h, zoom, fx, fy) {
    if (!img) return null; const s = Math.max(w / img.width, h / img.height) * zoom, iw = img.width * s, ih = img.height * s;
    const dx = cl(x + w / 2 - fx * iw, x + w - iw, x), dy = cl(y + h / 2 - fy * ih, y + h - ih, y); g.drawImage(img, dx, dy, iw, ih); return [dx, dy, iw, ih];
  }
  function contain(img, cx, cy, mw, mh) { if (!img) return [0, 0]; const s = Math.min(mw / img.width, mh / img.height), w = img.width * s, h = img.height * s; g.drawImage(img, cx - w / 2, cy - h / 2, w, h); return [w, h]; }

  // ---------- texto que se escribe al ritmo de la voz ----------
  function visibles(o, lt) {   // cuántas letras de la palabra se ven: se teclea entre o.a y o.b (lo que dura decirla)
    const b = o.b != null ? o.b : o.a + Math.max(0.18, o.w.length * 0.055);
    return Math.floor(o.w.length * cl((lt - o.a) / Math.max(0.12, b - o.a), 0, 1) + 0.0001);
  }
  function renderPalabras(ps, lt, cx, cy, tam, maxw) {
    g.save(); g.font = TIT(tam); g.textBaseline = "alphabetic";
    const sp = g.measureText(" ").width, lineas = [[]]; let w = 0;
    ps.forEach(o => { const ww = g.measureText(o.w).width; if (w + ww > maxw && lineas[lineas.length - 1].length) { lineas.push([]); w = 0; } lineas[lineas.length - 1].push([o, ww]); w += ww + sp; });
    const lh = tam * 1.18, y0 = cy - (lineas.length - 1) * lh / 2 + tam * 0.33;
    let cursor = null;
    lineas.forEach((L, j) => {
      const tw = L.reduce((s, [, ww]) => s + ww + sp, -sp); let x = cx - tw / 2;
      L.forEach(([o, ww]) => {
        const n = visibles(o, lt);
        if (n > 0) {
          const t = o.w.slice(0, n); g.font = o.r ? TIT(tam, 800).replace("800", "italic 800") : TIT(tam);
          g.fillStyle = o.r ? RO : BL; g.shadowColor = "rgba(0,0,0,0.9)"; g.shadowBlur = 20; g.fillText(t, x, y0 + j * lh);
          if (n < o.w.length) cursor = [x + g.measureText(t).width + 4, y0 + j * lh];
          if (o.r && n === o.w.length) { const k = easeOut((lt - (o.b || o.a + 0.3)) / 0.35); g.shadowBlur = 0; g.fillRect(x, y0 + j * lh + tam * 0.16, ww * k, Math.max(4, tam * 0.06)); }
        }
        x += ww + sp;
      });
    });
    if (cursor && Math.floor(lt * 4) % 2 === 0) { g.shadowBlur = 0; g.fillStyle = RO; g.fillRect(cursor[0], cursor[1] - tam * 0.78, Math.max(4, tam * 0.05), tam * 0.9); }
    g.restore();
  }
  function teclear(t, lt, a, cps) { const v = Math.max(75, (cps || 22) * 3); return t.slice(0, Math.floor(cl((lt - a + 0.1) * v, 0, t.length))); }   // rápido: la letra nunca va por detrás de la voz

  // ---------- planos ----------
  function kb(p, u) { const k = p.kb || [0.5, 0.5, 1.0, 0.5, 0.5, 1.06]; return [lerp(k[0], k[3], u), lerp(k[1], k[4], u), lerp(k[2], k[5], u)]; }
  function filtroFoto(p, lt) {
    let f = p.bn ? "grayscale(1) sepia(0.28) contrast(1.15) brightness(0.92)" : "saturate(0.55) contrast(1.12) brightness(0.82)";
    const rev = p.revelar ? ease(cl((lt - 0.05) / 0.9, 0, 1)) : 1;
    if (rev < 1) f = `invert(${(1 - rev).toFixed(3)}) ` + f + ` brightness(${(0.6 + 0.4 * rev).toFixed(3)})`;
    return [f, rev];
  }
  function foto(p, lt, dur) {
    const img = IM[p.img], k0 = p.kb || [0.5, 0.5, 1.0]; let fx = k0[0], fy = k0[1], z = Math.max(1, k0[2]);
    g.fillStyle = "#070707"; g.fillRect(0, 0, W, H);
    const marco = p.marco === true; let x = 0, y = 0, w = W, h = H;
    if (marco) { const m = VERT ? 60 : 84; x = m; y = VERT ? 260 : 76; w = W - 2 * m; h = H - 2 * y; }
    const [f, rev] = filtroFoto(p, lt); let R = null;
    const LL = VERT && window.LLENO, pequena = img && Math.max(w / img.width, h / img.height) * z > 1.35;
    const vertical = (!LL || pequena) && img && (img.height > img.width * 0.92 || pequena) && !p.cubrir;
    if (vertical) {
      g.save(); g.filter = "grayscale(0.7) blur(18px) brightness(0.42)"; cover(img, x, y, w, h, 1.2, 0.5, 0.5); g.restore();
      g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); g.filter = f;
      const s = Math.min(h * 0.94 / img.height * (p.zv || 1), w * 0.92 / img.width, 1.3), iw = img.width * s, ih = img.height * s, vy = (p.zv || 1) > 1 ? (ih - h) * 0.12 : 0;
      R = [x + w / 2 - iw / 2, y + h / 2 - ih / 2 + vy, iw, ih]; g.drawImage(img, R[0], R[1], iw, ih); g.restore();
    } else if (!LL && VERT && img && img.width > img.height * 1.05 && !p.cubrir) {
      // vertical: la foto apaisada entera (recortando poco) sobre un fondo desenfocado de sí misma
      g.save(); g.filter = "grayscale(0.6) blur(22px) brightness(0.4)"; cover(img, 0, 0, W, H, 1.2, 0.5, 0.5); g.restore();
      const s = W * 1.22 * z / img.width, iw = img.width * s, ih = img.height * s, px = W / 2 - fx * iw + (0.5 - 0.5) * 0, py = H * 0.44 - fy * ih;
      const dx = cl(px, W - iw, 0), dy = py; g.save(); g.filter = f; g.drawImage(img, dx, dy, iw, ih); g.restore(); R = [dx, dy, iw, ih];
      const sh = g.createLinearGradient(0, dy - 40, 0, dy + 60); sh.addColorStop(0, "rgba(0,0,0,0.6)"); sh.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = sh; g.fillRect(0, dy - 40, W, 100);
    } else {
      if (LL && img) { const u = eio(cl(lt / Math.max(dur || 4, 0.5), 0, 1)), ap = img.width / img.height;
        if (ap > 0.6) fx = cl(fx + lerp(-0.14, 0.14, u) * (p._pan || 1), 0.2, 0.8); else fy = cl(fy + lerp(-0.08, 0.08, u), 0.15, 0.85); z = Math.max(z, 1.04); }
      g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); g.filter = f; R = cover(img, x, y, w, h, z, fx, fy); g.restore(); }
    if (img && !/carta|cifra|tarjeta|cartel|det_|puerta|licencia|mapa|sello/.test(p.img || "")) { g.save(); g.globalCompositeOperation = "soft-light"; g.fillStyle = "rgba(40,70,110,0.32)"; g.fillRect(x, y, w, h); g.restore(); }   // perfil «fotografía»: frío y contenido
    if (p.foco && R) foco(p.foco, R, lt, [0, 0, W, H]);
    if (rev < 1) { g.save(); g.globalCompositeOperation = "multiply"; g.fillStyle = `rgba(160,25,12,${(0.4 * (1 - rev)).toFixed(3)})`; g.fillRect(x, y, w, h); g.restore(); }
    if (p.destello && lt < 0.25) { g.fillStyle = `rgba(255,250,240,${(0.8 * (1 - lt / 0.25)).toFixed(3)})`; g.fillRect(x, y, w, h); }   // flash de cámara
    if (marco) negativo(x, y, w, h, p.etiqueta, lt);
    if (p.circulo) circulo(p.circulo, lt);
  }
  // zona importante de una foto: se oscurece el resto y se dibuja un círculo rojo (coordenadas en fracciones de la imagen)
  function foco(c, R, lt, clip) {
    const u = expo((lt - (c.a ?? 0.9)) / 0.35); if (u <= 0) return;
    const cx = R[0] + c.x * R[2], cy = R[1] + c.y * R[3], rx = c.rx * R[2], ry = (c.ry ?? c.rx) * R[3];
    g.save(); g.beginPath(); g.rect(clip[0], clip[1], clip[2], clip[3]); g.clip();
    g.translate(cx, cy); g.scale(1, ry / rx); const vg = g.createRadialGradient(0, 0, rx * 1.05, 0, 0, rx * 2.4); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, `rgba(0,0,0,${(0.62 * u).toFixed(3)})`);
    g.fillStyle = vg; g.fillRect(-W * 3, -H * 6, W * 6, H * 12); g.restore();
    const q = easeOut((lt - (c.a ?? 0.9) - 0.1) / 0.5); if (q > 0) boli(cx, cy, rx * 1.12, ry * 1.12, q, 3);
    if (c.t && q > 0.6) { g.save(); g.font = MAQ(40); g.fillStyle = BL; g.shadowColor = "#000"; g.shadowBlur = 14; g.fillText(teclear(c.t, lt, (c.a ?? 0.9) + 0.9, 24), c.tx ?? cx + rx * 1.2 + 30, c.ty ?? cy - ry * 1.1 - 10); g.restore(); }
  }
  // copias de papel sobre la mesa: cada foto cae y se asienta, con borde blanco, sombra y su pie escrito a máquina
  function copia(p, lt, dur) {
    const its = p.items, n = its.length, I0 = IM[its[0].img];
    g.fillStyle = "#0c0b0a"; g.fillRect(0, 0, W, H);
    if (I0) { g.save(); g.globalAlpha = 0.22; g.filter = "grayscale(1) blur(22px) brightness(0.55)"; cover(I0, 0, 0, W, H, 1.15, 0.5, 0.5); g.restore(); }
    const lay = VERT ? [[[0.5, 0.45, 0.86]], [[0.5, 0.29, 0.8], [0.5, 0.66, 0.8]], [[0.5, 0.22, 0.7], [0.5, 0.5, 0.7], [0.5, 0.78, 0.7]]]
                     : [[[0.5, 0.47, 0.6]], [[0.29, 0.47, 0.42], [0.71, 0.5, 0.42]], [[0.19, 0.48, 0.3], [0.5, 0.45, 0.3], [0.81, 0.5, 0.3]]];
    const deriva = 1;
    g.save(); g.translate(W / 2, H / 2); g.scale(deriva, deriva); g.translate(-W / 2, -H / 2);
    its.forEach((o, i) => {
      const img = IM[o.img]; if (!img) return; const t0 = o.a ?? i * 0.7, a = expo((lt - t0) / 0.38); if (a <= 0) return;
      const L = (lay[Math.min(n, 3) - 1] || lay[0])[Math.min(i, 2)], cx = W * (o.x ?? L[0]), cy = H * (o.y ?? L[1]);
      const maxw = W * (o.w ?? L[2]), maxh = H * (VERT ? (n === 1 ? 0.52 : n === 2 ? 0.33 : 0.24) : (n === 1 ? 0.7 : 0.62));
      const s = Math.min(maxw / img.width, maxh / img.height), iw = img.width * s, ih = img.height * s, bd = Math.max(14, iw * 0.035);
      const rot = (o.rot ?? (i % 2 ? 2.2 : -1.8)) * Math.PI / 180;
      g.save(); g.globalAlpha = Math.min(1, a * 1.4); g.translate(cx + (1 - a) * 160, cy + (1 - a) * 220); g.rotate(rot + (1 - a) * 0.12); const sc0 = 1 + 0.08 * (1 - a); g.scale(sc0, sc0);
      g.shadowColor = "rgba(0,0,0,0.85)"; g.shadowBlur = 40; g.shadowOffsetY = 16; g.fillStyle = "#e9e2d2"; g.fillRect(-iw / 2 - bd, -ih / 2 - bd, iw + 2 * bd, ih + 2 * bd + (o.etq ? bd * 2.2 : 0));
      g.shadowBlur = 0; g.shadowOffsetY = 0; g.filter = o.color ? "sepia(0.25) contrast(1.06) brightness(0.95)" : "grayscale(1) sepia(0.3) contrast(1.12) brightness(0.93)"; g.drawImage(img, -iw / 2, -ih / 2, iw, ih); g.filter = "none";
      if (o.foco) { const c = o.foco, u = easeOut((lt - t0 - (c.a ?? 1.0)) / 0.7); if (u > 0) { g.strokeStyle = RO; g.lineWidth = 6; g.lineCap = "round"; g.beginPath(); for (let z = 0; z <= 60 * u * 1.08; z++) { const an = -1.9 + z / 60 * Math.PI * 2; const px = -iw / 2 + c.x * iw + Math.cos(an) * c.rx * iw, py = -ih / 2 + c.y * ih + Math.sin(an) * (c.ry ?? c.rx) * ih; z ? g.lineTo(px, py) : g.moveTo(px, py); } g.stroke(); } }
      if (o.etq) { g.font = MAQ(Math.max(20, Math.min(30, iw * 0.034))); g.fillStyle = "#2a2622"; g.textAlign = "center"; g.fillText(teclear(o.etq, lt, t0 + 0.2, 48), 0, ih / 2 + bd * 1.95); }
      g.restore();
    });
    g.restore();
  }
  function negativo(x, y, w, h, etq, lt) {
    g.fillStyle = "#0b0a09"; g.fillRect(0, 0, W, y); g.fillRect(0, y + h, W, H - y - h); g.fillRect(0, y, x, h); g.fillRect(x + w, y, W - x - w, h);
    g.fillStyle = "#1e1b17"; const pw = 30, ph = 20, n = Math.floor(W / 56);
    for (let i = 0; i < n; i++) { const px = 12 + i * 56; g.fillRect(px, y - ph - 14, pw, ph); g.fillRect(px, y + h + 14, pw, ph); }
    g.strokeStyle = "rgba(236,230,218,0.08)"; g.lineWidth = 2; g.strokeRect(x, y, w, h);
    if (etq) { g.save(); g.font = MAQ(VERT ? 30 : 30); g.fillStyle = "rgba(225,160,90,0.85)"; g.fillText(teclear(etq, lt, 0.4, 26), x + 6, y + h + ph + 58); g.restore(); }
  }
  function circulo(c, lt) {
    const u = easeOut((lt - (c.a || 0.8)) / 0.8); if (u <= 0) return;
    g.save(); g.strokeStyle = RO; g.lineWidth = 7; g.lineCap = "round"; g.globalAlpha = 0.95; g.beginPath();
    const n = 60, rx = c.rx, ry = c.ry || c.rx;
    for (let i = 0; i <= n * u * 1.08; i++) { const a = -1.9 + i / n * Math.PI * 2, j = 1 + 0.05 * Math.sin(i * 0.7); const px = c.x + Math.cos(a) * rx * j, py = c.y + Math.sin(a) * ry * j; i ? g.lineTo(px, py) : g.moveTo(px, py); }
    g.stroke(); g.restore();
    if (c.t && u > 0.5) { g.save(); g.font = MAQ(40); g.fillStyle = BL; g.shadowColor = "#000"; g.shadowBlur = 14; g.fillText(teclear(c.t, lt, (c.a || 0.8) + 0.5, 24), c.tx ?? c.x + rx + 30, c.ty ?? c.y - ry - 10); g.restore(); }
  }
  function escena(p, lt, dur) {
    const k0 = p.kb || [0.5, 0.5, 1.0];
    g.save(); g.filter = "saturate(0.55) contrast(1.15) brightness(0.74)"; cover(IM[p.img], 0, 0, W, H, Math.max(1, k0[2]), k0[0], k0[1]); g.restore();
    if (p.nieve !== false) nieve(lt, p.nieve || 1);
    if (p.circulo) circulo(p.circulo, lt);
  }
  function nieve(t, k) {
    g.save(); g.fillStyle = "rgba(230,236,245,0.75)";
    for (let i = 0; i < 150 * k; i++) { const s = rnd(i + 1) * 2.4 + 0.8, x = (rnd(i * 3.1) * W + t * (18 + 30 * rnd(i * 7.3)) + Math.sin(t * 0.8 + i) * 12) % W, y = (rnd(i * 5.7) * H + t * (40 + 60 * s)) % H; g.globalAlpha = 0.25 + 0.5 * rnd(i * 9.1); g.fillRect(x, y, s, s); }
    g.restore();
  }
  // documento sobre una mesa oscura: la cámara se acerca a cada zona importante y la marca en rojo
  function doc(p, lt, dur) { return p.modo === "lupa" ? docLupa(p, lt) : docCam(p, lt, dur); }
  function docLupa(p, lt) {
    const img = IM[p.img]; g.fillStyle = "#0a0908"; g.fillRect(0, 0, W, H); if (!img) return;
    g.save(); g.filter = "blur(26px) brightness(0.26) grayscale(0.6)"; cover(img, 0, 0, W, H, 1.3, 0.5, 0.5); g.restore();
    const pasos = (p.pasos || [{ t: 0 }]).filter(x => x.marca || x.t === 0 || x.nota); let i = 0; while (i + 1 < pasos.length && lt >= pasos[i + 1].t) i++;
    const A = pasos[i], hayLupa = !!(A.marca || A.r) && i > 0, kl = hayLupa ? easeOut((lt - A.t) / 0.7) : 0;
    // la hoja: centrada; cuando sale la lupa se desplaza a un lado
    const kk = i > 0 ? 1 : 0, mov = ease(cl((lt - (pasos[1] ? pasos[1].t : 1e9)) / 0.7, 0, 1)) * kk;
    const mh = H * (VERT ? lerp(0.62, 0.42, mov) : 0.84), mw = W * (VERT ? 0.86 : lerp(0.6, 0.4, mov)), s0 = Math.min(mw / img.width, mh / img.height) * (1 + 0.02 * cl(lt / 6, 0, 1));
    const iw = img.width * s0, ih = img.height * s0, cx = VERT ? W / 2 : lerp(W / 2, W * 0.25, mov), cy = VERT ? lerp(H / 2, H * 0.3, mov) : H / 2;
    const ox = cx - iw / 2, oy = cy - ih / 2;
    g.save(); g.translate(cx, cy); g.rotate(p.rot ?? -0.012); g.translate(-cx, -cy);
    g.shadowColor = "rgba(0,0,0,0.85)"; g.shadowBlur = 50; g.shadowOffsetY = 18; g.fillStyle = "#000"; g.fillRect(ox, oy, iw, ih); g.shadowBlur = 0; g.shadowOffsetY = 0;
    const filtro = p.color ? "sepia(0.35) contrast(1.08) brightness(0.92)" : "grayscale(1) sepia(0.45) contrast(1.12) brightness(0.9)"; g.filter = filtro; g.drawImage(img, ox, oy, iw, ih); g.filter = "none";
    for (let j = 1; j <= i; j++) {
      const m = pasos[j].marca; if (!m) continue; const q = easeOut((lt - pasos[j].t - 0.15) / 0.6); if (q <= 0) continue;
      const mx = ox + m.r[0] * iw, my = oy + m.r[1] * ih, mw2 = m.r[2] * iw, mh2 = m.r[3] * ih; g.save(); g.globalAlpha = j === i ? 0.95 : 0.45; marcaR(m.tipo, mx, my, mw2, mh2, q); g.restore();
    }
    g.restore();
    if (hayLupa && kl > 0) {   // recuadro ampliado de la zona importante, unido a la hoja por dos líneas rojas
      const r = A.r || A.marca.r, sw = r[2] * img.width, sh = r[3] * img.height;
      const bw = VERT ? W * 0.88 : W * 0.48, bh = VERT ? H * 0.3 : H * 0.66, sc = Math.min(bw / sw, bh / sh), dw = sw * sc, dh = sh * sc;
      const bx = VERT ? W / 2 - dw / 2 : W * 0.73 - dw / 2, by = VERT ? H * 0.68 - dh / 2 : H / 2 - dh / 2;
      const zx = ox + r[0] * iw, zy = oy + r[1] * ih, zw = r[2] * iw, zh = r[3] * ih;
      g.save(); g.globalAlpha = kl; g.strokeStyle = "rgba(195,38,28,0.7)"; g.lineWidth = 2.5;
      g.beginPath(); if (VERT) { g.moveTo(zx, zy + zh); g.lineTo(bx, by); g.moveTo(zx + zw, zy + zh); g.lineTo(bx + dw, by); } else { g.moveTo(zx + zw, zy); g.lineTo(bx, by); g.moveTo(zx + zw, zy + zh); g.lineTo(bx, by + dh); } g.stroke();
      const s1 = 0.92 + 0.08 * kl; g.translate(bx + dw / 2, by + dh / 2); g.scale(s1, s1); g.translate(-(bx + dw / 2), -(by + dh / 2));
      g.shadowColor = "rgba(0,0,0,0.9)"; g.shadowBlur = 40; g.fillStyle = "#000"; g.fillRect(bx - 8, by - 8, dw + 16, dh + 16); g.shadowBlur = 0;
      g.filter = filtro; g.drawImage(img, r[0] * img.width, r[1] * img.height, sw, sh, bx, by, dw, dh); g.filter = "none";
      g.strokeStyle = RO; g.lineWidth = 6; g.strokeRect(bx - 8, by - 8, dw + 16, dh + 16); g.restore();
    }
    const nota = A.nota || p.nota; if (nota) { g.save(); g.font = MAQ(VERT ? 38 : 40); const tx = teclear(nota, lt, (A.nota ? A.t : 0) + 0.6, 26), x = VERT ? 60 : 90, y = VERT ? H - 160 : H - 60; g.fillStyle = "rgba(0,0,0,0.75)"; if (tx) g.fillRect(x - 16, y - 46, g.measureText(nota).width + 32, 66); g.fillStyle = BL; g.fillText(tx, x, y); g.restore(); }
  }
  function marcaR(tipo, mx, my, mw, mh, q) {
    g.strokeStyle = RO; g.fillStyle = RO; g.lineWidth = 6; g.lineCap = "round";
    if (tipo === "caja") { g.beginPath(); const per = 2 * (mw + mh), L = per * q; let d = 0; const pts = [[mx, my], [mx + mw, my], [mx + mw, my + mh], [mx, my + mh], [mx, my]]; g.moveTo(mx, my); for (let z = 1; z < pts.length && d < L; z++) { const [x0, y0] = pts[z - 1], [x1, y1] = pts[z], sl = Math.hypot(x1 - x0, y1 - y0), f = Math.min(1, (L - d) / sl); g.lineTo(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f); d += sl; } g.stroke(); }
    else if (tipo === "circ") { g.beginPath(); for (let z = 0; z <= 60 * q * 1.08; z++) { const a = -1.9 + z / 60 * Math.PI * 2; const px = mx + mw / 2 + Math.cos(a) * mw * 0.62, py = my + mh / 2 + Math.sin(a) * mh * 0.75; z ? g.lineTo(px, py) : g.moveTo(px, py); } g.stroke(); }
    else { g.globalAlpha *= 0.3; g.fillRect(mx, my, mw * q, mh); g.globalAlpha /= 0.3; g.fillRect(mx, my + mh, mw * q, 5); }
  }
  // ---------- cámara de documental ----------
  // Recorrido suave por el documento (curva de aceleración cinematográfica, escala interpolada en logaritmo),
  // profundidad de campo (todo desenfocado salvo la zona que se explica), luz de flexo, cinta adhesiva,
  // marcas a mano (rotulador rojo, subrayado de fluorescente) y etiqueta de nota unida a la zona con una línea.
  const eio = x => x <= 0 ? 0 : x >= 1 ? 1 : (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
  function vistaDoc(img, r) {   // escala y centro (en px de la imagen) para encuadrar el rectángulo r
    const full = (VERT && window.LLENO) ? Math.min(Math.max(W * 1.04 / img.width, H * 0.92 / img.height), W * 1.6 / img.width) : Math.min(W * (VERT ? 0.9 : 0.62) / img.width, H * (VERT ? 0.62 : 0.86) / img.height);
    if (!r || (r[2] >= 0.98 && r[3] >= 0.98)) return { s: full, cx: img.width / 2, cy: img.height / 2 };
    let s = (VERT && window.LLENO) ? Math.min(W * 0.95 / (r[2] * img.width), H * 0.6 / (r[3] * img.height)) : Math.min(W * 0.62 / (r[2] * img.width), H * (VERT ? 0.42 : 0.62) / (r[3] * img.height));
    s = Math.min(s, full * 3.4, 1.7); s = Math.max(s, full * 1.15);   // ni más de lo que aguanta la imagen ni un falso acercamiento
    return { s, cx: (r[0] + r[2] / 2) * img.width, cy: (r[1] + r[3] / 2) * img.height };
  }
  function docCam(p, lt, dur) {
    const img = IM[p.img]; g.fillStyle = "#0b0a09"; g.fillRect(0, 0, W, H); if (!img) return;
    // mesa: el propio documento muy desenfocado + luz cálida de flexo
    g.save(); g.filter = "blur(30px) brightness(0.22) grayscale(0.5)"; cover(img, 0, 0, W, H, 1.35, 0.5, 0.5); g.restore();
    const lamp = g.createRadialGradient(W * 0.3, H * 0.15, 40, W * 0.3, H * 0.2, W * 0.75); lamp.addColorStop(0, "rgba(255,190,120,0.16)"); lamp.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = lamp; g.fillRect(0, 0, W, H);
    const pasos = (p.pasos || [{ t: 0 }]).map(x => Object.assign({}, x, { r: x.r || (x.marca ? [x.marca.r[0] - x.marca.r[2] * 0.35, x.marca.r[1] - x.marca.r[3] * 1.2, x.marca.r[2] * 1.7, x.marca.r[3] * 3.4] : null) }));
    let i = 0; while (i + 1 < pasos.length && lt >= pasos[i + 1].t) i++;
    const A = pasos[i], V0 = vistaDoc(img, null), V1 = vistaDoc(img, A.r), k = 1, golpe = i > 0 ? 1 - cl((lt - A.t) / 0.16, 0, 1) : 0, sube = i === 0 ? (1 - expo(lt / 0.42)) * H * 0.75 : 0;
    let ls = Math.exp(lerp(Math.log(V0.s), Math.log(V1.s), k)); let cxI = lerp(V0.cx, V1.cx, k), cyI = lerp(V0.cy, V1.cy, k);
    let rI = A.r;
    if (p.linterna) {   // examen con linterna: la cámara viaja con suavidad de una zona a otra (sin saltos ni golpe)
      const Ap = pasos[Math.max(0, i - 1)], u = i > 0 ? eio(cl((lt - A.t) / 0.95, 0, 1)) : 1, Va = vistaDoc(img, Ap.r), Vb = vistaDoc(img, A.r);
      ls = Math.exp(lerp(Math.log(Va.s), Math.log(Vb.s), u)) * (1 + 0.025 * cl(lt / Math.max(dur || 8, 1), 0, 1));
      cxI = lerp(Va.cx, Vb.cx, u); cyI = lerp(Va.cy, Vb.cy, u);
      const ra = Ap.r || [0, 0, 1, 1], rb = A.r || [0, 0, 1, 1]; rI = ra.map((v, j) => lerp(v, rb[j], u));
    } else if (!A.r && pasos.length === 1) {   // un solo paso: acercamiento progresivo de lectura, de arriba abajo
      const tN = pasos.length > 1 ? pasos[1].t : (dur || 5), u = eio(cl(lt / Math.max(tN, 1), 0, 1));
      ls *= lerp(1.12, VERT ? 1.45 : 1.75, u); cyI = lerp(img.height * 0.3, img.height * 0.62, u);
    } else if (A.r) { const tN = i + 1 < pasos.length ? pasos[i + 1].t : (dur || 5); ls *= 1 + 0.07 * eio(cl((lt - A.t) / Math.max(tN - A.t, 1), 0, 1)); }
    if (VERT && window.LLENO && !A.r && pasos.length > 1) { const u = eio(cl(lt / Math.max(dur || 4, 0.5), 0, 1)) - 0.5, sx = Math.max(0, img.width * ls - W) / ls, sy = Math.max(0, img.height * ls - H) / ls; cxI += u * sx * 0.8; cyI += u * sy * 0.8; }
    const s0 = Math.min(ls, (img.width < 700 ? 1.9 : 1.1) * (window.ZMAX || 1)), rot = (p.rot ?? -0.014) + (i > 0 ? 0.008 * Math.sin(i * 2.1) : 0);
    let ox = W / 2 - cxI * s0, oy = H / 2 - cyI * s0 + sube; const iw = img.width * s0, ih = img.height * s0;
    if (VERT && window.LLENO) { if (iw >= W) ox = cl(ox, W - iw, 0); if (ih >= H) oy = cl(oy - sube, H - ih, 0) + sube; }
    const filtro = p.color ? "sepia(0.35) contrast(1.08) brightness(0.92)" : "grayscale(1) sepia(0.45) contrast(1.12) brightness(0.9)";
    const pintar = (c, blur) => { c.save(); c.translate(W / 2, H / 2); c.rotate(rot); c.translate(-W / 2, -H / 2);
      c.shadowColor = "rgba(0,0,0,0.85)"; c.shadowBlur = 60; c.shadowOffsetY = 22; c.fillStyle = "#000"; c.fillRect(ox, oy, iw, ih); c.shadowBlur = 0; c.shadowOffsetY = 0;
      c.filter = filtro + (blur > 0.2 ? ` blur(${blur.toFixed(1)}px)` : ""); c.drawImage(img, ox, oy, iw, ih); c.filter = "none";
      // cinta adhesiva en las esquinas de arriba
      c.fillStyle = "rgba(222,208,170,0.55)"; for (const [tx, ang] of [[ox + iw * 0.06, -0.5], [ox + iw * 0.94, 0.45]]) { c.save(); c.translate(tx, oy + 4); c.rotate(ang); c.fillRect(-Math.max(40, iw * 0.06), -14, Math.max(80, iw * 0.12), 28); c.restore(); }
      c.restore(); };
    // profundidad de campo: hoja desenfocada + zona importante nítida con borde suave
    const enfoque = i > 0 ? expo((lt - A.t - 0.12) / 0.35) : 0;
    pintar(g, p.linterna ? 0 : Math.max(5.5 * enfoque, 14 * golpe));
    if (!p.linterna && enfoque > 0.01 && A.r) {
      og.setTransform(1, 0, 0, 1, 0, 0); og.clearRect(0, 0, W, H); pintar(og, 0);
      const rx = ox + (A.r[0] + A.r[2] / 2) * iw, ry = oy + (A.r[1] + A.r[3] / 2) * ih, ra = Math.max(A.r[2] * iw, 60) * 0.62, rb = Math.max(A.r[3] * ih, 40) * 0.72;
      og.save(); og.globalCompositeOperation = "destination-in"; og.translate(rx, ry); og.scale(1, rb / ra);
      const gm = og.createRadialGradient(0, 0, ra * 0.75, 0, 0, ra * 1.35); gm.addColorStop(0, "rgba(0,0,0,1)"); gm.addColorStop(1, "rgba(0,0,0,0)"); og.fillStyle = gm; og.fillRect(-ra * 2, -ra * 2, ra * 4, ra * 4); og.restore();
      g.drawImage(OFF, 0, 0);
      // viñeta que dirige la mirada
      g.save(); g.translate(rx, ry); g.scale(1, rb / ra); const vg = g.createRadialGradient(0, 0, ra * 0.9, 0, 0, ra * 2.6); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, `rgba(0,0,0,${(0.55 * enfoque).toFixed(3)})`); g.fillStyle = vg; g.fillRect(-W * 2, -H * 4, W * 4, H * 8); g.restore();
    }
    if (p.linterna) {   // linterna: el papel se apaga y una luz cálida y suave revela solo la zona que se está leyendo
      const os = cl(lt / 1.2, 0, 1), m = rI, full = m[2] > 0.97 && m[3] > 0.97;
      const cx = ox + (m[0] + m[2] / 2) * iw, cy = oy + (m[1] + m[3] / 2) * ih, ra = Math.max(m[2] * iw * 0.62, 140), rb = Math.max(m[3] * ih * 0.75, 90);
      g.save(); g.translate(cx, cy); g.scale(1, rb / ra);
      const lz = g.createRadialGradient(0, 0, ra * 0.7, 0, 0, ra * 1.55); lz.addColorStop(0, "rgba(0,0,0,0)"); lz.addColorStop(1, `rgba(3,3,4,${((full ? 0.25 : 0.68) * os).toFixed(3)})`);
      g.fillStyle = lz; g.fillRect(-W * 3, -H * 8, W * 6, H * 16);
      const cal = g.createRadialGradient(0, 0, 0, 0, 0, ra); cal.addColorStop(0, `rgba(255,214,160,${(0.07 * os).toFixed(3)})`); cal.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = cal; g.fillRect(-ra, -ra, ra * 2, ra * 2);
      g.restore();
    }
    // marcas a mano (todas las alcanzadas; la actual más viva)
    g.save(); g.translate(W / 2, H / 2); g.rotate(rot); g.translate(-W / 2, -H / 2);
    for (let j = 1; j <= i; j++) {
      const m = pasos[j].marca; if (!m) continue; const q = easeOut((lt - pasos[j].t - 0.3) / 0.45); if (q <= 0) continue;
      const mx = ox + m.r[0] * iw, my = oy + m.r[1] * ih, mw = m.r[2] * iw, mh = m.r[3] * ih; g.save(); g.globalAlpha = j === i ? 0.95 : 0.4;
      if (m.tipo === "sub") rotulador(mx, my, mw, mh, q, j); else if (m.tipo === "circ") boli(mx + mw / 2, my + mh / 2, mw * 0.62, mh * 0.8, q, j); else marcaR(m.tipo, mx, my, mw, mh, q);
      g.restore();
    }
    g.restore();
    // etiqueta de nota unida a la zona
    const nota = A.nota; if (nota && i > 0 && A.r) {
      const q = expo((lt - A.t - 0.55) / 0.3); if (q > 0) {
        const tx = teclear(nota, lt, A.t + 0.6, 40); g.save(); g.font = MAQ(VERT ? 34 : 34); const tw = g.measureText(nota).width + 40, th = 58;
        const zx = ox + (A.r[0] + A.r[2]) * iw, zy = oy + (A.r[1] + A.r[3]) * ih; let bx = cl(zx + 30, 40, W - tw - 40), by = cl(zy + 40, 60, H - th - 60);
        if (VERT) { bx = cl(W / 2 - tw / 2, 30, W - tw - 30); by = cl(zy + 60, 200, H - 320); }
        g.globalAlpha = q; g.strokeStyle = RO; g.lineWidth = 3; g.beginPath(); g.moveTo(Math.min(zx, bx + tw / 2), zy - 4); g.lineTo(bx + 20, by + th / 2); g.stroke();
        g.shadowColor = "rgba(0,0,0,0.7)"; g.shadowBlur = 20; g.fillStyle = "#e6dcc6"; g.translate(bx, by); g.rotate(-0.015); g.fillRect(0, 0, tw, th); g.shadowBlur = 0;
        g.fillStyle = RO; g.fillRect(0, 0, 8, th); g.fillStyle = "#1d1a16"; g.fillText(tx, 24, th * 0.68); g.restore();
      }
    }
    if (p.nota && i === 0) { g.save(); g.font = MAQ(VERT ? 38 : 40); const tx = teclear(p.nota, lt, 0.6, 26), x = VERT ? 60 : 90, y = VERT ? H - 160 : H - 60; g.fillStyle = "rgba(0,0,0,0.75)"; if (tx) g.fillRect(x - 16, y - 46, g.measureText(p.nota).width + 32, 66); g.fillStyle = BL; g.fillText(tx, x, y); g.restore(); }
  }
  // subrayado de fluorescente rojo, con borde irregular, que se pinta de izquierda a derecha
  function rotulador(x, y, w, h, q, seed) {
    g.save(); g.globalCompositeOperation = "multiply"; g.fillStyle = "rgba(225,70,50,0.5)"; g.beginPath();
    const n = 24, L = w * q; g.moveTo(x, y + h * 0.1);
    for (let z = 0; z <= n; z++) { const xx = x + L * z / n; g.lineTo(xx, y + h * 0.05 + Math.sin(z * 1.7 + seed) * h * 0.06); }
    for (let z = n; z >= 0; z--) { const xx = x + L * z / n; g.lineTo(xx, y + h * 1.02 + Math.sin(z * 1.3 + seed * 2) * h * 0.06); }
    g.closePath(); g.fill(); g.restore();
  }
  // círculo de bolígrafo rojo: dos vueltas imperfectas
  function boli(cx, cy, rx, ry, q, seed) {
    g.save(); g.strokeStyle = RO; g.lineWidth = Math.max(4, rx * 0.025); g.lineCap = "round"; g.beginPath();
    const n = 90, tot = 1.85 * q;
    for (let z = 0; z <= n * tot; z++) { const a = -2.2 + z / n * Math.PI * 2, j = 1 + 0.06 * Math.sin(z * 0.21 + seed) + 0.03 * (z / n); const px = cx + Math.cos(a) * rx * j, py = cy + Math.sin(a) * ry * j * (1 - 0.04 * z / n); z ? g.lineTo(px, py) : g.moveTo(px, py); }
    g.stroke(); g.restore();
  }
  // mapa: costas reales (Natural Earth) en proyección polar, ruta que se dibuja y puntos que se escriben
  function proy0(lon, lat, M) { const r = (90 - lat) * M.k, a = (lon - M.lon0) * Math.PI / 180; return [r * Math.sin(a), r * Math.cos(a)]; }
  function proy(lon, lat, M) { const [x, y] = proy0(lon, lat, M), [x0, y0] = proy0(M.lon0, M.latc, M); return [M.cx + x - x0, M.cy + y - y0]; }
  function mapa(p, lt) {
    g.fillStyle = "#0b0d10"; g.fillRect(0, 0, W, H);
    const M = Object.assign({ lon0: 28, latc: 81.3, k: VERT ? 115 : 128, cx: W / 2, cy: H / 2 }, p.vista || {}), Z = 1 + 0.03 * lt;
    M.k *= Z; if (VERT) M.k *= 0.62;
    // océano con rejilla
    g.save(); g.strokeStyle = "rgba(170,180,195,0.10)"; g.lineWidth = 1.2;
    for (let lat = 74; lat <= 90; lat += 2) { g.beginPath(); for (let lon = -20; lon <= 80; lon += 2) { const [x, y] = proy(lon, lat, M); lon === -20 ? g.moveTo(x, y) : g.lineTo(x, y); } g.stroke(); }
    for (let lon = -20; lon <= 80; lon += 10) { g.beginPath(); for (let lat = 74; lat <= 90; lat += 1) { const [x, y] = proy(lon, lat, M); lat === 74 ? g.moveTo(x, y) : g.lineTo(x, y); } g.stroke(); }
    // tierra
    g.fillStyle = "#2a2723"; g.strokeStyle = "rgba(236,230,218,0.55)"; g.lineWidth = 1.6;
    for (const pol of window.COSTAS || []) { g.beginPath(); pol.forEach(([lon, lat], i) => { const [x, y] = proy(lon, lat, M); i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.closePath(); g.fill(); g.stroke(); }
    g.restore();
    // ruta
    const R = p.ruta || [], tr = p.tr || [0, 1], u = cl((lt - tr[0]) / Math.max(0.1, tr[1] - tr[0]), 0, 1);
    if (R.length > 1) {
      const pts = R.map(([lo, la]) => proy(lo, la, M)); let L = 0; const seg = []; for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); seg.push(d); L += d; }
      let q = L * ease(u), last = pts[0]; g.save(); g.strokeStyle = RO; g.lineWidth = 6; g.setLineDash(p.discontinua ? [16, 12] : []); g.beginPath(); g.moveTo(...pts[0]);
      for (let i = 1; i < pts.length && q > 0; i++) { const f = Math.min(1, q / seg[i - 1]); last = [lerp(pts[i - 1][0], pts[i][0], f), lerp(pts[i - 1][1], pts[i][1], f)]; g.lineTo(...last); q -= seg[i - 1]; }
      g.stroke(); g.setLineDash([]); g.fillStyle = RO; g.beginPath(); g.arc(last[0], last[1], 11 + 3 * Math.sin(lt * 6), 0, 7); g.fill(); g.restore();
    }
    for (const e of p.puntos || []) {
      if (lt < e.a) continue; const [x, y] = proy(e.lon, e.lat, M), k = easeOut((lt - e.a) / 0.4);
      g.save(); g.fillStyle = e.rojo ? RO : BL; g.globalAlpha = k; g.beginPath(); g.arc(x, y, 9, 0, 7); g.fill();
      g.font = MAQ(VERT ? 34 : 36); g.textAlign = e.izq ? "right" : "left"; g.fillStyle = BL; g.shadowColor = "#000"; g.shadowBlur = 10;
      g.fillText(teclear(e.t, lt, e.a + 0.15, 24), x + (e.izq ? -20 : 20), y - 14); if (e.sub) { g.font = MAQ(26); g.fillStyle = GR; g.fillText(teclear(e.sub, lt, e.a + 0.6, 30), x + (e.izq ? -20 : 20), y + 22); }
      g.restore();
    }
    if (p.titulo) { g.save(); g.font = MAQ(VERT ? 34 : 34); g.fillStyle = GR; g.fillText(teclear(p.titulo, lt, 0.2, 26), VERT ? 60 : 90, VERT ? 220 : 90); g.restore(); }
  }
  function objetos(p, lt) {
    g.fillStyle = "#050505"; g.fillRect(0, 0, W, H);
    const its = p.items, n = its.length, esp = VERT ? Math.min(W * 0.9 / Math.min(n, 2), 620) : Math.min(W * 0.84 / n, n === 1 ? 780 : n === 2 ? 640 : 520);
    its.forEach((o, i) => {
      const a = expo((lt - (o.a ?? i * 0.5)) / 0.35); if (a <= 0) return;
      let cx, cy; if (VERT) { const fila = Math.floor(i / 2), col = i % 2, cols = Math.min(n - fila * 2, 2); cx = W / 2 + (col - (cols - 1) / 2) * esp; cy = H / 2 + (fila - (Math.ceil(n / 2) - 1) / 2) * esp * 1.05; } else { cx = W / 2 + (i - (n - 1) / 2) * esp; cy = H / 2 + 10; }
      const gl = g.createRadialGradient(cx, cy, 10, cx, cy, esp * 0.6); gl.addColorStop(0, `rgba(190,120,60,${0.2 * a})`); gl.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gl; g.fillRect(cx - esp, cy - esp, esp * 2, esp * 2);
      const z = 1 + 0.06 * cl((lt - (o.a ?? i * 0.5)) / 4, 0, 1);
      g.save(); g.globalAlpha = a; g.filter = "saturate(0.7) contrast(1.1)"; contain(IM[o.img], cx, cy + (1 - a) * 30, esp * 0.82 * z, esp * 0.82 * z); g.restore();
      if (o.t) { g.save(); g.font = MAQ(32); g.fillStyle = BL; g.textAlign = "center"; g.fillText(teclear(o.t, lt, (o.a ?? i * 0.5) + 0.4, 24), cx, cy + esp * 0.52); g.restore(); }
    });
  }
  function retratos(p, lt) {
    g.fillStyle = "#070707"; g.fillRect(0, 0, W, H);
    if (p.fondo) { g.save(); g.globalAlpha = 0.25; g.filter = "grayscale(1) blur(6px)"; cover(IM[p.fondo], 0, 0, W, H, 1.1, 0.5, 0.5); g.restore(); }
    const its = p.items, n = its.length, cw = VERT ? 300 : (n === 1 ? 470 : n === 2 ? 420 : 360), ch = cw * 1.28, gap = VERT ? 40 : 70;
    its.forEach((o, i) => {
      const t0 = o.a ?? i * 0.6, a = expo((lt - t0) / 0.35); if (a <= 0) return;
      let cx = W / 2 + (i - (n - 1) / 2) * (cw + gap), cy = H / 2 - 40;
      if (VERT) { cx = W / 2 + ((i % 2) - (Math.min(n, 2) - 1) / 2) * (cw + gap); cy = H / 2 - 120 + Math.floor(i / 2) * (ch + 120) - (Math.ceil(n / 2) - 1) * (ch + 120) / 2; }
      g.save(); g.translate(cx, cy + (1 - a) * 40); g.rotate((i % 2 ? 1 : -1) * 0.025); g.globalAlpha = a;
      g.fillStyle = PAPEL; g.shadowColor = "rgba(0,0,0,0.8)"; g.shadowBlur = 30; g.fillRect(-cw / 2 - 14, -ch / 2 - 14, cw + 28, ch + 28); g.shadowBlur = 0;
      g.save(); g.beginPath(); g.rect(-cw / 2, -ch / 2, cw, ch); g.clip(); g.filter = "grayscale(1) contrast(1.15) brightness(0.9)";
      const img = IM[o.img]; if (img) { const f = o.f || [0.5, 0.3]; const s = Math.max(cw / img.width, ch / img.height) * (o.z || 1) * (1 + 0.04 * cl(lt - t0, 0, 3) / 3), iw = img.width * s, ih = img.height * s; g.drawImage(img, cl(-iw * f[0], cw / 2 - iw, -cw / 2), cl(-ih * f[1], ch / 2 - ih, -ch / 2), iw, ih); }
      g.restore();
      let fsN = 40; g.font = TIT(fsN); while (fsN > 22 && g.measureText(o.nombre || "").width > cw + gap - 16) { fsN -= 2; g.font = TIT(fsN); }   // el nombre nunca invade el retrato de al lado
      g.fillStyle = BL; g.textAlign = "center"; g.fillText(teclear(o.nombre || "", lt, t0 + 0.3, 26), 0, ch / 2 + 74);
      if (o.sub) { g.font = MAQ(26); g.fillStyle = GR; g.fillText(teclear(o.sub, lt, t0 + 0.8, 30), 0, ch / 2 + 110); }
      if (o.cruz && lt > o.cruz) { const k = easeOut((lt - o.cruz) / 0.5); g.strokeStyle = RO; g.lineWidth = 8; g.beginPath(); g.moveTo(-cw / 2, ch / 2); g.lineTo(-cw / 2 + cw * k, ch / 2 - ch * k); g.stroke(); }
      g.restore();
    });
  }
  function fecha(p, lt) {
    if (p.fondo) { g.fillStyle = "#060606"; g.fillRect(0, 0, W, H); } else fondoOscuro();   // sin foto: mesa de investigación, nunca negro
    if (p.fondo) { g.save(); g.globalAlpha = 0.35; g.filter = "grayscale(0.6) brightness(0.6) blur(2px)"; cover(IM[p.fondo], 0, 0, W, H, 1.08 + lt * 0.01, 0.5, 0.5); g.restore(); }
    const s = teclear(p.t, lt, 0.15, 14);
    g.save(); g.textAlign = "center"; g.font = MAQ(VERT ? 96 : 130); g.fillStyle = BL; g.shadowColor = "#000"; g.shadowBlur = 18; g.fillText(s, W / 2, H / 2);
    if (s.length < p.t.length && Math.floor(lt * 4) % 2 === 0) { const w = g.measureText(s).width; g.fillStyle = RO; g.fillRect(W / 2 + w / 2 + 8, H / 2 - 96, 8, 104); }
    const a0 = 0.15 + p.t.length / 14 + 0.2;
    if (p.sub && lt > a0) { g.font = MAQ(VERT ? 34 : 40); g.fillStyle = GR; g.fillText(teclear(p.sub, lt, a0, 26), W / 2, H / 2 + 86); const k = easeOut((lt - a0) / 0.6); g.fillStyle = RO; g.fillRect(W / 2 - 140 * k, H / 2 + 34, 280 * k, 6); }
    g.restore();
  }
  function texto(p, lt) {
    g.fillStyle = "#050505"; g.fillRect(0, 0, W, H);
    if (p.fondo) { g.save(); g.globalAlpha = 0.34; g.filter = "grayscale(1) sepia(0.2) blur(2px) brightness(0.8)"; cover(IM[p.fondo], 0, 0, W, H, 1.1 + lt * 0.008, 0.5, 0.5); g.restore(); }
    renderPalabras(p.palabras, lt, W / 2, H / 2, VERT ? 84 : 96, VERT ? W * 0.84 : W * 0.74);
  }
  function rotulo(o, lt) {   // titular encima de la imagen: se escribe al ritmo de la frase
    const b = o.b != null ? 1 - easeOut((lt - o.b) / 0.4) : 1; if (lt < o.a || b <= 0) return;
    const cps = o.cps || 20, t = teclear(o.t, lt, o.a, cps);
    g.save(); g.globalAlpha = b; const tam = o.tam || (VERT ? 70 : 84); g.font = TIT(tam);
    const x0 = o.x ?? (o.centro ? W / 2 : (VERT ? 70 : 130)), y = o.yf != null ? H * o.yf : (o.y ?? (VERT ? H * (window.SUBS ? 0.6 : 0.72) : H - 175));   // en los clips con subtítulos, el rótulo sube para no pisarlos
    const full = g.measureText(o.t).width; let xx = o.centro ? x0 - full / 2 : x0;
    // banda oscura detrás para que se lea sobre cualquier foto
    const gr = g.createLinearGradient(0, y - tam * 1.6, 0, y + tam); gr.addColorStop(0, "rgba(0,0,0,0)"); gr.addColorStop(1, "rgba(0,0,0,0.55)"); g.fillStyle = gr; g.fillRect(0, y - tam * 1.6, W, tam * 2.8);
    g.shadowColor = "rgba(0,0,0,0.95)"; g.shadowBlur = 22; let quedan = t.length;
    for (const w of o.t.split(" ")) {
      if (quedan <= 0) break; const v = w.slice(0, quedan), rojo = (o.rojo || []).includes(w);
      g.font = rojo ? TIT(tam, "italic 800") : TIT(tam); g.fillStyle = rojo ? RO : BL; g.fillText(v, xx, y); xx += g.measureText(w + " ").width; quedan -= w.length + 1;
    }
    g.shadowBlur = 0; if (!o.centro) { const k = easeOut((lt - o.a) / 0.5); g.fillStyle = RO; g.fillRect(x0, y + 22, 130 * k, 6); }
    if (o.sub) { const a2 = o.a + o.t.length / cps; g.font = MAQ(VERT ? 30 : 34); g.fillStyle = GR; const sw = g.measureText(o.sub).width; g.fillText(teclear(o.sub, lt, a2, 28), o.centro ? W / 2 - sw / 2 : x0, y + 72); }
    g.restore();
  }
  function marca(p, lt, dur) {
    g.fillStyle = "#040404"; g.fillRect(0, 0, W, H);
    const cx = W / 2, cy = H / 2, r = (VERT ? 150 : 170) * (1 + 0.025 * Math.sin(lt * 0.9)), a = 0.45 + 0.55 * easeOut(lt / 1.0);   // sin arranque en negro
    // sol negro que aparece: corona de luz y disco oscuro
    const cor = g.createRadialGradient(cx, cy - 60, r * 0.9, cx, cy - 60, r * 1.9); cor.addColorStop(0, `rgba(255,236,210,${0.85 * a})`); cor.addColorStop(0.25, `rgba(220,80,40,${0.35 * a})`); cor.addColorStop(1, "rgba(0,0,0,0)");
    g.fillStyle = cor; g.fillRect(0, 0, W, H); g.fillStyle = "#050506"; g.beginPath(); g.arc(cx, cy - 60, r, 0, 7); g.fill();
    const b = easeOut((lt - 0.3) / 0.7); g.save(); g.globalAlpha = b; g.textAlign = "center"; g.font = TIT(VERT ? 110 : 140, 800); g.fillStyle = BL; g.shadowColor = "#000"; g.shadowBlur = 20;
    g.fillText(p.titulo || LX("OSCURNA", "OBSCURNA"), cx, cy + r + 90); g.shadowBlur = 0; g.font = MAQ(VERT ? 38 : 34); g.fillStyle = VERT ? BL : GR; g.fillText(teclear(p.sub || LX("CASOS REALES · LO QUE NADIE EXPLICÓ", "REAL CASES · WHAT NO ONE EXPLAINED"), lt, 1.0, 30), cx, cy + r + 150); g.restore();
    
  }
  function acabado(t) {
    const ph = (t * 0.07) % 1, fuga = Math.max(0, Math.sin(ph * Math.PI * 2)) ** 6 * 0.45;
    if (fuga > 0.01) { const lx = (Math.floor(t * 0.07) % 2) ? W : 0, gr = g.createRadialGradient(lx, H * 0.4, 30, lx, H * 0.4, W * 0.55); gr.addColorStop(0, `rgba(255,120,50,${fuga})`); gr.addColorStop(0.4, `rgba(190,40,20,${fuga * 0.5})`); gr.addColorStop(1, "rgba(0,0,0,0)"); g.globalCompositeOperation = "screen"; g.fillStyle = gr; g.fillRect(0, 0, W, H); g.globalCompositeOperation = "source-over"; }
    const f = Math.floor(t * 24); g.fillStyle = "rgba(236,230,218,0.5)";
    for (let i = 0; i < 6; i++) { if (rnd(f * 13 + i) > 0.55) continue; const x = rnd(f * 7 + i * 3) * W, y = rnd(f * 11 + i * 5) * H, s = 1 + rnd(f + i) * 3; g.fillRect(x, y, s, s * (1 + rnd(i + f * 2) * 3)); }
    g.globalAlpha = 0.11; g.globalCompositeOperation = "overlay"; g.drawImage(GRANO[f % GRANO.length], 0, 0, W, H); g.globalCompositeOperation = "source-over"; g.globalAlpha = 1;
    const v = g.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.35, W / 2, H / 2, Math.max(W, H) * 0.75); v.addColorStop(0, "rgba(0,0,0,0)"); v.addColorStop(1, window.CINE ? "rgba(0,0,0,0.72)" : "rgba(0,0,0,0.6)"); g.fillStyle = v; g.fillRect(0, 0, W, H);
  }

  // ---------- texto cinético: solo las palabras clave, cada una entra en el instante en que se dice ----------
  // estilos: s pequeña (sans), m media (sans), G grande cursiva roja (serif), N número gigante, b blanca grande serif
  function kt(K, lt) {
    const esc = W / 1920 * (VERT ? 1.35 : 1), T = { s: [SANS(84 * esc, 800), 1.12], m: [SANS(132 * esc, 900), 1.0], G: [TIT(190 * esc, "italic 800"), 1.05], b: [TIT(160 * esc, 800), 1.05], N: [SANS(400 * esc, 900), 0.95] };
    const lineas = K.lineas, maxw = W * (VERT ? 0.9 : 0.82);
    const med = lineas.map(L => { let w = 0, h = 0; for (const o of L) { g.font = T[o.s][0]; const m = g.measureText(o.w); o._w = m.width; w += m.width; h = Math.max(h, parseFloat(T[o.s][0].match(/([\d.]+)px/)[1]) * T[o.s][1]); } w += (L.length - 1) * 24 * esc; return [w, h]; });
    const totalH = med.reduce((a, b) => a + b[1], 0), f = Math.min(1, maxw / Math.max(...med.map(x => x[0])));
    let y = (K.y != null ? H * K.y : H / 2) - totalH * f / 2;
    g.save(); g.textBaseline = "alphabetic";
    lineas.forEach((L, j) => {
      const [lw, lh] = med[j]; let x = K.izq ? W * 0.08 : W / 2 - lw * f / 2; y += lh * f;
      for (const o of L) {
        const e = expo((lt - o.a) / 0.28); if (e > 0) {
          g.save(); g.font = T[o.s][0]; const ww = o._w * f, base = y - lh * f * 0.18;
          g.beginPath(); g.rect(x - 20, y - lh * f * 1.05, ww + 60, lh * f * 1.25); g.clip();
          g.translate(x, base + (1 - e) * lh * f * 0.9); g.scale(f, f);
          g.fillStyle = (o.s === "G" || o.s === "N") ? RO : BL; g.shadowColor = "rgba(0,0,0,0.6)"; g.shadowBlur = 30; g.fillText(o.w, 0, 0);
          if (o.s === "G" && e > 0.6) { const u = easeOut((lt - o.a - 0.2) / 0.35); g.shadowBlur = 0; g.fillRect(0, 18 * esc, o._w * u, 7 * esc); }
          g.restore();
        }
        x += o._w * f + 24 * esc * f;
      }
    });
    g.restore();
  }
  function enBuffer(cv, fn) { const g0 = g; g = cv.getContext("2d"); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.filter = "none"; g.clearRect(0, 0, W, H); fn(); g = g0; }

  // ================= gráficos de investigación (Zodiaco, 5-12): todo dibujado por código sobre material real =================
  const ROV = "#ff2a1f";
  let MESA = null;
  function fondoOscuro() {   // mesa de investigación: fieltro carbón con textura y luz de flexo (no una pantalla negra)
    if (!MESA || MESA._w !== W) { MESA = texturaPared(W * 2, H * 2); MESA._w = W; }
    g.drawImage(MESA, 0, 0, W, H);
    const lz = g.createRadialGradient(W * 0.5, H * 0.42, Math.min(W, H) * 0.1, W * 0.5, H * 0.5, Math.max(W, H) * 0.7);
    lz.addColorStop(0, "rgba(255,226,190,0.07)"); lz.addColorStop(1, "rgba(0,0,0,0.45)"); g.fillStyle = lz; g.fillRect(0, 0, W, H);
    return; g.save(); g.strokeStyle = "rgba(200,205,215,0.05)"; g.lineWidth = 1; const st = VERT ? 54 : 60; for (let x = 0; x < W; x += st) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, H); g.stroke(); } for (let y = 0; y < H; y += st) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); } g.restore(); }
  // mapa real (imagen) oscurecido, con pines y rutas trazadas: coordenadas en fracción de la imagen
  function mapa2(p, lt, dur) {
    const img = IM[p.img]; fondoOscuro(); if (!img) return;
    const v = p.vista || [0.5, 0.5, 1.0], v2 = p.vista2 || v, u = eio(cl(lt / Math.max(1, dur), 0, 1));
    const cx = lerp(v[0], v2[0], u), cy = lerp(v[1], v2[1], u), z = lerp(v[2], v2[2], u);
    const s = Math.max(W / img.width, H / img.height) * z * (VERT ? 1.0 : 1.0), iw = img.width * s, ih = img.height * s;
    const ox = W / 2 - cx * iw, oy = H / 2 - cy * ih, P = (x, y) => [ox + x * iw, oy + y * ih];
    g.save(); g.filter = "grayscale(1) sepia(0.35) contrast(1.25) brightness(0.42)"; g.drawImage(img, ox, oy, iw, ih); g.restore();
    const vg = g.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.2, W / 2, H / 2, Math.max(W, H) * 0.7); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(0,0,0,0.65)"); g.fillStyle = vg; g.fillRect(0, 0, W, H);
    for (const r of p.rutas || []) {
      const k = eio(cl((lt - r.a) / (r.d || 1.2), 0, 1)); if (k <= 0) continue; const [x0, y0] = P(...r.de), [x1, y1] = P(...r.a2);
      g.save(); g.strokeStyle = ROV; g.lineWidth = VERT ? 6 : 5; g.setLineDash([18, 12]); g.beginPath(); g.moveTo(x0, y0); g.lineTo(lerp(x0, x1, k), lerp(y0, y1, k)); g.stroke(); g.setLineDash([]);
      if (r.t && k > 0.6) { g.font = MAQ(VERT ? 38 : 34); g.fillStyle = BL; g.shadowColor = "#000"; g.shadowBlur = 12; g.textAlign = "center"; g.fillText(teclear(r.t, lt, r.a + 0.6 * (r.d || 1.2), 30), (x0 + x1) / 2, (y0 + y1) / 2 - 18); }
      g.restore();
    }
    for (const e of p.puntos || []) {
      if (lt < e.a) continue; const [x, y] = P(e.x, e.y), k = easeOut((lt - e.a) / 0.35), pul = 1 + 0.25 * Math.max(0, Math.sin((lt - e.a) * 5)) * (lt - e.a < 1.6 ? 1 : 0);
      g.save(); g.globalAlpha = k; g.strokeStyle = ROV; g.lineWidth = 3; g.beginPath(); g.arc(x, y, 26 * pul, 0, 7); g.stroke();
      g.fillStyle = ROV; g.shadowColor = ROV; g.shadowBlur = 18; g.beginPath(); g.arc(x, y, 10, 0, 7); g.fill(); g.shadowBlur = 0;
      const izq = e.izq, fs = VERT ? 44 : 40; g.font = SANS(fs, 900); g.textAlign = izq ? "right" : "left"; g.fillStyle = BL; g.shadowColor = "#000"; g.shadowBlur = 14;
      g.fillText(teclear(e.t.toUpperCase(), lt, e.a + 0.1, 30), x + (izq ? -40 : 40), y - 4);
      if (e.sub) { g.font = MAQ(VERT ? 32 : 30); g.fillStyle = "#ffcfc8"; g.fillText(teclear(e.sub, lt, e.a + 0.45, 30), x + (izq ? -40 : 40), y + fs * 0.85); }
      g.restore();
    }
    if (p.titulo) { g.save(); g.font = MAQ(VERT ? 34 : 32); g.fillStyle = GR; g.fillText(teclear(p.titulo, lt, 0.1, 30), VERT ? 60 : 80, VERT ? 210 : 80); g.fillStyle = ROV; g.fillRect(VERT ? 60 : 80, VERT ? 226 : 94, 90 * easeOut(lt / 0.6), 4); g.restore(); }
  }
  // ficha de expediente: foto real a la izquierda, datos que aparecen al decirse
  function ficha(p, lt, dur) {
    fondoOscuro(); const LL = VERT && window.LLENO, img = IM[p.img], nL = (p.lineas || []).length, cw = LL ? W * 0.92 : VERT ? W * 0.86 : W * 0.74, chMax = LL ? H * 0.8 : VERT ? H * 0.62 : H * 0.7, chTxt = 200 + (p.nombre ? 100 : 0) + nL * 70 + 40 + (img && VERT ? chMax * 0.45 : 0), ch = img && !VERT ? chMax : Math.min(chMax, Math.max(chTxt, H * 0.46)), x0 = (W - cw) / 2, y0 = (H - ch) / 2 + (VERT ? 40 : 0);
    const k = easeOut(lt / 0.45); g.save(); g.globalAlpha = k; g.shadowColor = "rgba(0,0,0,0.9)"; g.shadowBlur = 50; g.fillStyle = "#16171a"; g.fillRect(x0, y0, cw, ch); g.shadowBlur = 0;
    g.strokeStyle = "rgba(236,230,218,0.25)"; g.lineWidth = 2; g.strokeRect(x0 + 14, y0 + 14, cw - 28, ch - 28);
    g.font = MAQ(VERT ? 30 : 28); g.fillStyle = GR; g.fillText(p.cab || LX("EXPEDIENTE · CASO ZODIACO", "CASE FILE · ZODIAC"), x0 + 40, y0 + 62); g.fillStyle = ROV; g.fillRect(x0 + 40, y0 + 76, 120, 4);
    let tx = x0 + 40, ty = y0 + 130;
    if (img) { const fh = VERT ? ch * 0.42 : ch - 190, fw = Math.min(fh * img.width / img.height, VERT ? cw - 80 : cw * 0.38), fh2 = fw * img.height / img.width;
      g.save(); g.filter = "grayscale(1) contrast(1.15) brightness(0.95)"; g.drawImage(img, x0 + 40, y0 + 110, fw, Math.min(fh2, fh)); g.restore(); g.strokeStyle = "rgba(236,230,218,0.5)"; g.strokeRect(x0 + 40, y0 + 110, fw, Math.min(fh2, fh));
      if (VERT) { ty = y0 + 140 + Math.min(fh2, fh); } else { tx = x0 + 80 + fw; } }
    if (p.nombre) { let fs = LL ? 76 : VERT ? 58 : 66; g.font = SANS(fs, 900); while (fs > 34 && g.measureText(p.nombre.toUpperCase()).width > x0 + cw - 40 - tx) { fs -= 2; g.font = SANS(fs, 900); } g.fillStyle = BL; g.fillText(teclear(p.nombre.toUpperCase(), lt, 0.25, 34), tx, ty + 20); ty += VERT ? 90 : 100; }
    const LH = LL ? 70 : VERT ? 62 : 64;
    for (const L of p.lineas || []) { g.font = MAQ(LL ? 46 : 36); let fs2 = LL ? 46 : 36; while (fs2 > 28 && g.measureText(L.t).width > x0 + cw - 40 - tx) { fs2 -= 2; g.font = MAQ(fs2); }
      if (lt < L.a) { ty += LH; continue; } g.fillStyle = L.rojo ? "#ff6a5f" : "#d9d2c2"; const t = teclear(L.t, lt, L.a, 40); g.fillText(t, tx, ty);
      if (L.rojo) { const q = easeOut((lt - L.a - 0.3) / 0.5); g.fillStyle = ROV; g.fillRect(tx, ty + 12, g.measureText(L.t).width * q, 4); }
      ty += LH; }
    if (p.sello && lt > p.sello.a) { const q = easeOut((lt - p.sello.a) / 0.3); g.save(); g.translate(x0 + cw - (VERT ? 200 : 260), y0 + ch - 110); g.rotate(-0.12); g.scale(1.4 - 0.4 * q, 1.4 - 0.4 * q); g.globalAlpha = q * 0.9; g.strokeStyle = ROV; g.lineWidth = 6; g.font = SANS(VERT ? 44 : 46, 900); const sw = g.measureText(p.sello.t).width + 40; g.strokeRect(-sw / 2, -42, sw, 70); g.fillStyle = ROV; g.textAlign = "center"; g.fillText(p.sello.t, 0, 12); g.restore(); }
    g.restore();
  }
  // línea de tiempo: fechas que se encienden al decirse
  function crono(p, lt, dur) {
    if (VERT && window.LLENO) return cronoV(p, lt, dur);
    fondoOscuro(); const it = p.hitos || [], n = it.length, y = VERT ? H * 0.5 : H * 0.55, x0 = VERT ? 90 : 160, x1 = W - x0;
    if (p.titulo) { g.font = MAQ(VERT ? 34 : 32); g.fillStyle = GR; g.fillText(teclear(p.titulo, lt, 0.1, 30), x0, VERT ? 260 : 150); }
    const k = eio(cl(lt / 0.7, 0, 1)); g.strokeStyle = "rgba(236,230,218,0.5)"; g.lineWidth = 3; g.beginPath(); g.moveTo(x0, y); g.lineTo(lerp(x0, x1, k), y); g.stroke();
    it.forEach((e, i) => { const x = n > 1 ? lerp(x0 + 40, x1 - 40, i / (n - 1)) : W / 2, on = lt >= e.a, q = on ? easeOut((lt - e.a) / 0.35) : 0, act = on && (i === n - 1 || lt < it[i + 1].a);
      g.save(); g.fillStyle = on ? ROV : "rgba(236,230,218,0.35)"; g.beginPath(); g.arc(x, y, on ? 12 + 6 * q : 9, 0, 7); g.fill();
      if (on) { g.globalAlpha = q; g.textAlign = "center"; g.font = SANS(VERT ? 46 : (act ? 66 : 52), 900); g.fillStyle = act ? BL : "#bdb6a8"; const up = i % 2 === 0 || VERT; g.fillText(e.fecha, x, up ? y - 44 : y + 76);
        if (e.t) { g.font = MAQ(VERT ? 28 : 32); g.fillStyle = act ? "#ffcfc8" : GR; const lines = e.t.split("|"); lines.forEach((l, j) => g.fillText(l, x, (up ? y + 60 : y + 120) + j * 34)); } }
      g.restore(); });
  }
  function cronoV(p, lt, dur) {
    fondoOscuro(); const it = p.hitos || [], n = it.length, x = W * 0.14, ya = H * 0.2, yb = H * 0.86;
    if (p.titulo) { g.font = MAQ(44); g.fillStyle = GR; g.fillText(teclear(p.titulo, lt, 0.1, 30), x - 40, H * 0.15); }
    const k = eio(cl(lt / 0.7, 0, 1)); g.strokeStyle = "rgba(236,230,218,0.5)"; g.lineWidth = 4; g.beginPath(); g.moveTo(x, ya); g.lineTo(x, lerp(ya, yb, k)); g.stroke();
    it.forEach((e, i) => { const y = n > 1 ? lerp(ya + 50, yb - 120, i / (n - 1)) : (ya + yb) / 2, on = lt >= e.a, q = on ? easeOut((lt - e.a) / 0.35) : 0, act = on && (i === n - 1 || lt < it[i + 1].a);
      g.save(); g.fillStyle = on ? ROV : "rgba(236,230,218,0.35)"; g.beginPath(); g.arc(x, y, on ? 16 + 8 * q : 12, 0, 7); g.fill();
      if (on) { g.globalAlpha = q; g.font = SANS(act ? 78 : 64, 900); g.fillStyle = act ? BL : "#bdb6a8"; g.fillText(e.fecha, x + 60, y + 24);
        if (e.t) { g.font = MAQ(40); g.fillStyle = act ? "#ffcfc8" : GR; e.t.split("|").forEach((l, j) => g.fillText(l, x + 62, y + 80 + j * 48)); } }
      g.restore(); });
  }

  // ---------- PIZARRA DE INVESTIGACIÓN (Oscurna) ----------
  // Pared física (fieltro carbón), copias con borde y chincheta, notas mecanografiadas, hilos con caída real y sombra.
  // Hilo: "doc" = relación documentada (rojo continuo) · "hip" = hipótesis (rojo discontinuo, rotulado) · "abierta" = sin resolver (gris punteado).
  // Cámara: poses {t, x, y, vw} en coordenadas de pared; viaja con curva suave y llega exactamente sobre el elemento citado.
  let PARED = null;
  const ESTILO_HILO = { doc: { c: "#b3160d", d: [], w: 5, t: LX("DOCUMENTADO", "DOCUMENTED") }, ind: { c: "rgba(226,96,60,0.95)", d: [10, 9], w: 4, t: LX("INDICIO", "LEAD") },
    hip: { c: "rgba(214,70,55,0.9)", d: [22, 16], w: 4, t: LX("HIPÓTESIS", "HYPOTHESIS") }, abierta: { c: "rgba(170,170,175,0.85)", d: [4, 14], w: 4, t: LX("SIN RESOLVER", "UNRESOLVED") },
    contra: { c: "rgba(150,158,170,0.95)", d: [], w: 4, t: LX("NO COINCIDE", "DOES NOT MATCH") } };
  // ARCHIVO: hilo fino de algodón encerado (burdeos apagado / carbón), sin brillo decorativo
  const HILO_ARCH = { doc: { c: "#5a1c17", d: [], w: 2.4, t: LX("DOCUMENTADO", "DOCUMENTED") }, ind: { c: "#6b4a38", d: [9, 7], w: 2.2, t: LX("INDICIO", "LEAD") },
    hip: { c: "#5a1c17", d: [16, 11], w: 2.2, t: LX("HIPÓTESIS", "HYPOTHESIS") }, abierta: { c: "rgba(38,38,40,0.9)", d: [2, 8], w: 2.4, t: LX("SIN RESOLVER", "UNRESOLVED") }, contra: { c: "#2e3238", d: [], w: 2.4, t: LX("NO COINCIDE", "DOES NOT MATCH") } };
  // tres direcciones de arte para la pared (window.ARCHIVO): A archivo histórico · B sala de investigación · C expediente editorial
  const VAR = () => window.ARCHIVO === "B" ? "B" : window.ARCHIVO === "C" ? "C" : "A";
  const HILO_B = { doc: { c: "#9a6a48", d: [], w: 1.9, t: LX("DOCUMENTADO", "DOCUMENTED") }, ind: { c: "#7d6250", d: [8, 6], w: 1.8, t: LX("INDICIO", "LEAD") }, hip: { c: "#9a6a48", d: [14, 10], w: 1.8, t: LX("HIPÓTESIS", "HYPOTHESIS") },
    abierta: { c: "rgba(150,150,150,0.75)", d: [2, 7], w: 1.9, t: LX("SIN RESOLVER", "UNRESOLVED") }, contra: { c: "#6c7480", d: [], w: 1.9, t: LX("NO COINCIDE", "DOES NOT MATCH") } };
  const HILO_C = { doc: { c: "rgba(28,27,25,0.85)", d: [], w: 1.7, t: LX("DOCUMENTADO", "DOCUMENTED") }, ind: { c: "rgba(28,27,25,0.7)", d: [7, 5], w: 1.6, t: LX("INDICIO", "LEAD") }, hip: { c: "rgba(120,30,22,0.85)", d: [12, 8], w: 1.6, t: LX("HIPÓTESIS", "HYPOTHESIS") },
    abierta: { c: "rgba(28,27,25,0.55)", d: [2, 6], w: 1.7, t: LX("SIN RESOLVER", "UNRESOLVED") }, contra: { c: "rgba(40,50,70,0.8)", d: [], w: 1.7, t: LX("NO COINCIDE", "DOES NOT MATCH") } };
  const EH = k => { const M = !window.ARCHIVO ? ESTILO_HILO : VAR() === "B" ? HILO_B : VAR() === "C" ? HILO_C : HILO_ARCH; const o = M[k] || M.doc; return window.LANG === "en" ? Object.assign({}, o, { t: ({ "DOCUMENTADO": "DOCUMENTED", "INDICIO": "LEAD", "HIPÓTESIS": "HYPOTHESIS", "SIN RESOLVER": "UNRESOLVED", "NO COINCIDE": "DOES NOT MATCH" })[o.t] || o.t }) : o; };
  function chinArch(x, y, r, sem) {   // chincheta de latón, de acero o de cabeza negra (cada pieza la suya)
    if (VAR() === "C") { g.fillStyle = "rgba(0,0,0,0.3)"; g.beginPath(); g.arc(x + 1.5, y + 2, r * 0.55, 0, 7); g.fill(); g.fillStyle = "#1b1a18"; g.beginPath(); g.arc(x, y, r * 0.5, 0, 7); g.fill(); return; }   // expediente: punto de referencia mate
    const h = VAR() === "B" ? 0.9 : hsh(sem), c0 = h < 0.5 ? "#e6d39a" : h < 0.8 ? "#d4d6d8" : "#5a5650", c1 = h < 0.5 ? "#5c4418" : h < 0.8 ? "#3c3f44" : "#0e0d0c";
    g.fillStyle = "rgba(0,0,0,0.45)"; g.beginPath(); g.ellipse(x + r * 0.55, y + r * 0.8, r * 1.05, r * 0.8, 0.5, 0, 7); g.fill();
    const pg = g.createRadialGradient(x - r * 0.35, y - r * 0.4, r * 0.1, x, y, r); pg.addColorStop(0, c0); pg.addColorStop(1, c1); g.fillStyle = pg; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill();
    g.fillStyle = "rgba(255,255,255,0.35)"; g.beginPath(); g.arc(x - r * 0.35, y - r * 0.4, r * 0.22, 0, 7); g.fill(); }
  function texturaPared(WW, WH) {
    const c = document.createElement("canvas"); c.width = WW / 2; c.height = WH / 2; const q = c.getContext("2d");
    q.fillStyle = "#17171a"; q.fillRect(0, 0, c.width, c.height);
    const d = q.getImageData(0, 0, c.width, c.height);
    for (let i = 0; i < d.data.length; i += 4) { const n = (Math.random() - 0.5) * 16; d.data[i] += n; d.data[i + 1] += n; d.data[i + 2] += n + 1; }
    q.putImageData(d, 0, 0);
    for (let k = 0; k < 260; k++) { q.fillStyle = `rgba(0,0,0,${0.05 + Math.random() * 0.06})`; q.fillRect(Math.random() * c.width, Math.random() * c.height, 2 + Math.random() * 40, 1); }
    const lz = q.createRadialGradient(c.width * 0.45, c.height * 0.25, 40, c.width * 0.5, c.height * 0.5, c.width * 0.75);
    lz.addColorStop(0, "rgba(255,225,190,0.09)"); lz.addColorStop(1, "rgba(0,0,0,0.35)"); q.fillStyle = lz; q.fillRect(0, 0, c.width, c.height);
    return c;
  }
  // ---- PARED2 (Diátlov en adelante): corcho oscuro, papel con fibra, manchas y pliegues, cinta, tinta de máquina irregular,
  //      rotulador a mano, hilos que pasan POR DETRÁS de las piezas (nunca tapan texto ni caras), foco con desenfoque y cámara viva ----
  let CORCHO = null, FIBRA = null;
  const hsh = s => { let h = 2166136261; for (const c of String(s)) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return (h >>> 0) / 4294967295; };
  function texturaCorcho(w, h) {
    const c = document.createElement("canvas"); c.width = w; c.height = h; const q = c.getContext("2d");
    const AR = !!window.ARCHIVO; q.fillStyle = AR ? "#2b251e" : "#2a2119"; q.fillRect(0, 0, w, h);
    for (let k = 0; k < 26000; k++) { const x = Math.random() * w, y = Math.random() * h, r = 0.6 + Math.random() * 2.4, l = Math.random();
      q.fillStyle = l < 0.5 ? `rgba(12,8,5,${0.25 + Math.random() * 0.35})` : (AR ? `rgba(${118 + Math.random() * 40},${100 + Math.random() * 30},${78 + Math.random() * 24},${0.06 + Math.random() * 0.14})` : `rgba(${120 + Math.random() * 60},${90 + Math.random() * 40},${60 + Math.random() * 30},${0.08 + Math.random() * 0.18})`);
      q.beginPath(); q.ellipse(x, y, r, r * (0.5 + Math.random() * 0.6), Math.random() * 3, 0, 7); q.fill(); }
    for (let k = 0; k < 40; k++) { const x = Math.random() * w, y = Math.random() * h, r = 80 + Math.random() * 260, al = 0.08 + Math.random() * 0.1;   // manchas que se repiten en los bordes (la textura enlaza sin costuras)
      for (const dx of [-w, 0, w]) for (const dy of [-h, 0, h]) { const gr = q.createRadialGradient(x + dx, y + dy, 0, x + dx, y + dy, r); gr.addColorStop(0, `rgba(0,0,0,${al})`); gr.addColorStop(1, "rgba(0,0,0,0)"); q.fillStyle = gr; q.fillRect(x + dx - r, y + dy - r, 2 * r, 2 * r); } }
    for (let k = 0; k < 120; k++) { const x = Math.random() * w, y = Math.random() * h; q.fillStyle = "rgba(0,0,0,0.55)"; q.beginPath(); q.arc(x, y, 1.6, 0, 7); q.fill(); }   // agujeros de chinchetas antiguas
    return c;
  }
  function texturaTela(w, h) {   // B: tela de archivo oscura (sarga) sobre tablero
    const c = document.createElement("canvas"); c.width = w; c.height = h; const q = c.getContext("2d"); q.fillStyle = "#17181b"; q.fillRect(0, 0, w, h);
    const d = q.getImageData(0, 0, w, h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = (y * w + x) * 4, tw = ((x + y) % 6 < 3 ? 5 : -4) + ((x - y + 600) % 9 < 2 ? 3 : 0), n = (Math.random() - 0.5) * 10 + tw; d.data[i] += n; d.data[i + 1] += n; d.data[i + 2] += n + 1; } q.putImageData(d, 0, 0);
    for (let k = 0; k < 30; k++) { const x = Math.random() * w, y = Math.random() * h, r = 120 + Math.random() * 300; for (const dx of [-w, 0, w]) for (const dy of [-h, 0, h]) { const gr = q.createRadialGradient(x + dx, y + dy, 0, x + dx, y + dy, r); gr.addColorStop(0, `rgba(0,0,0,${0.06 + Math.random() * 0.08})`); gr.addColorStop(1, "rgba(0,0,0,0)"); q.fillStyle = gr; q.fillRect(x + dx - r, y + dy - r, 2 * r, 2 * r); } }
    return c;
  }
  function texturaLino(w, h) {   // C: tablero forrado de lino gris cálido, mate
    const c = document.createElement("canvas"); c.width = w; c.height = h; const q = c.getContext("2d"); q.fillStyle = "#6f6a61"; q.fillRect(0, 0, w, h);
    const d = q.getImageData(0, 0, w, h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = (y * w + x) * 4, n = (Math.random() - 0.5) * 9 + (x % 3 === 0 ? -3 : 0) + (y % 3 === 0 ? -3 : 0); d.data[i] += n; d.data[i + 1] += n; d.data[i + 2] += n; } q.putImageData(d, 0, 0);
    for (let k = 0; k < 24; k++) { const x = Math.random() * w, y = Math.random() * h, r = 160 + Math.random() * 320; for (const dx of [-w, 0, w]) for (const dy of [-h, 0, h]) { const gr = q.createRadialGradient(x + dx, y + dy, 0, x + dx, y + dy, r); gr.addColorStop(0, `rgba(40,30,20,${0.03 + Math.random() * 0.04})`); gr.addColorStop(1, "rgba(0,0,0,0)"); q.fillStyle = gr; q.fillRect(x + dx - r, y + dy - r, 2 * r, 2 * r); } }
    return c;
  }
  function texturaFibra() {
    const c = document.createElement("canvas"); c.width = c.height = 512; const q = c.getContext("2d"); q.fillStyle = "#fff"; q.fillRect(0, 0, 512, 512);
    const d = q.getImageData(0, 0, 512, 512); for (let i = 0; i < d.data.length; i += 4) { const n = 235 + Math.random() * 20; d.data[i] = d.data[i + 1] = d.data[i + 2] = n; } q.putImageData(d, 0, 0);
    q.strokeStyle = "rgba(120,100,70,0.10)"; for (let k = 0; k < 500; k++) { const x = Math.random() * 512, y = Math.random() * 512, a = Math.random() * 3; q.lineWidth = 0.6; q.beginPath(); q.moveTo(x, y); q.lineTo(x + Math.cos(a) * 14, y + Math.sin(a) * 14); q.stroke(); }
    return c;
  }
  function papel(o, x, y, w, h) {   // fibra, amarilleo en los bordes, pliegue, mancha de café y esquina doblada (según la pieza, siempre la misma)
    if (!FIBRA) FIBRA = texturaFibra(); const r = hsh(o.id);
    g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); g.globalCompositeOperation = "multiply"; g.fillStyle = g.createPattern(FIBRA, "repeat"); g.fillRect(x, y, w, h);
    const am = g.createRadialGradient(x + w / 2, y + h / 2, Math.min(w, h) * 0.3, x + w / 2, y + h / 2, Math.max(w, h) * 0.75); am.addColorStop(0, "rgba(255,255,255,0)"); am.addColorStop(1, "rgba(150,120,70,0.35)"); g.fillStyle = am; g.fillRect(x, y, w, h);
    if (r > 0.35) { const px = x + w * (0.2 + 0.6 * hsh(o.id + "p")); const lg = g.createLinearGradient(px - 6, 0, px + 6, 0); lg.addColorStop(0, "rgba(0,0,0,0)"); lg.addColorStop(0.5, "rgba(0,0,0,0.10)"); lg.addColorStop(0.55, "rgba(255,255,255,0.25)"); lg.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = lg; g.fillRect(px - 6, y, 12, h); }
    if (r > (window.ARCHIVO ? 0.94 : 0.8)) { const cx = x + w * (0.8 + 0.12 * hsh(o.id + "c")), cy = y + h * (0.86 + 0.1 * hsh(o.id + "d")), rr = Math.min(w, h) * 0.14; g.globalCompositeOperation = "multiply";
      g.strokeStyle = window.ARCHIVO ? "rgba(120,80,40,0.11)" : "rgba(120,80,40,0.22)"; g.lineWidth = rr * 0.12; g.beginPath(); g.arc(cx, cy, rr, 0.3, 5.9); g.stroke(); g.lineWidth = rr * 0.04; g.beginPath(); g.arc(cx + 3, cy - 2, rr * 0.93, 0, 6.28); g.stroke(); }
    g.restore();
    if (r < 0.25) { const e = Math.min(w, h) * 0.12; g.save(); g.fillStyle = "rgba(0,0,0,0.35)"; g.beginPath(); g.moveTo(x + w, y + h - e); g.lineTo(x + w - e, y + h); g.lineTo(x + w, y + h); g.fill();
      g.fillStyle = "#cfc4a8"; g.beginPath(); g.moveTo(x + w, y + h - e); g.lineTo(x + w - e, y + h); g.lineTo(x + w - e * 0.95, y + h - e * 0.95); g.fill(); g.restore(); }
  }
  function maq(t, x, y, semilla) {   // máquina de escribir: cada tipo con su presión de tinta y su pequeño desnivel
    if (!window.PARED2) { g.fillText(t, x, y); return; } let xx = x; const a0 = g.globalAlpha;
    for (let i = 0; i < t.length; i++) { const ch = t[i], r = hsh(semilla + i); g.globalAlpha = a0 * (0.72 + 0.28 * r); g.fillText(ch, xx, y + (r - 0.5) * 1.4); xx += g.measureText(ch).width; }
    g.globalAlpha = a0;
  }
  function rotulador(x0, y0, x1, y1, q, semilla, col) {   // subrayado de rotulador rojo, a mano
    if (q <= 0) return; g.save(); g.strokeStyle = col || (window.ARCHIVO ? "rgba(52,50,47,0.62)" : "rgba(196,22,12,0.85)"); g.lineWidth = window.ARCHIVO ? 2.2 : 5; g.lineCap = "round"; g.beginPath();
    const n = 18; for (let i = 0; i <= n * q; i++) { const u = i / n, x = x0 + (x1 - x0) * u, y = y0 + (y1 - y0) * u + Math.sin(u * 7 + hsh(semilla) * 6) * 2.2 + (u - 0.5) * 3; i ? g.lineTo(x, y) : g.moveTo(x, y); }
    g.stroke(); g.restore();
  }
  function cinta(x, y, ang, semilla) { g.save(); g.translate(x, y); g.rotate(ang); g.fillStyle = window.ARCHIVO ? "rgba(200,182,132,0.5)" : "rgba(222,214,188,0.78)"; g.fillRect(-46, -14, 92, 28);
    g.fillStyle = "rgba(255,255,255,0.18)"; for (let i = -44; i < 46; i += 5) g.fillRect(i, -14, 1.5, 28); g.restore(); }
  function poseCam(K, lt) {
    let i = 0; while (i + 1 < K.length && lt >= K[i + 1].t) i++;
    const A = K[i], B = K[Math.max(0, i - 1)], m = A.m || 1.8, u = i === 0 ? 1 : eio(cl((lt - A.t) / m, 0, 1));
    const vw = Math.exp(lerp(Math.log(B.vw), Math.log(A.vw), u));
    // deriva mínima mientras la cámara reposa (nunca queda congelada)
    const rep = cl((lt - A.t - m) / 6, 0, 1), dz = 1 - 0.035 * rep;
    return { x: lerp(B.x, A.x, u), y: lerp(B.y, A.y, u), vw: vw * dz, foco: u > 0.6 ? A.id : B.id };
  }
  function rectPieza(o) { const img = IM[o.img]; const w = o.w, h = img ? w * img.height / img.width : (o.h || w * 0.62); return [o.x - w / 2, o.y - h / 2, w, h]; }
  function puntoHilo(o, otro) { const r = rectPieza(o); return otro && otro.y > o.y + r[3] * 0.6 ? [o.x, r[1] + r[3] + 4] : [o.x, r[1] + 14]; }   // sale por abajo si el destino está debajo
  // en vertical la pared se traspone: lo que iba de izquierda a derecha se recorre de arriba abajo (cámara incluida)
  function trasponer(p) {
    if (p._T) return p._T; const T = JSON.parse(JSON.stringify(p));
    T.ancho = p.alto || 1800; T.alto = p.ancho || 3200;
    for (const o of T.piezas) { const x = o.x; o.x = o.y; o.y = x; }
    for (const c of T.cam) { const x = c.x; c.x = c.y; c.y = x; c.vw = c.vw * 0.5625 * 1.08; }
    return (p._T = T);
  }
  function megaPlano(p0) {   // la pared única del episodio vista desde este plano: tiempos absolutos -> relativos al plano
    if (p0._M) return p0._M; const M = window.MEGA, t0 = p0.t0g ?? p0.t0;
    return (p0._M = Object.assign({}, p0, { ancho: M.ancho, alto: M.alto,
      piezas: M.piezas.map(o => Object.assign({}, o, { a: (o.a || 0) - t0, lin: o.lin && o.lin.map(l => Object.assign({}, l, { a: l.a - t0 })), marcas: o.marcas && o.marcas.map(m => Object.assign({}, m, { t: m.t - t0 })) })),
      hilos: M.hilos.map(L => Object.assign({}, L, { t: L.t - t0 })) }));
  }
  let TESELA = null;
  function pizarra(p00, lt, dur) {
    const p0 = p00.mega ? megaPlano(p00) : p00;
    const p = VERT ? trasponer(p0) : p0;
    const WW = p.ancho || 3200, WH = p.alto || 1800, GRANDE = WW > 4000 || WH > 4000;
    if (!GRANDE && (!PARED || PARED._w !== WW)) { PARED = texturaPared(WW, WH); PARED._w = WW; }
    if (GRANDE && !TESELA) TESELA = texturaPared(3200, 2000);
    const P0 = poseCam(p.cam, lt);
    { P0.vw = Math.min(P0.vw, WW * 0.97, WH * 0.97 * W / H); const vh = P0.vw * H / W; P0.x = cl(P0.x, P0.vw / 2, WW - P0.vw / 2); P0.y = cl(P0.y, vh / 2, WH - vh / 2); }   // nunca se ve el borde de la pared
    const s = W / P0.vw, byId = {}; for (const o of p.piezas) byId[o.id] = o;
    g.fillStyle = "#0a0a0b"; g.fillRect(0, 0, W, H);
    const P2 = !!window.PARED2, tg = (p00.t0 || 0) + lt;
    g.save(); g.translate(W / 2, H / 2); if (P2) g.rotate(0.0035 * Math.sin(tg * 0.31) + 0.002 * Math.sin(tg * 0.83)); g.scale(s, s); g.translate(-P0.x - (P2 ? P0.vw * 0.0025 * Math.sin(tg * 0.47) : 0), -P0.y - (P2 ? P0.vw * 0.0018 * Math.sin(tg * 0.61) : 0));
    if (P2) { const kv = window.ARCHIVO ? VAR() : "0"; if (!CORCHO || CORCHO._v !== kv) { CORCHO = kv === "B" ? texturaTela(1200, 800) : kv === "C" ? texturaLino(1200, 800) : texturaCorcho(1600, 1000); CORCHO._v = kv; } g.fillStyle = g.createPattern(CORCHO, "repeat"); g.fillRect(0, 0, WW, WH); }
    else if (GRANDE) { g.fillStyle = g.createPattern(TESELA, "repeat"); g.fillRect(0, 0, WW, WH); } else g.drawImage(PARED, 0, 0, WW, WH);
    const vx0 = P0.x - P0.vw / 2 - 700, vx1 = P0.x + P0.vw / 2 + 700, vh2 = P0.vw * H / W / 2 + 700, vy0 = P0.y - vh2, vy1 = P0.y + vh2;
    const fuera = o => o.x < vx0 - o.w || o.x > vx1 + o.w || o.y < vy0 - 700 || o.y > vy1 + 700;
    const enFoco = id => !P0.foco || P0.foco === "todo" || id === P0.foco || (p.grupos && (p.grupos[P0.foco] || []).includes(id));
    const hayQ = p.piezas.some(o => o.interrog), etqR = [];
    function dibHilos(fase) {
    for (const L of p.hilos) {
      const A = byId[L.de], B = byId[L.a2]; if (!A || !B || (fuera(A) && fuera(B))) continue;
      const aQ = !!(A.interrog || B.interrog || (window.PARED2 && L._detras)); if (fase === "q" && !aQ) continue; if (fase === "resto" && aQ) continue;   /* los hilos que llegan a la carta «?» pasan por detrás de ella */ const q = eio(cl((lt - L.t) / (L.d || 1.4), 0, 1)); if (q <= 0) continue;
      let pts = []; const P2h = !!window.PARED2;
      if (P2h) {   // como en una pared real: el hilo sale de la chincheta hacia arriba, cruza por el hueco libre sobre las fichas con una chincheta de paso y baja a la otra chincheta
        const ra = rectPieza(A), rb = rectPieza(B), pinY = (O, r) => r[1] - (O.nota || O.interrog ? 0 : 14) + 14, bajoY = (O, r) => r[1] + r[3] + (O.img && !O.lin ? 60 : 0) - 16;
        let pa = [A.x, pinY(A, ra)], pb = [B.x, pinY(B, rb)], gy = Math.min(ra[1], rb[1]) - 60 - 18 * (hsh(L.de + L.a2) - 0.5);
        if (bajoY(B, rb) + 40 < ra[1]) { pb = [B.x + (A.x - B.x) * 0.15 * Math.sign(1), bajoY(B, rb)]; gy = (bajoY(B, rb) + ra[1]) / 2; L._abajo = [pb, "b"]; }      // B encima: el hilo sube por el hueco y se clava en el borde inferior de B
        else if (bajoY(A, ra) + 40 < rb[1]) { pa = [A.x + (B.x - A.x) * 0.15, bajoY(A, ra)]; gy = (bajoY(A, ra) + rb[1]) / 2; L._abajo = [pa, "a"]; }
        else L._abajo = null;
        const wa = [pa[0] + (pb[0] - pa[0]) * 0.18, gy], wb = [pa[0] + (pb[0] - pa[0]) * 0.82, gy];
        const tramos = [[pa, wa], [wa, wb], [wb, pb]], lon = tramos.map(([u, v]) => Math.hypot(v[0] - u[0], v[1] - u[1])), tot = lon.reduce((x, y) => x + y, 0);
        let quedan = tot * q; for (let k2 = 0; k2 < 3 && quedan > 0; k2++) { const [u, v] = tramos[k2], f = Math.min(1, quedan / lon[k2]), n = Math.max(4, Math.round(lon[k2] / 25)), sag = lon[k2] * (window.ARCHIVO ? 0.011 : 0.025);
          for (let i = 0; i <= n * f; i++) { const t2 = i / n; pts.push([u[0] + (v[0] - u[0]) * t2, u[1] + (v[1] - u[1]) * t2 + Math.sin(Math.PI * t2) * sag]); } quedan -= lon[k2]; }
        L._paso = [wa, wb];
      } else {
        const [x0, y0] = puntoHilo(A, B), [x1, y1] = puntoHilo(B, A), mx = (x0 + x1) / 2, my = Math.max(y0, y1) + Math.hypot(x1 - x0, y1 - y0) * 0.12;
        for (let i = 0; i <= 60 * q; i++) { const u = i / 60, a = (1 - u) * (1 - u), b = 2 * u * (1 - u), c = u * u; pts.push([a * x0 + b * mx + c * x1, a * y0 + b * my + c * y1]); }
      }
      if (pts.length < 2) continue; L._pts = pts; L._q = q;
      if (P2h && L._detras === undefined && q >= 1) {   // si el hilo atraviesa otra ficha, pasa por detrás de ella (nunca tapa texto)
        L._detras = false; for (const o of p.piezas) { if (o === A || o === B || o.interrog) continue; const r = rectPieza(o);
          if (pts.some(([px, py], i) => i % 3 === 0 && px > r[0] + 6 && px < r[0] + r[2] - 6 && py > r[1] + 6 && py < r[1] + r[3] - 6)) { L._detras = true; break; } } } const x0 = pts[0][0], y0 = pts[0][1], x1 = pts[pts.length - 1][0], y1 = pts[pts.length - 1][1];
      const traza = (dx, dy, col, lw) => { g.beginPath(); pts.forEach(([x, y], i) => i ? g.lineTo(x + dx, y + dy) : g.moveTo(x + dx, y + dy)); g.strokeStyle = col; g.lineWidth = lw; g.stroke(); };
      g.save(); g.lineCap = "round";
      const ES = EH(L.tipo); g.setLineDash(ES.d); const AR = !!window.ARCHIVO;
      if (!(AR && VAR() === "C")) traza(AR ? 3 : 7, AR ? 5 : 11, AR ? "rgba(0,0,0,0.38)" : "rgba(0,0,0,0.45)", AR ? 2.6 : 6);   // la línea de lápiz del expediente no proyecta sombra
      if (!AR) for (const [px, py] of [[x0, y0], [x1, y1]]) { g.fillStyle = "#5e0d08"; g.beginPath(); g.arc(px, py, 7, 0, 7); g.fill(); }
      if (window.PARED2 && !AR) { g.setLineDash(ES.d); traza(0, 0, "rgba(40,4,2,0.75)", ES.w + 2.2); }
      g.setLineDash(ES.d); traza(0, 0, ES.c, ES.w);
      if (AR) { if (VAR() !== "C") { g.setLineDash(ES.d.length ? ES.d : [5, 4]); traza(0, -0.6, "rgba(255,225,200,0.10)", 0.9); } g.setLineDash([]); for (const [px, py] of [[x0, y0], [x1, y1]]) chinArch(px, py, 6.5, L.de + L.a2 + px); }
      else if (window.PARED2 && !ES.d.length) { g.setLineDash([3, 6]); traza(0, -0.8, "rgba(255,140,120,0.45)", 1.6); g.setLineDash([]); }   // hilo trenzado: reflejo en espiral
      if (P2h && L._abajo && q > 0.02 && window.ARCHIVO) { const [px, py] = L._abajo[0]; if (L._abajo[1] === "a" || q > 0.97) chinArch(px, py, 7, L.de + "ab"); }
      else if (P2h && L._abajo && q > 0.02) { const [px, py] = L._abajo[0]; if (L._abajo[1] === "a" || q > 0.97) { const pg = g.createRadialGradient(px - 3, py - 3, 2, px, py, 11); pg.addColorStop(0, "#e0584c"); pg.addColorStop(1, "#5e0d08"); g.fillStyle = "rgba(0,0,0,0.5)"; g.beginPath(); g.arc(px + 5, py + 6, 10, 0, 7); g.fill(); g.fillStyle = pg; g.beginPath(); g.arc(px, py, 10, 0, 7); g.fill(); } }
      if (P2h && L._paso && window.ARCHIVO) { for (const [px, py] of L._paso) { if (Math.hypot(px - x0, py - y0) > Math.hypot(x1 - x0, y1 - y0) + 2 && q < 1) continue; chinArch(px, py, 5.5, L.de + px); } }
      else if (P2h && L._paso) { g.setLineDash([]); for (const [px, py] of L._paso) { if (Math.hypot(px - x0, py - y0) > Math.hypot(x1 - x0, y1 - y0) + 2 && q < 1) continue;
          const pg = g.createRadialGradient(px - 2, py - 3, 1, px, py, 8); pg.addColorStop(0, "#d9d2c2"); pg.addColorStop(1, "#6d665c"); g.fillStyle = "rgba(0,0,0,0.45)"; g.beginPath(); g.arc(px + 4, py + 5, 7, 0, 7); g.fill(); g.fillStyle = pg; g.beginPath(); g.arc(px, py, 7, 0, 7); g.fill(); } }
      g.restore();
      if (L.etq && q > 0.95 && !hayQ) { const [ex, ey] = pts[Math.floor(pts.length / 2)]; if (etqR.some(([a1, b1]) => Math.abs(a1 - ex) < 260 && Math.abs(b1 - ey) < 60)) continue; etqR.push([ex, ey]); g.save(); g.font = MAQ(26); const tw = g.measureText(L.etq).width + 26;
        g.fillStyle = window.ARCHIVO ? "#ddd3bb" : "rgba(12,12,14,0.9)"; g.fillRect(ex - tw / 2, ey + 14, tw, 40); g.strokeStyle = EH(L.tipo).c; g.lineWidth = 2; g.strokeRect(ex - tw / 2, ey + 14, tw, 40);
        g.fillStyle = window.ARCHIVO ? "#1e1c19" : BL; g.textAlign = "center"; g.fillText(teclear(L.etq, lt, L.t + (L.d || 1.4), 34), ex, ey + 43); g.restore(); }
    }
    }
    if (P2 && p.hilos.some(L => L._detras === undefined && lt - L.t > (L.d || 1.4))) { g.save(); g.globalAlpha = 0; dibHilos("resto"); g.restore(); etqR.length = 0; }   // decide qué hilos pasan por detrás ANTES de dibujar (sin fotograma erróneo al empezar un trozo)
    if (P2) dibHilos("q");
    // piezas
    for (const o of p.piezas) {
      const k = easeOut((lt - (o.a || 0)) / 0.5); if (k <= 0 || fuera(o)) continue;
      const [x, y, w, h] = rectPieza(o), img = IM[o.img], par = (P0.x - o.x) * 0.012 * (o.z || 1);   // paralaje leve por capa
      g.save(); g.translate(o.x + par, o.y); g.rotate(o.rot || 0); g.scale(1.05 - 0.05 * k, 1.05 - 0.05 * k); g.translate(-o.x, -o.y); g.globalAlpha = k;
      const AR = !!window.ARCHIVO, hP = hsh(o.id + "m"), desenf = P2 && !enFoco(o.id), BL0 = AR ? (VAR() === "B" ? "blur(4.6px) brightness(0.8)" : VAR() === "C" ? "blur(2.6px)" : "blur(3.4px)") : "blur(2.2px)"; if (desenf) g.filter = BL0;
      const zz = o.z || 1, SB = AR && VAR() === "B", SC = AR && VAR() === "C"; g.shadowColor = SC ? "rgba(20,15,10,0.45)" : "rgba(0,0,0,0.75)"; g.shadowBlur = (SC ? 16 : 34) * zz * zz; g.shadowOffsetX = (SB ? 22 : SC ? 4 : 10) * zz * zz; g.shadowOffsetY = (SB ? 12 : SC ? 7 : 16) * zz * zz;   // la sombra cae según la luz de cada dirección   // profundidad: lo que está más cerca proyecta más sombra
      const borde = o.nota || o.interrog ? 0 : (AR && img && !o.lin ? 12 : 14), ZONA = P2 && String(o.id)[0] === "Z", POLA = P2 && img && !o.lin, bajo = POLA ? (AR ? 12 : (o.etq ? 74 : 30)) : borde;
      const MAT = !AR || o.interrog || ZONA ? "" : img && !o.lin ? "foto" : hP < 0.24 ? "ficha" : hP < 0.44 ? "cebolla" : "mecano";   // cada documento, su soporte
      const TONO = ["#e9e0c8", "#e3d7ba", "#ddd0b0", "#e6dfcd", "#d8ccad"][Math.floor(hsh(o.id + "tono") * 5)];
      const colPapel = o.interrog ? "#0b0b0d" : ZONA ? (AR ? "#b8986a" : "#c3a272") : MAT === "foto" ? "#e7e1d2" : MAT === "cebolla" ? "#d9d6cb" : MAT ? TONO : o.lin ? "#f0eadc" : o.nota ? "#e6dcc4" : "#ece6d8";
      if (ZONA) { g.fillStyle = colPapel; g.beginPath(); g.moveTo(x + 18, y); g.lineTo(x + 34, y - 46); g.lineTo(x + w * 0.55, y - 46); g.lineTo(x + w * 0.55 + 16, y); g.closePath(); g.fill(); }   // pestaña de carpeta
      g.fillStyle = colPapel;
      if (MAT && MAT !== "foto") { const X0 = x - borde, Y0 = y - borde, X1 = x + w + borde, Y1 = y + h + bajo, j = (i, a) => (hsh(o.id + i) - 0.5) * a; g.beginPath(); g.moveTo(X0 + j(1, 3), Y0 + j(2, 3));
        for (let i = 1; i <= 8; i++) g.lineTo(X0 + (X1 - X0) * i / 8, Y0 + j("t" + i, 2.6)); for (let i = 1; i <= 6; i++) g.lineTo(X1 + j("r" + i, 2.6), Y0 + (Y1 - Y0) * i / 6);
        for (let i = 7; i >= 0; i--) g.lineTo(X0 + (X1 - X0) * i / 8, Y1 + j("b" + i, 2.6)); for (let i = 5; i >= 1; i--) g.lineTo(X0 + j("l" + i, 2.6), Y0 + (Y1 - Y0) * i / 6); g.closePath(); g.fill(); }
      else g.fillRect(x - borde, y - borde, w + 2 * borde, h + borde + bajo);
      g.shadowColor = "transparent";
      if (P2 && !o.interrog) papel(o, x - borde, y - borde, w + 2 * borde, h + borde + bajo);
      if (P2 && !o.interrog) { const cg = g.createLinearGradient(0, y + h + bajo - 26, 0, y + h + bajo); cg.addColorStop(0, "rgba(0,0,0,0)"); cg.addColorStop(1, "rgba(0,0,0,0.16)"); g.fillStyle = cg; g.fillRect(x - borde, y + h + bajo - 26, w + 2 * borde, 26); }   // papel que se curva
      if (P2 && o.lin && !ZONA && (!AR || MAT === "ficha")) {   // ficha rayada: margen rojo doble y renglones azules donde asienta el texto
        const n = Math.max(1, o.lin.length), dy = ((o.nota || "").split("|").length - 1) * 56;
        g.save(); g.strokeStyle = AR ? "rgba(70,100,150,0.17)" : "rgba(70,110,170,0.30)"; g.lineWidth = 1.5; for (let j = -1; j < n + 1; j++) { const yy = y + 180 + dy + j * 44; if (yy > y + h - 8) break; g.beginPath(); g.moveTo(x + 8, yy); g.lineTo(x + w - 8, yy); g.stroke(); }
        g.strokeStyle = AR ? "rgba(170,60,50,0.25)" : "rgba(200,40,30,0.45)"; g.beginPath(); g.moveTo(x + 44, y + 8); g.lineTo(x + 44, y + h - 8); g.moveTo(x + 49, y + 8); g.lineTo(x + 49, y + h - 8); g.stroke(); g.restore(); }
      if (img) { g.filter = (desenf ? BL0 + " " : "") + (o.color ? "sepia(0.25) contrast(1.08) brightness(0.92)" : AR ? "grayscale(1) sepia(0.22) contrast(1.05) brightness(0.86)" : "grayscale(1) sepia(0.3) contrast(1.12) brightness(0.9)"); g.drawImage(img, x, y, w, h); g.filter = desenf ? BL0 : "none"; }
      if (o.lin) {   // ficha de pared: cabecera, nombre y líneas que se teclean cuando la voz las dice
        const aj = (t, f0, fnt, mw) => { let f = f0; g.font = fnt(f); while (f > 18 && g.measureText(t).width > mw) { f -= 1; g.font = fnt(f); } return f; };
        const MX = P2 ? (ZONA ? 30 : MAT && MAT !== "ficha" ? 44 : 62) : 28, MW = w - MX - 28;
        const TINTA = MAT === "cebolla" ? "#2c3150" : MAT === "ficha" ? "#1d2033" : "#1c1a17", CINTA_R = MAT === "cebolla" ? "#2c3150" : MAT === "ficha" ? "#1d2033" : "#7a2018";   // cinta bicolor de máquina; la copia en papel cebolla sale en azul carbón
        g.fillStyle = ZONA ? "#3a2a14" : MAT ? TINTA : "#1c1a17"; aj(o.cab || "", 26, MAQ, MW); if (ZONA) { g.save(); g.font = AR ? MAQ(32) : "38px Beb"; g.fillText(teclear(o.cab || "", lt, (o.a || 0) + 0.2, 34), x + 44, y - 12); g.restore(); } else maq(teclear(o.cab || "", lt, (o.a || 0) + 0.2, 34), x + MX, y + 50, o.id + "c");
        const FNOM = MAT ? (f => MAQ(Math.round(f * 0.92))) : window.PARED2 ? (f => `${Math.round(f * 1.3)}px Beb`) : (f => SANS(f, 900));
        g.fillStyle = ZONA ? "#2c1c0a" : MAT ? CINTA_R : "#8f1a12"; const NL = (o.nota || "").split("|"), dyN = (NL.length - 1) * 56; const fN = Math.min(...NL.map(t => aj(t, 52, FNOM, MW))); g.font = FNOM(fN);
        NL.forEach((t, j) => { const tt = teclear(MAT ? t.toUpperCase() : t, lt, (o.a || 0) + 0.4 + 0.25 * j, 30); if (MAT) { maq(tt, x + MX, y + 112 + j * 56, o.id + "n" + j); maq(tt, x + MX + 0.8, y + 112 + j * 56, o.id + "n" + j); } else g.fillText(tt, x + MX, y + (P2 ? 112 : 118) + j * 56); });   // título tecleado con doble golpe
        o.lin.forEach((l, j) => { if (lt < l.a) return; g.fillStyle = l.rojo ? (MAT ? CINTA_R : "#8f1a12") : (ZONA ? "#3a2a14" : MAT ? TINTA : "#2a2622"); aj(l.t, 30, MAQ, MW); maq(teclear(l.t, lt, l.a, 40), x + MX, y + 172 + dyN + j * 44, o.id + j);
          if (l.rojo) { const q = easeOut((lt - l.a - 0.4) / 0.5); if (P2) { rotulador(x + MX - 4, y + 182 + dyN + j * 44, x + MX + 4 + g.measureText(l.t).width, y + 182 + dyN + j * 44, q, o.id + j);
              if (!AR && q > 0.6 && g.measureText(l.t).width < MW - 50) { g.save(); g.font = "44px Mano"; g.fillStyle = "rgba(196,22,12,0.9)"; g.globalAlpha *= easeOut((q - 0.6) / 0.4); g.fillText("!", x + w - 40, y + 176 + dyN + j * 44); g.restore(); } } else g.fillRect(x + 28, y + 180 + dyN + j * 44, g.measureText(l.t).width * q, 3); } });
      } else if (o.nota) {   // nota mecanografiada: fecha grande y línea de texto
        const ajusta = (t, f0, fnt) => { let f = f0; g.font = fnt(f); while (f > 18 && g.measureText(t).width > w * 0.86) { f -= 1; g.font = fnt(f); } return f; };
        g.fillStyle = "#1c1a17"; ajusta(o.cab || "", Math.round(w * 0.075), MAQ); g.fillText(teclear(o.cab || "", lt, (o.a || 0) + 0.3, 30), x + w * 0.08, y + h * 0.24);
        const FN2 = MAT ? (f => MAQ(Math.round(f * 0.95))) : P2 ? (f => `${Math.round(f * 1.3)}px Beb`) : (f => SANS(f, 900));
        g.fillStyle = MAT ? "#7a2018" : "#8f1a12"; const NT = MAT ? o.nota.toUpperCase() : o.nota; ajusta(NT, Math.round(w * 0.15), FN2); const tn = teclear(NT, lt, (o.a || 0) + 0.5, 24);
        if (MAT) { maq(tn, x + w * 0.08, y + h * 0.56, o.id + "N"); maq(tn, x + w * 0.08 + 0.8, y + h * 0.56, o.id + "N"); } else g.fillText(tn, x + w * 0.08, y + h * 0.56);
        g.fillStyle = "#2a2622"; const fl = Math.min(...(o.txt || "").split("|").map(l => ajusta(l, Math.round(w * 0.068), MAQ))); g.font = MAQ(fl); (o.txt || "").split("|").forEach((l, j) => g.fillText(teclear(l, lt, (o.a || 0) + 0.9, 34), x + w * 0.08, y + h * 0.76 + j * w * 0.085));
      }
      if (o.interrog) {   // carta central: negra, sin foto ni nombre, una interrogación roja grande
        g.strokeStyle = "rgba(143,26,18,0.55)"; g.lineWidth = 3; g.strokeRect(x + 14, y + 14, w - 28, h - 28);
        const pl = lt > (o.a || 0) + (o.pulso || 99) ? 0.5 + 0.5 * Math.sin((lt - (o.a || 0) - o.pulso) * 2.2) : 0;
        g.save(); g.shadowOffsetX = 0; g.shadowOffsetY = 0; g.textAlign = "center"; g.font = SANS(Math.round(h * 0.66), 900); g.fillStyle = window.ARCHIVO ? "#a3170e" : "#c4160c"; g.shadowColor = "rgba(255,40,25," + (window.ARCHIVO ? 0.12 + 0.15 * pl : 0.35 + 0.4 * pl) + ")"; g.shadowBlur = window.ARCHIVO ? 10 + 14 * pl : 30 + 50 * pl;
        g.fillText("?", x + w / 2, y + h * 0.7); g.shadowBlur = 0; g.font = MAQ(Math.round(w * 0.055)); g.fillStyle = "rgba(200,192,180,0.8)"; g.fillText(teclear(window.TXT_Q || LX("SIN IDENTIFICAR", "UNIDENTIFIED"), lt, (o.a || 0) + 0.8, 26), x + w / 2, y + h - 40); g.restore();
      }
      for (const mk of o.marcas || []) { const q = easeOut((lt - mk.t) / 0.4); if (q <= 0) continue; const px = x + mk.x * w, py = y + mk.y * h;
        g.save(); g.globalAlpha = k * q; g.fillStyle = ROV; g.beginPath(); g.arc(px, py, 7 + 5 * (1 - q), 0, 7); g.fill(); g.strokeStyle = "rgba(255,42,31,0.5)"; g.lineWidth = 2; g.beginPath(); g.arc(px, py, 16 + 10 * q, 0, 7); g.stroke();
        g.font = MAQ(Math.round(w * 0.045)); g.fillStyle = "#fff"; g.shadowColor = "#000"; g.shadowBlur = 6; g.textAlign = mk.izq ? "right" : "left"; g.fillText(mk.n, px + (mk.izq ? -22 : 22), py + 7); g.restore(); }
      if (!enFoco(o.id)) { g.fillStyle = "rgba(6,6,8,0.5)"; g.fillRect(x - borde, y - borde, w + 2 * borde, h + borde + bajo); }
      if (o.etq && POLA && AR) { g.save(); const L0 = o.etq.split("|")[0].toUpperCase(); let fe = Math.round(Math.max(20, w * 0.085)); g.font = MAQ(fe); while (fe > 16 && g.measureText(L0).width > w * 0.9) { fe -= 1; g.font = MAQ(fe); }
        const tw = Math.min(w, g.measureText(L0).width + 28), tx = x + (w - tw) * hsh(o.id + "e"), ty = y + h + bajo + 10; g.shadowColor = "rgba(0,0,0,0.45)"; g.shadowBlur = 8; g.shadowOffsetY = 3;
        g.fillStyle = "#e2d9c2"; g.fillRect(tx, ty, tw, fe + 16); g.shadowColor = "transparent"; g.fillStyle = "#1e1c19"; maq(teclear(L0, lt, (o.a || 0) + 0.6, 30), tx + 14, ty + fe + 5, o.id + "e"); g.restore(); }
      else if (o.etq && POLA) { g.save(); let fe = Math.round(Math.max(30, w * 0.075)); g.font = fe + "px Mano"; const L0 = o.etq.split("|")[0]; while (fe > 22 && g.measureText(L0).width > w + 10) { fe -= 2; g.font = fe + "px Mano"; }
        g.fillStyle = "rgba(28,30,48,0.88)"; g.fillText(teclear(L0, lt, (o.a || 0) + 0.6, 26), x + 2, y + h + 50); g.restore(); }
      else if (o.etq) { const fe = Math.round(Math.max(22, w * 0.045)); g.font = MAQ(fe); g.fillStyle = "rgba(236,230,218,0.85)"; o.etq.split("|").forEach((e, j) => g.fillText(teclear(e, lt, (o.a || 0) + 0.6 + 0.3 * j, 30), x - borde, y + h + borde + w * 0.06 + j * fe * 1.25)); }
      g.filter = "none";
      if (P2 && img && !o.lin && hsh(o.id + "t") > 0.45 && !(AR && VAR() === "C")) { g.globalAlpha = k; cinta(x - borde + 30, y - borde + 4, -0.5, o.id); cinta(x + w + borde - 30, y - borde + 4, 0.5, o.id + "b"); g.restore(); continue; }
      // chincheta
      if (AR) { g.globalAlpha = k; chinArch(o.x + (hsh(o.id + "px") - 0.5) * w * 0.3, y - borde + 16, 9, o.id); g.restore(); continue; }
      g.globalAlpha = k; g.fillStyle = "rgba(0,0,0,0.5)"; g.beginPath(); g.arc(o.x + 5, y - borde + 20, 11, 0, 7); g.fill();
      const pg = g.createRadialGradient(o.x - 3, y - borde + 11, 2, o.x, y - borde + 14, 12); pg.addColorStop(0, "#e0584c"); pg.addColorStop(1, "#5e0d08");
      g.fillStyle = pg; g.beginPath(); g.arc(o.x, y - borde + 14, 11, 0, 7); g.fill();
      g.restore();
    }
    dibHilos(P2 ? "resto" : "todos");
    g.restore();
    if (P2 && window.ARCHIVO && VAR() === "B") { g.save(); const lx = -W * 0.15, ly = H * (0.35 + 0.03 * Math.sin(tg * 0.05));   // luz rasante lateral, el resto en penumbra
      let fl = g.createRadialGradient(lx, ly, 10, lx, ly, W * 1.15); fl.addColorStop(0, "rgba(255,236,205,0.6)"); fl.addColorStop(0.5, "rgba(255,236,205,0.05)"); fl.addColorStop(1, "rgba(0,0,0,0)");
      g.globalCompositeOperation = "soft-light"; g.fillStyle = fl; g.fillRect(0, 0, W, H);
      fl = g.createLinearGradient(0, 0, W, 0); fl.addColorStop(0, "rgba(0,0,0,0)"); fl.addColorStop(0.55, "rgba(0,0,0,0.25)"); fl.addColorStop(1, "rgba(0,0,0,0.72)");
      g.globalCompositeOperation = "source-over"; g.fillStyle = fl; g.fillRect(0, 0, W, H);
      const vg = g.createLinearGradient(0, 0, 0, H); vg.addColorStop(0, "rgba(0,0,0,0.35)"); vg.addColorStop(0.3, "rgba(0,0,0,0)"); vg.addColorStop(0.75, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(0,0,0,0.45)"); g.fillStyle = vg; g.fillRect(0, 0, W, H); g.restore(); }
    else if (P2 && window.ARCHIVO && VAR() === "C") { g.save(); const vg = g.createRadialGradient(W * 0.5, H * 0.42, H * 0.35, W * 0.5, H * 0.5, Math.hypot(W, H) * 0.62); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(15,12,8,0.42)"); g.fillStyle = vg; g.fillRect(0, 0, W, H); g.restore(); }   // luz cenital suave y uniforme
    else if (P2 && window.ARCHIVO) { g.save(); const lx = W * (0.3 + 0.04 * Math.sin(tg * 0.05)), ly = -H * 0.1;
      let fl = g.createRadialGradient(lx, ly, 10, lx, ly, Math.hypot(W, H) * 0.95); fl.addColorStop(0, "rgba(255,226,180,0.55)"); fl.addColorStop(0.45, "rgba(255,226,180,0.08)"); fl.addColorStop(1, "rgba(0,0,0,0.0)");
      g.globalCompositeOperation = "soft-light"; g.fillStyle = fl; g.fillRect(0, 0, W, H);
      fl = g.createRadialGradient(lx, ly, H * 0.2, lx, ly, Math.hypot(W, H) * 1.05); fl.addColorStop(0, "rgba(0,0,0,0)"); fl.addColorStop(0.6, "rgba(0,0,0,0.18)"); fl.addColorStop(1, "rgba(0,0,0,0.62)");
      g.globalCompositeOperation = "source-over"; g.fillStyle = fl; g.fillRect(0, 0, W, H); g.restore(); }
    else if (P2) { g.save(); g.globalCompositeOperation = "soft-light"; const fl = g.createRadialGradient(W * 0.48, H * 0.4, 20, W * 0.5, H * 0.45, Math.max(W, H) * 0.6); fl.addColorStop(0, "rgba(255,214,160,0.55)"); fl.addColorStop(1, "rgba(0,0,0,0.5)"); g.fillStyle = fl; g.fillRect(0, 0, W, H); g.restore(); }
    // luz de investigación: el borde del encuadre cae a negro, el centro queda iluminado
    const vg = g.createRadialGradient(W / 2, H * 0.46, Math.min(W, H) * 0.3, W / 2, H / 2, Math.max(W, H) * 0.72);
    vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(0,0,0,0.62)"); g.fillStyle = vg; g.fillRect(0, 0, W, H);
    if (p.leyenda && !hayQ && lt > (p.leyenda.a || 0)) { g.save(); g.font = MAQ(VERT ? 26 : 24); g.globalAlpha = easeOut((lt - (p.leyenda.a || 0)) / 0.6) * 0.9; const x = VERT ? 50 : 60, y = H - (VERT ? 120 : 64);
      const usados = [...new Set(p.hilos.filter(L => lt >= L.t && byId[L.de] && byId[L.a2] && !(fuera(byId[L.de]) && fuera(byId[L.a2]))).map(L => L.tipo || "doc"))].map(k => EH(k));   // solo los tipos de hilo que se ven
      usados.forEach(({ c, d, t }, i) => {
        const xx = x + (VERT ? (i % 2) * 480 : i * 380), y2 = VERT ? y - Math.floor(i / 2) * 44 : y; g.setLineDash(d); g.strokeStyle = c; g.lineWidth = 4; g.beginPath(); g.moveTo(xx, y2 - 8); g.lineTo(xx + 60, y2 - 8); g.stroke(); g.setLineDash([]); g.fillStyle = BL; g.fillText(t, xx + 74, y2); });
      g.restore(); }
  }

  // ---------- PARALAJE 2.5D (capas sujeto/fondo validadas por motor/paralaje.py) ----------
  // El fondo (sin sujeto, desenfocado) y el sujeto se mueven a distinta velocidad; desplazamiento total < 1,5 % del ancho.
  function paralaje(p, lt, dur) {
    const F = IM[p.fondo_capa], S = IM[p.sujeto], O = IM[p.img]; g.fillStyle = "#070707"; g.fillRect(0, 0, W, H); if (!F || !S) return foto(p, lt, dur);
    const u = eio(cl(lt / Math.max(dur, 1), 0, 1)), dir = p.dir || 1, f = filtroFoto(p, lt)[0];
    // ambiente: la propia foto muy desenfocada llena el encuadre
    g.save(); g.filter = "grayscale(0.9) blur(30px) brightness(0.16)"; cover(F, 0, 0, W, H, 1.15, 0.5, 0.5); g.restore();
    const s0 = Math.min(H * (VERT ? 0.62 : 1.04) / O.height, W * (VERT ? 1.0 : 0.62) / O.width), cx = W * (p.x ?? 0.5), cy = VERT ? H * 0.5 : H - O.height * s0 / 2 + H * 0.02;
    const capa = (img, sc, dx, dy, filtro) => { const w = O.width * s0 * sc, h = O.height * s0 * sc; g.save(); g.filter = filtro; g.drawImage(img, cx - w / 2 + dx, cy - h / 2 + dy, w, h); g.restore(); };
    // fondo: más lento y más lejos
    const sb = 1.06 + 0.02 * u, db = dir * W * 0.006 * (u - 0.5);
    g.save(); const wb = O.width * s0 * sb, hb = O.height * s0 * sb, gx = cx - wb / 2 + db;
    const gr = g.createLinearGradient(gx, 0, gx + wb, 0); capa(F, sb, db, 0, f + " brightness(0.9)");
    g.restore();
    // bordes laterales del fondo fundidos con el ambiente
    for (const [x0, x1] of [[gx - 2, gx + wb * 0.12], [gx + wb + 2, gx + wb * 0.88]]) { const lg = g.createLinearGradient(x0, 0, x1, 0); lg.addColorStop(0, "rgba(7,7,7,1)"); lg.addColorStop(1, "rgba(7,7,7,0)"); g.fillStyle = lg; g.fillRect(Math.min(x0, x1), 0, Math.abs(x1 - x0), H); }
    // sujeto: más cerca, se acerca un poco más deprisa y se desplaza en sentido contrario
    const ss = 1.03 + 0.045 * u, ds = -dir * W * 0.008 * (u - 0.5);
    g.save(); g.shadowColor = "rgba(0,0,0,0.55)"; g.shadowBlur = 40; capa(S, ss, ds, 0, f); g.restore();
    // luz lateral muy suave sobre el sujeto
    const lz = g.createRadialGradient(cx - W * 0.08, H * 0.3, 20, cx, H * 0.45, W * 0.45); lz.addColorStop(0, "rgba(255,225,190,0.06)"); lz.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = lz; g.fillRect(0, 0, W, H);
  }

  // ---------- TARJETA 3D FLOTANTE: documento o foto que gira despacio en perspectiva sobre un fondo oscuro ----------
  function tarjeta3D(img, cx, cy, w, ang, filtro, borde) {
    const ih = w * img.height / img.width, f = w * 2.4, N = 48, c = Math.cos(ang), sn = Math.sin(ang);
    const P = X => { const z = X * sn, k = f / (f + z); return [cx + X * c * k, k]; };
    // sombra
    const [xa, ka] = P(-w / 2 - (borde || 0)), [xb, kb] = P(w / 2 + (borde || 0)); g.save(); g.filter = "blur(28px)"; g.fillStyle = "rgba(0,0,0,0.75)"; g.beginPath();
    g.moveTo(xa + 30, cy - ih * ka / 2 + 40); g.lineTo(xb + 30, cy - ih * kb / 2 + 40); g.lineTo(xb + 30, cy + ih * kb / 2 + 50); g.lineTo(xa + 30, cy + ih * ka / 2 + 50); g.closePath(); g.fill(); g.restore();
    if (borde) { g.fillStyle = "#ece6da"; g.beginPath(); g.moveTo(xa, cy - (ih / 2 + borde) * ka); g.lineTo(xb, cy - (ih / 2 + borde) * kb); g.lineTo(xb, cy + (ih / 2 + borde * 2.2) * kb); g.lineTo(xa, cy + (ih / 2 + borde * 2.2) * ka); g.closePath(); g.fill(); }
    g.save(); g.filter = filtro || "none";
    for (let i = 0; i < N; i++) { const X0 = -w / 2 + w * i / N, X1 = X0 + w / N + 0.6, [x0, k0] = P(X0), [x1, k1] = P(X1), k = (k0 + k1) / 2;
      g.drawImage(img, img.width * i / N, 0, img.width / N + 1, img.height, x0, cy - ih * k / 2, x1 - x0 + 0.8, ih * k); }
    g.restore();
    const lz = g.createLinearGradient(xa, 0, xb, 0); lz.addColorStop(0, `rgba(255,240,220,${0.10 * Math.max(0, -sn)})`); lz.addColorStop(1, `rgba(0,0,0,${0.35 * Math.max(0, sn)})`);
    g.fillStyle = lz; g.beginPath(); g.moveTo(xa, cy - ih * ka / 2); g.lineTo(xb, cy - ih * kb / 2); g.lineTo(xb, cy + ih * kb / 2); g.lineTo(xa, cy + ih * ka / 2); g.closePath(); g.fill();
    return [xa, xb, cy - ih / 2, cy + ih / 2];
  }
  function flota(p, lt, dur) {
    const img = IM[p.img]; if (!img) return fondoOscuro();
    const u = eio(cl(lt / Math.max(dur, 1), 0, 1));
    // fondo: carbón con la propia imagen enorme y muy desenfocada (luz ambiente del documento)
    g.fillStyle = "#0c0c0e"; g.fillRect(0, 0, W, H);
    g.save(); g.globalAlpha = 0.28; g.filter = "grayscale(0.7) blur(40px) brightness(0.55)"; cover(img, 0, 0, W, H, 1.25 + 0.05 * u, 0.5, 0.5); g.restore();
    const vg = g.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.2, W / 2, H / 2, Math.max(W, H) * 0.7); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(0,0,0,0.7)"); g.fillStyle = vg; g.fillRect(0, 0, W, H);
    const retrato = img.height > img.width, maxW = (VERT ? 0.86 : (retrato ? 0.36 : 0.62)) * W, maxH = (VERT ? 0.6 : 0.78) * H;
    let w = Math.min(maxW, maxH * img.width / img.height, img.width * (img.width < 700 ? 1.9 : 1.15)) * (1 + 0.06 * u);
    const dir = p.dir || 1, ang = dir * lerp(p.a0 ?? 0.38, p.a1 ?? 0.10, u), cx = W * (VERT ? 0.5 : (p.x ?? 0.5)) + Math.sin(lt * 0.35) * 6, cy = H * (VERT ? 0.46 : 0.5) + Math.sin(lt * 0.5) * 5;
    const ent = easeOut(lt / 0.6);
    g.save(); g.globalAlpha = ent; const doc = /carta|cifra|tarjeta|cartel|licencia|puerta|mapa|sello/.test(p.img);
    const R = tarjeta3D(img, cx, cy + (1 - ent) * 40, w, ang, doc ? "sepia(0.25) contrast(1.08) brightness(0.95)" : "grayscale(1) contrast(1.1) brightness(0.92)", doc ? 0 : Math.max(10, w * 0.025));
    g.restore();
    if (p.etq) { g.save(); g.font = MAQ(VERT ? 30 : 26); g.fillStyle = "rgba(236,230,218,0.85)"; g.textAlign = "center"; g.fillText(teclear(p.etq, lt, 0.7, 34), cx, Math.min(H - 60, R[3] + (VERT ? 90 : 70))); g.restore(); }
  }
  // llamada: onda de audio al ritmo de la voz real (tiempos de las palabras) sobre un documento o foto real
  function recrea(p, lt, dur) { window.RECREA(g, W, H, p, lt, dur, { MAQ, SANS, teclear }); }
  function llamada(p, lt, dur) {
    const img = IM[p.img]; fondoOscuro();
    if (p.escena) { window.RECREA(g, W, H, Object.assign({}, p, { rotulo: null, horas: null }), lt, dur, { MAQ, SANS, teclear }); g.fillStyle = "rgba(0,0,0,0.35)"; g.fillRect(0, 0, W, H); }
    else if (img) { g.save(); g.filter = "grayscale(1) sepia(0.3) brightness(0.32) contrast(1.2)"; cover(img, 0, 0, W, H, 1.08, 0.5, 0.5); g.restore(); }
    const hablando = (p.voz || []).some(([a, b]) => lt >= a - 0.03 && lt <= b + 0.05), N = VERT ? 46 : 84, bw = (VERT ? W * 0.8 : W * 0.62) / N, cx = W / 2, cy = H * (VERT ? 0.52 : 0.55);
    g.save(); for (let i = 0; i < N; i++) { const fx = i / (N - 1), env = Math.sin(Math.PI * fx), nz = 0.35 + 0.65 * Math.abs(Math.sin(lt * 17.3 + i * 1.7) * Math.cos(lt * 9.1 + i * 0.6));
      const a = (hablando ? env * nz : env * 0.05) * (VERT ? 260 : 220); g.fillStyle = i % 7 === 0 ? ROV : "rgba(236,230,218,0.85)"; g.fillRect(cx - N * bw / 2 + i * bw + bw * 0.2, cy - a / 2 - 2, bw * 0.6, a + 4); }
    g.restore();
    g.save(); g.textAlign = "center"; g.font = SANS(VERT ? 42 : 44, 900); g.fillStyle = BL; g.shadowColor = "#000"; g.shadowBlur = 12; g.fillText(teclear(p.t || "", lt, 0.15, 30), cx, cy - (VERT ? 230 : 190));
    if (p.sub) { g.font = MAQ(VERT ? 30 : 30); g.fillStyle = "#ffcfc8"; g.fillText(teclear(p.sub, lt, 0.5, 30), cx, cy - (VERT ? 180 : 140)); }
    const parp = Math.floor(lt * 2) % 2 === 0; g.fillStyle = parp ? ROV : "rgba(255,42,31,0.3)"; g.beginPath(); g.arc(cx - (VERT ? 210 : 240), cy + (VERT ? 200 : 170), 10, 0, 7); g.fill();
    g.font = MAQ(VERT ? 28 : 28); g.fillStyle = GR; g.textAlign = "left"; g.fillText(LX("GRABACIÓN NO CONSERVADA · RECREACIÓN GRÁFICA", "RECORDING NOT PRESERVED · GRAPHIC RECREATION"), cx - (VERT ? 190 : 220), cy + (VERT ? 210 : 180)); g.restore();
  }

  function camara(p, lt, dur, fn) {
    if (window.CINE && ["ficha", "crono", "llamada"].includes(p.tipo)) { const u = eio(cl(lt / Math.max(dur, 1), 0, 1)), s = 1 + 0.03 * u; g.save(); g.translate(W / 2, H / 2); g.scale(s, s); g.translate(-W / 2, -H / 2); fn(); g.restore(); return; }
    if (!window.CINE || !["foto", "escena", "copia", "fecha"].includes(p.tipo)) return fn();
    const u = eio(cl((lt + 0.15) / (dur + 0.45), 0, 1)), h = Math.abs(Math.sin((p.t0 || 0) * 12.9898) * 43758.5453) % 1;
    const modo = Math.floor(h * 6); let dx = 0, dy = 0, s = 1;
    if (modo === 0) s = 1.0 + 0.07 * u;                                   // acercamiento lento
    else if (modo === 1) s = 1.07 - 0.065 * u;                            // alejamiento
    else if (modo === 2) { s = 1.065; dx = W * 0.028 * (u - 0.5); }       // paneo a la derecha
    else if (modo === 3) { s = 1.065; dx = -W * 0.028 * (u - 0.5); }      // paneo a la izquierda
    else if (modo === 4) { s = 1.06 + 0.02 * u; dy = -H * 0.03 * (u - 0.5); }   // subida
    else { s = 1.03 + 0.04 * u; dx = W * 0.012 * (u - 0.5); dy = H * 0.014 * (u - 0.5); }   // empuje en diagonal
    g.save(); g.translate(W / 2 + dx, H / 2 + dy); g.scale(s, s); g.translate(-W / 2, -H / 2); fn(); g.restore();
  }
  // rótulo editorial Oscurna (nombre + función): carbón translúcido, filo gris acero, acento rojo, entra y sale con suavidad
  function tercio(T, lt, dur) {
    const a = T.a ?? 0.8, fin = T.b ?? dur - 0.6, k = easeOut((lt - a) / 0.5) * (1 - easeOut((lt - fin) / 0.5)); if (k <= 0) return;
    const x = VERT ? 60 : 110, y = VERT ? H * 0.72 : H * 0.74, fs = VERT ? 54 : 50;
    g.save(); g.globalAlpha = k; g.font = SANS(fs, 900); const w1 = g.measureText(T.nombre).width; g.font = MAQ(VERT ? 30 : 26); const w2 = g.measureText(T.sub || "").width;
    const bw = Math.max(w1, w2) + 70, bh = fs + (T.sub ? 74 : 40), dx = (1 - k) * -30;
    g.fillStyle = "rgba(14,14,16,0.78)"; g.fillRect(x + dx, y, bw, bh); g.strokeStyle = "rgba(140,146,156,0.55)"; g.lineWidth = 1.5; g.strokeRect(x + dx + 0.5, y + 0.5, bw - 1, bh - 1);
    g.fillStyle = ROV; g.fillRect(x + dx, y, 5, bh);
    g.fillStyle = BL; g.font = SANS(fs, 900); g.fillText(teclear(T.nombre, lt, a + 0.1, 34), x + dx + 34, y + fs + 12);
    if (T.sub) { g.font = MAQ(VERT ? 30 : 26); g.fillStyle = "#b9b4a8"; g.fillText(teclear(T.sub, lt, a + 0.5, 40), x + dx + 34, y + fs + 54); }
    g.restore();
  }
  // título de capítulo (identidad Oscurna): número mecanografiado, filo rojo que se dibuja y título que aparece letra a letra
  function apertura(p, lt) {   // apertura: sale de negro (solo sonido ambiente) y teclea lugar, fecha y hora sobre el mapa 3D
    if (p.fecha) { const a = (p.desde_negro || 0) + 0.6, x = VERT ? 60 : 80, y = VERT ? H - 300 : H - 150; g.save(); g.font = MAQ(VERT ? 34 : 32); g.fillStyle = "#FF2A2A"; g.shadowColor = "#000"; g.shadowBlur = 10;
      g.fillText(teclear(p.fecha[0], lt, a, 22), x, y);
      if (p.fecha[1]) { g.fillStyle = BL; g.font = MAQ(VERT ? 30 : 28); g.fillText(teclear(p.fecha[1], lt, a + p.fecha[0].length / 22 + 0.3, 22), x, y + (VERT ? 50 : 46)); } g.restore(); }
    if (p.desde_negro) { const k = 1 - cl((lt - p.desde_negro) / 1.4, 0, 1); if (k > 0) { g.fillStyle = `rgba(0,0,0,${k})`; g.fillRect(0, 0, W, H); } }
  }
  function capitulo(C, lt) {
    const a0 = C.a ?? 0.2;
    if (lt >= a0 - 0.05 && lt < a0 + 1.5) {   // cortinilla negra de 1,5 s: «FILE 01» en rojo y título a máquina
      const q = lt - a0, op = Math.min(1, (q + 0.05) / 0.12) * (1 - cl((q - 1.32) / 0.18, 0, 1));
      g.save(); g.globalAlpha = op; g.fillStyle = "#050505"; g.fillRect(0, 0, W, H); g.textAlign = "center";
      g.font = MAQ(VERT ? 40 : 44); g.fillStyle = "#FF2A2A"; g.fillText(teclear(LX(`ARCHIVO ${String(C.n).padStart(2, "0")}`, `FILE ${String(C.n).padStart(2, "0")}`), lt, a0, 30), W / 2, H * 0.44);
      g.fillStyle = "#FF2A2A"; g.fillRect(W / 2 - 60, H * 0.44 + 22, 120 * easeOut(q / 0.5), 3);
      g.font = TIT(VERT ? 70 : 82, 800); g.fillStyle = BL; const n = Math.floor(cl((q - 0.25) / 0.9, 0, 1) * C.t.length); g.fillText(C.t.slice(0, n), W / 2, H * 0.44 + 110);
      g.restore(); return; }
    return; const a = a0 + 1.5, d = C.d ?? 3.2, k = easeOut((lt - a) / 0.4) * (1 - easeOut((lt - a - d) / 0.7)); if (k <= 0) return;
    const V = VERT, x = V ? 60 : 110, y = V ? H * 0.2 : H * 0.2;
    g.save(); const sh = g.createLinearGradient(0, y - 140, 0, y + 200); sh.addColorStop(0, "rgba(0,0,0,0)"); sh.addColorStop(0.5, `rgba(0,0,0,${0.55 * k})`); sh.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = sh; g.fillRect(0, y - 140, W, 340);
    g.globalAlpha = k; g.font = MAQ(V ? 30 : 28); g.fillStyle = "#cfc8b8"; g.fillStyle = "#FF2A2A"; g.fillText(LX(`ARCHIVO ${String(C.n).padStart(2, "0")}`, `FILE ${String(C.n).padStart(2, "0")}`), x, y - 40); g.fillStyle = "#cfc8b8";
    const lw = (V ? W * 0.7 : W * 0.36) * easeOut((lt - a - 0.25) / 0.9); g.fillStyle = ROV; g.fillRect(x, y - 22, lw, 3);
    g.font = TIT(V ? 76 : 84, 800); g.fillStyle = BL; g.shadowColor = "#000"; g.shadowBlur = 18;
    g.fillText(C.t, x, y + (V ? 62 : 70));
    if (C.sub) { g.shadowBlur = 0; g.font = MAQ(V ? 28 : 26); g.fillStyle = GR; g.fillText(teclear(C.sub, lt, a + 1.3, 30), x, y + (V ? 120 : 125)); }
    g.restore();
  }
  function plano(p, lt, dur) {
    const dib = () => (({ foto, escena, objetos, retratos, fecha, texto, marca, doc, mapa, copia, mapa2, ficha, crono, llamada, pizarra, paralaje, recrea, flota })[p.tipo] || (window.TIPOS || {})[p.tipo])(p, lt, dur);
    const base = () => { camara(p, lt, dur, dib); for (const o of p.rotulos || []) rotulo(o, lt); if (p.tercio) tercio(p.tercio, lt, dur); if (p.fecha || p.desde_negro) apertura(p, lt); if (p.capitulo) capitulo(p.capitulo, lt); };
    if (p.kt && p.kt.lineas.length) {
      const a0 = Math.min(...p.kt.lineas.flat().map(o => o.a)), k = expo((lt - a0 + 0.05) / 0.3);
      if (k > 0) { enBuffer(B3, base); g.save(); g.filter = `blur(${(5 * k).toFixed(1)}px) brightness(${(1 - 0.42 * k).toFixed(3)})`; g.drawImage(B3, 0, 0); g.restore(); kt(p.kt, lt); return; }
    }
    base();
  }

  // transiciones: corte (con «pop» de entrada), empuje vertical, barrido rojo, círculo que se abre, desenfoque
  const sstep2 = x => x * x * (3 - 2 * x);
  window.frame = function (t) {
    const P = window.PLAN; let i = P.findIndex(p => t >= p.t0 && t < p.t1); if (i < 0) i = P.length - 1;
    const p = P[i], lt = t - p.t0, dur = p.t1 - p.t0, tr = i > 0 ? (p.tr || "corte") : "corte", prev = P[i - 1];
    const D = { empuje: 0.3, barrido: 0.42, circulo: 0.34, desenfoque: 0.24, corte: 0.22, fundido: 0.3, pagina: 0.62, desliza: 0.5, foco: 0.55 }[tr] || 0.22, e = cl(lt / D, 0, 1);
    g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.filter = "none";
    if (tr === "corte" || !prev || e >= 1 || prev.tipo === "marca") {
      const pop = 1;   // corte seco: sin «golpe» de escala al entrar (al usuario le parecía una transición)
      if (pop > 1.0005) { enBuffer(B1, () => plano(p, lt, dur)); g.save(); g.translate(W / 2, H / 2); g.scale(pop, pop); g.translate(-W / 2, -H / 2); g.drawImage(B1, 0, 0); g.restore(); }
      else plano(p, lt, dur);
    } else {
      const lp = t - prev.t0, dp = prev.t1 - prev.t0;
      enBuffer(B1, () => plano(prev, lp, dp)); enBuffer(B2, () => plano(p, lt, dur));
      if (tr === "empuje") {
        const k = eio(e), dy = H * k, bl = Math.sin(Math.PI * k) * 18;
        g.save(); g.filter = `blur(${bl.toFixed(1)}px)`; g.drawImage(B1, 0, -dy); g.drawImage(B2, 0, H - dy); g.restore();
      } else if (tr === "barrido") {
        const k = eio(e), px = lerp(-W * 0.45, W * 1.05, k), bw = W * 0.4;
        g.drawImage(B1, 0, 0); g.save(); g.beginPath(); g.rect(0, 0, Math.max(0, px), H); g.clip(); g.drawImage(B2, 0, 0); g.restore();
        g.fillStyle = RO; g.fillRect(px, 0, bw, H); g.fillStyle = "#7a130d"; g.fillRect(px + bw * 0.86, 0, bw * 0.14, H);
      } else if (tr === "circulo") {
        const k = expo(e), r = k * Math.hypot(W, H) * 0.56;
        g.drawImage(B1, 0, 0); g.save(); g.beginPath(); g.arc(W / 2, H / 2, r, 0, 7); g.clip(); g.drawImage(B2, 0, 0); g.restore();
        if (k < 0.98) { g.strokeStyle = RO; g.lineWidth = 10 * (1 - k) + 2; g.beginPath(); g.arc(W / 2, H / 2, r, 0, 7); g.stroke(); }
      } else if (tr === "pagina") {   // pasar página de dossier: la hoja anterior se levanta desde la esquina inferior derecha y deja ver la nueva, con sombra del pliegue
        const k = eio(e), x = lerp(W * 1.15, -W * 0.6, k), inc = H * 0.35;
        g.drawImage(B2, 0, 0);
        g.save(); g.beginPath(); g.moveTo(0, 0); g.lineTo(x + inc, 0); g.lineTo(x - inc, H); g.lineTo(0, H); g.closePath(); g.clip(); g.drawImage(B1, 0, 0); g.restore();
        const sg = g.createLinearGradient(x - 60, 0, x + 120, 0); sg.addColorStop(0, "rgba(0,0,0,0)"); sg.addColorStop(0.45, "rgba(0,0,0,0.45)"); sg.addColorStop(1, "rgba(0,0,0,0)");
        g.save(); g.fillStyle = sg; g.beginPath(); g.moveTo(x + inc - 40, 0); g.lineTo(x + inc + 160, 0); g.lineTo(x - inc + 160, H); g.lineTo(x - inc - 40, H); g.closePath(); g.fill();
        const rv = g.createLinearGradient(x - 120, 0, x, 0); rv.addColorStop(0, "rgba(232,226,212,0)"); rv.addColorStop(1, "rgba(232,226,212,0.85)"); g.fillStyle = rv; g.beginPath(); g.moveTo(x + inc - 110, 0); g.lineTo(x + inc, 0); g.lineTo(x - inc, H); g.lineTo(x - inc - 110, H); g.closePath(); g.fill(); g.restore();
      } else if (tr === "desliza") {   // expedientes que se deslizan sobre la mesa oscura: el anterior sale por la izquierda, el nuevo entra por la derecha con sombra
        const k = eio(e); g.fillStyle = "#16120f"; g.fillRect(0, 0, W, H);
        g.save(); g.translate(-W * 0.9 * k, 0); g.rotate(-0.025 * k); g.drawImage(B1, 0, 0); g.restore();
        g.save(); g.shadowColor = "rgba(0,0,0,0.7)"; g.shadowBlur = 40; g.shadowOffsetX = -14; g.translate(W * (1 - k), H * 0.02 * (1 - k)); g.rotate(0.03 * (1 - k)); g.drawImage(B2, 0, 0); g.restore();
      } else if (tr === "foco") {   // cambio de enfoque: la imagen anterior se desenfoca, la nueva entra desenfocada y se enfoca
        const k = eio(e), b1 = 22 * Math.min(1, k * 2), b2 = 22 * Math.min(1, (1 - k) * 2);
        g.save(); g.filter = `blur(${b1.toFixed(1)}px)`; g.drawImage(B1, 0, 0); g.restore();
        g.save(); g.globalAlpha = sstep2(k); g.filter = `blur(${b2.toFixed(1)}px)`; g.drawImage(B2, 0, 0); g.restore();
      } else if (tr === "fundido") {
        g.drawImage(B1, 0, 0); g.save(); g.globalAlpha = eio(e); g.drawImage(B2, 0, 0); g.restore();
      } else {
        g.save(); g.filter = `blur(${(16 * e).toFixed(1)}px)`; g.globalAlpha = 1 - e; g.drawImage(B1, 0, 0); g.restore();
        g.save(); g.filter = `blur(${(16 * (1 - e)).toFixed(1)}px)`; g.globalAlpha = e; g.drawImage(B2, 0, 0); g.restore();
      }
    }
    g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.filter = "none"; acabado(t);
    if (window.SUBS && !["marca", "fecha"].includes(p.tipo)) subtitulos(t);
    if (window.CAB && !["marca", "mapa", "cierre_tk"].includes(p.tipo)) cabecera(t);
  };
  function subtitulos(t) {
    const S = window.SUBS, c = S.find(c => t >= c.a - 0.05 && t < c.b + 0.25); if (!c) return;
    const tam = Math.round(W * 0.06), y = H * (window.SUBS_Y || 0.7);
    g.save(); g.font = SANS(tam, 900); g.textAlign = "left"; g.lineJoin = "round";
    const sp = g.measureText(" ").width, anch = c.ws.map(o => g.measureText(o.w).width);
    const lineas = [[]]; let w = 0; c.ws.forEach((o, i) => { if (w + anch[i] > W * 0.86 && lineas[lineas.length - 1].length) { lineas.push([]); w = 0; } lineas[lineas.length - 1].push(i); w += anch[i] + sp; });
    const ent = expo((t - c.a + 0.05) / 0.18);
    lineas.forEach((L, j) => {
      const tw = L.reduce((a, i) => a + anch[i] + sp, -sp); let x = W / 2 - tw / 2; const yy = y + j * tam * 1.18 + (1 - ent) * 20;
      L.forEach(i => { const o = c.ws[i], sig = c.ws[i + 1], activa = t >= o.a && t < (sig ? Math.min(o.b + 0.08, sig.a) : o.b + 0.08);
        g.globalAlpha = ent; g.lineWidth = tam * 0.16; g.strokeStyle = "rgba(0,0,0,0.92)"; g.strokeText(o.w, x, yy);
        g.fillStyle = activa ? ROV : (t >= o.a ? BL : "rgba(236,230,218,0.82)"); g.fillText(o.w, x, yy); x += anch[i] + sp; });
    });
    g.restore();
  }
  function cabecera(t) {
    const C0 = window.CAB, k = 1;
    if (C0.g) {   // titular gigante del TikTok: blanco y la(s) última(s) palabra(s) en rojo #FF2A2A, contorno negro, siempre arriba
      const w = C0.p.split(" "), nr = w.length > 3 ? 2 : 1, l1 = w.slice(0, w.length - nr).join(" "), l2 = w.slice(w.length - nr).join(" ");
      g.save(); g.textAlign = "center"; let s = Math.round(W * 0.115); g.font = SANS(s, 900);
      while (s > 60 && Math.max(g.measureText(l1).width, g.measureText(l2).width) > W * 0.9) { s -= 4; g.font = SANS(s, 900); }
      g.lineJoin = "round"; g.lineWidth = s * 0.16; g.strokeStyle = "rgba(0,0,0,0.92)"; const y = H * 0.1;
      g.strokeText(l1, W / 2, y); g.fillStyle = "#FFFFFF"; g.fillText(l1, W / 2, y);
      g.strokeText(l2, W / 2, y + s * 1.05); g.fillStyle = "#FF2A2A"; g.fillText(l2, W / 2, y + s * 1.05); g.restore(); return; }
    if (C0.d) { g.save(); g.textAlign = "center"; g.font = MAQ(Math.round(W * 0.036)); g.fillStyle = "rgba(240,234,222,0.85)"; g.shadowColor = "#000"; g.shadowBlur = 14; g.fillText(C0.p, W / 2, H * 0.065); g.restore(); return; }
    g.save(); g.textAlign = "center"; g.font = MAQ(Math.round(W * 0.03)); g.fillStyle = "rgba(236,230,218,0.9)"; g.shadowColor = "#000"; g.shadowBlur = 12;
    const y = H * 0.115; g.fillText(C0.t, W / 2, y);
    g.shadowBlur = 0; g.font = SANS(Math.round(W * 0.034), 900); const pw = g.measureText(C0.p).width + 34;
    g.fillStyle = RO; g.fillRect(W / 2 - pw / 2, y + 18, pw, W * 0.05); g.fillStyle = BL; g.fillText(C0.p, W / 2, y + 18 + W * 0.038);
    g.restore();
  }
  // contexto para módulos externos (tipos de plano propios de cada episodio: window.TIPOS)
  window.VC = { get g() { return g; }, get W() { return W; }, get H() { return H; }, get VERT() { return VERT; }, IM, cover, contain, cargar, cl, ease, easeOut, lerp, expo,
    eio: x => eio(x), MAQ, SANS, TIT, teclear: (t, lt, a, cps) => teclear(t, lt, a, cps), fondoOscuro: () => fondoOscuro(), BL, RO, GR, PAPEL, get ROV() { return ROV; } };
  window.iniciar = async function (w, h) {
    try { await Promise.all([document.fonts.load("60px Beb"), document.fonts.load("40px Mano")]); } catch (e) {}
    W = w; H = h; VERT = h > w; C = document.getElementById("c"); C.width = W; C.height = H; g = C.getContext("2d"); OFF = document.createElement("canvas"); OFF.width = W; OFF.height = H; og = OFF.getContext("2d"); [B1, B2, B3] = [0, 1, 2].map(() => { const c = document.createElement("canvas"); c.width = W; c.height = H; return c; });
    for (let k = 0; k < 6; k++) { const c = document.createElement("canvas"); c.width = W / 2; c.height = H / 2; const q = c.getContext("2d"), d = q.createImageData(c.width, c.height); for (let i = 0; i < d.data.length; i += 4) { const v = 128 + (Math.random() - 0.5) * 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; } q.putImageData(d, 0, 0); GRANO.push(c); }
    const srcs = new Set(); for (const p of window.PLAN) { for (const k of ["img", "fondo", "fondo_capa", "sujeto"]) if (p[k]) srcs.add(p[k]); for (const o of p.items || []) if (o.img) srcs.add(o.img); for (const o of p.piezas || []) if (o.img) srcs.add(o.img); } for (const o of (window.MEGA || {}).piezas || []) if (o.img) srcs.add(o.img);
    await Promise.all([...srcs].map(async s => { IM[s] = await cargar(window.BASE + s); }));
    await document.fonts.load("700 90px Tit"); await document.fonts.load("italic 800 90px Tit"); await document.fonts.load("40px Maq"); await document.fonts.load("900 90px Sans"); await document.fonts.load("800 90px Sans");
    window.frame(0); window.done = true;
  };
})();
