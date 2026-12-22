# LAB v3 · Demo 03 (v2 + lupa de cristal real sobre el cohete: aumento óptico por refracción, no un zoom) · Paralaje con planos reales sobre una copia fotográfica (Blender/Cycles).
# Foto: «Dr. Robert H. Goddard and a liquid oxygen-gasoline rocket in the frame from which it was fired on March 16, 1926»,
# NASA GSFC, GSFC_20171208_Archive_e002224 (dominio público, obra del Gobierno de EE. UU.).
# Qué se separa y por qué: SOLO las tablas apoyadas en primer término (borde recto y limpio, máscara de la v1 afinada con GrabCut).
# Goddard sostiene una pata del bastidor y los tubos del bastidor cruzan el árbol: separar esos planos obligaría a inventar
# píxeles detrás de líneas finas, así que persona, bastidor, árbol y cielo siguen en la misma placa, sin deformar.
# Puesta en escena: la copia está sobre una mesa bajo un flexo; la cámara se eleva hasta quedar perpendicular a la copia.
# En ese instante el recorte de las tablas se separa de la copia SIN cambiar su proyección (invisible para el espectador);
# a partir de ahí, el travelling revela una profundidad real (geometría y desenfoque ópticos, no un zoom sobre una imagen plana).
# El hueco que puede descubrirse detrás de las tablas está limitado a lo que se reconstruyó en la v1 (franja de ≤ 70 px).
# Uso: python3 escena.py OUT f0 f1 [--muestras N] [--prueba] [--fotogramas a,b]
import bpy, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "comun"))
import bl
from mathutils import Vector, Matrix

AQUI = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(AQUI, "tex")
OUT, F0, F1, opt = bl.argumentos()
DUR = 22.0; NF = int(DUR * bl.FPS)
S = bl.escena(opt["muestras"], opt["prueba"], NF, exposicion=-0.4)
S.cycles.max_bounces = 8; S.cycles.transmission_bounces = 8

# ---------- mesa ----------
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
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.25, -0.02)); mesa = bpy.context.object
mesa.scale = (2.4, 1.4, 0.04); bpy.ops.object.transform_apply(scale=True); mesa.data.materials.append(madera()); bl.bisel(mesa, 0.006, 3)
pared = bl.mat("pared", (0.018, 0.017, 0.016), rug=0.9, var_rug=0.05)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 1.0, 0.5), rotation=(math.radians(90), 0, 0)); bpy.context.object.scale = (8, 3, 1); bpy.context.object.data.materials.append(pared)

# ---------- la copia: papel baritado mate con margen blanco; imagen de 18 cm de ancho ----------
IW, IH = 3297, 4296; AW = 0.18; AH = AW * IH / IW; Z0 = 0.0006
papel = bl.mat("papel_copia", (0.78, 0.76, 0.71), rug=0.55, var_rug=0.08)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.0002)); borde = bpy.context.object; borde.scale = (AW + 0.014, AH + 0.014, 0.0004)
bpy.ops.object.transform_apply(scale=True); borde.data.materials.append(papel)
def plano_imagen(nombre, ruta, esquinas, alfa=False):
    m, t = bl.mat_imagen(nombre, ruta, rug=0.5, bump=0.05)
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Coat Weight"].default_value = 0.12; b.inputs["Coat Roughness"].default_value = 0.35
    if alfa: m.node_tree.links.new(t.outputs["Alpha"], b.inputs["Alpha"]); t.image.alpha_mode = "STRAIGHT"
    me = bpy.data.meshes.new(nombre); me.from_pydata([tuple(p) for p in esquinas], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(); [setattr(uv.data[i], "uv", c) for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)])]
    o = bpy.data.objects.new(nombre, me); bl.enlaza(o); me.materials.append(m); return o
