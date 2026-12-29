# real.py: los objetos de la mesa dejan de parecer de plástico. Latón viejo (pátina, roña en los rincones, cantos gastados, huellas), hierro oxidado y martillado, y cantos vivos donde los hay
import bpy,math,numpy as np
from mathutils import Vector,noise
def _n(N,t,**k):
    n=N.new(t)
    for a,v in k.items():
        if a in n.inputs: n.inputs[a].default_value=v
        else: setattr(n,a,v)
    return n
def _rampa(N,p): r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position,e[0].color=p[0][0],(*p[0][1],1); e[1].position,e[1].color=p[-1][0],(*p[-1][1],1); [setattr(e.new(q),'color',(*c,1)) for q,c in p[1:-1]]; return r
def _rango(N,L,s,a,b,c,d): m=_n(N,'ShaderNodeMapRange'); m.inputs[1].default_value,m.inputs[2].default_value,m.inputs[3].default_value,m.inputs[4].default_value=a,b,c,d; L.new(s,m.inputs[0]); return m.outputs[0]
def _mult(N,L,a,b,op='MULTIPLY'):
    m=_n(N,'ShaderNodeMath',operation=op); L.new(a,m.inputs[0]); 
    if hasattr(b,'links'): L.new(b,m.inputs[1])
    else: m.inputs[1].default_value=b
    return m.outputs[0]
