# LAB v2 · utilidades comunes de Blender/Cycles para las demos de OSCURNA / OBSCURNA.
# Escena base, materiales con variación (sin «metal brillante» por defecto), estudio con ciclorama (sin horizonte),
# cámara con trayectoria continua (Hermite cúbica: velocidad continua entre claves, parada suave solo donde se pide),
# foco animado (rack focus) y exportación de anclas 2D por fotograma para los rótulos.
import bpy, math, os, sys, json
from mathutils import Vector

FPS = 30

def argumentos():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    out = a[0]; f0 = int(a[1]) if len(a) > 2 and a[1].isdigit() else 1; f1 = int(a[2]) if len(a) > 2 and a[2].isdigit() else None
    opt = {"muestras": int(a[a.index("--muestras") + 1]) if "--muestras" in a else 32, "prueba": "--prueba" in a,
           "anclas": "--anclas" in a, "sueltos": [int(x) for x in a[a.index("--fotogramas") + 1].split(",")] if "--fotogramas" in a else None,
           "guardar": "--blend" in a}
    os.makedirs(out, exist_ok=True); return out, f0, f1, opt

def escena(muestras=32, prueba=False, nf=300, exposicion=0.0, mirada="AgX - Medium High Contrast"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene
    S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = muestras
    S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = 0.02
    S.cycles.use_denoising = True; S.cycles.denoiser = "OPENIMAGEDENOISE"
    S.cycles.max_bounces = 8; S.cycles.glossy_bounces = 4; S.cycles.transmission_bounces = 8; S.cycles.transparent_max_bounces = 8
    S.cycles.caustics_reflective = False; S.cycles.caustics_refractive = False; S.cycles.blur_glossy = 1.0
    S.render.resolution_x, S.render.resolution_y = (960, 540) if prueba else (1920, 1080); S.render.resolution_percentage = 100
    S.render.fps = FPS; S.frame_start, S.frame_end = 1, nf
    S.view_settings.view_transform = "AgX"; S.view_settings.look = mirada; S.view_settings.exposure = exposicion
    S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_depth = "8"; S.render.image_settings.compression = 15
    S.render.film_transparent = False
    W = bpy.data.worlds.new("mundo"); S.world = W; W.use_nodes = True
    W.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.0045, 0.005, 1); W.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    return S

# ---------- materiales ----------
def _nodos(m): m.use_nodes = True; return m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes["Principled BSDF"]