def L(px, py, z=Z0): return Vector(((px / IW - 0.5) * AW, (0.5 - py / IH) * AH, z))
foto = plano_imagen("foto", os.path.join(TEX, "placa.jpg"), [L(0, IH), L(IW, IH), L(IW, 0), L(0, 0)])
X1, Y0 = [int(v) for v in open(os.path.join(TEX, "tablas_caja.txt")).read().split()[:2]]
TAB = [L(0, IH), L(X1, IH), L(X1, Y0), L(0, Y0)]           # esquinas del recorte de las tablas sobre la copia
tablas = plano_imagen("tablas", os.path.join(TEX, "tablas.png"), TAB, alfa=True)
tablas.visible_shadow = False

# ---------- luz: flexo cálido desde arriba a la izquierda, sala fría, relleno mínimo ----------
FLEXO = bl.luz("flexo", "SPOT", 38, (-0.38, 0.10, 0.55), apunta=(0.0, 0.0, 0.0), color=(1.0, 0.84, 0.64), tam=0.08, angulo_cono=48, difuminado=0.7)
SALA = bl.luz("sala", "AREA", 3, (0.8, 0.9, 0.9), apunta=(0, 0, 0), color=(0.66, 0.76, 1.0), tam=1.4)
bl.luz("relleno", "AREA", 0.8, (0.2, -1.0, 0.5), apunta=(0, 0, 0), color=(1.0, 0.95, 0.9), tam=1.0)


# ---------- v3: lupa de lectura (cristal real, IOR 1,52; aro y mango de latón) ----------
VIDRIO = bpy.data.materials.new("vidrio"); VIDRIO.use_nodes = True; bv = VIDRIO.node_tree.nodes["Principled BSDF"]
bv.inputs["Base Color"].default_value = (0.97, 0.985, 0.98, 1); bv.inputs["Roughness"].default_value = 0.0; bv.inputs["IOR"].default_value = 1.52
bv.inputs["Transmission Weight"].default_value = 1.0; bv.inputs["Specular IOR Level"].default_value = 0.12   # lente con tratamiento antirreflejo
# v4: lente biconvexa de superficies ESFÉRICAS (como una lupa real), no una esfera aplastada: focal conocida y sin deformación en el centro.
AP, RC, CANTO = 0.021, 0.062, 0.0016                       # radio útil, radio de curvatura de cada cara y grosor del canto (m)
FOCAL = RC / (2 * (1.52 - 1))                              # ≈ 59,6 mm (lente delgada)
def lente_biconvexa(anillos=48, seg=128):
    zc = math.sqrt(RC * RC - AP * AP); perfil = []
    for i in range(anillos + 1): r = AP * i / anillos; perfil.append((r, math.sqrt(RC * RC - r * r) - zc + CANTO / 2))
    perfil += [(r, -z) for r, z in reversed(perfil)]
    v, c, filas = [], [], []
    for r, z in perfil:
        if r == 0: filas.append([len(v)]); v.append((0, 0, z)); continue
        filas.append(list(range(len(v), len(v) + seg))); v += [(r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z) for k in range(seg)]
    for p, q in zip(filas, filas[1:]):
        for k in range(seg):
            j = (k + 1) % seg
            c.append((p[0], q[k], q[j]) if len(p) == 1 else (p[k], q[0], p[j]) if len(q) == 1 else (p[k], q[k], q[j], p[j]))
    me = bpy.data.meshes.new("lente"); me.from_pydata(v, [], c); me.validate(); o = bpy.data.objects.new("lente", me); bl.enlaza(o); return bl.suave(o, 50)
