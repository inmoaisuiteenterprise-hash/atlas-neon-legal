# LAB demo 07 · Reconstrucción 3D ESQUEMÁTICA de un espacio histórico: el radiotelescopio de Arecibo (configuración de 1974, sin la cúpula gregoriana de 1997).
# Cifras documentadas: plato de 305 m (casquete esférico de 265 m de radio), plataforma de 820 t a unos 150 m sobre el plato, 18 cables principales
# (6 por torre), tres torres de hormigón (una de 111 m y dos de 81 m, con la cima a la misma cota), brazo azimutal de 93 m (Wikipedia «Arecibo Telescope»;
# Cornell Chronicle «Some facts about Arecibo»). APROXIMADO (sin dato a mano): distancia de las torres al centro, tamaño del triángulo, terreno
# (se representa neutro, sin inventar el relieve de la dolina), detalles de la plataforma. No hay personas.
# Uso: python3 escena.py OUT_DIR [f0 f1] [--muestras N] [--prueba]
import bpy, bmesh, math, sys, os, json
from mathutils import Vector
args = sys.argv[1:]; OUT = args[0]; F0 = int(args[1]) if len(args) > 2 else 1; F1 = int(args[2]) if len(args) > 2 else 420
SAMPLES = int(args[args.index("--muestras") + 1]) if "--muestras" in args else 20; PRUEBA = "--prueba" in args
os.makedirs(OUT, exist_ok=True); FPS, NF = 30, 420
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
S.render.engine = "CYCLES"; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True; S.cycles.denoiser = "OPENIMAGEDENOISE"
S.cycles.max_bounces = 4; S.cycles.diffuse_bounces = 2; S.cycles.glossy_bounces = 2; S.cycles.volume_bounces = 0
S.render.resolution_x, S.render.resolution_y = (960, 540) if PRUEBA else (1920, 1080); S.render.fps = FPS; S.frame_start, S.frame_end = 1, NF
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; S.render.image_settings.file_format = "PNG"
S.render.film_transparent = False
# cielo neutro: degradado gris azulado, luz cenital difusa + sol bajo suave (no es una hora documentada)
Wd = bpy.data.worlds.new("w"); S.world = Wd; Wd.use_nodes = True; nt = Wd.node_tree; bgn = nt.nodes["Background"]
tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); cr = nt.nodes.new("ShaderNodeValToRGB")
cr.color_ramp.elements[0].position = 0.5; cr.color_ramp.elements[0].color = (0.20, 0.22, 0.25, 1); cr.color_ramp.elements[1].position = 0.6; cr.color_ramp.elements[1].color = (0.11, 0.13, 0.16, 1)
nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], cr.inputs[0]); nt.links.new(cr.outputs[0], bgn.inputs[0]); bgn.inputs[1].default_value = 0.8
def mat(n, c, met=0.0, rug=0.6):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Metallic"].default_value = met; b.inputs["Roughness"].default_value = rug; return m
HORM = mat("hormigon", (0.42, 0.41, 0.39), 0, 0.85); ACERO = mat("acero", (0.36, 0.37, 0.39), 0.8, 0.45); CABLE = mat("cable", (0.10, 0.10, 0.11), 0.6, 0.5)
SUELO = mat("suelo", (0.075, 0.08, 0.075), 0, 0.95)
def niebla(m, col=(0.20, 0.22, 0.25), dist=1400.0):
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; out = nt.nodes["Material Output"]
    cd = nt.nodes.new("ShaderNodeCameraData"); mth = nt.nodes.new("ShaderNodeMath"); mth.operation = "DIVIDE"; mth.inputs[1].default_value = dist
    ex = nt.nodes.new("ShaderNodeMath"); ex.operation = "MULTIPLY"; ex.inputs[1].default_value = -1.0
    ep = nt.nodes.new("ShaderNodeMath"); ep.operation = "EXPONENT"; inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (*col, 1); em.inputs[1].default_value = 1.0
    mx = nt.nodes.new("ShaderNodeMixShader"); L = nt.links.new
    L(cd.outputs["View Distance"], mth.inputs[0]); L(mth.outputs[0], ex.inputs[0]); L(ex.outputs[0], ep.inputs[0]); L(ep.outputs[0], inv.inputs[1])
    L(inv.outputs[0], mx.inputs[0]); L(b.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs["Surface"])
