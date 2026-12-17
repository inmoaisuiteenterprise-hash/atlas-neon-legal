# LAB v2 · Demo 10 · Paso 1: el valle kárstico de Arecibo con relieve REAL (Blender/Cycles).
# Datos: Terrain Tiles «terrarium» z13 (USGS 3DEP/NED + SRTM, dominio público; AWS Open Data), 18,1 m por píxel.
# Representación sobria: relieve gris con curvas de nivel cada 20 m, mar oscuro, sol bajo del noroeste. Exageración vertical ×1,6
# (se declara en el rótulo técnico). Nada de texturas inventadas, árboles ni «maqueta»: solo la forma del terreno medido.
# La cámara baja desde el mar, al norte, hasta quedar casi cenital sobre la dolina donde se construyó el telescopio.
# Uso: python3 relieve.py OUT f0 f1 [--muestras N] [--prueba] [--fotogramas a,b] [--anclas]
import bpy, math, os, sys, json
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "comun"))
import bl
from mathutils import Vector

AQUI = os.path.dirname(os.path.abspath(__file__))
OUT, F0, F1, opt = bl.argumentos()
TI = json.load(open(os.path.join(AQUI, "tiempos.json"))); DUR = TI["fin_relieve"]; NF = int(round(DUR * bl.FPS))
S = bl.escena(opt["muestras"], opt["prueba"], NF, exposicion=0.0)
EXA = 1.6; MPX = 0.01814                       # km por píxel; exageración vertical
E = np.load(os.path.join(AQUI, "dem_arecibo.npy")).astype(np.float32)[::2, ::2]
h, w = E.shape; R0, C0 = 1087 / 2, 1250 / 2    # telescopio en el origen
ys, xs = np.mgrid[0:h, 0:w]
X = (xs - C0) * MPX * 2; Y = (R0 - ys) * MPX * 2; Z = np.where(E > 0.5, E, -0.4) / 1000 * EXA          # el mar queda bajo el plano de agua
verts = np.stack([X, Y, Z], -1).reshape(-1, 3)
caras = []
idx = np.arange(h * w).reshape(h, w)
a, b, c, d = idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()
me = bpy.data.meshes.new("terreno"); me.vertices.add(len(verts)); me.vertices.foreach_set("co", verts.astype(np.float32).ravel())
nq = len(a); me.loops.add(nq * 4); me.polygons.add(nq)
me.loops.foreach_set("vertex_index", np.stack([a, b, c, d], -1).ravel().astype(np.int32))
me.polygons.foreach_set("loop_start", (np.arange(nq) * 4).astype(np.int32)); me.polygons.foreach_set("loop_total", np.full(nq, 4, np.int32))
me.update(); me.validate()
ter = bpy.data.objects.new("terreno", me); bl.enlaza(ter); me.polygons.foreach_set("use_smooth", [True] * nq)

