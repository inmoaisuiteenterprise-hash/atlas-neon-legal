# LAB v5 · Demo 01 (v2 + equipo de tierra y piezas menores del diagrama, sin barridos ciegos de cámara) · Despiece mecánico 3D del cohete de Goddard (16-III-1926). Blender/Cycles, geometría real.
# Reconstrucción ESQUEMÁTICA según «Figure 1 · Dr. Goddard's 1926 Rocket» (NASA MSFC 9138033, dominio público).
# Proporciones medidas sobre el diagrama: 1 px de la vista de 900 px = 4,5 mm (altura total ≈ 3,1 m).
# Cada pieza se separa según su unión: válvulas que se desenroscan, motor que sale por su eje, conductos que se apartan
# en su plano, escudo que sube por el eje, depósito de oxígeno que se desenrosca del de gasolina. Luego se vuelve a montar.
# Tiempos sincronizados con la narración (tiempos.json: líneas y palabras clave). Uso: python3 escena.py OUT f0 f1 [--muestras N] [--anclas]
import bpy, math, os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "comun"))
import bl
from mathutils import Vector

OUT, F0, F1, opt = bl.argumentos()
TJ = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tiempos.json")))
DUR_V3 = TJ["dur"]; TJ["dur"] = 39.0                       # v4: 7,3 s más para separar el plano final en dos planos legibles
T = TJ["t"]; NF = int(TJ["dur"] * bl.FPS)
S = bl.escena(opt["muestras"], opt["prueba"], NF, exposicion=0.0)

def Z(y): return (728 - y) * 0.0045          # fila del diagrama -> altura (m); el fondo del depósito de gasolina apoya en el suelo
# ---------- materiales (cada uno según su función; nada de cromo) ----------
ALU = bl.mat("aluminio_tanque", (0.50, 0.50, 0.48), metal=1.0, rug=0.40, var_rug=0.14, escala_var=9, bump=0.04)
ACERO_OSC = bl.mat("acero_calor", (0.20, 0.17, 0.15), metal=1.0, rug=0.48, var_rug=0.15, escala_var=25, bump=0.06)
COBRE = bl.mat("cobre_tubo", (0.58, 0.36, 0.25), metal=1.0, rug=0.36, var_rug=0.10, escala_var=40)
LATON = bl.mat("laton", (0.62, 0.47, 0.26), metal=1.0, rug=0.30, var_rug=0.08)
GALV = bl.mat("galvanizado", (0.47, 0.48, 0.48), metal=1.0, rug=0.55, var_rug=0.18, escala_var=14, bump=0.05)
NEGRO = bl.mat("ebonita", (0.025, 0.022, 0.02), metal=0.0, rug=0.55)
SUELO = bl.mat("hormigon", (0.045, 0.046, 0.048), metal=0.0, rug=0.78, var_rug=0.12, escala_var=3, bump=0.15, escala_bump=25)

def cil(nombre, r, z0, z1, x=0.0, y=0.0, m=ALU, v=96, bev=0.0015):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=z1 - z0, location=(x, y, (z0 + z1) / 2))
    o = bpy.context.object; o.name = nombre; o.data.materials.append(m); bl.suave(o)
    if bev: bl.bisel(o, bev, 2)
    return o
def cono(nombre, r0, r1, z0, z1, m=GALV, v=96):
    bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r0, radius2=r1, depth=z1 - z0, location=(0, 0, (z0 + z1) / 2))
    o = bpy.context.object; o.name = nombre; o.data.materials.append(m); bl.suave(o); return o
def aro(nombre, r, z, grosor=0.004, m=ALU):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=grosor, major_segments=96, minor_segments=12, location=(0, 0, z))
    o = bpy.context.object; o.name = nombre; o.data.materials.append(m); bl.suave(o, 80); return o
def pernos(nombre, r, z, n=12, m=LATON):
    obs = []
    for i in range(n):
        a = 2 * math.pi * i / n
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.0042, depth=0.006, location=(r * math.cos(a), r * math.sin(a), z))
        o = bpy.context.object; o.data.materials.append(m); obs.append(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); obs[0].name = nombre; return obs[0]
def redondea(pts, r=0.05, n=8):
    """Polilínea con codos redondeados (un tubo real se dobla, no se quiebra)."""
    P = [Vector(p) for p in pts]; out = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]; u = (a - b).normalized(); w = (c - b).normalized()
        rr = min(r, (a - b).length * 0.45, (c - b).length * 0.45); p0 = b + u * rr; p1 = b + w * rr
        for k in range(n + 1):
            s = k / n; out.append((1 - s) ** 2 * p0 + 2 * (1 - s) * s * b + s ** 2 * p1)
    out.append(P[-1]); return out
