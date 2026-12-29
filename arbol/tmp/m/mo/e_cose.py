# costado de lona del bote: SUSCRÍBETE A OSCURNA en puntadas. Salen: sin coser, cosido y el orden de cada puntada
from bote import *; import json; from bpy_extras.object_utils import world_to_camera_view as wc
A={'S':[[(.62,.86),(.45,1),(.2,1),(.05,.84),(.08,.66),(.3,.54),(.5,.46),(.64,.3),(.58,.1),(.38,0),(.15,.02),(.02,.16)]],'U':[[(.05,1),(.05,.3),(.15,.06),(.35,0),(.55,.06),(.65,.3),(.65,1)]],'C':[[(.64,.84),(.45,1),(.22,.98),(.06,.78),(.02,.5),(.06,.22),(.22,.02),(.45,0),(.64,.16)]],'R':[[(.05,0),(.05,1)],[(.05,1),(.42,1),(.6,.86),(.6,.66),(.42,.52),(.05,.5)],[(.34,.5),(.66,0)]],'I':[[(.1,1),(.1,0)]],'Í':[[(.1,1),(.1,0)],[(.05,1.14),(.22,1.32)]],'B':[[(.05,0),(.05,1)],[(.05,1),(.38,1),(.55,.88),(.55,.68),(.38,.54),(.05,.53)],[(.38,.53),(.6,.4),(.62,.16),(.42,0),(.05,0)]],'E':[[(.58,1),(.05,1),(.05,0),(.6,0)],[(.05,.52),(.48,.52)]],'T':[[(.0,1),(.7,1)],[(.35,1),(.35,0)]],'A':[[(.0,0),(.35,1),(.7,0)],[(.12,.34),(.58,.34)]],'O':[[(.35,1),(.12,.92),(.02,.68),(.02,.32),(.12,.08),(.35,0),(.58,.08),(.68,.32),(.68,.68),(.58,.92),(.35,1)]],'N':[[(.05,0),(.05,1),(.62,0),(.62,1)]]}
AN={'I':.2,'Í':.24,' ':.42}
def puntadas(txt,x0,y0,h,paso=.030,hueco=.30):
    o=[];x=x0
    for c in txt:
        for P in A.get(c,[]):
            P=[np.array((x+p[0]*h,y0+p[1]*h)) for p in P]; L=np.concatenate([[0],np.cumsum([np.linalg.norm(b-a) for a,b in zip(P,P[1:])])]); n=max(1,round(L[-1]/paso)); X=np.array(P); q=lambda s:np.array([np.interp(s,L,X[:,0]),np.interp(s,L,X[:,1])])
            for i in range(n): d=L[-1]/n; o.append((q(i*d+d*hueco*.5),q((i+1)*d-d*hueco*.5)))
        x+=(AN.get(c,.68)+.24)*h
    return o,x-.24*h
limpia(); r=random.Random(9); ML=lona('lb',((.13,.108,.080),(.27,.232,.178),(.40,.355,.28)),hilo=1100.,bump=.45); e=bote(True,ml=ML)
l1,x1=puntadas('SUSCRÍBETE',0,0,.152); l2,x2=puntadas('A OSCURNA',0,0,.152); T_=[(a+(-x1/2,.165),b+(-x1/2,.165)) for a,b in l1]+[(a+(-x2/2,-.030),b+(-x2/2,-.030)) for a,b in l2]
def en(p): # punto del texto → costado del casco (lado -y) buscando la altura
    s=.5+p[0]/LG; z=.115+p[1]*.90; lo,hi=0,1.
    for _ in range(24):
        m=(lo+hi)/2
        if casco(s,-m).z<z: lo=m
        else: hi=m
    return casco(s,-lo)
