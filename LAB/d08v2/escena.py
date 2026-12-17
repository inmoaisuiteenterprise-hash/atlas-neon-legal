# LAB v2 · Demo 08 · Sistema tipográfico propio en 3D: la ficha técnica del mensaje de Arecibo (Blender/Cycles).
# Sistema (fuentes OFL): TÍTULO/CIFRA = Source Serif 4 Display Semibold (extruida, de hueso) · INFORMACIÓN = IBM Plex Sans
# Condensed Medium en versalitas espaciadas (impresa a ras) · TÉCNICO = IBM Plex Mono (unidades, fechas, operaciones).
# Acento único: regla roja #FF2A2A bajo la cifra que se nombra. Sin neón, sin brillos añadidos, sin plantillas.
# Datos verificados: 16-XI-1974 · 2.380 MHz · 450 kW · 1.679 bits a 10 bit/s → 167,9 s (menos de tres minutos).
# Puesta en escena: las piezas de tipo yacen sobre una mesa en la penumbra; una luz cenital estrecha «lee» cada ficha cuando
# la voz la nombra y la cámara se desliza a ras de mesa de una a otra (travelling lateral con cambio de foco).
# Uso: python3 escena.py OUT f0 f1 [--muestras N] [--prueba] [--fotogramas a,b]
import bpy, math, os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "comun"))
import bl
from mathutils import Vector

AQUI = os.path.dirname(os.path.abspath(__file__)); FU = os.path.join(AQUI, "..", "comun", "fuentes")
OUT, F0, F1, opt = bl.argumentos()
TI = json.load(open(os.path.join(AQUI, "tiempos.json"))); DUR = TI["dur"]; LN = TI["lineas"]; NF = int(round(DUR * bl.FPS))
S = bl.escena(opt["muestras"], opt["prueba"], NF, exposicion=-0.2)
FT = {k: bpy.data.fonts.load(os.path.join(FU, f)) for k, f in
      {"cifra": "SourceSerif4Display-Semibold.ttf", "info": "IBMPlexSansCondensed-Medium.ttf", "tec": "IBMPlexMono-Regular.ttf"}.items()}

# ---------- mesa: papel de lino gris muy oscuro sobre tablero ----------
mesa_m = bl.mat("lino", (0.030, 0.030, 0.032), rug=0.85, var_rug=0.1, bump=0.05, escala_bump=900)
bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, 0)); bpy.context.object.data.materials.append(mesa_m)
HUESO = bl.mat("hueso", (0.80, 0.77, 0.69), rug=0.38, var_rug=0.08, clearcoat=0.15)
GRIS = bl.mat("gris_impreso", (0.48, 0.47, 0.45), rug=0.7)
ROJO = bl.mat("rojo", (1.0, 0.024, 0.024), rug=0.5)

def texto(s, fuente, tam, loc, extr=0.0, mat=HUESO, alin="LEFT", esp=1.0):
    c = bpy.data.curves.new("t", "FONT"); c.body = s; c.font = FT[fuente]; c.size = tam; c.align_x = alin; c.space_character = esp
    c.extrude = extr; c.bevel_depth = 0.0; c.bevel_resolution = 2
    o = bpy.data.objects.new("t", c); bl.enlaza(o); o.location = Vector(loc) + Vector((0, 0, extr + 0.0003)); o.data.materials.append(mat); return o
def regla(x0, x1, y):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, y, 0.0006)); o = bpy.context.object
    o.scale = (x1 - x0, 0.0035, 0.0012); o.data.materials.append(ROJO); return o

# ---------- fichas (de izquierda a derecha, separadas 0,62 m) ----------
FICHAS = [("16 · XI · 1974", "FECHA DE EMISIÓN", "1974-11-16 · Arecibo"),
          ("2.380", "FRECUENCIA", "MHz"),
          ("450", "POTENCIA", "kW"),
          ("1.679", "BITS · A 10 BIT/S", "1.679 = 73 × 23"),
          ("< 3 min", "DURACIÓN", "1.679 ÷ 10 = 167,9 s")]