def tubo(nombre, pts, r=0.0065, m=COBRE):
    cu = bpy.data.curves.new(nombre, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 6; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); q = redondea(pts); sp.points.add(len(q) - 1)
    for p, c in zip(sp.points, q): p.co = (c.x, c.y, c.z, 1)
    o = bpy.data.objects.new(nombre, cu); bl.enlaza(o); o.data.materials.append(m); return o

# ---------- piezas ----------
camara = cil("camara", 0.034, Z(190), Z(120), m=ACERO_OSC, bev=0.003)
tapa = cil("tapa_motor", 0.038, Z(124), Z(116), m=ACERO_OSC, bev=0.002)
tobera = cono("tobera", 0.030, 0.012, Z(222), Z(190), m=ACERO_OSC)   # se ensancha hacia abajo (salida de gases)
encendedor = cil("encendedor", 0.0045, Z(116), Z(62), m=NEGRO, v=24, bev=0)
v_izq = cil("valvula_izq", 0.010, -0.018, 0.018, m=LATON, v=32); v_izq.rotation_euler = (0, math.radians(90), 0); v_izq.location = (-0.052, 0, Z(104))
v_der = cil("valvula_der", 0.010, -0.018, 0.018, m=LATON, v=32); v_der.rotation_euler = (0, math.radians(90), 0); v_der.location = (0.052, 0, Z(104))
for v in (v_izq, v_der):   # volante de la válvula de aguja
    bpy.ops.mesh.primitive_torus_add(major_radius=0.012, minor_radius=0.0022, location=(v.location.x * 1.45, 0, v.location.z), rotation=(0, math.radians(90), 0))
    vol = bpy.context.object; vol.data.materials.append(LATON); vol.parent = v; vol.matrix_parent_inverse = v.matrix_world.inverted()