niebla(SUELO)
def niebla_altura(m, z0, z1, col=(0.20, 0.22, 0.25)):
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; out = nt.nodes["Material Output"]
    g = nt.nodes.new("ShaderNodeNewGeometry"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = z1; mr.inputs["From Max"].default_value = z0; mr.clamp = True
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (*col, 1); mx = nt.nodes.new("ShaderNodeMixShader"); L = nt.links.new
    L(g.outputs["Position"], sp.inputs[0]); L(sp.outputs["Z"], mr.inputs["Value"]); L(mr.outputs["Result"], mx.inputs[0])
    L(b.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs["Surface"])
# plato: casquete esférico (R = 265 m, diámetro 305 m), superficie de paneles con retícula
R, RD = 265.0, 152.5; zr = R - math.sqrt(R * R - RD * RD)
bm = bmesh.new(); nr, ns = 60, 180
verts = [[None] * ns for _ in range(nr + 1)]
cen = bm.verts.new((0, 0, 0))
for i in range(1, nr + 1):
    r = RD * i / nr; z = R - math.sqrt(R * R - r * r)
    for j in range(ns):
        a = 2 * math.pi * j / ns; verts[i][j] = bm.verts.new((r * math.cos(a), r * math.sin(a), z))
for j in range(ns): bm.faces.new((cen, verts[1][j], verts[1][(j + 1) % ns]))
for i in range(1, nr):
    for j in range(ns): bm.faces.new((verts[i][j], verts[i + 1][j], verts[i + 1][(j + 1) % ns], verts[i][(j + 1) % ns]))
me = bpy.data.meshes.new("plato"); bm.to_mesh(me); plato = bpy.data.objects.new("plato", me); bpy.context.collection.objects.link(plato)
pm = bpy.data.materials.new("paneles"); pm.use_nodes = True; pnt = pm.node_tree; pb = pnt.nodes["Principled BSDF"]
pb.inputs["Metallic"].default_value = 0.15; pb.inputs["Roughness"].default_value = 0.55
br = pnt.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 1.0; br.inputs["Mortar Size"].default_value = 0.02
br.inputs["Color1"].default_value = (0.70, 0.71, 0.72, 1); br.inputs["Color2"].default_value = (0.64, 0.65, 0.66, 1); br.inputs["Mortar"].default_value = (0.16, 0.16, 0.17, 1)
tco = pnt.nodes.new("ShaderNodeTexCoord"); mp = pnt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / 1.8, 1 / 0.9, 1)   # paneles de ~1 × 2 m (3 × 6 pies)
pnt.links.new(tco.outputs["Object"], mp.inputs[0]); pnt.links.new(mp.outputs[0], br.inputs[0])
br2 = pnt.nodes.new("ShaderNodeTexBrick"); br2.inputs["Scale"].default_value = 1 / 40.0; br2.inputs["Mortar Size"].default_value = 0.9; br2.offset = 0.0
br2.inputs["Color1"].default_value = (1, 1, 1, 1); br2.inputs["Color2"].default_value = (1, 1, 1, 1); br2.inputs["Mortar"].default_value = (0.35, 0.35, 0.36, 1)
mul = pnt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 1.0
pnt.links.new(tco.outputs["Object"], br2.inputs[0]); pnt.links.new(br.outputs["Color"], mul.inputs[6]); pnt.links.new(br2.outputs["Color"], mul.inputs[7]); pnt.links.new(mul.outputs[2], pb.inputs["Base Color"])
me.materials.append(pm); bpy.ops.object.select_all(action="DESELECT"); plato.select_set(True); bpy.context.view_layer.objects.active = plato; bpy.ops.object.shade_smooth()
# terreno neutro a la cota del borde, con el hueco del plato
bpy.ops.mesh.primitive_circle_add(vertices=180, radius=RD + 2, fill_type="NOTHING", location=(0, 0, zr)); anillo = bpy.context.object
bpy.ops.mesh.primitive_plane_add(size=30000, location=(0, 0, zr - 0.05)); suelo = bpy.context.object; suelo.data.materials.append(SUELO)
suelo.hide_render = True; bo = suelo.modifiers.new("hueco", "BOOLEAN"); bpy.ops.mesh.primitive_cylinder_add(vertices=180, radius=RD + 1, depth=200, location=(0, 0, zr)); hueco = bpy.context.object
bo.object = hueco; hueco.hide_render = True; hueco.hide_viewport = True; bpy.data.objects.remove(anillo)
# torres: cimas a la misma cota (z = zr + 111). La alta en el suelo; las bajas sobre un relleno neutro de 30 m (el relieve real no se modela)
TOP = zr + 111.0; RT = 225.0
for k in range(3): pass
torres = []
for k, (ang, h) in enumerate(((90, 111.0), (210, 81.0), (330, 81.0))):
    a = math.radians(ang); x, y = RT * math.cos(a), RT * math.sin(a); base = TOP - h
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=9.5, radius2=5.5, depth=h + 40, location=(x, y, base - 20 + (h + 40) / 2)); tw = bpy.context.object
    tw.rotation_euler = (0, 0, a + math.pi / 4); tw.data.materials.append(HORM)
    torres.append(Vector((x, y, TOP)))
