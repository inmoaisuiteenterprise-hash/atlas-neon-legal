# LAB v2 · Demo 04 · Linterna de archivo sobre el testamento de Nobel (Blender/Cycles).
# Documento real: testamento de Alfred Nobel, París, 27-XI-1895 (Wikimedia Commons, dominio público). Pliego abierto:
# última página a la izquierda, primera a la derecha. Líneas leídas a tamaño real antes de señalarlas (coordenadas en px del
# escaneo de 2965×2056, comprobadas sobre recortes):
#   p.1  «Testament» · «Jag undertecknad Alfred Bernhard / Nobel förklarar härmed efter moget / betänkande min yttersta vilja…»
#   p.4  «Detta testamente är hittills det enda giltiga / och upphäfver alla mina föregående testamentariska…»
#        «Paris den 27 November 1895» · firma · «…med fullt förstånd / och af fri vilja undertecknat…» · cuatro testigos.
# El párrafo entre la frase de validez y la fecha no se narra ni se señala: la linterna lo cruza atenuada y sin detenerse.
# Luz: una linterna física (foco de cono estrecho y fuente pequeña) que el narrador «lleva»: su mancha sigue la tinta que se lee.
# Subrayados: lápiz rojo (#FF2A2A) pintado EN el papel (se deforma con él y recibe la misma luz), al ritmo exacto de las palabras.
# Cámara: lectura que baja por la página (la cámara se desliza como quien recorre un texto), cruce del pliego, bajada a la
# fecha y la firma, y retirada para ver a los cuatro testigos.
# Uso: python3 escena.py OUT f0 f1 [--muestras N] [--prueba] [--fotogramas a,b]
import bpy, math, os, sys, json
import numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "comun"))
import bl
from mathutils import Vector

AQUI = os.path.dirname(os.path.abspath(__file__))
OUT, F0, F1, opt = bl.argumentos()
TEX = os.path.join(AQUI, "..", "d02_capas", "tex", "testamento_nobel_1895.jpg")
TI = json.load(open(os.path.join(AQUI, "tiempos.json")))
DUR = TI["dur"]; PW = TI["palabras"]; NF = int(round(DUR * bl.FPS))
S = bl.escena(opt["muestras"], opt["prueba"], NF, exposicion=-0.2)
S.cycles.max_bounces = 5

# ---------- mesa y pared (nogal procedural, como en la demo 02 v2) ----------
def madera():
    m = bpy.data.materials.new("nogal"); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, 9.0, 1.0)
    wv = N.new("ShaderNodeTexWave"); wv.wave_type = "RINGS"; wv.inputs["Scale"].default_value = 3.0; wv.inputs["Distortion"].default_value = 9; wv.inputs["Detail"].default_value = 6
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 40; nz.inputs["Detail"].default_value = 8
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.030, 0.014, 0.007, 1); cr.color_ramp.elements[1].color = (0.115, 0.058, 0.028, 1)
    mx = N.new("ShaderNodeMath"); mx.operation = "MULTIPLY_ADD"; mx.inputs[1].default_value = 0.8
    L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], wv.inputs[0]); L.new(tc.outputs["Object"], nz.inputs[0])
    L.new(wv.outputs["Fac"], mx.inputs[0]); L.new(nz.outputs["Fac"], mx.inputs[2]); L.new(mx.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], b.inputs["Base Color"])
    rr = N.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.22; rr.inputs["To Max"].default_value = 0.42
    L.new(nz.outputs["Fac"], rr.inputs[0]); L.new(rr.outputs[0], b.inputs["Roughness"]); b.inputs["Coat Weight"].default_value = 0.35; b.inputs["Coat Roughness"].default_value = 0.18
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.08; L.new(wv.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    return m
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.2, -0.02)); mesa = bpy.context.object; mesa.name = "mesa"
mesa.scale = (2.4, 1.4, 0.04); bpy.ops.object.transform_apply(scale=True); mesa.data.materials.append(madera()); bl.bisel(mesa, 0.006, 3)