xg, xo = -0.16, 0.17
c_gas = tubo("conducto_gasolina", [(-0.07, 0, Z(104)), (xg, 0, Z(160)), (xg, 0, Z(560)), (-0.064, 0, Z(600)), (-0.064, 0, Z(640))])
c_ox = tubo("conducto_oxigeno", [(0.07, 0, Z(104)), (xo, 0, Z(160)), (xo, 0, Z(500)), (0.07, 0, Z(520)), (0.07, 0, Z(530))])
escudo = cono("escudo", 0.055, 0.004, Z(527), Z(490), m=GALV)
dep_ox = cil("deposito_oxigeno", 0.075, Z(612), Z(530), m=ALU, bev=0.004)
ox_aros = [aro("aro_ox_a", 0.0755, Z(533)), aro("aro_ox_b", 0.0755, Z(609))]
ox_pernos = pernos("pernos_ox", 0.071, Z(612) + 0.002)
cuello = cil("rosca", 0.022, Z(622), Z(612), m=LATON, v=48, bev=0)
dep_ga = cil("deposito_gasolina", 0.060, Z(728) + 0.0005, Z(622), m=ALU, bev=0.004)
ga_aros = [aro("aro_ga_a", 0.0605, Z(625)), aro("aro_ga_b", 0.0605, Z(725))]
# lámina con el diagrama original de 1926 (la fuente de esta reconstrucción), apoyada al fondo
PAPEL, _ = bl.mat_imagen("diagrama", os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex", "diagrama.jpg"), rug=0.8, color_mult=(0.60, 0.56, 0.49))
bpy.ops.mesh.primitive_plane_add(size=1, location=(1.25, 1.1, 0.83)); lam = bpy.context.object; lam.scale = (1.16, 1.6, 1)
lam.rotation_euler = (math.radians(84), 0, math.radians(-14)); lam.data.materials.append(PAPEL)
bpy.ops.object.transform_apply(scale=True); md = lam.modifiers.new("grosor", "SOLIDIFY"); md.thickness = 0.004
foco_lam = bl.luz("foco_lamina", "SPOT", 40, (2.2, -0.9, 3.0), apunta=(1.25, 1.1, 0.8), color=(1.0, 0.92, 0.8), tam=0.3, angulo_cono=30, difuminado=0.8)
suelo = bl.ciclorama(ancho=40, fondo=12, alto=10, radio=3.5, material=SUELO, y0=4.0)

G = {"motor": bl.vacio("g_motor", [camara, tapa, tobera]), "encendedor": bl.vacio("g_enc", [encendedor]),
     "v_izq": bl.vacio("g_vi", [v_izq], ), "v_der": bl.vacio("g_vd", [v_der]),
     "c_gas": bl.vacio("g_cg", [c_gas]), "c_ox": bl.vacio("g_co", [c_ox]), "escudo": bl.vacio("g_esc", [escudo]),
     "dep_ox": bl.vacio("g_dox", [dep_ox, *ox_aros, ox_pernos]), "dep_ga": bl.vacio("g_dga", [dep_ga, *ga_aros, cuello])}
for k in ("encendedor", "v_izq", "v_der"): G[k].parent = G["motor"]

# ---------- v3: piezas menores y equipo de tierra que aparecen en el diagrama de 1926 ----------
GOMA = bl.mat("goma", (0.03, 0.028, 0.026), metal=0.0, rug=0.62, var_rug=0.1, escala_var=30)
VERDE = bl.mat("cilindro_oxigeno", (0.13, 0.17, 0.14), metal=0.6, rug=0.45, var_rug=0.2, escala_var=8, bump=0.03)
venteo = tubo("venteo", [(-0.035, 0, Z(531)), (-0.035, 0, Z(512)), (-0.05, 0, Z(506))], r=0.0032, m=LATON)
tapa_v = cil("tapa_venteo", 0.0055, Z(509), Z(503), x=-0.052, m=LATON, v=24, bev=0)
quemador = cil("quemador", 0.016, Z(648), Z(638), x=0.072, m=LATON, v=48, bev=0.001)
mecha = cil("mecha", 0.004, Z(638), Z(632), x=0.072, m=NEGRO, v=16, bev=0)
cordon = tubo("cordon", [(0.06, -0.01, Z(560)), (0.10, -0.03, Z(600)), (0.14, -0.05, 0.08), (0.30, -0.08, 0.008), (0.55, -0.12, 0.006)], r=0.0018, m=bl.mat("cordel", (0.55, 0.50, 0.40), metal=0.0, rug=0.8))
retencion = cil("valvula_retencion", 0.014, 0.006, 0.036, x=-0.03, y=-0.07, m=LATON, v=6, bev=0.001)
manguera = tubo("manguera", [(-0.03, -0.07, 0.03), (0.05, -0.15, 0.012), (0.35, -0.22, 0.012), (0.70, -0.18, 0.012), (0.92, -0.10, 0.05)], r=0.007, m=GOMA)
cil_ox = cil("cilindro_oxigeno", 0.075, -0.45, 0.45, m=VERDE, v=64, bev=0.006); cil_ox.rotation_euler = (0, math.radians(90), math.radians(18)); cil_ox.location = (1.40, 0.05, 0.075)
cuello_ox = cil("valvula_cilindro", 0.02, -0.03, 0.03, m=LATON, v=24, bev=0); cuello_ox.rotation_euler = cil_ox.rotation_euler; cuello_ox.location = (0.96, -0.10, 0.075)
varilla = tubo("varilla_articulada", [(0.09, 0.06, 0.0), (0.42, 0.06, Z(410))], r=0.006, m=GALV)
bisagra = cil("bisagra", 0.012, -0.02, 0.02, m=GALV, v=24, bev=0); bisagra.rotation_euler = (math.radians(90), 0, 0); bisagra.location = (0.09, 0.06, 0.012)
for o in (venteo, tapa_v): o.parent = G["dep_ox"]
for o in (quemador, mecha): o.parent = G["dep_ga"]

# ---------- luz con intención: clave lateral cálida (volumen), recorte frío (silueta), charco de luz en el suelo ----------
clave = bl.luz("clave", "AREA", 900, (-2.6, -2.2, 3.6), apunta=(0, 0, 1.4), color=(1.0, 0.90, 0.78), tam=1.6)
recorte = bl.luz("recorte", "AREA", 700, (1.9, 2.4, 2.9), apunta=(0, 0, 1.6), color=(0.72, 0.82, 1.0), tam=0.5)
charco = bl.luz("charco", "SPOT", 520, (0.0, -0.3, 5.5), apunta=(0, 0, 0), color=(1.0, 0.95, 0.88), tam=0.4, angulo_cono=26, difuminado=1.0)
relleno = bl.luz("relleno", "AREA", 60, (2.8, -3.0, 1.2), apunta=(0, 0, 1.2), color=(0.9, 0.93, 1.0), tam=3.0)
BASE = {o: o.data.energy for o in (clave, recorte, charco, relleno, foco_lam)}

# ---------- tiempos (narración) ----------
L = T["lineas"]; W = T["palabras"]
t2, t3, t4, t5 = L[1][0], L[2][0], L[3][0], L[4][0]
w_motor, w_dep, w_gas, w_ox, w_esc = W["motor"], W["depositos"], W["gasolina"], W["oxigeno"], W["escudo"]
t_rosca = L[3][1] - 0.6                       # el depósito de oxígeno se desenrosca al final de la frase del escudo
t_monta = t5 + 2.6                            # vuelta a montar mientras se habla del vuelo (después de «dos segundos y medio»)
def montaje(t, a, b, vuelta, dv=1.3): return bl.tramo(t, a, b) * (1 - bl.tramo(t, vuelta, vuelta + dv))

def preparar(t):
    for o, e in BASE.items():   # la luz «entra» al principio (revelado) y baja al final
        o.data.energy = e * (0.15 + 0.85 * bl.tramo(t, 0.0, 1.6)) * (1 - 0.6 * bl.tramo(t, TJ["dur"] - 1.6, TJ["dur"]))
    BAJA = bl.tramo(t, T_A + 3.2, T_B)             # v4: la lámina de referencia pierde luz al bajar para que no compita con los rótulos
    foco_lam.data.energy *= 1 - 0.95 * BAJA; clave.data.energy *= 1 - 0.25 * BAJA
    cam.d.dof.aperture_fstop = 2.2 + 5.8 * bl.tramo(t, t5 + 1.0, T_A)   # v4: más profundidad de campo donde hay que leer piezas a distintas distancias
    # 1) válvulas de aguja: se desenroscan (giran) y salen radialmente
    k = montaje(t, t3 - 0.2, t3 + 0.9, t_monta + 1.6, 0.9)
    G["v_izq"].location = (-0.05 * k, 0, 0); G["v_der"].location = (0.05 * k, 0, 0)
    G["v_izq"].rotation_euler = (math.radians(-540 * k), 0, 0); G["v_der"].rotation_euler = (math.radians(540 * k), 0, 0)
    # 2) encendedor: sale hacia arriba por su eje
    G["encendedor"].location = (0, 0, 0.16 * montaje(t, t3 + 0.3, t3 + 1.3, t_monta + 1.4, 0.9))
    # 3) motor: se extrae hacia arriba por el eje (guía vertical)
    G["motor"].location = (0, 0, 0.38 * montaje(t, t3 + 0.9, t3 + 2.4, t_monta + 1.0, 1.2))
    # 4) conductos: se apartan en su plano, primero gasolina y luego oxígeno (con la palabra)
    G["c_gas"].location = (-0.24 * montaje(t, w_gas - 0.3, w_gas + 1.1, t_monta + 0.7, 1.2), 0, 0)
    G["c_ox"].location = (0.24 * montaje(t, w_ox - 0.3, w_ox + 1.1, t_monta + 0.6, 1.2), 0, 0)
    # 5) escudo: sube por el eje
    G["escudo"].location = (0, 0, 0.46 * montaje(t, w_esc - 0.2, w_esc + 1.4, t_monta + 0.3, 1.2))
    # 6) depósito de oxígeno: media vuelta para desenroscarse, luego se eleva
    r = montaje(t, t_rosca, t_rosca + 0.9, t_monta, 1.1); s = montaje(t, t_rosca + 0.8, t_rosca + 1.9, t_monta, 1.1)
    G["dep_ox"].rotation_euler = (0, 0, math.radians(-180 * r)); G["dep_ox"].location = (0, 0, 0.015 * r + 0.26 * s)
    cam.aplica(t)

T_A, T_B = 29.6, 34.6
# ---------- cámara: grúa de abajo arriba, primer plano del motor, bajada a depósitos, arco durante el despiece, plano general ----------
Mt = (0, 0, Z(160)); Dp = (0, 0, Z(620))
CLAVES = [
    (0.0, (-0.35, -4.4, 0.9), (0.45, 0, 1.6), 28, (0, 0, 1.4), True),
    (max(2.5, w_motor - 1.9), (0.2, -3.0, 1.6), (0.25, 0, 1.85), 30, (0, 0, 1.7), False),
    (w_motor + 0.5, (0.40, -0.9, Mt[2] + 0.07), (0, 0, Mt[2] + 0.01), 62, Mt, True),
    ((w_motor + w_dep) / 2 + 0.7, (0.95, -2.5, 1.45), (0.05, 0, 1.2), 32, (0, 0, 1.25), False),   # v3: retrocede al bajar (sin barrido ciego)
    (w_dep + 0.9, (0.5, -1.15, 0.85), (0, 0, 0.6), 50, Dp, True),
    # v5: más cerca durante la extracción; en la v4 las piezas ocupaban una décima parte del cuadro y los conductos quedaban fuera por abajo
    (t3 + 0.6, (0.75, -2.15, 2.95), (0, 0, 2.86), 38, (0, 0, 2.8), False),
    (w_gas - 0.6, (0.05, -2.10, 2.77), (0, 0, 2.69), 38, (0, 0, 2.7), False),
    (w_ox + 0.6, (-0.75, -2.10, 2.66), (0, 0, 2.56), 38, (0, 0, 2.6), False),
    (w_esc + 0.4, (-0.7, -1.8, 1.55), (0, 0, 1.32), 42, (0, 0, 1.35), False),
    (t_rosca - 0.2, (-0.2, -1.75, 1.3), (0, 0, 1.08), 42, (0, 0, 1.1), False),
    (t_rosca + 1.8, (0.75, -1.5, 0.95), (0, 0, 0.82), 46, (0, 0, 0.8), True),
    (t5 + 3.2, (-0.25, -4.6, 1.3), (0.45, 0, 1.55), 28, (0, 0, 1.45), False),
    # v4: el final se divide en dos planos. A) cohete completo, con las piezas principales; B) bajada a la base, con las piezas menores y el equipo de tierra
    (T_A, (-0.30, -4.95, 1.42), (0.12, 0, 1.46), 28, (0, 0, 1.45), True),
    (T_A + 3.6, (-0.24, -4.90, 1.42), (0.12, 0, 1.46), 28, (0, 0, 1.45), False),
    (T_B, (0.80, -2.80, 1.42), (0.46, 0, 0.42), 33, (0.35, -0.05, 0.25), True),
    (TJ["dur"], (0.86, -2.76, 1.38), (0.46, 0, 0.42), 33, (0.35, -0.05, 0.25), True)]
cam = bl.Camara(S, CLAVES, fstop=2.2)

PUNTOS = {"motor": (camara, (0.036, 0, 0)), "c_gas": (c_gas, (xg, 0, Z(380))), "c_ox": (c_ox, (xo, 0, Z(380))),
          "escudo": (escudo, (0.03, 0, Z(510) - Z(510))), "dep_ox": (dep_ox, (0.076, 0, 0)), "dep_ga": (dep_ga, (0.061, 0, 0)),
          "v_izq": (v_izq, (0, 0, 0)), "encendedor": (encendedor, (0, 0, 0.02)),
          "venteo": (tapa_v, (0, 0, 0.003)), "quemador": (quemador, (0.016, 0, 0)), "cordon": (cordon, (0.30, -0.08, 0.008)),
          "retencion": (retencion, (0, 0, 0.015)), "manguera": (manguera, (0.55, -0.20, 0.012)), "cil_ox": (cil_ox, (0, 0, 0.075)),
          "varilla": (varilla, (0.09 + 0.33 * 0.40, 0.06, Z(410) * 0.40)),
          "rosca": (cuello, (-0.022, 0, 0)), "motor2": (camara, (0.034, 0, 0)), "ga3": (c_gas, (xg, 0, Z(195))), "ox3": (c_ox, (xo, 0, Z(195))), "ga2": (c_gas, (xg, 0, Z(300))), "ox2": (c_ox, (xo, 0, Z(300))), "escudo2": (escudo, (-0.02, 0, 0)),
          "dep_ox2": (dep_ox, (-0.075, 0, 0.04)), "dep_ga2": (dep_ga, (-0.060, 0, -0.06))}
def anclas(t):
    f = {}
    for k, (o, d) in PUNTOS.items():
        base = o.matrix_world.translation if o.type != "CURVE" else o.matrix_world @ Vector((0, 0, 0))
        p = (o.matrix_world @ Vector(d)) if o.type == "CURVE" else base + Vector(d)
        f[k] = bl.proyecta(S, cam.o, p)
    return f
bl.bucle(S, OUT, F0, F1, opt, preparar, anclas)
