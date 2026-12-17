# LAB v2 · demo 09 · Simulación física real (v2: grietas que se propagan desde el impacto, fondo continuo sin horizonte, cámara que sigue la caída y termina en el detalle)
# Base v1: (Blender/Bullet): una placa de vidrio cae sobre un suelo de madera y se rompe.
# La placa se fractura de antemano en celdas de Voronoi (más densas cerca de la esquina que golpea primero) unidas por
# restricciones FIXED rompibles: se rompe sola cuando el impacto supera el umbral, no por animación a mano.
# Escala ×10 (Bullet trabaja mal con piezas de milímetros): placa 2,0 × 1,5 × 0,03 u; gravedad −98,1 u/s² → el movimiento es el real.
# Cámara lenta ×0,2 (time_scale). Exporta eventos.json (choques por pieza: tiempo, intensidad, suelo/cristal) para el sonido.
# Uso: python3 escena.py OUT_DIR [f_ini f_fin] [--muestras N] [--prueba] [--solo-sim]
import bpy, bmesh, math, sys, os, json, random
import numpy as np
from mathutils import Vector, Matrix
from scipy.spatial import Voronoi
args = sys.argv[1:]; OUT = args[0]; F0 = int(args[1]) if len(args) > 2 and args[1].isdigit() else 1
F1 = int(args[2]) if len(args) > 2 and args[2].isdigit() else 240
SAMPLES = int(args[args.index("--muestras") + 1]) if "--muestras" in args else 24; PRUEBA = "--prueba" in args; SOLO_SIM = "--solo-sim" in args
SUELTOS = [int(x) for x in args[args.index("--fotogramas") + 1].split(",")] if "--fotogramas" in args else None
os.makedirs(OUT, exist_ok=True)
FPS, NF = 30, 420; ESC = 0.14
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
S.render.engine = "CYCLES"; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True; S.cycles.denoiser = "OPENIMAGEDENOISE"
S.cycles.max_bounces = 8; S.cycles.diffuse_bounces = 2; S.cycles.glossy_bounces = 4; S.cycles.transmission_bounces = 8; S.cycles.volume_bounces = 0
S.cycles.caustics_reflective = False; S.cycles.caustics_refractive = False; S.cycles.blur_glossy = 1.0
S.render.resolution_x, S.render.resolution_y = (960, 540) if PRUEBA else (1920, 1080); S.render.fps = FPS; S.frame_start, S.frame_end = 1, NF
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"
S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_depth = "8"
W = bpy.data.worlds.new("w"); S.world = W; W.use_nodes = True; W.node_tree.nodes["Background"].inputs[0].default_value = (0.003, 0.0035, 0.004, 1)

# ---------- suelo: pizarra oscura (el vidrio se lee sobre oscuro) + fondo curvo continuo (sin línea de horizonte) ----------
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "comun")); import bl
PIZ = bl.mat("pizarra", (0.028, 0.03, 0.033), metal=0.0, rug=0.42, var_rug=0.18, escala_var=0.35, bump=0.08, escala_bump=3.0)
fondo = bl.ciclorama(ancho=200, fondo=60, alto=60, radio=14, material=PIZ, y0=18.0)
bpy.ops.mesh.primitive_plane_add(size=120); suelo = bpy.context.object; suelo.name = "suelo"; suelo.hide_render = True
# ---------- vidrio ----------
vid = bpy.data.materials.new("vidrio"); vid.use_nodes = True; b = vid.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.92, 0.97, 0.95, 1); b.inputs["Transmission Weight"].default_value = 1.0
b.inputs["IOR"].default_value = 1.52; b.inputs["Roughness"].default_value = 0.015

# ---------- fractura de Voronoi ----------
random.seed(7); np.random.seed(7)
AX, AY, T = 1.0, 0.75, 0.03                    # medias dimensiones y grosor
impacto = np.array([AX, -AY])                  # la esquina (+x, −y) toca primero
pts = []
while len(pts) < 84:                            # muestreo por rechazo: más celdas (y más pequeñas) cerca de la esquina de impacto
    p = np.array([np.random.uniform(-AX, AX), np.random.uniform(-AY, AY)])
    if np.random.rand() < math.exp(-np.linalg.norm(p - impacto) / 0.38) + 0.05: pts.append(p)
pts = np.array(pts)
far = np.array([[-10, -10], [10, -10], [10, 10], [-10, 10]]); vor = Voronoi(np.vstack([pts, far]))
from shapely.geometry import Polygon, box
rect = box(-AX, -AY, AX, AY); celdas = []
for i in range(len(pts)):
    reg = vor.regions[vor.point_region[i]]
    if -1 in reg or not reg: continue
    full = Polygon(vor.vertices[reg]).intersection(rect)
    pol = full.buffer(-0.004, join_style=2)          # junta de 0,8 mm reales: sin solapes que empujen piezas al empezar
    if pol.area > 1e-4: celdas.append((pol, full))
