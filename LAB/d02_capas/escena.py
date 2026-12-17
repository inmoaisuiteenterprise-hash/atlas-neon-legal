# LAB demo 02 · Billetes y documentos que se mueven entre planos de profundidad (Blender/Cycles, 3D real con oclusión, sombras y desenfoque óptico).
# Texturas (dominio público, Wikimedia Commons): testamento de Alfred Nobel (27-XI-1895), billete de 10 coronas de 1910 y de 1000 coronas de 1909 (Sveriges Riksbank).
# Uso: python3 escena.py OUT_DIR [frame_ini frame_fin] [--muestras N] [--prueba]
import bpy, math, sys, os, json
from mathutils import Vector
args = sys.argv[1:]; OUT = args[0]; F0 = int(args[1]) if len(args) > 2 else 1; F1 = int(args[2]) if len(args) > 2 else 360
SAMPLES = int(args[args.index("--muestras") + 1]) if "--muestras" in args else 20; PRUEBA = "--prueba" in args
os.makedirs(OUT, exist_ok=True); TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex")
FPS, NF = 30, 360
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
S.render.engine = "CYCLES"; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True; S.cycles.denoiser = "OPENIMAGEDENOISE"
S.cycles.max_bounces = 4; S.cycles.diffuse_bounces = 2; S.cycles.glossy_bounces = 2; S.cycles.transmission_bounces = 2; S.cycles.volume_bounces = 0
S.render.resolution_x, S.render.resolution_y = (960, 540) if PRUEBA else (1920, 1080); S.render.fps = FPS; S.frame_start, S.frame_end = 1, NF
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"
S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_depth = "8"
W = bpy.data.worlds.new("w"); S.world = W; W.use_nodes = True; W.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.0045, 0.005, 1)

