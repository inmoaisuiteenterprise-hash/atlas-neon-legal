# LAB demo 01 · Despiece 3D real (Blender/Cycles) del cohete de Goddard (1926)
# Geometría según el diagrama «Figure 1 · Dr. Goddard's 1926 Rocket» (NASA MSFC, id 9138033, dominio público).
# Proporciones medidas sobre el diagrama (1 px de la vista de 900 px = 4,5 mm). Es una reconstrucción ESQUEMÁTICA.
# Uso: python3 escena.py OUT_DIR [frame_ini frame_fin] [--muestras N] [--prueba]
import bpy, math, sys, json, os
from mathutils import Vector
args = [a for a in sys.argv[1:]]
OUT = args[0]; F0 = int(args[1]) if len(args) > 2 else 1; F1 = int(args[2]) if len(args) > 2 else 420
SAMPLES = int(args[args.index("--muestras") + 1]) if "--muestras" in args else 24
PRUEBA = "--prueba" in args
os.makedirs(OUT, exist_ok=True)
FPS, NF = 30, 420
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.engine = "CYCLES"; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True; S.cycles.denoiser = "OPENIMAGEDENOISE"
S.cycles.max_bounces = 6; S.cycles.glossy_bounces = 3; S.cycles.transmission_bounces = 4; S.cycles.caustics_reflective = False; S.cycles.caustics_refractive = False
S.render.resolution_x, S.render.resolution_y = (960, 540) if PRUEBA else (1920, 1080)
S.render.fps = FPS; S.frame_start, S.frame_end = 1, NF
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"
S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_depth = "8"
W = bpy.data.worlds.new("w"); S.world = W; W.use_nodes = True
W.node_tree.nodes["Background"].inputs[0].default_value = (0.006, 0.007, 0.009, 1); W.node_tree.nodes["Background"].inputs[1].default_value = 1.0

def Z(y): return (760 - y) * 0.0045          # fila del diagrama -> altura (m)
def mat(nombre, color, metal=1.0, rug=0.3, emis=None, alfa=1.0):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rug
    if emis: b.inputs["Emission Color"].default_value = (*emis, 1); b.inputs["Emission Strength"].default_value = 0.0
    if alfa < 1: b.inputs["Alpha"].default_value = alfa
    return m
ACERO = mat("acero", (0.56, 0.57, 0.58), 1.0, 0.32)
LATON = mat("laton", (0.66, 0.50, 0.28), 1.0, 0.28)
OSCURO = mat("oscuro", (0.05, 0.05, 0.055), 0.6, 0.45)
COBRE = mat("cobre", (0.62, 0.34, 0.22), 1.0, 0.3)

def cil(nombre, r, z0, z1, x=0.0, y=0.0, m=ACERO, v=64):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=z1 - z0, location=(x, y, (z0 + z1) / 2))
    o = bpy.context.object; o.name = nombre; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
def cono(nombre, r0, r1, z0, z1, x=0.0, m=ACERO):
    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=r0, radius2=r1, depth=z1 - z0, location=(x, 0, (z0 + z1) / 2))
    o = bpy.context.object; o.name = nombre; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
def tubo(nombre, pts, r=0.008, m=COBRE):
    cu = bpy.data.curves.new(nombre, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 6
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts): p.co = (*c, 1)
    o = bpy.data.objects.new(nombre, cu); bpy.context.collection.objects.link(o); o.data.materials.append(m); return o
def vacio(nombre, hijos):
    e = bpy.data.objects.new(nombre, None); bpy.context.collection.objects.link(e)
    for h in hijos: h.parent = e
    return e

# --- piezas (medidas del diagrama) ---
motor = [cil("camara", 0.034, Z(190), Z(120), m=ACERO), cono("tobera", 0.012, 0.030, Z(222), Z(190), m=ACERO),
         cil("encendedor", 0.004, Z(120), Z(62), m=OSCURO),
         cil("valvula_izq", 0.011, Z(108), Z(92), x=-0.05, m=LATON), cil("valvula_der", 0.011, Z(108), Z(92), x=0.05, m=LATON)]
for v in motor[3:]: v.rotation_euler = (0, math.radians(90), 0)
xg, xo = -0.16, 0.17                                    # conductos: x=265 y x=345 sobre el eje 300
gasol = tubo("conducto_gasolina", [(-0.05, 0, Z(100)), (xg, 0, Z(190)), (xg, 0, Z(520)), (-0.06, 0, Z(560)), (-0.06, 0, Z(640))])
oxig = tubo("conducto_oxigeno", [(0.05, 0, Z(100)), (xo, 0, Z(190)), (xo, 0, Z(520)), (0.07, 0, Z(540))])
escudo = cono("deflector", 0.052, 0.002, Z(527), Z(493), m=ACERO)
dep_ox = cil("deposito_oxigeno", 0.075, Z(612), Z(530), m=ACERO)
dep_ga = cil("deposito_gasolina", 0.060, Z(728), Z(622), m=ACERO)
union = cil("linea_presion", 0.005, Z(625), Z(610), m=COBRE)
RAIZ = bpy.data.objects.new("raiz", None); bpy.context.collection.objects.link(RAIZ)
RAIZ.rotation_euler = (0, math.radians(90), 0); RAIZ.location = (-1.6, 0, 0.62)   # el cohete se tumba: despiece horizontal, lectura 16:9
G = {"motor": vacio("g_motor", motor), "gasolina_c": vacio("g_cg", [gasol]), "oxigeno_c": vacio("g_co", [oxig]),
     "deflector": vacio("g_def", [escudo]), "dep_ox": vacio("g_dox", [dep_ox, union]), "dep_ga": vacio("g_dga", [dep_ga])}

