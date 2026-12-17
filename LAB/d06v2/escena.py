# LAB v2 · Demo 06 · Cómo se lee el mensaje de Arecibo (Blender/Cycles; rótulos en postproducción con anclas 3D).
# Datos: los 1.679 bits reales del mensaje (16-XI-1974), 73 filas × 23 columnas, en el orden de emisión.
# Objeto: un tablero de piezas (una por bit). Los «unos» se levantan 4 mm y son de hueso; los «ceros» quedan a ras, oscuros.
# Una luz rasante hace legible el relieve (sin texturas inventadas). Cada bloque se señala en rojo #FF2A2A cuando se nombra.
# Reparto por filas de los siete bloques (análisis propio; hay filas compartidas entre nucleótidos y hélice):
#   números 0–3 · números atómicos 5–9 · nucleótidos 11–29 · hélice 30–44 · figura humana 45–54 · sistema solar 56–59 · telescopio 60–72
# Uso: python3 escena.py OUT f0 f1 [--muestras N] [--prueba] [--fotogramas a,b] [--anclas]
import bpy, bmesh, math, os, sys, json
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "comun"))
import bl
from mathutils import Vector

AQUI = os.path.dirname(os.path.abspath(__file__))
OUT, F0, F1, opt = bl.argumentos()
TI = json.load(open(os.path.join(AQUI, "tiempos.json"))); DUR = TI["dur"]; LN = TI["lineas"]; NF = int(round(DUR * bl.FPS))
B = "".join(c for c in open(os.path.join(AQUI, "arecibo_bits.txt")).read() if c in "01"); assert len(B) == 1679
G = np.array([int(c) for c in B]).reshape(73, 23)
BLOQ = [(0, 3), (5, 9), (11, 29), (30, 44), (45, 54), (56, 59), (60, 72)]
S = bl.escena(opt["muestras"], opt["prueba"], NF, exposicion=-0.3)

# ---------- tablero ----------
P = 0.010; LADO = 0.0084; ALTO_UNO = 0.004
def xy(r, c): return ((c - 11) * P, (36 - r) * P)
pizarra = bl.mat("pizarra", (0.022, 0.023, 0.026), rug=0.72, var_rug=0.15, bump=0.04, escala_bump=300)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -0.006)); base = bpy.context.object; base.scale = (0.30, 0.82, 0.012)
bpy.ops.object.transform_apply(scale=True); base.data.materials.append(pizarra); bl.bisel(base, 0.002, 3)
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, -0.012)); suelo = bpy.context.object; suelo.data.materials.append(bl.mat("suelo", (0.005, 0.005, 0.006), rug=0.9))
# piezas: una malla con 1.679 prismas; cada pieza guarda (fila, columna, bit) para animarla
bm = bmesh.new(); piezas = []
for r in range(73):
    for c in range(23):
        x, y = xy(r, c); h = 0.0012
        vs = [bm.verts.new((x + sx * LADO / 2, y + sy * LADO / 2, z)) for z in (0.0, h) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): bm.faces.new([vs[i] for i in f])
        piezas.append((r, c, G[r, c]))
me = bpy.data.meshes.new("piezas"); bm.to_mesh(me); bm.free()
tab = bpy.data.objects.new("piezas", me); bl.enlaza(tab)
bv = tab.modifiers.new("bisel", "BEVEL"); bv.width = 0.0006; bv.segments = 2; bv.limit_method = "ANGLE"
NV = len(me.vertices); CO0 = np.zeros(NV * 3, np.float32); me.vertices.foreach_get("co", CO0); CO0 = CO0.reshape(-1, 3)
ARRIBA_V = (np.arange(NV) % 8) >= 4                                         # vértices superiores de cada pieza
PIEZA_V = np.arange(NV) // 8
FIL = np.array([p[0] for p in piezas]); BIT = np.array([p[2] for p in piezas])
# color por cara: atributo «tono» (0 = cero oscuro, 1 = uno hueso, 2 = uno señalado en rojo)
at = me.attributes.new("tono", "FLOAT", "FACE"); NF_ = len(me.polygons)
m = bpy.data.materials.new("pieza"); m.use_nodes = True; N = m.node_tree.nodes; Lk = m.node_tree.links; b = N["Principled BSDF"]
an = N.new("ShaderNodeAttribute"); an.attribute_name = "tono"; an.attribute_type = "GEOMETRY"
cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = "LINEAR"; E = cr.color_ramp.elements
E[0].position = 0.0; E[0].color = (0.035, 0.036, 0.040, 1); E[1].position = 0.5; E[1].color = (0.80, 0.76, 0.66, 1)
e2 = E.new(1.0); e2.color = (1.0, 0.024, 0.024, 1)
mr = N.new("ShaderNodeMath"); mr.operation = "MULTIPLY"; mr.inputs[1].default_value = 0.5
Lk.new(an.outputs["Fac"], mr.inputs[0]); Lk.new(mr.outputs[0], cr.inputs[0]); Lk.new(cr.outputs[0], b.inputs["Base Color"])
b.inputs["Roughness"].default_value = 0.45; b.inputs["Coat Weight"].default_value = 0.2
me.materials.append(m); tab.data.polygons.foreach_set("use_smooth", [False] * NF_)