# ---------- el pliego: papel con grosor, pliegue central y bordes curvados; subrayado pintado en el propio papel ----------
DW, DH = 2965, 2056; ANCHO = 0.44; ALTO = ANCHO * DH / DW
m, tx = bl.mat_imagen("testamento", TEX, rug=0.7, bump=0.25)
N = m.node_tree.nodes; Lk = m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Specular IOR Level"].default_value = 0.3
OV = "/tmp/d04v2_lapiz_%d.png" % os.getpid()
cv2.imwrite(OV, np.zeros((DH // 2, DW // 2), np.uint8))
ov = N.new("ShaderNodeTexImage"); ov.image = bpy.data.images.load(OV); ov.image.colorspace_settings.name = "Non-Color"; ov.extension = "CLIP"
mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["B"].default_value = (1.0, 0.024, 0.024, 1)   # #FF2A2A en lineal
Lk.new(tx.outputs["Color"], mx.inputs["A"]); Lk.new(ov.outputs["Color"], mx.inputs["Factor"]); Lk.new(mx.outputs["Result"], b.inputs["Base Color"])
bpy.ops.mesh.primitive_grid_add(x_subdivisions=90, y_subdivisions=63, size=1)
hojao = bpy.context.object; hojao.name = "pliego"; hojao.scale = (ANCHO, ALTO, 1); bpy.ops.object.transform_apply(scale=True)
hw, hh = ANCHO / 2, ALTO / 2
def alzado(x, y): return 0.0035 * (abs(x) / hw) ** 4 + 0.00175 * (abs(y) / hh) ** 6 + 0.0018 * (1 - math.exp(-(x / 0.012) ** 2))
for v in hojao.data.vertices: v.co.z = alzado(v.co.x, v.co.y)
hojao.data.materials.append(m); bl.suave(hojao, 60)
so = hojao.modifiers.new("grosor", "SOLIDIFY"); so.thickness = 0.00022; so.offset = -1
hojao.location = (0.0, 0.0, 0.0008); hojao.rotation_euler = (0, 0, math.radians(-2.0))
bpy.context.view_layer.update()
def P(px, py, dz=0.0):
    x, y = (px / DW - 0.5) * ANCHO, (0.5 - py / DH) * ALTO
    return hojao.matrix_world @ Vector((x, y, alzado(x, y) + dz))

# ---------- subrayados: [x0,y0,x1,y1] en px del escaneo; cada clave se dibuja durante su palabra narrada ----------
SUB = {"testamento": [[2080, 228, 2414, 228]],
       "firmante": [[1760, 332, 2190, 332]], "nombre": [[2228, 332, 2814, 332], [1671, 398, 1879, 398]],
       "reflexion": [[2393, 398, 2857, 398], [1665, 458, 2025, 458]], "voluntad": [[2060, 458, 2535, 458]],
       "unico": [[300, 462, 1417, 462]], "anula": [[225, 518, 1417, 518]],
       "fecha": [[800, 878, 1430, 870], [840, 926, 962, 924]], "firma": [[860, 966, 1440, 966]],
       "testigos": [[200, 1372, 660, 1372], [740, 1360, 1300, 1360], [120, 1545, 580, 1545], [820, 1578, 1200, 1578]],
       "juicio": [[1080, 1100, 1440, 1100]], "libre": [[200, 1152, 660, 1152]]}
rng = np.random.default_rng(7)
GRANO = cv2.GaussianBlur(rng.random((DH // 2, DW // 2)).astype(np.float32), (0, 0), 0.8); GRANO = 0.70 + 0.30 * (GRANO - GRANO.min()) / (np.ptp(GRANO) + 1e-6)
def lapiz(t):
    """Máscara del lápiz rojo en el instante t (mitad de resolución del escaneo). Trazo a mano: grosor y presión variables."""
    c = np.zeros((DH // 2, DW // 2), np.float32); cabeza = None
    for k, segs in SUB.items():
        a, b_ = PW[k]; lon = [math.dist(s[:2], s[2:]) for s in segs]; tot = sum(lon)
        f = bl.eio((t - a) / max(0.25, b_ - a)) if t > a else 0.0
        if f <= 0: continue
        resto = f * tot
        for j, (s, l) in enumerate(zip(segs, lon)):
            if resto <= 0: break
            g = min(1.0, resto / l); resto -= l; n = max(2, int(l / 12 * g))
            for i in range(n):
                u0, u1 = i / n * g, (i + 1) / n * g; uu = (u0 + u1) / 2
                x0, y0 = s[0] + (s[2] - s[0]) * u0, s[1] + (s[3] - s[1]) * u0 + 2.2 * math.sin(7.3 * u0 + j + len(k))
                x1, y1 = s[0] + (s[2] - s[0]) * u1, s[1] + (s[3] - s[1]) * u1 + 2.2 * math.sin(7.3 * u1 + j + len(k))
                presion = min(1.0, uu / 0.06, (1 - uu) / 0.05 if g >= 1 else 1.0) * (0.85 + 0.15 * math.sin(11 * uu + j))
                cv2.line(c, (int(round(x0 * 2)), int(round(y0 * 2))), (int(round(x1 * 2)), int(round(y1 * 2))), float(presion), 4, cv2.LINE_AA, 2)
            if g < 1 or (j == len(segs) - 1 and f < 1): cabeza = (s[0] + (s[2] - s[0]) * g, s[1] + (s[3] - s[1]) * g)
    return np.clip(c * GRANO, 0, 1), cabeza

# ---------- luz: la linterna (foco estrecho, fuente pequeña, cálido) + penumbra de la sala ----------
LAMP = bl.luz("linterna", "SPOT", 0, (0, -0.2, 0.4), apunta=(0, 0, 0), color=(1.0, 0.80, 0.58), tam=0.012, angulo_cono=26, difuminado=0.85)
bl.luz("sala", "AREA", 1.2, (0.9, 1.0, 0.8), apunta=(0, 0, 0), color=(0.62, 0.72, 0.95), tam=1.6)
bl.luz("rebote", "AREA", 0.35, (0.0, -1.0, 0.5), apunta=(0, 0, 0), color=(1.0, 0.9, 0.8), tam=1.0)
pared = bl.mat("pared", (0.018, 0.017, 0.016), rug=0.9, var_rug=0.05)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 1.6, 0.5), rotation=(math.radians(90), 0, 0)); bpy.context.object.scale = (8, 3, 1); bpy.context.object.data.materials.append(pared)

# objetivos de la linterna (px) y su intensidad: [(t, px, py, W, parada)]
def w(k, i=0): return PW[k][i]
CEN = {k: (sum((s[0] + s[2]) / 2 for s in v) / len(v), sum((s[1] + s[3]) / 2 for s in v) / len(v) - 25) for k, v in SUB.items()}
LZ = [(0.0, 1480, 760, 0.0, 1.0, True), (1.2, 2050, 300, 7.0, 1.0, False), (w("testamento") - 0.2, 2245, 205, 8.0, 1.0, True), (w("testamento", 1) + 0.6, 2245, 215, 8.0, 1.0, True),
      (w("firmante") - 0.3, 1800, 315, 8.0, 1.0, False), (w("voluntad", 1) + 0.2, 2300, 445, 8.0, 1.0, True),
      (w("unico") - 0.4, 360, 440, 7.0, 1.0, False), (w("anula", 1) + 0.1, 1380, 505, 8.0, 1.0, True),
      (w("anula", 1) + 0.9, 1250, 690, 2.2, 1.0, False), (w("fecha") - 0.1, 820, 860, 8.0, 1.0, False), (w("fecha", 1), 1200, 890, 8.5, 1.0, True),
      (w("firma"), 900, 945, 8.5, 1.0, False), (w("firma", 1) + 0.3, 1420, 950, 8.5, 1.0, True),
      (w("testigos"), 700, 1430, 6.0, 1.45, False), (w("testigos", 1) + 0.2, 760, 1460, 6.0, 1.45, True),
      (w("juicio") - 0.2, 1150, 1080, 8.0, 1.0, False), (w("libre", 1) + 0.2, 560, 1140, 8.0, 1.0, True), (DUR - 0.6, 760, 1250, 6.5, 1.45, True), (DUR, 760, 1250, 6.0, 1.45, True)]

# ---------- cámara: (t, objetivo px, distancia, inclinación desde la vertical, guiñada, focal, parada) ----------
def vista(t, px, py, dist, incl, gui, lens, parada):
    T = P(px, py); a, g = math.radians(incl), math.radians(gui)
    off = Vector((math.sin(a) * math.sin(g), -math.sin(a) * math.cos(g), math.cos(a))) * dist
    return (t, tuple(T + off), tuple(T), lens, tuple(T), parada)
CK = [vista(0.0, 1500, 700, 0.70, 48, -6, 40, True),
      vista(w("testamento") - 0.3, 2230, 260, 0.30, 38, 4, 55, False),
      vista(w("firmante"), 2000, 330, 0.30, 36, 2, 55, False),
      vista(w("voluntad", 1), 2280, 440, 0.30, 36, 4, 55, False),          # la cámara baja por las líneas mientras se leen
      vista(w("unico") - 0.1, 600, 470, 0.33, 37, -4, 55, False),          # cruce del pliego (travelling sobre el lomo)
      vista(w("anula", 1) + 0.2, 1050, 520, 0.33, 37, -2, 55, False),
      vista(w("fecha") - 0.2, 1000, 880, 0.30, 36, 2, 58, False),          # bajada continua: el párrafo intermedio pasa sin detenerse
      vista(w("firma", 1) + 0.2, 1170, 930, 0.26, 34, 3, 62, True),
      vista(w("testigos") + 0.2, 760, 1380, 0.52, 40, -3, 50, False),       # retirada: se ven los cuatro testigos
      vista(w("juicio"), 880, 1180, 0.40, 38, -2, 52, False),
      vista(DUR, 820, 1260, 0.56, 42, -5, 48, True)]
CAM = bl.Camara(S, CK, fstop=2.8)

def preparar(t):
    tl = bl.hermite([(k[0], (k[1], k[2], k[3], k[4]), k[5]) for k in LZ], t)
    lap, cab = lapiz(t)
    px, py = (cab if cab is not None else (tl[0], tl[1]))
    if cab is not None: px, py = 0.55 * px + 0.45 * tl[0], 0.55 * py + 0.45 * tl[1]     # la mano sigue el lápiz, con inercia
    obj = P(px, py); pos = obj + Vector((-0.06, -0.20, 0.34)) * tl[3]
    LAMP.location = pos; LAMP.rotation_euler = (obj - pos).to_track_quat("-Z", "Y").to_euler()
    LAMP.data.energy = 0.6 * max(0.0, tl[2]) * tl[3] ** 2 * (1 - 0.03 * math.sin(t * 2.1))       # leve vida de la llama/pila, sin parpadeo
    cv2.imwrite(OV, (lap * 255).astype(np.uint8)); ov.image.reload()
    CAM.aplica(t)
bl.bucle(S, OUT, F0, F1, opt, preparar)