for e in G.values(): e.parent = RAIZ
# --- flujo (esquema): trazos que suben por los conductos; chorro hacia el deflector ---
def flujo(nombre, base, color):
    o = base.copy(); o.data = base.data.copy(); o.data.bevel_depth = 0.0085; bpy.context.collection.objects.link(o); o.parent = base.parent
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); mix = nt.nodes.new("ShaderNodeMixShader"); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (*color, 1); em.inputs[1].default_value = 1.4
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"; wv.bands_direction = "Z"; wv.inputs["Scale"].default_value = 9.0; wv.inputs["Distortion"].default_value = 0
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = 0.86; cr.color_ramp.elements[1].position = 0.97
    gate = nt.nodes.new("ShaderNodeMath"); gate.operation = "MULTIPLY"; gate.name = "gate"; gate.inputs[1].default_value = 0.0
    L = nt.links.new
    L(tc.outputs["Object"], mp.inputs[0]); L(mp.outputs[0], wv.inputs[0]); L(wv.outputs["Fac"], cr.inputs[0]); L(cr.outputs[0], gate.inputs[0])
    L(gate.outputs[0], mix.inputs[0]); L(tr.outputs[0], mix.inputs[1]); L(em.outputs[0], mix.inputs[2]); L(mix.outputs[0], out.inputs[0])
    o.data.materials.clear(); o.data.materials.append(m); return o, mp, gate
fg, mpg, gg = flujo("flujo_gas", gasol, (1.0, 0.50, 0.12))
fo, mpo, go = flujo("flujo_ox", oxig, (0.35, 0.65, 1.0))
chorro = cono("chorro", 0.010, 0.040, Z(470), Z(222), m=bpy.data.materials.new("chorro"))
cm = chorro.data.materials[0]; cm.use_nodes = True; nt = cm.node_tree; nt.nodes.clear()
o_ = nt.nodes.new("ShaderNodeOutputMaterial"); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
ve = nt.nodes.new("ShaderNodeEmission"); ve.inputs[0].default_value = (1.0, 0.45, 0.15, 1)   # emisión volumétrica: brillo proporcional al grosor, bordes suaves
tcj = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.name = "mx"; m2.inputs[1].default_value = 0.0
L = nt.links.new
L(tcj.outputs["Generated"], sep.inputs[0]); L(sep.outputs["Z"], inv.inputs[1]); L(inv.outputs[0], m2.inputs[0]); L(m2.outputs[0], ve.inputs[1])
L(tr.outputs[0], o_.inputs["Surface"]); L(ve.outputs[0], o_.inputs["Volume"])
chorro.rotation_euler = (math.pi, 0, 0); chorro.parent = G["motor"]; chorro.visible_shadow = False

# --- suelo oscuro con reflejo suave (sombras de contacto lejanas) ---
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 4.0, 0.6), rotation=(math.radians(90), 0, 0)); fondo = bpy.context.object
fondo.data.materials.append(mat("fondo", (0.022, 0.024, 0.028), 0.0, 0.9))   # telón lejano que recoge la luz clave (degradado natural, sin horizonte)

# --- luces: clave lateral cálida suave, recorte frío trasero, relleno muy bajo ---
def luz(nombre, tipo, energia, loc, rot, color, tam=1.0):
    d = bpy.data.lights.new(nombre, tipo); d.energy = energia; d.color = color
    if tipo == "AREA": d.size = tam
    o = bpy.data.objects.new(nombre, d); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; bpy.context.collection.objects.link(o); return o
luz("clave", "AREA", 260, (-2.2, -1.6, 2.6), (55, 0, -55), (1.0, 0.93, 0.84), 1.6)
luz("recorte", "AREA", 340, (1.6, 2.0, 2.2), (-60, 0, 140), (0.78, 0.86, 1.0), 0.8)
luz("relleno", "AREA", 25, (2.5, -2.5, 1.0), (75, 0, 45), (0.9, 0.92, 1.0), 3.0)

# --- animación ---
def eio(x): x = min(1, max(0, x)); return 0.5 - 0.5 * math.cos(math.pi * x)
def seg(t, a, b): return eio((t - a) / (b - a))
DESP = {"motor": (0, 0, 0.42), "gasolina_c": (-0.30, 0, 0.10), "oxigeno_c": (0.30, 0, 0.10), "deflector": (0, 0, 0.20), "dep_ox": (0, 0, 0.0), "dep_ga": (0, 0, -0.30)}
RETR = {"motor": 0.0, "deflector": 0.25, "gasolina_c": 0.45, "oxigeno_c": 0.55, "dep_ox": 0.0, "dep_ga": 0.35}   # escalonado (s)
def explode(t, k):   # 0 montado, 1 despiece; separa de 2.6 a 5.6 s, vuelve de 7.4 a 9.4 s
    r = RETR[k]; return seg(t, 2.6 + r, 4.4 + r) * (1 - seg(t, 7.6 + r * 0.5, 9.2 + r * 0.5))
