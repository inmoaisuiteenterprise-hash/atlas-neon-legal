# LAB demo 09 · Simulación física real (Blender/Bullet): una placa de vidrio cae sobre un suelo de madera y se rompe.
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
FPS, NF = 30, 240; ESC = 0.14
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
S.render.engine = "CYCLES"; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True; S.cycles.denoiser = "OPENIMAGEDENOISE"
S.cycles.max_bounces = 8; S.cycles.diffuse_bounces = 2; S.cycles.glossy_bounces = 4; S.cycles.transmission_bounces = 8; S.cycles.volume_bounces = 0
S.cycles.caustics_reflective = False; S.cycles.caustics_refractive = False; S.cycles.blur_glossy = 1.0
S.render.resolution_x, S.render.resolution_y = (960, 540) if PRUEBA else (1920, 1080); S.render.fps = FPS; S.frame_start, S.frame_end = 1, NF
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"
S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_depth = "8"
W = bpy.data.worlds.new("w"); S.world = W; W.use_nodes = True; W.node_tree.nodes["Background"].inputs[0].default_value = (0.003, 0.0035, 0.004, 1)

# ---------- suelo de madera (procedural, tablas) ----------
bpy.ops.mesh.primitive_plane_add(size=600); suelo = bpy.context.object; suelo.name = "suelo"
m = bpy.data.materials.new("madera"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.12, 1.0, 1.0)
nt.links.new(tc.outputs["Object"], mp.inputs[0])
wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 2.2; wv.inputs["Distortion"].default_value = 11; wv.inputs["Detail"].default_value = 8; wv.bands_direction = "Y"
nt.links.new(mp.outputs[0], wv.inputs[0])
br = nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 1.0; br.inputs["Mortar Size"].default_value = 0.004; br.offset = 0.5
br.inputs["Color1"].default_value = (1, 1, 1, 1); br.inputs["Color2"].default_value = (0.8, 0.8, 0.8, 1); br.inputs["Mortar"].default_value = (0.1, 0.1, 0.1, 1)
br.inputs["Brick Width"].default_value = 9.0; br.inputs["Row Height"].default_value = 1.4
nt.links.new(tc.outputs["Object"], br.inputs[0])
cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.035, 0.018, 0.009, 1); cr.color_ramp.elements[1].color = (0.11, 0.062, 0.032, 1)
nt.links.new(wv.outputs["Fac"], cr.inputs[0])
mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0
nt.links.new(cr.outputs[0], mx.inputs[6]); nt.links.new(br.outputs["Color"], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 30
rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.55; rr.inputs["To Max"].default_value = 0.78
nt.links.new(nz.outputs[0], rr.inputs[0]); nt.links.new(rr.outputs[0], b.inputs["Roughness"])
bm_ = nt.nodes.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value = 0.25; nt.links.new(br.outputs["Fac"], bm_.inputs["Height"]); nt.links.new(bm_.outputs[0], b.inputs["Normal"])
suelo.data.materials.append(m)

# ---------- vidrio ----------
vid = bpy.data.materials.new("vidrio"); vid.use_nodes = True; b = vid.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.92, 0.97, 0.95, 1); b.inputs["Transmission Weight"].default_value = 1.0
b.inputs["IOR"].default_value = 1.52; b.inputs["Roughness"].default_value = 0.015

# ---------- fractura de Voronoi ----------
random.seed(7); np.random.seed(7)
AX, AY, T = 1.0, 0.75, 0.03                    # medias dimensiones y grosor
impacto = np.array([AX, -AY])                  # la esquina (+x, −y) toca primero
pts = []
while len(pts) < 58:                            # muestreo por rechazo: más celdas (y más pequeñas) cerca de la esquina de impacto
    p = np.array([np.random.uniform(-AX, AX), np.random.uniform(-AY, AY)])
    if np.random.rand() < math.exp(-np.linalg.norm(p - impacto) / 0.45) + 0.06: pts.append(p)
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
PIV = Vector((0, 0, 6.2)); ROT = Matrix.Rotation(math.radians(-24), 4, "X") @ Matrix.Rotation(math.radians(20), 4, "Y") @ Matrix.Rotation(math.radians(28), 4, "Z")
for o, c, pol in piezas:
    o.matrix_world = Matrix.Translation(PIV) @ ROT @ Matrix.Translation((c[0], c[1], 0))