piezas = []; bordes = []
for k, (pol, full) in enumerate(celdas):
    c = np.array(pol.centroid.coords[0]); xy = np.array(pol.exterior.coords[:-1]) - c
    me = bpy.data.meshes.new(f"p{k}"); bm = bmesh.new()
    vb = [bm.verts.new((x, y, -T / 2)) for x, y in xy]; vt = [bm.verts.new((x, y, T / 2)) for x, y in xy]
    n = len(xy); bm.faces.new(vt)
    bm.faces.new(list(reversed(vb)))
    for j in range(n): bm.faces.new([vb[j], vb[(j + 1) % n], vt[(j + 1) % n], vt[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(f"pieza{k:02d}", me); bpy.context.collection.objects.link(o); o.data.materials.append(vid)
    bv = o.modifiers.new("bisel", "BEVEL"); bv.width = 0.004; bv.segments = 1
    piezas.append((o, c, pol)); bordes.append(full)
# placa colocada: inclinada, cayendo desde 6 u sobre el suelo, la esquina de impacto más baja
PIV = Vector((0, 0, 3.4)); ROT = Matrix.Rotation(math.radians(-24), 4, "X") @ Matrix.Rotation(math.radians(20), 4, "Y") @ Matrix.Rotation(math.radians(28), 4, "Z")
for o, c, pol in piezas:
    o.matrix_world = Matrix.Translation(PIV) @ ROT @ Matrix.Translation((c[0], c[1], 0))
# placa entera (solo se ve hasta el primer contacto; así no se ven las juntas de la fractura antes de romperse)
bpy.ops.mesh.primitive_cube_add(size=1); entera = bpy.context.object; entera.name = "placa_entera"
entera.scale = (2 * AX, 2 * AY, T); bpy.ops.object.transform_apply(scale=True)
vm = vid.copy(); vm.name = "vidrio_entero"; nt = vm.node_tree; N = nt.nodes; Lk = nt.links
pb = N["Principled BSDF"]; out = N["Material Output"]; tr = N.new("ShaderNodeBsdfTransparent"); mxs = N.new("ShaderNodeMixShader")
tcx = N.new("ShaderNodeTexCoord"); dist = N.new("ShaderNodeVectorMath"); dist.operation = "DISTANCE"; dist.inputs[1].default_value = (AX, -AY, 0)
frente = N.new("ShaderNodeValue"); frente.name = "frente"; frente.outputs[0].default_value = -1.0
cmp_ = N.new("ShaderNodeMath"); cmp_.operation = "GREATER_THAN"
Lk.new(tcx.outputs["Object"], dist.inputs[0]); Lk.new(dist.outputs["Value"], cmp_.inputs[0]); Lk.new(frente.outputs[0], cmp_.inputs[1])
Lk.new(cmp_.outputs[0], mxs.inputs[0]); Lk.new(tr.outputs[0], mxs.inputs[1]); Lk.new(pb.outputs[0], mxs.inputs[2]); Lk.new(mxs.outputs[0], out.inputs["Surface"])
entera.data.materials.append(vm); FRENTE = frente
bve = entera.modifiers.new("bisel", "BEVEL"); bve.width = 0.004; bve.segments = 1
M_ENTERA0 = Matrix.Translation(PIV) @ ROT; entera.matrix_world = M_ENTERA0
REF = max(piezas, key=lambda q: np.linalg.norm(q[1] - impacto))[0]; M_REF0 = REF.matrix_world.copy()   # la pieza más lejana del impacto es la última en moverse
# ---------- cuerpos rígidos ----------
bpy.ops.rigidbody.world_add(); RW = S.rigidbody_world
RW.time_scale = ESC; RW.substeps_per_frame = 40; RW.solver_iterations = 40; RW.point_cache.frame_start = 1; RW.point_cache.frame_end = NF
S.gravity = (0, 0, -98.1)
col = bpy.data.collections.new("RigidBodyWorld"); RW.collection = col
def rb(o, tipo, forma, masa=1.0, fr=0.5, rest=0.15):
    col.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
    if o.rigid_body is None: bpy.ops.rigidbody.object_add()
    r = o.rigid_body; r.type = tipo; r.collision_shape = forma; r.mass = masa; r.friction = fr; r.restitution = rest
    r.use_margin = True; r.collision_margin = 0.002; r.linear_damping = 0.04; r.angular_damping = 0.12
    o.select_set(False)
rb(suelo, "PASSIVE", "BOX", fr=0.65, rest=0.08)
for o, c, pol in piezas: rb(o, "ACTIVE", "CONVEX_HULL", masa=max(0.02, pol.area * 2.5), fr=0.45, rest=0.3)
# restricciones FIXED rompibles entre celdas vecinas (comparten borde)
cons = bpy.data.collections.new("cons"); S.collection.children.link(cons); RW.constraints = cons; nc = 0
for i in range(len(piezas)):
    for j in range(i + 1, len(piezas)):
        inter = bordes[i].exterior.intersection(bordes[j].exterior)
        if inter.length > 0.02:
            m_ = np.array(inter.centroid.coords[0])
            e = bpy.data.objects.new(f"c{i}_{j}", None); cons.objects.link(e)
            e.matrix_world = Matrix.Translation(PIV) @ ROT @ Matrix.Translation((m_[0], m_[1], 0))
            bpy.context.view_layer.objects.active = e; e.select_set(True); bpy.ops.rigidbody.constraint_add(); e.select_set(False)
            rc = e.rigid_body_constraint; rc.type = "FIXED"; rc.object1 = piezas[i][0]; rc.object2 = piezas[j][0]
            rc.use_breaking = True; rc.breaking_threshold = 1.2 * inter.length; nc += 1

# ---------- luz: rasante lateral (brillos en los cantos), contraluz frío, un toque de relleno ----------
bl.luz("rasante", "AREA", 1800, (-9, 2.5, 2.2), apunta=(0, 0, 0.3), color=(1.0, 0.86, 0.68), tam=2.5)
bl.luz("contraluz", "AREA", 1200, (3, 10, 4.5), apunta=(0, 0, 0.3), color=(0.70, 0.82, 1.0), tam=5.0)
bl.luz("ventana", "AREA", 90, (0.5, 12, 6.5), apunta=(0.5, 0, 0), color=(0.9, 0.95, 1.0), tam=10.0)
bl.luz("relleno", "AREA", 90, (3, -9, 5), apunta=(0, 0, 0.5), color=(0.85, 0.9, 1.0), tam=6.0)
# ---------- cámara: acompaña la caída, se pega al suelo en el impacto, rodea los fragmentos y termina en el detalle ----------
CAMV = bl.Camara(S, [
    (0.0, (2.6, -7.2, 4.4), (0.3, 0, 3.4), 45, (0, 0, 3.4), True),
    (1.7, (2.0, -5.6, 1.2), (0.6, -0.4, 0.35), 50, (0.9, -0.6, 0.1), False),
    (3.2, (1.6, -4.4, 0.65), (0.5, -0.2, 0.1), 50, (0.6, -0.3, 0.05), False),
    (7.5, (-1.4, -3.9, 0.95), (0.3, 0.0, 0.05), 55, (0.2, -0.2, 0.03), False),
    (11.0, (-0.2, -2.3, 0.55), (0.35, 0.1, 0.02), 75, (0.25, -0.35, 0.02), False),
    (14.0, (0.5, -1.9, 0.48), (0.45, 0.2, 0.02), 80, (0.55, 0.35, 0.02), True)], fstop=2.0)
cam = CAMV.o
# ---------- simulación paso a paso + eventos de choque ----------
ev = []; prev = {}; contacto = False
print("piezas", len(piezas), "restricciones", nc, flush=True)
for f in range(1, F1 + 1):
    S.frame_set(f); t = (f - 1) / FPS
    CAMV.aplica(t)
    if f == 1 or SOLO_SIM or F0 == 1:
        for o, c, pol in piezas:
            pos = o.matrix_world.translation.copy()
            if o.name in prev:
                v = (pos - prev[o.name][0]) * FPS / ESC; dv = (v - prev[o.name][1]).length if prev[o.name][1] is not None else 0
                if dv > 2.5 and f > 2: ev.append({"t": round(t, 3), "pieza": o.name, "dv": round(dv, 2), "z": round(pos.z, 3), "area": round(pol.area, 4)})
                prev[o.name] = (pos, v)
            else: prev[o.name] = (pos, None)
    if not contacto and min((o.matrix_world @ Vector(b)).z for o, c, pol in piezas for b in o.bound_box) < 0.004: contacto = f   # primer contacto real con el suelo
    # la grieta avanza desde la esquina de impacto: delante del frente la placa sigue entera; detrás, ya son piezas
    fr = -1.0 if not contacto else (f - contacto + 1) * 0.32
    FRENTE.outputs[0].default_value = fr
    entera.hide_render = fr > 2 * (AX + AY)
    for o, c, pol in piezas: o.hide_render = not (contacto and np.linalg.norm(c - impacto) < fr + 0.05)
    if not entera.hide_render: entera.matrix_world = REF.matrix_world @ M_REF0.inverted() @ M_ENTERA0
    if "--diag" in args and f % 5 == 0:
        P0 = np.array([list(o.matrix_world.translation) for o, c, pol in piezas]); 
        if f == 5: ref = P0.copy()
        from scipy.spatial.distance import pdist
        d = np.abs(pdist(P0) - pdist(ref)).max() if f > 5 else 0          # invariante a giros: >0 solo si la placa se rompe
        print("diag", f, round(t, 2), "zmin", round(P0[:, 2].min(), 2), "deform", round(float(d), 3), flush=True)
    if SOLO_SIM or f < F0 or (SUELTOS and f not in SUELTOS): continue
    ruta = os.path.join(OUT, f"f{f:04d}.png")
    if os.path.exists(ruta): continue
    S.render.filepath = ruta; bpy.ops.render.render(write_still=True); print("fotograma", f, flush=True)
if F0 == 1: json.dump({"fps": FPS, "escala_tiempo": ESC, "eventos": ev}, open(os.path.join(OUT, "eventos.json"), "w"), indent=0)
print("ok", len(ev), "eventos")
if SOLO_SIM and "--diag" not in args:
    for o, c, pol in piezas: print("fin", o.name, tuple(round(x, 2) for x in o.matrix_world.translation), round(pol.area, 3))
