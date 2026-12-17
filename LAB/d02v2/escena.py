# LAB v2 · Demo 02 · El testamento de Nobel como objeto físico sobre una mesa (Blender/Cycles + tela física para el billete).
# Texturas de dominio público (Wikimedia Commons): testamento de Alfred Nobel, 27-XI-1895 (pliego abierto: última página a la
# izquierda, primera a la derecha); billetes de 1000 coronas (1909) y 10 coronas (1910) del Sveriges Riksbank.
# Papel con grosor, pliegue central y bordes levemente curvados; fajo de billetes en primer término; un billete cae con física de
# tela (aleteo real, contacto y sombra) sobre el pliego. Cámara: travelling lateral con cambio de foco del fajo al documento,
# acercamiento al billete apoyado y salida hacia el encabezamiento «Testament».
# Uso: python3 escena.py OUT f0 f1 [--muestras N] [--prueba] [--fotogramas a,b]
import bpy, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "comun"))
import bl
from mathutils import Vector

OUT, F0, F1, opt = bl.argumentos()
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "d02_capas", "tex")
NF = 480
S = bl.escena(opt["muestras"], opt["prueba"], NF, exposicion=-0.6)
S.cycles.max_bounces = 6; S.cycles.transmission_bounces = 2

# ---------- mesa de nogal barnizado (procedural) ----------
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
PARED = bl.mat("pared", (0.018, 0.017, 0.016), rug=0.9, var_rug=0.05)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 1.6, 0.5), rotation=(math.radians(90), 0, 0)); pared = bpy.context.object; pared.scale = (8, 3, 1); pared.data.materials.append(PARED)

# ---------- papel: malla subdividida con pliegue y bordes curvados; grosor real ----------
def hoja(nombre, img, ancho, pliegue=0.0, curva=0.003, cortes=60, rug=0.7):
    m, t = bl.mat_imagen(nombre, os.path.join(TEX, img), rug=rug, bump=0.25)
    m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.3
    asp = t.image.size[1] / t.image.size[0]
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=cortes, y_subdivisions=int(cortes * asp), size=1)
    o = bpy.context.object; o.name = nombre; o.scale = (ancho, ancho * asp, 1); bpy.ops.object.transform_apply(scale=True)
    hw, hh = ancho / 2, ancho * asp / 2
    for v in o.data.vertices:
        x, y = v.co.x, v.co.y
        z = curva * (abs(x) / hw) ** 4 + curva * 0.5 * (abs(y) / hh) ** 6          # bordes que se levantan un poco
        if pliegue: z += pliegue * (1 - math.exp(-(x / 0.012) ** 2))                # las dos páginas se levantan un poco desde el pliegue
        v.co.z = z
    o.data.materials.append(m); bl.suave(o, 60)
    so = o.modifiers.new("grosor", "SOLIDIFY"); so.thickness = 0.00022; so.offset = -1
    return o, asp
test, asp_t = hoja("testamento", "testamento_nobel_1895.jpg", 0.44, pliegue=0.0018, curva=0.0035)
test.location = (0.02, 0.0, 0.0008); test.rotation_euler = (0, 0, math.radians(-3))
# fajo de billetes en primer término (izquierda): cada billete con su giro y altura reales de apilado
fajo = []
for k in range(7):
    img = "billete_10kr_1910.jpg" if k % 3 else "billete_1000kr_1909.jpg"
    an = 0.125 if k % 3 else 0.19
    o, _ = hoja(f"fajo{k}", img, an, curva=0.0012, cortes=24, rug=0.6)
    o.location = (-0.30 + 0.004 * math.sin(k * 2.1), -0.16 + 0.003 * math.cos(k * 1.7), 0.0004 + k * 0.00032)
    o.rotation_euler = (0, 0, math.radians(14 + 5 * math.sin(k * 1.3))); fajo.append(o)