# placa entera (solo se ve hasta el primer contacto; así no se ven las juntas de la fractura antes de romperse)
bpy.ops.mesh.primitive_cube_add(size=1); entera = bpy.context.object; entera.name = "placa_entera"
entera.scale = (2 * AX, 2 * AY, T); bpy.ops.object.transform_apply(scale=True); entera.data.materials.append(vid)
bve = entera.modifiers.new("bisel", "BEVEL"); bve.width = 0.004; bve.segments = 1
M_ENTERA0 = Matrix.Translation(PIV) @ ROT; entera.matrix_world = M_ENTERA0
REF = piezas[0][0]; M_REF0 = REF.matrix_world.copy()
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

# ---------- luz y cámara ----------
def luz(n, e, loc, mira, col, tam):
    d = bpy.data.lights.new(n, "AREA"); d.energy = e; d.color = col; d.size = tam
    o = bpy.data.objects.new(n, d); o.location = loc; bpy.context.collection.objects.link(o)
    o.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
luz("clave", 1500, (-7, 6, 9), (0, 0, 0), (1.0, 0.88, 0.72), 4.0)       # cálida, a contraluz: brillos en los cantos
luz("recorte", 700, (8, 7, 5.5), (0, 0, 0.5), (0.72, 0.82, 1.0), 3.0)
luz("ventana", 170, (0.5, 10, 3.2), (0.5, 0, 0), (0.9, 0.95, 1.0), 9.0)   # se refleja en el vidrio tumbado: da forma a los cantos
luz("relleno", 70, (2, -9, 5), (0, 0, 0.5), (0.85, 0.9, 1.0), 6.0)
cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); bpy.context.collection.objects.link(cam); S.camera = cam
cd.lens = 42; cd.clip_end = 3000; cd.dof.use_dof = True; cd.dof.aperture_fstop = 4.0
foco = bpy.data.objects.new("foco", None); bpy.context.collection.objects.link(foco); cd.dof.focus_object = foco
def eio_(x): return 0.5 - 0.5 * math.cos(math.pi * x)
def camara(t):
    # plano bajo, casi a ras de suelo; acompaña la caída y se acerca despacio a los fragmentos
    k = min(1, max(0, (t - 3.2) / 4.6)); k = 0.5 - 0.5 * math.cos(math.pi * k)
    p = Vector((1.6, -6.8, 1.5)).lerp(Vector((1.1, -4.7, 0.95)), k); q = Vector((0.5, 0, 1.25)).lerp(Vector((0.5, -0.15, 0.05)), eio_(min(1, t / 3.0))).lerp(Vector((0.25, 0.15, 0.05)), k)
    return p, q
foco_p = lambda t: Vector((0.6, -0.15, 0.1)) if t > 2.6 else Vector((0.4, 0, 2.6)).lerp(Vector((0.6, -0.15, 0.1)), t / 2.6)

# ---------- simulación paso a paso + eventos de choque ----------
ev = []; prev = {}; contacto = False
print("piezas", len(piezas), "restricciones", nc, flush=True)
for f in range(1, F1 + 1):
    S.frame_set(f); t = (f - 1) / FPS
    p, q = camara(t); cam.location = p; cam.rotation_euler = (q - p).to_track_quat("-Z", "Y").to_euler(); foco.location = foco_p(t)
    if f == 1 or SOLO_SIM or F0 == 1:
        for o, c, pol in piezas:
            pos = o.matrix_world.translation.copy()
            if o.name in prev:
                v = (pos - prev[o.name][0]) * FPS / ESC; dv = (v - prev[o.name][1]).length if prev[o.name][1] is not None else 0
                if dv > 2.5 and f > 2: ev.append({"t": round(t, 3), "pieza": o.name, "dv": round(dv, 2), "z": round(pos.z, 3), "area": round(pol.area, 4)})
                prev[o.name] = (pos, v)
            else: prev[o.name] = (pos, None)
    if not contacto and min((o.matrix_world @ Vector(b)).z for o, c, pol in piezas for b in o.bound_box) < 0.004: contacto = True   # primer contacto real con el suelo
    entera.hide_render = contacto
    for o, c, pol in piezas: o.hide_render = not contacto
    if not contacto: entera.matrix_world = REF.matrix_world @ M_REF0.inverted() @ M_ENTERA0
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