lente = lente_biconvexa(); lente.data.materials.append(VIDRIO)
LATON = bl.mat("laton_lupa", (0.60, 0.45, 0.24), metal=1.0, rug=0.28, var_rug=0.1)
bpy.ops.mesh.primitive_torus_add(major_radius=0.0215, minor_radius=0.0017, major_segments=96, minor_segments=16, location=(0, 0, 0)); aro = bpy.context.object
aro.scale = (1, 1, 1.6); aro.data.materials.append(LATON); bl.suave(aro, 80)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.0035, depth=0.06, location=(0.052, 0, 0), rotation=(0, math.radians(90), 0)); mango = bpy.context.object
mango.data.materials.append(bl.mat("ebano", (0.02, 0.012, 0.008), rug=0.35)); bl.suave(mango)
LUPA = bl.vacio("lupa", [lente, aro, mango])
# v4, causa del cristal oscuro: Cycles sin cáusticas trata el vidrio como OPACO para la luz directa, y la lente tapaba el flexo justo sobre lo que
# había que leer. Un cristal real deja pasar ~92 % de la luz: la lente deja de dar sombra; el aro y el mango sí la dan (sombra de contacto real).
lente.visible_shadow = False
for o in (aro, mango): o.visible_shadow = True
# v4, reflejo: el flexo no se refleja en la lente a plena potencia; un segundo foco idéntico, enlazado SOLO a la lente, deja un destello tenue
# (equivale al tratamiento antirreflejo). El latón, la mesa y el papel siguen recibiendo el flexo original sin cambios.
BRILLO = float(os.environ.get("BRILLO", "0.05"))
def enlaza_luz(luz, objetos, estado):
    c = bpy.data.collections.new("enlace_" + luz.name); luz.light_linking.receiver_collection = c
    for o in objetos: c.objects.link(o)
    for x in c.collection_objects: x.light_linking.link_state = estado
enlaza_luz(FLEXO, [lente], "EXCLUDE"); enlaza_luz(SALA, [lente], "EXCLUDE")
destello = bl.luz("destello", "SPOT", 38 * BRILLO, (-0.38, 0.10, 0.55), apunta=(0.0, 0.0, 0.0), color=(1.0, 0.84, 0.64), tam=0.08, angulo_cono=48, difuminado=0.7)
enlaza_luz(destello, [lente], "INCLUDE")
T_LUPA = (15.4, 17.4)
H_REPOSO, H_LECTURA = 0.0056, 0.035                       # apoyada en la mesa / sostenida a la distancia de lectura
def coloca_lupa(t):
    u = bl.eio((t - T_LUPA[0]) / (T_LUPA[1] - T_LUPA[0])); d = bl.eio((t - 18.0) / 3.2)
    # v4: la lupa se posa sobre el motor (fila 610 de la foto) y baja despacio hasta la tobera (fila 890): se reconoce la pieza entera y se ve trabajar a la óptica
    yl = MOT.y + (TOB.y - MOT.y) * d
    x = R.x + 0.09 * (1 - u); y = (R.y - 0.035) * (1 - u) + yl * u
    LUPA.location = (x, y, H_REPOSO + (H_LECTURA - H_REPOSO) * u); LUPA.rotation_euler = (0, math.radians(-3 * u), math.radians(-25 + 8 * u))

# ---------- cámara ----------
Q = L(1640, 2350, 0.0); R = L(1760, 680, 0.0); MOT = L(1765, 610, 0.0); TOB = L(1762, 890, 0.0); V = L(1790, 750, 0.0); HC = 0.40; T_AL = 7.4; T_SEP = (7.6, 8.6); H_SEP = 0.035
CAL = Vector((Q.x, Q.y, HC))                               # posición alineada (perpendicular a la copia)
CK = [(0.0, (0.07, -0.60, 0.11), (0.0, -0.03, 0.0), 55, (0.0, -0.11, 0.0), True),
      (3.6, (-0.10, -0.40, 0.27), (0.0, 0.0, 0.0), 52, (0.0, 0.0, 0.0), False),
      (T_AL, tuple(CAL), (Q.x, Q.y, 0.0), 50, (Q.x, Q.y, Z0), True),
      (T_SEP[1], tuple(CAL), (Q.x, Q.y, 0.0), 50, (Q.x, Q.y, Z0), True),
      (13.2, (Q.x + 0.004, Q.y - 0.010, HC - 0.09), (Q.x + 0.010, Q.y - 0.002, 0.0), 50, (Q.x + 0.018, Q.y + 0.01, Z0), False),
      (14.6, (Q.x + 0.006, Q.y + 0.010, HC - 0.17), (Q.x + 0.010, Q.y + 0.018, 0.0), 50, (Q.x + 0.012, Q.y + 0.02, Z0), False),
      (16.6, (V.x + 0.003, V.y - 0.026, 0.188), (V.x, V.y, 0.0), 50, (V.x, V.y, Z0), False),
      (DUR, (V.x - 0.002, V.y - 0.022, 0.180), (V.x - 0.001, V.y, 0.0), 50, (V.x, V.y, Z0), True)]