DX = 0.62; reglas = []; centros = []
for i, (cifra, info, tec) in enumerate(FICHAS):
    x = i * DX; tam = 0.085 if i == 0 else 0.12
    c = texto(cifra, "cifra", tam, (x, 0.0, 0.0), extr=0.006)
    bpy.context.view_layer.update(); ev = c.evaluated_get(bpy.context.evaluated_depsgraph_get()); w = max(v[0] for v in ev.bound_box) - min(v[0] for v in ev.bound_box)
    texto(info, "info", 0.034, (x, 0.105 if i else 0.085, 0.0), mat=GRIS, esp=1.25)
    if i in (1, 2): texto(tec, "tec", 0.05, (x + w + 0.02, 0.0, 0.0), extr=0.003)
    else: texto(tec, "tec", 0.034, (x, -0.075, 0.0), mat=GRIS)
    r = regla(x, x + w, -0.025 if i in (1, 2) else -0.025); r.scale.x = 0.0001; reglas.append((r, w, x)); centros.append(Vector((x + w / 2, 0.02, 0.0)))

# ---------- luz: cenital estrecha que «lee» cada ficha + contraluz fría rasante + penumbra ----------
LEE = bl.luz("lectura", "SPOT", 0, (0, 0, 0.9), apunta=(0, 0, 0), color=(1.0, 0.90, 0.76), tam=0.05, angulo_cono=38, difuminado=0.8)
bl.luz("rasante", "AREA", 6, (1.2, 1.2, 0.12), apunta=(1.2, 0, 0), color=(0.70, 0.80, 1.0), tam=0.8)
SALA = bl.luz("sala", "AREA", 0.8, (1.2, -1.5, 1.4), apunta=(1.2, 0, 0), color=(1, 0.96, 0.9), tam=3.0)

TA = [LN[k][0] for k in range(5)]
def vista(t, i, dist, incl, gui, lens, parada):
    T = centros[i]; a, g = math.radians(incl), math.radians(gui)
    return (t, tuple(T + Vector((math.sin(a) * math.sin(g), -math.sin(a) * math.cos(g), math.cos(a))) * dist), tuple(T), lens, tuple(T), parada)
CK = [vista(0.0, 0, 1.15, 64, -18, 50, True)]
for i in range(5):
    CK.append(vista(TA[i] + 0.25, i, 0.90 if i == 0 else 0.66, 58, -10 + 4 * i, 50, False))
    CK.append(vista((LN[i][1] + 0.15) if i < 4 else DUR - 1.6, i, 0.84 if i == 0 else 0.62, 57, -8 + 4 * i, 52, i == 4))
CK.append((DUR, (-0.80, -1.35, 0.95), (1.40, 0.05, 0.0), 35, (0.9, 0.0, 0.0), True))
CAM = bl.Camara(S, CK, fstop=2.0)

def preparar(t):
    CAM.aplica(t)
    # la luz de lectura viaja a la ficha nombrada (ligeramente antes de la palabra, como quien apunta)
    pos = bl.hermite(sorted([(TA[i] - 0.3, tuple(centros[i]), True) for i in range(5)] + [(LN[i][1], tuple(centros[i]), True) for i in range(4)]) + [(DUR, tuple(centros[4]), True)], t)
    P = Vector(pos); LEE.location = P + Vector((-0.08, -0.15, 0.85)); LEE.rotation_euler = (P - LEE.location).to_track_quat("-Z", "Y").to_euler()
    LEE.data.energy = 30 * bl.eio(t / 0.9) * (1 - 0.5 * bl.eio((t - (DUR - 1.6)) / 1.4))
    SALA.data.energy = 0.8 + 14.0 * bl.eio((t - (DUR - 1.8)) / 1.6)     # al final la sala se aclara: se ve la ficha completa
    for i, (r, w, x) in enumerate(reglas):
        u = bl.eio((t - TA[i] - 0.15) / 0.7); r.scale.x = max(1e-4, u); r.location.x = x + w * u / 2
        r.dimensions = (max(1e-5, w * u), 0.0035, 0.0012)
bl.bucle(S, OUT, F0, F1, opt, preparar)