def laton_viejo(m,esc=1.,vejez=1.):
    t=m.node_tree; t.nodes.clear(); N,L=t.nodes,t.links; out=N.new('ShaderNodeOutputMaterial'); b=N.new('ShaderNodeBsdfPrincipled'); L.new(b.outputs[0],out.inputs[0]); co=_n(N,'ShaderNodeTexCoord').outputs['Object']
    def ru(s,d=8,r=.6,v=None): q=_n(N,'ShaderNodeTexNoise',Scale=s*esc,Detail=d,Roughness=r); L.new(v or co,q.inputs['Vector']); return q.outputs[0]
    gr,me,fi=ru(2.3,9,.65),ru(9,10,.7),ru(70,6,.6); mp=_n(N,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(3,3,160); L.new(co,mp.inputs[0]); ray=ru(1.6,5,.7,mp.outputs[0]); mp2=_n(N,'ShaderNodeMapping'); mp2.inputs['Scale'].default_value=(60,4,9); mp2.inputs['Rotation'].default_value=(.6,.3,.9); L.new(co,mp2.inputs[0]); ara=ru(2.,4,.8,mp2.outputs[0])
    ao=_n(N,'ShaderNodeAmbientOcclusion',Distance=.16,samples=6); hu=_rango(N,L,ao.outputs['AO'],.35,.95,1.,0.) # rincones
    ge=_n(N,'ShaderNodeNewGeometry'); bv=_n(N,'ShaderNodeBevel',Radius=.022,samples=4); vm=_n(N,'ShaderNodeVectorMath',operation='DOT_PRODUCT'); L.new(bv.outputs[0],vm.inputs[0]); L.new(ge.outputs['Normal'],vm.inputs[1]); can=_rango(N,L,vm.outputs['Value'],.985,.90,0.,1.) # cantos gastados
    man=_mult(N,L,_rango(N,L,gr,.25,.80,.05,.75),.50*vejez,'MULTIPLY'); man=_mult(N,L,man,_mult(N,L,_rango(N,L,me,.40,.80,0.,.26),1.*vejez),'ADD'); man=_mult(N,L,man,_mult(N,L,hu,1.15*vejez),'ADD'); man=_mult(N,L,man,_mult(N,L,can,.85),'SUBTRACT')
    c=_rampa(N,[(.0,(.50,.335,.135)),(.32,(.335,.205,.072)),(.66,(.215,.128,.046)),(1.15 if False else 1.,(.060,.040,.022))]); L.new(man,c.inputs[0]); L.new(c.outputs[0],b.inputs['Base Color']); L.new(_rango(N,L,man,.6,1.2,1.,.45),b.inputs['Metallic'])
    rg=_mult(N,L,_rango(N,L,man,.0,.9,.24,.66),_rango(N,L,fi,.35,.7,-.05,.09),'ADD'); rg=_mult(N,L,rg,_rango(N,L,ara,.60,.74,0.,.16),'ADD'); L.new(rg,b.inputs['Roughness'])
    h=_mult(N,L,_mult(N,L,gr,.55),_mult(N,L,ray,.05),'ADD'); h=_mult(N,L,h,_mult(N,L,fi,.030),'ADD'); h=_mult(N,L,h,_mult(N,L,_rango(N,L,ara,.62,.72,0.,1.),-.05),'ADD'); bu=_n(N,'ShaderNodeBump',Strength=.55,Distance=.030); L.new(h,bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal'])
def hierro_viejo(m,esc=1.):
    t=m.node_tree; t.nodes.clear(); N,L=t.nodes,t.links; out=N.new('ShaderNodeOutputMaterial'); b=N.new('ShaderNodeBsdfPrincipled'); L.new(b.outputs[0],out.inputs[0]); co=_n(N,'ShaderNodeTexCoord').outputs['Object']; oi=_n(N,'ShaderNodeObjectInfo'); va=_n(N,'ShaderNodeVectorMath',operation='ADD'); L.new(co,va.inputs[0]); sc=_n(N,'ShaderNodeVectorMath',operation='SCALE'); sc.inputs[0].default_value=(31,17,23); L.new(oi.outputs['Random'],sc.inputs['Scale']); L.new(sc.outputs[0],va.inputs[1]); v=va.outputs[0]
    def ru(s,d=8,r=.65): q=_n(N,'ShaderNodeTexNoise',Scale=s*esc,Detail=d,Roughness=r); L.new(v,q.inputs['Vector']); return q.outputs[0]
    a,f,g=ru(5,10,.7),ru(38,9,.7),ru(120,5,.6); s=_mult(N,L,_mult(N,L,a,.65),_mult(N,L,f,.35),'ADD'); c=_rampa(N,[(.36,(.030,.027,.026)),(.47,(.036,.024,.019)),(.56,(.070,.030,.014)),(.67,(.125,.052,.020)),(.78,(.050,.024,.014))]); L.new(s,c.inputs[0]); L.new(c.outputs[0],b.inputs['Base Color']); L.new(_rango(N,L,s,.42,.54,.75,.05),b.inputs['Metallic']); L.new(_rango(N,L,s,.38,.58,.46,.93),b.inputs['Roughness'])
    h=_mult(N,L,_mult(N,L,a,.6),_mult(N,L,f,.5),'ADD'); h=_mult(N,L,h,_mult(N,L,g,.16),'ADD'); bu=_n(N,'ShaderNodeBump',Strength=.9,Distance=.016/esc**.2); b.inputs['Specular IOR Level'].default_value=.25; L.new(h,bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal'])
def cantos(ang=32): # las caras planas dejan de sombrearse como bolas
    for me in {o.data for o in bpy.data.objects if o.type=='MESH'}:
        if me.name.split('.')[0] in ('caja','t','an','eje','v','tubo0','tubo1','tubo2','ar','oc','le','base','tapaf','vid','mecha','aro','tab') or me.name.startswith(('tubo','clavo','cab','mg')):
            try: me.set_sharp_from_angle(angle=math.radians(ang))
            except Exception as e: print('canto',me.name,e)
def clavo(L,sem,m): # clavo cuadrado de fragua: caras martilladas, punta y cabeza irregulares, algo torcido
    r=np.random.default_rng(sem); V=[];F=[]; na,nz=20,34; fx,fy=r.normal(0,.022,2); fas=r.uniform(0,6.28)
    def cu(a,k=.80): c,s=math.cos(a),math.sin(a); return 1/max(abs(c),abs(s))*k+(1-k)
    pe=[(0,.0)]+[(L*(i/nz),.006+.024*min(1,(i/nz)*1.25)**.9) for i in range(1,nz+1)]; hc=[(L+.001,.046),(L+.007,.060),(L+.020,.061),(L+.032,.040),(L+.037,.0)]
    for j,(z,w) in enumerate(pe+hc):
        cab=j>nz; u=z/L
        for i in range(na):
            a=6.2832*i/na; q=w*cu(a+(.0 if not cab else .25),.80 if not cab else .45); p=Vector((math.cos(a)*2,math.sin(a)*2,z*9+sem*7)); q*=1+(.07 if not cab else .12)*noise.noise(p)+.035*noise.noise(p*3); V.append((q*math.cos(a)+fx*(u*u-u)*L*2.2,q*math.sin(a)+fy*(u*u-u)*L*2.2,z+(0 if not cab else .010*noise.noise(p*1.3))))
    n=len(pe)+len(hc); F=[(j*na+i,j*na+(i+1)%na,(j+1)*na+(i+1)%na,(j+1)*na+i) for j in range(n-1) for i in range(na)]; me=bpy.data.meshes.new('clavo'); me.from_pydata(V,[],F); me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(50)); o=bpy.data.objects.new('clavo',me); bpy.context.scene.collection.objects.link(o); return o
def rehace_clavos(m):
    v=[o for o in bpy.data.objects if o.name.startswith('clavo_')]; r=np.random.default_rng(4); c=np.mean([o.location for o in v],0)
    for i,o in enumerate(v): n=clavo(float(r.uniform(.55,.86)),i+3,m); n.rotation_euler=(math.radians(90+r.uniform(-1.5,1.5)),r.uniform(0,6.28),0); n.rotation_euler=(math.radians(90),0,o.rotation_euler[2]+r.uniform(-.7,.7)); n.location=(c[0]+(o.location[0]-c[0])*1.5,c[1]+(o.location[1]-c[1])*1.45,.030+(.040 if i%4==3 else 0)); bpy.data.objects.remove(o)
def mugre(): # migas de óxido junto a los clavos y polvo de papel: lo que deja el uso
    r=np.random.default_rng(6); V=[];F=[]
    for k in range(420):
        x,y=(1.7+r.normal(0,.55),-1.55+r.normal(0,.36)) if k<240 else (r.uniform(-6,9),r.uniform(-3,.2)); s=r.uniform(.003,.011)*(1 if k<240 else .8); b=len(V); V+=[(x+s*math.cos(q)*r.uniform(.6,1.3),y+s*math.sin(q)*r.uniform(.6,1.3),.003+(s*.7 if j%2 else 0)) for j,q in enumerate(np.linspace(0,6.28,6)[:-1])]; F.append(tuple(range(b,b+5)))
    m=bpy.data.materials.new('migas'); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(.10,.055,.032,1); p.inputs['Roughness'].default_value=.95; me=bpy.data.meshes.new('migas'); me.from_pydata(V,[],F); me.materials.append(m); o=bpy.data.objects.new('migas',me); bpy.context.scene.collection.objects.link(o)
def todo(placa=True):
    for m in bpy.data.materials:
        n=m.name.split('.')[0]
        if n=='laton': laton_viejo(m)
        if n=='hierro': hierro_viejo(m,1.6)
        if n=='canamo' and m.use_nodes: m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.165,.105,.050,1); m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.1
        if n=='cuerocat' and m.use_nodes: m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.045,.020,.012,1)
        if n in ('mesa','nogal','nogalv') and m.use_nodes: # veta menos marcada: madera barnizada, no corteza
            for q in m.node_tree.nodes:
                if q.type=='BUMP' and not q.inputs['Strength'].is_linked: q.inputs['Strength'].default_value*=.45
    for o in bpy.data.objects: # el interior de la tapa de la brújula, más oscuro y sin repujado
        if o.type=='MESH' and o.parent and o.parent.name.split('.')[0]=='br' and o.data.name.split('.')[0]=='t':
            m=bpy.data.materials.new('latontapa'); m.use_nodes=True; laton_viejo(m,.8,1.25)
            for q in m.node_tree.nodes:
                if q.type=='BUMP': q.inputs['Strength'].default_value=.12
                if q.type=='VALTORGB':
                    for e in q.color_ramp.elements: e.color=(e.color[0]*.50,e.color[1]*.42,e.color[2]*.34,1)
            o.data.materials.clear(); o.data.materials.append(m); o.rotation_euler[0]=math.radians(82)
    cantos(); h=[m for m in bpy.data.materials if m.name.startswith('hierro')][0]; rehace_clavos(h); mugre()
