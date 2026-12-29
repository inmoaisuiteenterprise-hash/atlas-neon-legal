# plano3d.py: cámara libre sobre un plano con textura (papel, mapa, hielo). Sin grano animado. Lo usan hielo.py, hoja.py y mesa.py
import math, os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
W, H = 1920, 1080; FO = 2150.
_c = ['/tmp/out/f/', '/home/user/andree/fuentes8/', '/mnt/project-files/identidad_grafica/biblioteca/lib/fuentes/']
_ff = {}
def fuente(n, t):
    if (n, t) not in _ff: _ff[n, t] = ImageFont.truetype(next(c + n for c in _c if os.path.exists(c + n)), t)
    return _ff[n, t]
SANS, MONO, NEWS, NEWT = 'ibmplexsans_IBMPlexSans.ttf', 'ibmplexmono_IBMPlexMono-Medium.ttf', 'NewsreaderDisplay-Medium.ttf', 'NewsreaderText-Medium.ttf'
e3 = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (x - a) / (b - a)))); mz = lambda a, b, k: a + (b - a) * k
def senda(K):      # paso suave por claves (sin rebotes)
    x = np.array([k[0] for k in K], float); Y = np.array([k[1:] for k in K], float); h = np.diff(x); d = np.diff(Y, axis=0) / h[:, None]; m = np.zeros_like(Y)
    for i in range(1, len(x) - 1): a, b = d[i - 1], d[i]; w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; ok = a * b > 0; m[i] = np.where(ok, (w1 + w2) / (w1 / np.where(ok, a, 1) + w2 / np.where(ok, b, 1)), 0)
    if len(x) > 1: m[0], m[-1] = d[0] * .85, d[-1] * .85      # sin frenar a cero en los extremos: el corte cae en movimiento
    def g(t):
        t = min(max(t, x[0]), x[-1]); i = min(len(h) - 1, int(np.searchsorted(x, t, 'right') - 1)); u = (t - x[i]) / h[i]
        return (2 * u**3 - 3 * u**2 + 1) * Y[i] + (u**3 - 2 * u**2 + u) * h[i] * m[i] + (-2 * u**3 + 3 * u**2) * Y[i + 1] + (u**3 - u**2) * h[i] * m[i + 1]
    return g
_xx, _yy = np.meshgrid((np.arange(W, dtype=np.float32) + .5 - W / 2) / FO, (np.arange(H, dtype=np.float32) + .5 - H / 2) / FO)
def ejes(c):      # c = (u, v, log distancia, inclinación en grados, giro en grados). u a la derecha/este, v hacia abajo/sur
    tu, tv, lr, ph, ps = map(float, c); r = math.exp(lr); ph, ps = math.radians(ph), math.radians(ps); sp, cp, ss, cs = math.sin(ph), math.cos(ph), math.sin(ps), math.cos(ps)
    return (tu - ss * cp * r, tv + cs * cp * r, sp * r), (ss * cp, -cs * cp, -sp), (cs, ss, 0.), (-ss * sp, cs * sp, -cp)
def rayos(c):
    C, f, R, d = ejes(c); dz = np.minimum(f[2] + d[2] * _yy, -2e-3); t = C[2] / -dz
    return C[0] + t * (f[0] + R[0] * _xx + d[0] * _yy), C[1] + t * (f[1] + R[1] * _xx + d[1] * _yy), t, -dz
def proyecta(c, P):      # puntos (n,2) del plano → pantalla y profundidad
    C, f, R, d = ejes(c); q = np.column_stack([np.asarray(P, float) - C[:2], np.full(len(P), -C[2])]); z = q @ np.array(f); z_ = np.maximum(z, 1e-3); return np.column_stack([W / 2 + FO * (q @ np.array(R)) / z_, H / 2 + FO * (q @ np.array(d)) / z_]), z