def papel(nombre, img, rug=0.62):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX, img)); t.interpolation = "Cubic"
    nt.links.new(t.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rug
    b.inputs["Subsurface Weight"].default_value = 0.0; b.inputs["Specular IOR Level"].default_value = 0.25
    return m
def hoja(nombre, img, ancho, cortes=24):
    im = bpy.data.images.load(os.path.join(TEX, img)); asp = im.size[1] / im.size[0]
    bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.object; o.name = nombre; o.scale = (ancho, ancho * asp, 1)
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.subdivide(number_cuts=cortes); bpy.ops.object.mode_set(mode="OBJECT")
    o.data.materials.append(papel(nombre, img)); bpy.ops.object.shade_smooth()
    so = o.modifiers.new("grosor", "SOLIDIFY"); so.thickness = 0.00025
    return o
# mesa: superficie neutra oscura (no representa ningún mueble concreto)
bpy.ops.mesh.primitive_plane_add(size=6); mesa = bpy.context.object
mm = bpy.data.materials.new("mesa"); mm.use_nodes = True; nt = mm.node_tree; b = nt.nodes["Principled BSDF"]
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 180; nz.inputs["Detail"].default_value = 6
cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.020, 0.016, 0.013, 1); cr.color_ramp.elements[1].color = (0.045, 0.036, 0.029, 1)
nt.links.new(nz.outputs[0], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.55
mesa.data.materials.append(mm)

test = hoja("testamento", "testamento_nobel_1895.jpg", 0.44); test.location = (0, 0, 0.0009); test.rotation_euler = (0, 0, math.radians(-4))
oculto = hoja("billete_bajo", "billete_1000kr_1909.jpg", 0.20); oculto.location = (-0.20, 0.13, 0.0004); oculto.rotation_euler = (0, 0, math.radians(21))
A = hoja("billete_A", "billete_10kr_1910.jpg", 0.125); B = hoja("billete_B", "billete_10kr_1910.jpg", 0.125); C = hoja("billete_C", "billete_1000kr_1909.jpg", 0.20)
for o in (A, B, C):
    d = o.modifiers.new("curva", "SIMPLE_DEFORM"); d.deform_method = "BEND"; d.deform_axis = "Y"; d.angle = 0.0
# luz motivada: lámpara de mesa cálida arriba a la izquierda + relleno frío muy bajo
def luz(n, e, loc, rot, col, tam):
    d = bpy.data.lights.new(n, "AREA"); d.energy = e; d.color = col; d.size = tam
    o = bpy.data.objects.new(n, d); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; bpy.context.collection.objects.link(o)
luz("lampara", 38, (-0.55, 0.35, 0.75), (35, -38, 0), (1.0, 0.86, 0.68), 0.35)
luz("relleno", 3, (0.8, -0.7, 0.5), (60, 0, 50), (0.75, 0.82, 1.0), 1.2)

def eio(x): x = min(1, max(0, x)); return 0.5 - 0.5 * math.cos(math.pi * x)
def eout(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def lerp(a, b, k): return a + (b - a) * k
def L(p, q, k): return tuple(lerp(p[i], q[i], k) for i in range(len(p)))
def estado(t):
    st = {}
    # A: entra por detrás del testamento, pasa POR DEBAJO de él y sale por delante (la hoja lo tapa en el tramo central)
    u = eio((t - 0.4) / 3.2)
    st["A"] = (L((0.10, 0.36, 0.0004), (0.06, -0.20, 0.0004), u), (0, 0, math.radians(lerp(12, -9, u))), 0.0)
    # B: cae desde arriba con vaivén amortiguado y se posa ENCIMA del testamento
    v = (t - 3.0) / 1.9
    if v < 0: st["B"] = ((0.12, 0.02, 0.45), (0.4, 0.2, 0.3), 0.6)
    else:
        k = min(1, v); z = lerp(0.30, 0.0020, eout(k) if k < 1 else 1); osc = math.exp(-3.2 * k) * (1 - k)
        st["B"] = ((0.12 + 0.03 * math.sin(7 * k) * osc, 0.02 - 0.02 * k, z), (0.35 * osc * math.sin(9 * k), 0.25 * osc * math.cos(8 * k), math.radians(lerp(30, 14, eout(k)))), 0.55 * osc)
    # C: cruza en primer término, muy cerca de la cámara (desenfocado), de izquierda a derecha
    w = eio((t - 7.0) / 2.4)
    st["C"] = (L((-0.46, -0.34, 0.235), (0.42, -0.40, 0.215), w), (math.radians(-18), math.radians(6), math.radians(lerp(-8, 6, w))), 0.18)
    return st
CAM = [(0.0, (0.02, -0.78, 0.46), (0.00, 0.02, 0.0), 50, (0.0, 0.0, 0.0)),
       (3.0, (0.06, -0.70, 0.40), (0.02, -0.04, 0.0), 50, (0.02, -0.05, 0.0)),
       (6.5, (0.22, -0.55, 0.30), (0.10, 0.00, 0.0), 55, (0.12, 0.01, 0.002)),
       (9.5, (0.02, -0.52, 0.34), (-0.05, 0.00, 0.0), 55, (-0.05, 0.01, 0.0)),
       (12.0, (-0.04, -0.19, 0.24), (-0.05, 0.03, 0.0), 70, (-0.05, 0.03, 0.0))]
camd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", camd); bpy.context.collection.objects.link(cam); S.camera = cam
camd.dof.use_dof = True; camd.dof.aperture_fstop = 2.8; foco = bpy.data.objects.new("foco", None); bpy.context.collection.objects.link(foco); camd.dof.focus_object = foco
def camara(t):
    for a, b in zip(CAM, CAM[1:]):
        if a[0] <= t <= b[0]:
            k = eio((t - a[0]) / (b[0] - a[0])); return L(a[1], b[1], k), L(a[2], b[2], k), lerp(a[3], b[3], k), L(a[4], b[4], k)
    return CAM[-1][1:]
# fecha y firma del testamento (página izquierda, abajo): coordenadas de la textura -> mundo
for f in range(1, NF + 1):
    t = (f - 1) / FPS; st = estado(t)
    for k, o in (("A", A), ("B", B), ("C", C)):
        p, r, ang = st[k]; o.location = p; o.rotation_euler = r; o.modifiers["curva"].angle = ang
        o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f); o.modifiers["curva"].keyframe_insert("angle", frame=f)
    p, a, fl, fc = camara(t); cam.location = p; camd.lens = fl
    cam.rotation_euler = (Vector(a) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    foco.location = fc; cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f); camd.keyframe_insert("lens", frame=f); foco.keyframe_insert("location", frame=f)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "capas.blend"))
for f in range(F0, F1 + 1):
    S.frame_set(f); S.render.filepath = os.path.join(OUT, f"f{f:04d}.png")
    if not os.path.exists(S.render.filepath): bpy.ops.render.render(write_still=True)