def mat(nombre, color, metal=0.0, rug=0.5, var_rug=0.12, escala_var=18.0, bump=0.0, escala_bump=60.0, anis=0.0, emision=None, alfa=1.0, clearcoat=0.0):
    """Principled con variación de rugosidad por ruido (las superficies reales no son uniformes) y micro-relieve opcional."""
    m = bpy.data.materials.new(nombre); N, L, b = _nodos(m)
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Metallic"].default_value = metal
    if anis: b.inputs["Anisotropic"].default_value = anis
    if clearcoat: b.inputs["Coat Weight"].default_value = clearcoat
    if var_rug:
        tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = escala_var; nz.inputs["Detail"].default_value = 6
        mr = N.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = max(0.02, rug - var_rug); mr.inputs["To Max"].default_value = min(1, rug + var_rug)
        L.new(tc.outputs["Object"], nz.inputs["Vector"]); L.new(nz.outputs["Fac"], mr.inputs["Value"]); L.new(mr.outputs["Result"], b.inputs["Roughness"])
    else: b.inputs["Roughness"].default_value = rug
    if bump:
        tc2 = N.new("ShaderNodeTexCoord"); nz2 = N.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = escala_bump; nz2.inputs["Detail"].default_value = 8
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.002
        L.new(tc2.outputs["Object"], nz2.inputs["Vector"]); L.new(nz2.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    if emision: b.inputs["Emission Color"].default_value = (*emision[0], 1); b.inputs["Emission Strength"].default_value = emision[1]
    if alfa < 1: b.inputs["Alpha"].default_value = alfa
    return m

def mat_imagen(nombre, ruta, rug=0.75, bump=0.0, color_mult=None, espacio="sRGB", proyeccion=None):
    """Material a partir de una imagen real (documento, billete). El relieve se toma de la propia luminancia (fibra del papel, tinta)."""
    m = bpy.data.materials.new(nombre); N, L, b = _nodos(m)
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(ruta); t.image.colorspace_settings.name = espacio; t.interpolation = "Cubic"
    t.extension = "CLIP"
    if color_mult:
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1
        L.new(t.outputs["Color"], mx.inputs["A"]); mx.inputs["B"].default_value = (*color_mult, 1); L.new(mx.outputs["Result"], b.inputs["Base Color"])
    else: L.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rug
    if bump:
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.0004; bp.invert = True
        L.new(t.outputs["Color"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m, t

# ---------- geometría ----------
def enlaza(o, coleccion=None): (coleccion or bpy.context.scene.collection).objects.link(o); return o

def vacio(nombre, hijos=(), loc=(0, 0, 0)):
    e = bpy.data.objects.new(nombre, None); enlaza(e); e.location = loc
    for h in hijos: h.parent = e
    return e

def suave(o, angulo=35):
    for p in o.data.polygons: p.use_smooth = True
    try: o.data.set_sharp_from_angle(angle=math.radians(angulo))
    except Exception: pass
    return o

def bisel(o, ancho=0.002, seg=2):
    md = o.modifiers.new("bisel", "BEVEL"); md.width = ancho; md.segments = seg; md.limit_method = "ANGLE"; return o

def ciclorama(ancho=30.0, fondo=8.0, alto=6.0, radio=2.0, material=None, y0=0.0):
    """Suelo que se curva hacia una pared: fondo continuo, sin línea de horizonte."""
    import bmesh
    me = bpy.data.meshes.new("ciclorama"); bm = bmesh.new()
    perfil = [(y0 - fondo, 0.0)]
    for i in range(0, 25):
        a = math.pi / 2 * i / 24; perfil.append((y0 + radio * math.sin(a), radio - radio * math.cos(a)))
    perfil.append((y0 + radio, alto))
    filas = []
    for x in (-ancho / 2, ancho / 2): filas.append([bm.verts.new((x, y, z)) for y, z in perfil])
    for i in range(len(perfil) - 1): bm.faces.new((filas[0][i], filas[1][i], filas[1][i + 1], filas[0][i + 1]))
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("ciclorama", me); enlaza(o); suave(o, 80)
    if material: o.data.materials.append(material)
    return o

def luz(nombre, tipo, energia, loc, apunta=None, color=(1, 1, 1), tam=1.0, angulo_cono=None, difuminado=0.6, rot=None):
    d = bpy.data.lights.new(nombre, tipo); d.energy = energia; d.color = color
    if tipo == "AREA": d.size = tam; d.shape = "DISK"
    if tipo == "SPOT":
        d.spot_size = math.radians(angulo_cono or 40); d.spot_blend = difuminado; d.shadow_soft_size = tam
    if tipo in ("POINT",): d.shadow_soft_size = tam
    o = bpy.data.objects.new(nombre, d); enlaza(o); o.location = loc
    if apunta is not None: o.rotation_euler = (Vector(apunta) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    elif rot: o.rotation_euler = [math.radians(a) for a in rot]
    return o

# ---------- tiempo y cámara ----------
def eio(x): x = min(1.0, max(0.0, x)); return x * x * x * (x * (6 * x - 15) + 10)   # smootherstep: aceleración continua
def tramo(t, a, b): return eio((t - a) / (b - a)) if b > a else float(t >= a)

def hermite(claves, t):
    """claves: lista de (t, valor(tupla), parada:bool). Velocidad continua (Catmull-Rom); en claves con parada=True la velocidad es 0."""
    if t <= claves[0][0]: return list(claves[0][1])
    if t >= claves[-1][0]: return list(claves[-1][1])
    n = len(claves)
    def vel(i):
        if claves[i][2] or i == 0 or i == n - 1: return [0.0] * len(claves[i][1])
        t0, p0, _ = claves[i - 1]; t2, p2, _ = claves[i + 1]
        return [(b - a) / (t2 - t0) for a, b in zip(p0, p2)]
    for i in range(n - 1):
        ta, pa, _ = claves[i]; tb, pb, _ = claves[i + 1]
        if ta <= t <= tb:
            h = tb - ta; s = (t - ta) / h; va, vb = vel(i), vel(i + 1)
            h00 = 2 * s ** 3 - 3 * s ** 2 + 1; h10 = s ** 3 - 2 * s ** 2 + s; h01 = -2 * s ** 3 + 3 * s ** 2; h11 = s ** 3 - s ** 2
            return [h00 * a + h10 * h * u + h01 * b + h11 * h * v for a, b, u, v in zip(pa, pb, va, vb)]

class Camara:
    """Cámara física: posición, objetivo, focal (mm) y distancia de foco animadas por claves; f/ y sensor fijos por plano."""
    def __init__(self, S, claves, fstop=2.8, sensor=36.0, arriba=None):
        self.arriba = Vector(arriba).normalized() if arriba else None   # pista de «arriba» para planos cenitales (evita giros)
        # claves: [(t, pos(3), objetivo(3), focal, foco(3) o None, parada)]
        self.claves = claves; d = bpy.data.cameras.new("cam"); d.sensor_width = sensor; d.clip_start = 0.01; d.clip_end = 400
        d.dof.use_dof = True; d.dof.aperture_fstop = fstop; d.dof.aperture_blades = 7; d.dof.aperture_ratio = 1.0
        self.o = enlaza(bpy.data.objects.new("cam", d)); S.camera = self.o; self.d = d
    def en(self, t):
        C = self.claves
        P = hermite([(c[0], c[1], c[5]) for c in C], t); A = hermite([(c[0], c[2], c[5]) for c in C], t)
        F = hermite([(c[0], (c[3],), c[5]) for c in C], t)[0]
        Fo = hermite([(c[0], c[4] if c[4] is not None else c[2], c[5]) for c in C], t)
        return Vector(P), Vector(A), F, Vector(Fo)
    def aplica(self, t, temblor=0.0):
        p, a, f, fo = self.en(t)
        if temblor:   # «cámara en mano» muy leve (ruido suave de baja frecuencia), opcional
            p = p + Vector((math.sin(t * 0.9) * temblor, math.sin(t * 0.7 + 1) * temblor * 0.6, math.sin(t * 1.1 + 2) * temblor * 0.5))
        self.o.location = p; self.d.lens = f
        if self.arriba is None: self.o.rotation_euler = (a - p).to_track_quat("-Z", "Y").to_euler()
        else:
            from mathutils import Matrix
            fw = (a - p).normalized(); r = fw.cross(self.arriba).normalized(); u = r.cross(fw)
            self.o.rotation_euler = Matrix(((r.x, u.x, -fw.x), (r.y, u.y, -fw.y), (r.z, u.z, -fw.z))).to_euler()
        self.d.dof.focus_distance = max(0.05, (fo - p).dot((a - p).normalized()))

def proyecta(S, cam, punto):
    from bpy_extras.object_utils import world_to_camera_view
    v = world_to_camera_view(S, cam, Vector(punto)); return [round(v.x * S.render.resolution_x, 1), round((1 - v.y) * S.render.resolution_y, 1), round(v.z, 3)]

def bucle(S, OUT, F0, F1, opt, preparar, anclas=None, secuencial=False):
    """Recorre fotogramas: preparar(t) coloca todo; si opt['anclas'] solo exporta anclas (rápido, sin render)."""
    F1 = F1 or S.frame_end; filas = {}
    rango = range(1, S.frame_end + 1) if opt["anclas"] else (opt["sueltos"] or range(F0, F1 + 1))
    hecho = 0
    for f in rango:
        if secuencial:   # simulaciones (tela, cuerpos rígidos): avanzar fotograma a fotograma desde el principio
            for k in range(hecho + 1, f): S.frame_set(k)
        hecho = f
        t = (f - 1) / FPS; S.frame_set(f); preparar(t)
        bpy.context.view_layer.update()
        if anclas: filas[f] = anclas(t)
        if opt["anclas"]: continue
        ruta = os.path.join(OUT, f"f{f:04d}.png")
        if os.path.exists(ruta): continue
        S.render.filepath = ruta; bpy.ops.render.render(write_still=True); print("fotograma", f, flush=True)
    if opt["anclas"] and anclas: json.dump(filas, open(os.path.join(OUT, "anclas.json"), "w"))
    if opt["guardar"]: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "escena.blend"))