# ---------- luz ----------
bl.luz("rasante", "AREA", 26, (-0.55, 0.35, 0.20), apunta=(0, 0, 0), color=(1.0, 0.92, 0.82), tam=0.25)
bl.luz("contra", "AREA", 10, (0.35, 0.75, 0.30), apunta=(0, 0, 0), color=(0.70, 0.80, 1.0), tam=0.6)
bl.luz("relleno", "AREA", 1.5, (0.1, -0.9, 0.8), apunta=(0, 0, 0), color=(1, 0.96, 0.9), tam=1.2)

# ---------- tiempos ----------
T_LEV = (LN[0][0] + 0.6, LN[0][1] + 0.4)             # los unos se levantan fila a fila durante la primera frase
TB = [LN[1][0], LN[2][0], LN[3][0] - 0.2, LN[3][0] + 0.6 * (LN[3][1] - LN[3][0]), LN[4][0], LN[5][0], LN[6][0]]   # inicio de cada bloque
def centro(k):
    r0, r1 = BLOQ[k]; x, y = xy((r0 + r1) / 2, 11); return Vector((x, y, 0.0))
def vista(t, k, dist, incl, gui, lens, parada, dy=0.0):
    T = centro(k) + Vector((0, dy, 0)); a, g = math.radians(incl), math.radians(gui)
    return (t, tuple(T + Vector((math.sin(a) * math.sin(g), -math.sin(a) * math.cos(g), math.cos(a))) * dist), tuple(T), lens, tuple(T), parada)
CK = [(0.0, (0.0, -0.15, 2.15), (0.0, 0.0, 0.0), 50, (0.0, 0.0, 0.0), True),
      (T_LEV[1], (0.05, -0.35, 1.85), (0.0, 0.02, 0.0), 50, (0.0, 0.02, 0.0), False),
      vista(TB[0] + 0.3, 0, 0.42, 38, -14, 50, False), vista(TB[1] + 0.3, 1, 0.42, 36, -6, 50, False),
      vista(TB[2] + 0.5, 2, 0.58, 34, 8, 50, False), vista(TB[3] + 0.4, 3, 0.55, 34, 12, 50, False),
      vista(TB[4] + 0.5, 4, 0.50, 32, -8, 50, False), vista(TB[5] + 0.4, 5, 0.45, 36, -12, 50, False),
      vista(TB[6] + 0.6, 6, 0.52, 34, 6, 50, False),
      (DUR, (0.08, -0.62, 1.75), (0.0, -0.03, 0.0), 50, (0.0, -0.03, 0.0), True)]
CAM = bl.Camara(S, CK, fstop=3.2, arriba=(0, 1, 1))

def estado(t):
    """Altura de cada pieza y su tono en el instante t."""
    filas_lev = (t - T_LEV[0]) / (T_LEV[1] - T_LEV[0]) * 73
    lev = np.clip((filas_lev - FIL) / 2.5, 0, 1); lev = lev * lev * (3 - 2 * lev)
    h = 0.0012 + BIT * lev * ALTO_UNO
    tono = BIT * lev * 1.0
    for k, (r0, r1) in enumerate(BLOQ):
        if TB[k] <= t:
            fin = TB[k + 1] if k + 1 < len(TB) else LN[-1][1] + 0.3
            on = min(1, (t - TB[k]) / 0.5) * (1 - min(1, max(0, (t - fin) / 0.6)) * 0.85)
            sel = (FIL >= r0) & (FIL <= r1); tono = np.where(sel, tono * (1 + on), tono)
    return h, tono
def preparar(t):
    h, tono = estado(t)
    co = CO0.copy(); co[ARRIBA_V, 2] = h[PIEZA_V[ARRIBA_V]]; me.vertices.foreach_set("co", co.ravel()); me.update()
    at.data.foreach_set("value", np.repeat(tono, 6).astype(np.float32))
    CAM.aplica(t)
def anclas(t):
    out = {}
    for k, (r0, r1) in enumerate(BLOQ):
        xl, y0 = xy(r0 - 0.5, -0.5); xr, y1 = xy(r1 + 0.5, 22.5)
        out[k] = [bl.proyecta(S, CAM.o, (xl, y0, 0.002)), bl.proyecta(S, CAM.o, (xr, y0, 0.002)), bl.proyecta(S, CAM.o, (xl, y1, 0.002)), bl.proyecta(S, CAM.o, (xr, y1, 0.002))]
    return out
bl.bucle(S, OUT, F0, F1, opt, preparar, anclas=anclas)