# material: gris hipsométrico + curvas de nivel cada 20 m + mar oscuro
m = bpy.data.materials.new("relieve"); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; B = N["Principled BSDF"]
geo = N.new("ShaderNodeNewGeometry"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
metros = N.new("ShaderNodeMath"); metros.operation = "MULTIPLY"; metros.inputs[1].default_value = 1000 / EXA; L.new(sep.outputs["Z"], metros.inputs[0])
ramp = N.new("ShaderNodeValToRGB"); el = ramp.color_ramp.elements
el[0].position = 0.0; el[0].color = (0.030, 0.040, 0.050, 1); el[1].position = 1.0; el[1].color = (0.56, 0.55, 0.52, 1)
e1 = el.new(0.004); e1.color = (0.17, 0.17, 0.165, 1); e2 = el.new(0.25); e2.color = (0.27, 0.265, 0.25, 1); e3 = el.new(0.6); e3.color = (0.50, 0.49, 0.46, 1)
norm = N.new("ShaderNodeMath"); norm.operation = "DIVIDE"; norm.inputs[1].default_value = 600.0; L.new(metros.outputs[0], norm.inputs[0]); L.new(norm.outputs[0], ramp.inputs[0])
# curvas: distancia a múltiplo de 20 m
div = N.new("ShaderNodeMath"); div.operation = "DIVIDE"; div.inputs[1].default_value = 20.0; L.new(metros.outputs[0], div.inputs[0])
fr = N.new("ShaderNodeMath"); fr.operation = "FRACT"; L.new(div.outputs[0], fr.inputs[0])
d1 = N.new("ShaderNodeMath"); d1.operation = "SUBTRACT"; d1.inputs[1].default_value = 0.5; L.new(fr.outputs[0], d1.inputs[0])
ab = N.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; L.new(d1.outputs[0], ab.inputs[0])
lin = N.new("ShaderNodeMapRange"); lin.inputs["From Min"].default_value = 0.44; lin.inputs["From Max"].default_value = 0.5
lin.inputs["To Min"].default_value = 0.0; lin.inputs["To Max"].default_value = 1.0; L.new(ab.outputs[0], lin.inputs[0])
tierra = N.new("ShaderNodeMath"); tierra.operation = "GREATER_THAN"; tierra.inputs[1].default_value = 1.5; L.new(metros.outputs[0], tierra.inputs[0])
k = N.new("ShaderNodeMath"); k.operation = "MULTIPLY"; L.new(lin.outputs[0], k.inputs[0]); L.new(tierra.outputs[0], k.inputs[1])
k2 = N.new("ShaderNodeMath"); k2.operation = "MULTIPLY"; k2.inputs[1].default_value = 0.8; L.new(k.outputs[0], k2.inputs[0])
mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["B"].default_value = (0.25, 0.24, 0.22, 1)
L.new(k2.outputs[0], mx.inputs["Factor"]); L.new(ramp.outputs[0], mx.inputs["A"]); L.new(mx.outputs["Result"], B.inputs["Base Color"])
B.inputs["Roughness"].default_value = 0.9
me.materials.append(m)

# mar: plano de agua oscuro que se extiende más allá del modelo (no se ven bordes de «maqueta»)
agua = bl.mat("agua", (0.012, 0.018, 0.024), rug=0.35, var_rug=0.1)
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, 0.0)); bpy.context.object.data.materials.append(agua)
# anillo rojo de 305 m de diámetro, al tamaño real, sobre la dolina del telescopio (aparece en la frase del tamaño)
ROJO = bpy.data.materials.new("anillo"); ROJO.use_nodes = True; nb = ROJO.node_tree.nodes["Principled BSDF"]
nb.inputs["Base Color"].default_value = (1.0, 0.024, 0.024, 1); nb.inputs["Emission Color"].default_value = (1.0, 0.024, 0.024, 1); nb.inputs["Emission Strength"].default_value = 0.0
bpy.ops.mesh.primitive_torus_add(major_radius=0.1525, minor_radius=0.004, major_segments=160, minor_segments=8, location=(0, 0, 0)); anillo = bpy.context.object
anillo.data.materials.append(ROJO); anillo.visible_shadow = False
# luz: sol bajo del noroeste + cielo oscuro
sol = bpy.data.lights.new("sol", "SUN"); sol.energy = 3.2; sol.angle = math.radians(1.5); sol.color = (1.0, 0.93, 0.84)
so = bpy.data.objects.new("sol", sol); bl.enlaza(so); so.rotation_euler = (math.radians(52), 0, math.radians(-135))
S.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.05, 0.06, 0.075, 1); S.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0

# telescopio: centro de la dolina (origen). Cámara: del mar (norte) a casi cenital sobre la dolina.
Zt = float(Z[int(R0), int(C0)]); anillo.location.z = Zt + 0.012
CK = [(0.0, (1.0, 22.0, 7.0), (0.0, 10.0, 0.0), 35, (0.0, 10.0, 0.0), True),
      (DUR * 0.55, (0.8, 9.5, 5.2), (0.0, 1.8, Zt), 36, (0.0, 1.8, Zt), False),
      (DUR, (0.05, 1.3, 6.6 + Zt), (0.0, 0.0, Zt), 40, (0.0, 0.0, Zt), True)]
CAM = bl.Camara(S, CK, fstop=11.0, arriba=(0, 1, 1)); CAM.d.clip_end = 100
T_ANI = TI.get("anillo", DUR - 1.2)
def preparar(t):
    CAM.aplica(t); u = bl.eio((t - T_ANI) / 0.8); anillo.hide_render = u <= 0; nb.inputs["Emission Strength"].default_value = 2.5 * u
def anclas(t): return {"telescopio": bl.proyecta(S, CAM.o, (0, 0, Zt)), "costa": bl.proyecta(S, CAM.o, (0.0, 12.5, 0.0))}
bl.bucle(S, OUT, F0, F1, opt, preparar, anclas=anclas)
