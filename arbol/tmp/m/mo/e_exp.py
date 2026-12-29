# e_exp.py: el expediente que se abre sobre el mapa. modo: fondo | tapa n0 n1 | sombra n0 n1
import sys; sys.path.insert(0,'/tmp/m/mo'); src=open('/tmp/m/mo/e_h01a.py').read().split('\n'); from mesa3d import *
MO_=sys.argv[1]; W_,S_=(int(sys.argv[2]),int(sys.argv[3])); limpia(); exec('\n'.join(l for l in src[2:8]).replace("7.6,(.1,.0,0)","7.6,(.1,.0,.045)")) # misma mesa
for l in src[2:9]:
    if l.startswith('camara'): exec(l)
XL=-3.05 # bisagra, a la izquierda del mapa
def tela(n,col,rug=.75): # tela de encuadernar: trama fina y roces
    m=mat(n,col,rug,esp=.35); L=m.node_tree.links; p=m.node_tree.nodes['Principled BSDF']; co=_nodo(m,'ShaderNodeTexCoord'); w1=_nodo(m,'ShaderNodeTexWave',Scale=26,Distortion=.6,Detail=2); w2=_nodo(m,'ShaderNodeTexWave',Scale=26,Distortion=.6,Detail=2); w2.bands_direction='Y'; n1=_nodo(m,'ShaderNodeTexNoise',Scale=2.2,Detail=11,Roughness=.7); n2=_nodo(m,'ShaderNodeTexNoise',Scale=.6,Detail=8)
    for x in (w1,w2,n1,n2): L.new(co.outputs['Object'],x.inputs['Vector'])
    s=_nodo(m,'ShaderNodeMath',operation='ADD'); L.new(w1.outputs[1],s.inputs[0]); L.new(w2.outputs[1],s.inputs[1]); s2=_nodo(m,'ShaderNodeMath',operation='MULTIPLY_ADD'); s2.inputs[1].default_value=1.6; L.new(n1.outputs[0],s2.inputs[0]); L.new(s.outputs[0],s2.inputs[2]); bu=_nodo(m,'ShaderNodeBump',Strength=.34,Distance=.008); L.new(s2.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],p.inputs['Normal'])
    r=_nodo(m,'ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.30; r.color_ramp.elements[1].position=.72; r.color_ramp.elements[0].color=(*[c*.45 for c in col],1); r.color_ramp.elements[1].color=(*[min(1,c*1.75+.008) for c in col],1); L.new(n2.outputs[0],r.inputs[0]); L.new(r.outputs[0],p.inputs['Base Color']); return m
from mesa3d import _nodo
azul=tela('tela',(.020,.040,.055)); cu=mat('cuero2',(.085,.032,.014),.42); rugoso(cu,20,.6,9,(.3,.66),.02); la=laton()
AN,AL=6.45,8.15 # ancho y alto de la carpeta
CX,CY=XL+AN/2,.12
caja(AN,AL,.03,azul,(CX,CY,-.004),b=.01) # contratapa, bajo el mapa
for q in (caja(.30,AL+.02,.05,cu,(XL+.02,CY,.0),b=.02),): pass
e=bpy.data.objects.new('tapa',None); bpy.context.collection.objects.link(e); P=[caja(AN,AL,.085,azul,(AN/2,0,.045),b=.02),caja(.62,AL+.015,.10,cu,(.28,0,.045),b=.02)]
for sy in (1,-1): # cantoneras de cuero
    v=[(AN+.012,sy*(AL/2+.012),z) for z in (-.006,.098)]+[(AN-1.05,sy*(AL/2+.012),z) for z in (-.006,.098)]+[(AN+.012,sy*(AL/2-1.05),z) for z in (-.006,.098)]; f=[(1,3,5),(0,4,2),(0,2,3,1),(0,1,5,4),(2,4,5,3)]; o=malla('cant',v,f); P.append(pon(o,cu,suave=False))
o=papel('etiqueta.jpg',3.5,(3.55,1.15,.083),0,.006,.01,4,40,rug=.8); P.append(o)
for sy in (1,-1): P.append(caja(.55,.24,.05,la,(AN-.18,sy*1.9,.10),b=.03)) # cierres
ci=mat('cinta',(.16,.03,.02),.7); rugoso(ci,50,.4,4,dist=.01); P+=[caja(.16,AL+.03,.012,ci,(4.95+.55,0,.094),b=.003)]
for o in P: o.parent=e
e.location=(XL,CY,.42)
def ang(k): return 176*k
def eas(x): x=min(1,max(0,x)); return x*x*x*(x*(6*x-15)+10)
def pose(n): t=n/30; q=eas((t-.30)/1.45); e.rotation_euler=(0,-math.radians(176*q),0); e.location=(XL,CY,.42+.30*math.sin(math.pi*min(1,q))+.35*q)
s=bpy.context.scene; O='/tmp/m/m3/exp/'; os.makedirs(O,exist_ok=True)
if MO_=='fondo':
    for o in P: o.hide_render=True
    bpy.context.view_layer.update()
    for o in P: o.location.z-=500 if o.parent is None else 0
    e.location=(0,0,-500); bpy.context.view_layer.update(); saca('expf',{'izq':[a],'der':[b],'frio':[c]},W_,W_*9//16,S_)
else:
    s.render.engine='CYCLES'; s.cycles.samples=S_; s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.02; s.cycles.max_bounces=4; s.cycles.seed=7; s.render.resolution_x=W_; s.render.resolution_y=W_*9//16; s.view_settings.view_transform='Raw'; s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_depth='16'; s.render.image_settings.color_mode='RGBA'; s.render.use_persistent_data=True
    wo=bpy.data.worlds.new('w'); s.world=wo; wo.use_nodes=True; wo.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1); T_=set(P)
    for o in s.objects:
        if o.type!='MESH': continue
        if MO_=='tapa' and o not in T_: o.visible_camera=False
        if MO_=='sombra' and o in T_: o.visible_camera=False; o.visible_diffuse=False; o.visible_glossy=False
    s.render.film_transparent=(MO_=='tapa'); import time
    Ls={'izq':a,'der':b,'frio':c}; W3={'izq':1.,'der':.6,'frio':.8} # luces ya mezcladas como en el plano
    for k,l in Ls.items(): l.data.energy*=W3[k]
    for n in range(int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]) if len(sys.argv)>6 else 1):
        if n>=0: pose(n)
        else: e.location=(0,0,-500)
        f=O+f'{MO_}_{n:03d}'; t=time.time()
        if os.path.exists(f+'.npy'): continue
        s.render.filepath=f+'.exr'; bpy.ops.render.render(write_still=True); q=bpy.data.images.load(f+'.exr'); q.colorspace_settings.name='Non-Color'; h=W_*9//16; x=np.empty(W_*h*4,np.float32); q.pixels.foreach_get(x); np.save(f+'.npy',x.reshape(h,W_,4)[::-1].astype(np.float16)); bpy.data.images.remove(q); os.remove(f+'.exr'); print('LISTO',MO_,n,round(time.time()-t,1),flush=True)