H=noisemat('hiloc',((.55,.50,.40),(.82,.77,.66),(.93,.89,.80)),(.3,.5,.7),60.,(.7,.9),.6,.002); PT=[]
for i,(a,b) in enumerate(T_):
    pa,pb=en(a),en(b); n=Vector((0,-1,-.30)).normalized(); P=[pa+n*.008,pa.lerp(pb,.12)+n*.026,pa.lerp(pb,.5)+n*.030,pa.lerp(pb,.88)+n*.026,pb+n*.008]
    P=[p+Vector((r.gauss(0,.0008),0,r.gauss(0,.0008))) for p in P]; o=pon(tubo(P,.0050,7,'letra',.2,i),H); o['n']=i; PT.append(o)
ter=terreno(lambda x,y:.03*ru(x*2,y*2)-.05-.06*max(0,-y-.8),-5,5,-3,7,160,noisemat('playa',((.03,.03,.032),(.09,.085,.08),(.2,.19,.17)),(.3,.5,.7),7.,(.3,.8),1.,.05)); R=roca('rr',True)
for i in range(260): x=r.uniform(-3,3); y=r.uniform(-2.2,3.5); piedra((x,y,-.05+.03*ru(x*2,y*2)),r.uniform(.02,.10),R,i,2)
luzl=[foco((-3.2,-2.6,1.7),(0,-.5,.25),150,(1.,.80,.56),.35)]; cielo=[foco((2,-4,5),(0,0,.2),230,(.62,.78,1.),2.6)]
fondo('manana',9,15,1.12,.38); c=camara((.0,-3.25,.75),(.0,0,.32),46)
bpy.context.view_layer.update(); s=bpy.context.scene; W_,H_=(2160,1215) if not PV else (int(2160*float(PV)),int(1215*float(PV))); s.render.resolution_x=W_; s.render.resolution_y=H_
json.dump([[list(wc(s,c,en(q)+Vector((0,-.03,-.01))))[:2] for q in (a,b)] for a,b in T_],open('/tmp/m/dun/puntadas.json','w'))
if 'orden' in sys.argv or 1:
    [setattr(o,'hide_render',False) for o in PT]; dispara('cose',dict(luz=luzl,cielo=cielo),2880,1620,96,(.02,.03,.045))
    for o in bpy.data.objects: # tras prof() las luces quedan apagadas: se restaura y se repite sin puntadas
        if o.type=='LIGHT': o.hide_render=False
    s.view_layers[0].material_override=None; s.cycles.pixel_filter_type='BLACKMAN_HARRIS'; s.cycles.filter_width=1.5; s.cycles.max_bounces=6; [setattr(o,'hide_render',True) for o in PT]
    dispara('lisa',dict(luz=luzl,cielo=cielo),2880,1620,96,(.02,.03,.045))
    # orden
    for o in bpy.data.objects:
        if o.type in('MESH','LIGHT'): o.hide_render=o not in PT
    m=bpy.data.materials.new('or'); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); at=n.nodes.new('ShaderNodeObjectInfo'); em=n.nodes.new('ShaderNodeEmission'); ou=n.nodes.new('ShaderNodeOutputMaterial'); n.links.new(at.outputs['Object Index'],em.inputs['Strength']); n.links.new(em.outputs[0],ou.inputs[0])
    for i,o in enumerate(PT): o.pass_index=i+1
    s.view_layers[0].material_override=m; [setattr(o,'hide_render',True) for o in bpy.data.objects if o.name.startswith('fondo')]; s.world.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1); s.cycles.samples=1; s.cycles.use_denoising=False; s.cycles.use_adaptive_sampling=False; s.cycles.pixel_filter_type='BOX'; s.cycles.filter_width=.01; f='/tmp/m/dun/o.exr'; s.render.image_settings.color_depth='32'; s.render.filepath=f; bpy.ops.render.render(write_still=True); q=bpy.data.images.load(f); q.colorspace_settings.name='Non-Color'; x=np.empty(W_*H_*4,np.float32); q.pixels.foreach_get(x); np.save('/tmp/m/dun/orden.npy',x.reshape(H_,W_,4)[::-1,:,0]); print('ORDEN',len(PT),x.max())