def niveles(e, n=5):
    m = [e]
    for _ in range(n - 1): m.append(cv2.resize(m[-1], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
    return m
def muestra(m, c, c2, foco, esc=1., org=(0, 0), d2=(0, 0), coc_=15., borde=cv2.BORDER_REPLICATE, n=4):
    """m = niveles de la textura; esc = píxeles de textura por unidad; org = unidad del píxel (0,0); d2 = desplazamiento de la textura al fotograma siguiente"""
    U, V, t, dz = rayos(c); U2, V2, *_ = rayos(c2); mu, mv = (U2 - U - d2[0]) * .5, (V2 - V - d2[1]) * .5; q_ = t[:, :1]; pu = q_ / FO; pv = pu / np.maximum(dz[:, :1], .05); coc = np.abs(q_ - foco) / foco * coc_ * pu
    lod = np.clip(np.log2(np.maximum(pu * esc, 1e-3) + coc * esc * .55)[:, 0] + SESGO, 0, len(m) - 1); ch = 1 if m[0].ndim == 2 else m[0].shape[2]; out = np.zeros((H, W, ch), np.float32); mu = np.clip(mu, -60 * pu, 60 * pu); mv = np.clip(mv, -60 * pv, 60 * pv)
    for j in range(n):
        q = (j + .5) / n - .5; u = (U + q * mu + coc * .88 * math.cos(j * 2.4) - org[0]) * np.float32(esc); v = (V + q * mv + q * pv * .9 + coc * .88 * math.sin(j * 2.4) - org[1]) * np.float32(esc)
        for k in range(len(m)):
            f = np.maximum(0, 1 - np.abs(lod - k)); fi = np.nonzero(f > 0)[0]
            if not len(fi): continue
            a, b = fi[0], fi[-1] + 1; z = .5**k; e = cv2.remap(m[k], (u[a:b] * np.float32(z) + np.float32((z - 1) / 2)).astype(np.float32), (v[a:b] * np.float32(z) + np.float32((z - 1) / 2)).astype(np.float32), cv2.INTER_LINEAR, borderMode=borde); out[a:b] += e.reshape(b - a, W, ch) * (f[a:b, None, None] / n).astype(np.float32)
    return U, V, t, coc, pu, out
SESGO = float(os.environ.get('SESGO', 0))      # niveles de suavizado extra: evita el centelleo del detalle fino
TRAMA = ((np.random.default_rng(3).random((H, W, 1)) - .5) * 2 / 255).astype(np.float32)      # tramado fijo contra bandas
def texto(a, s, f, x, y, col=(232, 226, 214), al=1., anc='ls', velo=.55):      # rótulo con un velo suave propio
    if al <= 0: return a
    l, t, r, b = f.getbbox(s, anchor=anc); x0, y0, x1, y1 = int(x + l) - 90, int(y + t) - 70, int(x + r) + 90, int(y + b) + 70; X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if X1 <= X0 or Y1 <= Y0: return a
    L = Image.new('L', (X1 - X0, Y1 - Y0)); ImageDraw.Draw(L).text((x - X0, y - Y0), s, 255, f, anc); m = np.asarray(L, np.float32) / 255 * al
    if velo: q = np.zeros((y1 - y0, x1 - x0), np.float32); q[52:-52, 62:-62] = 1; q = cv2.GaussianBlur(q, (0, 0), 24)[Y0 - y0:Y0 - y0 + Y1 - Y0, X0 - x0:X0 - x0 + X1 - X0]; a[Y0:Y1, X0:X1] *= (1 - velo * al * q)[..., None]
    a[Y0:Y1, X0:X1] = a[Y0:Y1, X0:X1] * (1 - m[..., None]) + m[..., None] * np.array(col, np.float32) / 255; return a
def capa(a, m, col, al=1.): m = (m.astype(np.float32) / 255 * al)[..., None]; return a * (1 - m) + np.array(col, np.float32) / 255 * m
def video(ruta, f, n0, n1, pool):      # un MP4 por plano con los fotogramas exactos
    import subprocess; p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '13', '-pix_fmt', 'yuv420p', '-vf', 'scale=out_color_matrix=bt709', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', '-threads', '1', ruta], stdin=subprocess.PIPE)
    for b in pool.imap(f, range(n0, n1), 4): p.stdin.write(b)
    p.stdin.close(); assert p.wait() == 0