niebla_altura(HORM, zr - 10, zr + 55); niebla_altura(CABLE, zr - 10, zr + 45)
# plataforma triangular (aprox. 65 m de lado) a unos 150 m sobre el fondo del plato, con brazo azimutal curvo de 93 m y alimentador colgante
ZP = 150.0; LADO = 65.0; rp = LADO / math.sqrt(3)
esq = [Vector((rp * math.cos(math.radians(a)), rp * math.sin(math.radians(a)), ZP)) for a in (90, 210, 330)]
def viga(p, q, r=0.9, m=ACERO):
    d = q - p; bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=r, depth=d.length, location=(p + q) / 2)
    o = bpy.context.object; o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); o.data.materials.append(m); return o
for i in range(3):
    viga(esq[i], esq[(i + 1) % 3], 1.6); viga(esq[i] + Vector((0, 0, 9)), esq[(i + 1) % 3] + Vector((0, 0, 9)), 1.2)
    viga(esq[i], esq[i] + Vector((0, 0, 9)), 1.2); viga(esq[i], esq[(i + 1) % 3] + Vector((0, 0, 9)), 0.6)
pts = [Vector((46.5 * math.sin(math.radians(a)), 0, ZP - 8 - 30 * (1 - math.cos(math.radians(a))))) for a in range(-55, 56, 5)]   # arco de ~93 m
for p, q in zip(pts, pts[1:]): viga(p, q, 1.1)
viga(Vector((0, 0, ZP)), Vector((0, 0, ZP - 8)), 1.4)
bpy.ops.mesh.primitive_cube_add(size=1, location=(pts[5].x, 0, pts[5].z - 5)); casa = bpy.context.object; casa.scale = (8, 6, 7); casa.data.materials.append(ACERO)
viga(Vector((pts[16].x, 0, pts[16].z)), Vector((pts[16].x - 2, 0, pts[16].z - 29)), 0.5)          # alimentador lineal colgante (esquemático)
# cables: 6 por torre hacia la esquina más cercana de la plataforma + vientos traseros al suelo
for k, tp in enumerate(torres):
    c = esq[k]
    for j in range(6):
        off = Vector((0, 0, -1.5 * j)); viga(tp + off * 0.4, c + Vector(((j - 2.5) * 0.9, 0, 4)), 0.22, CABLE)
    atr = tp.copy(); atr.z = zr; d = (tp.xy.normalized()) * 150; atr.x += d.x; atr.y += d.y
    for j in range(3): viga(tp, atr + Vector(((j - 1) * 6, (j - 1) * 6, 0)), 0.22, CABLE)
# luces
sun = bpy.data.lights.new("sol", "SUN"); sun.energy = 2.2; sun.angle = math.radians(4); sun.color = (1.0, 0.95, 0.88)
so = bpy.data.objects.new("sol", sun); so.rotation_euler = (math.radians(58), 0, math.radians(-35)); bpy.context.collection.objects.link(so)
# cámara: aproximación aérea -> descenso hasta el borde -> avance por debajo de la plataforma mirando hacia arriba
def eio(x): x = min(1, max(0, x)); return 0.5 - 0.5 * math.cos(math.pi * x)
CAM = [(0.0, (-560, -760, 420), (0, 0, 60), 35), (4.0, (-380, -520, 250), (0, 0, 80), 35),
       (8.0, (-150, -230, 70), (0, 0, 120), 28), (11.0, (-40, -70, 40), (0, 0, 150), 24), (14.0, (10, -20, 30), (6, 0, 150), 22)]
camd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", camd); bpy.context.collection.objects.link(cam); S.camera = cam; camd.clip_end = 5000
def L(a, b, k): return [a[i] + (b[i] - a[i]) * k for i in range(3)]
def camara(t):
    for a, b in zip(CAM, CAM[1:]):
        if a[0] <= t <= b[0]:
            k = eio((t - a[0]) / (b[0] - a[0])); return L(a[1], b[1], k), L(a[2], b[2], k), a[3] + (b[3] - a[3]) * k
    return CAM[-1][1], CAM[-1][2], CAM[-1][3]
from bpy_extras.object_utils import world_to_camera_view
anclas = {}
for f in range(1, NF + 1):
    t = (f - 1) / FPS; p, a, fl = camara(t); cam.location = p; camd.lens = fl
    cam.rotation_euler = (Vector(a) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f); camd.keyframe_insert("lens", frame=f)
for f in range(1, NF + 1):
    S.frame_set(f); fila = {}
    for n, w in (("fondo", Vector((0, 0, 0))), ("plataforma", Vector((0, 0, ZP))), ("borde", Vector((RD, 0, zr))), ("borde2", Vector((-RD, 0, zr)))):
        v = world_to_camera_view(S, cam, w); fila[n] = (round(v.x, 5), round(1 - v.y, 5), round(v.z, 2))
    anclas[f] = fila
json.dump(anclas, open(os.path.join(OUT, "anclas.json"), "w"))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "arecibo.blend"))
for f in range(F0, F1 + 1):
    S.frame_set(f); S.render.filepath = os.path.join(OUT, f"f{f:04d}.png")
    if not os.path.exists(S.render.filepath): bpy.ops.render.render(write_still=True)