def lerp(a, b, k): return a + (b - a) * k
# claves de cámara: (t, posición, objetivo, focal mm)
CAM = [(0.0, (-0.70, -3.95, 1.55), (0.0, 0, 0.60), 40), (2.6, (-0.35, -3.45, 1.40), (0.0, 0, 0.60), 40),
       (5.6, (0.05, -3.75, 1.25), (0.0, 0, 0.60), 36), (7.4, (0.30, -3.35, 1.30), (0.1, 0, 0.60), 40),
       (9.6, (0.78, -0.80, 0.86), (1.05, 0, 0.62), 60), (10.4, (0.74, -0.78, 0.84), (1.00, 0, 0.62), 60),
       (12.6, (-0.62, -0.92, 0.82), (-0.40, 0, 0.60), 55), (14.0, (0.30, -3.95, 1.60), (0.0, 0, 0.55), 38)]
camd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", camd); bpy.context.collection.objects.link(cam); S.camera = cam
camd.sensor_width = 36; camd.dof.use_dof = True; camd.dof.aperture_fstop = 4.0
foco = bpy.data.objects.new("foco", None); bpy.context.collection.objects.link(foco); camd.dof.focus_object = foco
def camara(t):
    for (t0, p0, a0, f0), (t1, p1, a1, f1) in zip(CAM, CAM[1:]):
        if t0 <= t <= t1:
            k = eio((t - t0) / (t1 - t0)); return [lerp(p0[i], p1[i], k) for i in range(3)], [lerp(a0[i], a1[i], k) for i in range(3)], lerp(f0, f1, k)
    return list(CAM[-1][1]), list(CAM[-1][2]), CAM[-1][3]
anclas = {}
NOMBRES = {"motor": "camara del motor", "gasolina_c": "conducto de gasolina", "oxigeno_c": "conducto de oxigeno liquido",
           "deflector": "deflector", "dep_ox": "deposito de oxigeno liquido", "dep_ga": "deposito de gasolina"}
PUNTO = {"motor": (0.035, 0, Z(155)), "gasolina_c": (xg, 0, Z(330)), "oxigeno_c": (xo, 0, Z(330)), "deflector": (0.03, 0, Z(512)),
         "dep_ox": (0.075, 0, Z(570)), "dep_ga": (0.06, 0, Z(675))}
from bpy_extras.object_utils import world_to_camera_view
for f in range(1, NF + 1):
    t = (f - 1) / FPS
    for k, e in G.items():
        d = DESP[k]; x = explode(t, k); e.location = (d[0] * x, d[1] * x, d[2] * x); e.keyframe_insert("location", frame=f)
    p, a, fl = camara(t); cam.location = p; camd.lens = fl
    dirv = Vector(a) - Vector(p); cam.rotation_euler = dirv.to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f); camd.keyframe_insert("lens", frame=f)
    foco.location = a; foco.keyframe_insert("location", frame=f)
    fl_on = seg(t, 9.4, 10.2) * (1 - seg(t, 12.6, 13.4))              # flujo visible en el primer plano del motor
    for mp_, g_ in ((mpg, gg), (mpo, go)):
        mp_.inputs["Location"].default_value[2] = -t * 0.9; mp_.inputs["Location"].keyframe_insert("default_value", frame=f)
        g_.inputs[1].default_value = fl_on; g_.inputs[1].keyframe_insert("default_value", frame=f)
    mxn = cm.node_tree.nodes["mx"]; mxn.inputs[1].default_value = 26.0 * seg(t, 10.6, 11.4) * (1 - seg(t, 12.6, 13.4)); mxn.inputs[1].keyframe_insert("default_value", frame=f)
for fc in (bpy.data.actions[:]):
    for c in getattr(fc, "fcurves", []):
        for kp in c.keyframe_points: kp.interpolation = "LINEAR"
# anclas de rótulos (coordenadas de pantalla por fotograma) para el compositor 2D
for f in range(1, NF + 1):
    S.frame_set(f); fila = {}
    for k, e in G.items():
        w = e.matrix_world @ Vector(PUNTO[k]); v = world_to_camera_view(S, cam, w); fila[k] = (round(v.x, 5), round(1 - v.y, 5), round(v.z, 3))
    anclas[f] = fila
json.dump({"nombres": NOMBRES, "anclas": anclas}, open(os.path.join(OUT, "anclas.json"), "w"))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "despiece.blend"))
for f in range(F0, F1 + 1):
    S.frame_set(f); S.render.filepath = os.path.join(OUT, f"f{f:04d}.png")
    if not os.path.exists(S.render.filepath): bpy.ops.render.render(write_still=True)