CAM = bl.Camara(S, CK, fstop=4.0)
ARRIBA = Vector((0, 1, 1)).normalized()
def orienta(p, a):
    f = (a - p).normalized(); r = f.cross(ARRIBA); r.normalize(); u = r.cross(f)
    M = Matrix(((r.x, u.x, -f.x), (r.y, u.y, -f.y), (r.z, u.z, -f.z))); return M.to_euler()
def separa(h):
    """Coloca el recorte a una altura h sobre la copia, escalado para que desde CAL se proyecte exactamente sobre sus píxeles."""
    k = (HC - (Z0 + h)) / (HC - Z0)
    for v, p in zip(tablas.data.vertices, TAB):
        v.co = Vector((CAL.x + (p.x - CAL.x) * k, CAL.y + (p.y - CAL.y) * k, Z0 + h + 0.0002))
    tablas.data.update()

def preparar(t):
    p, a, f, fo = CAM.en(t)
    CAM.o.location = p; CAM.o.rotation_euler = orienta(p, a); CAM.d.lens = f
    CAM.d.dof.focus_distance = max(0.05, (fo - p).dot((a - p).normalized()))
    h = H_SEP * bl.eio((t - T_SEP[0]) / (T_SEP[1] - T_SEP[0])); separa(h)
    if t > 9.2 and t < 11.5:     # cambio de foco: de las tablas (primer término) a Goddard y el bastidor
        u = bl.eio((t - 9.2) / 2.3); CAM.d.dof.focus_distance = (1 - u) * (p.z - Z0 - H_SEP) + u * CAM.d.dof.focus_distance
    elif T_SEP[1] <= t <= 9.2: CAM.d.dof.focus_distance = p.z - Z0 - H_SEP
    coloca_lupa(t)
    if t > 13.2:     # para leer a través de la lupa: más profundidad de campo y foco en la copia
        u = bl.eio((t - 13.2) / 2.0); CAM.d.dof.aperture_fstop = 4.0 + 12.0 * u
        # v4: lo que se ve por la lupa es una imagen VIRTUAL, más lejos que el papel (s' = s·f/(f−s)); el foco pasa a esa imagen, como haría el ojo
        w = bl.eio((t - 16.6) / 1.4); s_ = LUPA.location.z - Z0; virtual = (p.z - LUPA.location.z) + s_ * FOCAL / (FOCAL - s_)
        CAM.d.dof.focus_distance = (1 - w) * CAM.d.dof.focus_distance + w * virtual
    else: CAM.d.dof.aperture_fstop = 4.0
    if os.environ.get("DIAG"):
        # cuánto fondo se descubre detrás del borde de las tablas (px de la foto): debe quedar ≤ 70
        pe = Vector((CAL.x + (L(X1 * 0.42, IH * 0.62).x - CAL.x) * ((HC - Z0 - h) / (HC - Z0)), 0, Z0 + h))
        e0 = L(X1 * 0.42, IH * 0.62); pe.y = CAL.y + (e0.y - CAL.y) * ((HC - Z0 - h) / (HC - Z0))
        s = (p.z - Z0) / (p.z - pe.z); proy = p + (pe - p) * s
        print("diag", round(t, 2), "desplazamiento px", round((proy - e0).length / AW * IW, 1), flush=True)
bl.bucle(S, OUT, F0, F1, opt, preparar)
