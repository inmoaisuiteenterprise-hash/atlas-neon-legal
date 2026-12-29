# mesa.py: papel, foto o recorte sobre una mesa oscura, visto a ras con una lámpara baja y lápiz. Sin grano animado.
# hoja(tinta) o foto(imagen) → textura; pinta(m, c, cb, luces, trazos) → fotograma float 0..1. Unidades = píxeles de textura.
from plano3d import *
def _mesa(TY, TX, r): return cv2.resize(r.normal(0, 1, (TY // 60, TX // 3)).astype(np.float32), (TX, TY), interpolation=cv2.INTER_CUBIC)
def _monta(rgb, h, caja, r, TY, TX):      # color + relieve + máscara del papel, con la mesa alrededor
    x0, y0, x1, y1 = caja; ho = np.zeros((TY, TX), np.float32); ho[y0:y1, x0:x1] = 1; bo = cv2.GaussianBlur(ho, (0, 0), 1.2); ma = _mesa(TY, TX, r); so = cv2.resize(cv2.GaussianBlur(cv2.resize(ho, (TX // 8, TY // 8)), (0, 0), 9), (TX, TY)); me = (.085 + .012 * ma) * (1 - .75 * so)
    nx = -cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8 * bo + (1 - bo) * ma * .05; ny = -cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8 * bo; b = bo[..., None]; rgb = rgb * b + me[..., None] * (1 - b) * np.array([.95, .9, .85], np.float32)
    e = np.dstack([np.clip(rgb, 0, 1) * 255, np.clip(nx * 90 + 128, 0, 255), np.clip(ny * 90 + 128, 0, 255)]).astype(np.uint8); return niveles(e, 5)
def _ruido(r, TY, TX, s, a): n = r.normal(0, 1, (int(TY / s) + 2, int(TX / s) + 2)).astype(np.float32); n = cv2.resize(cv2.GaussianBlur(n, (0, 0), 1.1), (TX, TY), interpolation=cv2.INTER_CUBIC); return n / n.std() * a
def _fibras(r, TY, TX, n):
    q = np.zeros((TY // 2, TX // 2), np.uint8)
    for _ in range(n): x, y, a, l = r.uniform(0, TX / 2), r.uniform(0, TY / 2), r.uniform(0, 6.28), r.uniform(8, 34); cv2.line(q, (int(x), int(y)), (int(x + l * math.cos(a)), int(y + l * math.sin(a) * .5)), int(r.uniform(60, 200)), 1, cv2.LINE_AA)
    return cv2.resize(cv2.GaussianBlur(q, (0, 0), .7), (TX, TY)).astype(np.float32) / 255
def hoja(ti, caja, semilla=41):      # ti: tinta 0..1 sobre papel nuevo
    TY, TX = ti.shape; r = np.random.default_rng(semilla); ru = lambda s, a: _ruido(r, TY, TX, s, a); fib = _fibras(r, TY, TX, int(TY * TX / 960)); h = ru(2.2, .26) + ru(5, .13) + ru(26, .24) + fib * 1.1 - cv2.GaussianBlur(ti, (0, 0), 1.8) * 5 + ru(330, 26)
    al = (.86 + ru(40, .012) + ru(3, .010) - fib * .05) * (1 - np.clip(cv2.GaussianBlur(ti, (0, 0), .8) * (.93 + ru(5, .05)), 0, 1) * .88); return _monta(al[..., None] * np.array([1., .905, .76], np.float32), h, caja, r, TY, TX)
def foto(im, ancho=2600, borde=0, mar=500, relieve=.5, semilla=5):      # im: BGR de 8 bits (foto, diario, recorte). Devuelve (niveles, caja). borde: filo blanco de copia fotográfica
    if im.ndim == 2: im = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR)
    k = ancho / im.shape[1]; im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)[..., ::-1].astype(np.float32) / 255; hh, ww = im.shape[:2]; TX, TY = ww + 2 * (mar + borde), hh + 2 * (mar + borde); TX += TX % 16; TY += TY % 16; rgb = np.full((TY, TX, 3), .86, np.float32) * np.array([1, .95, .87], np.float32)
    o = mar + borde; rgb[o:o + hh, o:o + ww] = im * .90; r = np.random.default_rng(semilla); g = np.zeros((TY, TX), np.float32); g[o:o + hh, o:o + ww] = im.mean(2); h = _ruido(r, TY, TX, 3, .18 * relieve) + _ruido(r, TY, TX, 420, 26) + cv2.GaussianBlur(g, (0, 0), 1.5) * 1.2 * relieve
    caja = (mar, mar, mar + ww + 2 * borde, mar + hh + 2 * borde); return _monta(rgb, h, caja, r, TY, TX), caja
_rl = np.random.default_rng(7); _gr = cv2.GaussianBlur(_rl.normal(0, 1, (256, 2048)).astype(np.float32), (0, 0), 1.1); _gr /= _gr.std()
def _lapiz(a, U, V, pu, coc, tr, k):
    x0, x1, y = tr; x0 -= 14; x1 += 18
    if k <= 0: return
    fi = np.nonzero((V.min(1) < y + 40) & (V.max(1) > y - 40))[0]
    if not len(fi): return
    s_ = slice(fi[0], fi[-1] + 1); U, V, pu, coc = U[s_], V[s_], pu[s_], coc[s_]; xe = x0 + (x1 - x0) * k; yc = y + 5 * np.sin((U - x0) / 260 + y) + 2.2 * np.sin((U - x0) / 61 + 1) - 5 * (U - x0) / (x1 - x0); an = 8.5 + 1.6 * np.sin((U - x0) / 143 + 2); bl = 1.6 + pu * .8 + coc * .8
    m = np.clip((an - np.abs(V - yc)) / bl + .5, 0, 1) * np.clip((U - x0) / (10 + bl) + .5, 0, 1) * np.clip((xe - U) / (14 + bl) + .5, 0, 1); g = cv2.remap(_gr, np.mod(U * .9, 2047).astype(np.float32), np.mod(V * .9, 255).astype(np.float32), cv2.INTER_LINEAR); m = (m * np.clip(.86 + .20 * g, .35, 1) * .93)[..., None].astype(np.float32); a[s_] = a[s_] * (1 - m) + np.array([.80, .125, .09], np.float32) * m
def pinta(m, c, cb, luces, trazos=(), ambiente=1., paso=lambda I, U, V: I, coc_=15.):
    """c, cb = cámara de este fotograma y del siguiente (u, v, log distancia, inclinación, giro); luces = [(u, v, altura, radio, fuerza)]; trazos = [((x0, x1, y), avance 0..1)]"""
    U, V, t, coc, pu, q = muestra(m, c, cb, math.exp(c[2]), coc_=coc_); a = q[..., :3] / 255; nx = (q[..., 3] - 128) / 90; ny = (q[..., 4] - 128) / 90; I = np.zeros((H, W), np.float32); nl = np.sqrt(1 + nx * nx + ny * ny)
    for LU, LV, LZ, R, G in luces:
        if G <= 0: continue
        vx, vy = LU - U, LV - V; d2 = vx * vx + vy * vy; I += (G * np.clip((nx * vx + ny * vy + LZ) / (np.sqrt(d2 + LZ * LZ) * nl), 0, None) / (LZ / math.sqrt(LZ * LZ + (.45 * R)**2)) / (1 + d2 / (R * R))**1.7).astype(np.float32)
    I = paso(I, U, V)
    for tr, k in trazos: _lapiz(a, U, V, pu, coc, tr, k)
    a = a * (I[..., None] * np.array([1.06, .97, .84], np.float32) + np.array([.020, .030, .042], np.float32) * ambiente) + np.array([.006, .010, .014], np.float32); return np.clip(1 - np.exp(-1.55 * a), 0, 1)**.92
trazo = lambda t, p, q: (lambda k: k * k * (3 - 2 * k) * .35 + k * .65)(min(1, max(0, (t - p) / (q - p))))