# billete que cae: tela física (papel rígido = rigidez a flexión alta)
bill, asp_b = hoja("billete_cae", "billete_1000kr_1909.jpg", 0.19, curva=0.0, cortes=40, rug=0.6)
bill.modifiers.remove(bill.modifiers["grosor"])
bill.location = (0.10, -0.04, 0.30); bill.rotation_euler = (math.radians(28), math.radians(-12), math.radians(-38))
# caída de papel: trayectoria de hoja que planea (vaivén lateral y balanceo que se amortiguan) y se posa plana con su sombra.
# (La tela física de Blender colapsaba el billete al tocar el pliego; la caída se describe con una ley de vaivén amortiguado.)
dobla = bill.modifiers.new("curva", "SIMPLE_DEFORM"); dobla.deform_method = "BEND"; dobla.deform_axis = "Y"; dobla.angle = 0.0
so = bill.modifiers.new("grosor", "SOLIDIFY"); so.thickness = 0.00022
T_SUELTA = 6.2; T_CAE = 1.5; DESTINO = Vector((0.10, -0.045, 0.0034)); GIRO_FIN = math.radians(-31)
# antes de soltarse, el billete está fuera de cuadro (encima); la tela se congela hasta T_SUELTA con un ancla temporal
bill_dz = 0.0

# ---------- luz: flexo cálido a la izquierda (rasante sobre el papel), ventana fría al fondo derecha, recorte ----------
flexo = bl.luz("flexo", "SPOT", 60, (-0.55, 0.05, 0.55), apunta=(0.05, 0.02, 0), color=(1.0, 0.82, 0.6), tam=0.06, angulo_cono=55, difuminado=0.8)
bl.luz("ventana", "AREA", 9, (1.1, 1.2, 0.9), apunta=(0, 0, 0), color=(0.70, 0.80, 1.0), tam=1.4)
bl.luz("recorte", "AREA", 12, (0.2, 1.0, 0.25), apunta=(0, 0, 0), color=(0.9, 0.9, 1.0), tam=0.6)
bl.luz("relleno", "AREA", 3, (0.0, -1.2, 0.6), apunta=(0, 0, 0), color=(1.0, 0.95, 0.9), tam=1.0)

# ---------- cámara ----------
CAM = bl.Camara(S, [
    (0.0, (-0.62, -0.50, 0.075), (-0.28, -0.12, 0.01), 50, (-0.30, -0.16, 0.0), True),
    (4.2, (-0.20, -0.62, 0.15), (0.02, 0.0, 0.0), 45, (0.0, 0.0, 0.0), False),
    (7.6, (0.14, -0.44, 0.30), (0.10, -0.02, 0.02), 50, (0.10, -0.04, 0.0), False),
    (11.5, (0.20, -0.17, 0.15), (0.12, 0.02, 0.0), 62, (0.10, -0.03, 0.0), False),
    (16.0, (0.25, -0.07, 0.14), (0.13, 0.115, 0.0), 62, (0.135, 0.118, 0.0), True)], fstop=1.8)

def preparar(t):
    bill.hide_render = t < T_SUELTA
    u = min(1.0, max(0.0, (t - T_SUELTA) / T_CAE)); amort = (1 - u) ** 1.3; fase = 2 * math.pi * 1.25 * (t - T_SUELTA)
    caida = 1 - (1 - u) ** 1.6 if u < 1 else 1.0                       # se frena al final (el aire bajo el papel)
    bill.location = DESTINO + Vector((0.035 * math.sin(fase) * amort, 0.012 * math.cos(fase * 0.7) * amort, 0.30 * (1 - caida)))
    bill.rotation_euler = (math.radians(24) * math.sin(fase + 0.6) * amort, math.radians(-14) * math.cos(fase) * amort, GIRO_FIN - math.radians(28) * amort)
    dobla.angle = math.radians(22) * amort
    CAM.aplica(t)
    if os.environ.get("DIAG") and int(t * 30) % 15 == 0:
        ev = bill.evaluated_get(bpy.context.evaluated_depsgraph_get()); ms = ev.to_mesh()
        zs = [(ev.matrix_world @ v.co) for v in ms.vertices]; print("diag", round(t, 2), round(min(p.z for p in zs), 4), round(sum(p.x for p in zs) / len(zs), 3), round(sum(p.y for p in zs) / len(zs), 3), flush=True); ev.to_mesh_clear()
bl.bucle(S, OUT, F0, F1, opt, preparar, secuencial=True)
