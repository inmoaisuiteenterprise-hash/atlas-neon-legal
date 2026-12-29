from kit import *; from kit import _nodo
limpia(); r=random.Random(5); T_=tierra(); T2=noisemat('turba',((.012,.008,.006),(.035,.022,.014),(.06,.040,.024)),(.3,.5,.7),5.,(.8,1.),1.,.05); R_=roca(); RS=roca('rh',True); C_=corteza()
# superficie: pequeño montículo sobre el hueco
def z_sup(x,y): return .42*math.exp(-((x/1.35)**2+((y-.75)/1.1)**2))+.10*ru(x*.8,y*.8,3)+.05*y+.05*ru(x*3,y*3)
def borde(a): # contorno del hueco en el corte (x,z)
    c,s=math.cos(a),math.sin(a); x=1.35*c*(1+.05*math.sin(3*a+1)); z=-.86+(.70*s if s>0 else .40*s*(abs(s)**.1))+.10*c*c*0; k=1+.05*ru(c*2+3,s*2,0,4); z=(z+.86)*k-.86; return x*k,(z if z>-1.17 else -1.17-.12*(-1.17-z))
# cara cortada
na=220; nr=70; v=[];f=[]
def fuera(a): # rayo desde el centro hasta el rectángulo/superficie
    c,s=math.cos(a),math.sin(a); L=[]
    if abs(c)>1e-6: L.append((7.5)/abs(c))
    if s<-1e-6: L.append(3.4/-s)
    t=min(L) if L else 9.
    if s>0:
        lo,hi=0,9.
        for _ in range(30):
            m=(lo+hi)/2; X,Z=m*c,-.86+m*s
            if Z<z_sup(X,0): lo=m
            else: hi=m
        t=min(t,lo)
    return t*c,-.86+t*s
A=sorted(set([2*math.pi*i/na for i in range(na)]+[math.atan2(.86+z_sup(x,0),x)%(2*math.pi) for x in np.linspace(-7.4,7.4,260)])); na=len(A)
for a in A:
    x0,z0=borde(a); x1,z1=fuera(a)
    for j in range(nr+1):
        u=(j/nr)**1.6; x=x0+(x1-x0)*u; z=z0+(z1-z0)*u; y=.10*ru(x*1.7,z*1.7,9)+.045*ru(x*7,z*7,2)+.02*ru(x*22,z*22,4,3); y*=min(1,.3+u*9); v.append((x,-abs(y)*.0+y,z))
for i in range(na):
    for j in range(nr): a=i*(nr+1)+j; b=((i+1)%na)*(nr+1)+j; f.append((a,a+1,b+1,b))
cara=malla('cara',v,f)
# turba negra arriba, tierra parda, piedras abajo: color por altura
m=noisemat('corte',((.022,.015,.011),(.075,.046,.027),(.16,.10,.060),(.27,.19,.12)),(.26,.45,.60,.78),1.7,(.72,1.),1.,.05,estira=(1,1,2.6),obj='Mundo'); L=m.node_tree.links; p=m.node_tree.nodes['Principled BSDF']; col=p.inputs['Base Color'].links[0].from_socket; g=_nodo(m,'ShaderNodeNewGeometry'); se=_nodo(m,'ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],se.inputs[0]); w=_nodo(m,'ShaderNodeTexNoise',Scale=1.2,Detail=6); L.new(g.outputs['Position'],w.inputs['Vector']); ma=_nodo(m,'ShaderNodeMath',operation='MULTIPLY_ADD'); ma.inputs[1].default_value=.55; L.new(w.outputs[0],ma.inputs[0]); L.new(se.outputs['Z'],ma.inputs[2]); rr=rampa(m,ma.outputs[0],((1.7,1.5,1.35),(1.15,1.05,.95),(.55,.50,.46),(.42,.40,.36)),(.0,.35,.62,.80)); mr=_nodo(m,'ShaderNodeMapRange'); mr.inputs['From Min'].default_value=-3.; mr.inputs['From Max'].default_value=.6; L.new(ma.outputs[0],mr.inputs[0]); L.new(mr.outputs[0],rr.inputs[0]); mu=_nodo(m,'ShaderNodeMixRGB',blend_type='MULTIPLY'); mu.inputs[0].default_value=1; L.new(col,mu.inputs[1]); L.new(rr.outputs[0],mu.inputs[2]); L.new(mu.outputs[0],p.inputs['Base Color']); pon(cara,m)
# hueco: del borde hacia dentro, cerrándose
v=[];f=[];nd=60; nb=200; PR=1.75
for i in range(nb):
    a=2*math.pi*i/nb; x0,z0=borde(a)
    for j in range(nd+1):
        u=j/nd; k=math.sqrt(max(0,1-u**2.6)); q=1+.07*ru(x0*2,z0*2,u*3); X=x0*k*q; Z=-.86+(z0+.86)*(k*.92+.08*(1-u))*q
        if Z<-1.17: Z=-1.17-.12*(-1.17-Z)+.015*ru(X*4,u*8,1)
        v.append((X,u*PR,Z+.03*ru(X*4,Z*4,u*7)))
for i in range(nb):
    for j in range(nd): a=i*(nd+1)+j; b=((i+1)%nb)*(nd+1)+j; f.append((a,b,b+1,a+1))
pon(malla('hueco',v,f),T2)
terreno(lambda x,y:z_sup(x,y)-.0,-7.6,7.6,0,16,240,T_)
# palos del techo, a la vista en el corte y dentro
for i in range(9): y=.02+.17*i; h=-.20+.02*r.random()-.10*(i/9)**2; rama((-1.42-.1*r.random(),y,h-.12),(1.45+.1*r.random(),y+r.uniform(-.06,.06),h-.10),.034+.012*r.random(),C_,.07,i*3+1,-.03,1)
for i in range(16): x=-1.0+.135*i; rama((x,-.03,-.22+.02*r.random()+.02*math.cos(x*1.4)),(x+r.uniform(-.1,.1),1.5,-.26),.014,C_,.06,60+i,-.02)
# raíces que cuelgan del corte
for i in range(60): x=r.uniform(-4.5,4.5); z=z_sup(x,0)-r.uniform(.05,.30); rama((x,-.03,z),(x+r.gauss(0,.12),-.05-.07*r.random(),z-r.uniform(.12,.55)),.0045,C_,.25,200+i)
for i in range(30): # piedras embebidas en el corte
    x=r.uniform(-5,5); z=r.uniform(-3.2,-.9); 
    if (x/1.4)**2+((z+.86)/.75)**2<1.25: continue
    piedra((x,.04,z),r.uniform(.03,.10)*(1+1.2*(r.random()<.2)),R_,i,3)
# hogar de piedra con brasas
HX,HY,HZ=.30,.62,-1.16
for i in range(11): a=2*math.pi*i/11; piedra((HX+.27*math.cos(a),HY+.22*math.sin(a),HZ+.025),.085+.02*r.random(),R_,i+50,3)
B_=brasa_mat(f=6.)
for i in range(26): a=r.uniform(0,6.28); d=.17*math.sqrt(r.random()); piedra((HX+d*math.cos(a),HY+.8*d*math.sin(a),HZ+.05+.06*r.random()),.036+.02*r.random(),B_,i+80,2)
for i,a in enumerate((.3,1.5,2.7,4.1,5.2)): rama((HX+.26*math.cos(a),HY+.2*math.sin(a),HZ+.05),(HX-.03*math.cos(a),HY,HZ+.15),.020,C_,.05,300+i)
# cama de hierba seca, manta de lona, botas, una lata y un trozo de vela en la pared
matas(5,.40,8); siembra([(-.72+.42*r.random()-.2,.25+1.0*r.random(),-1.17) for _ in range(46)],(.6,.9),(1.2,.3),7); siembra([(-.55+.42*r.random()-.2,.25+1.0*r.random(),-1.17) for _ in range(30)],(.6,.9),(-1.2,.2),17)
LO=lona(); tela(lambda u,w:(-1.02+.80*u,.36+.95*w,-1.005+.035*math.sin(u*7+w*4+2)+.03*math.sin(w*11)-.10*(abs(u-.5)*2)**3+.03*ru(u*5,w*5)),60,60,LO)
cu=noisemat('cuero',((.012,.007,.005),(.045,.024,.014),(.09,.055,.035)),(.3,.5,.7),6.,(.35,.7),.5,.01)
for i in range(22): x=.92+.045*(i%6)+.02*r.random(); z=-1.14+.045*(i//6); rama((x-.02,.35,z),(x+.03,.95,z+.01),.016+.008*r.random(),C_,.05,400+i,0,1) # leña
for i in range(3): rama((-1.18+.02*i,.5+.3*i,-1.15),(-1.05+.03*i,.5+.3*i,-.42),.026,C_,.07,430+i)
la=noisemat('lata',((.05,.03,.02),(.16,.13,.11),(.33,.31,.29)),(.3,.5,.7),5.,(.3,.7),.3,.005); la.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.8; pon(torno('lata',[(0,0),(.075,0),(.078,.01),(.078,.17),(.072,.17),(.072,.02),(0,.02)],48),la,(.02,.42,-1.17))
# hierba de encima, tumbada por el viento
matas(9,.62,3); pts=[]
for _ in range(2600): x=r.uniform(-7,7); y=.02+15*r.random()**2.0; pts.append((x,y,z_sup(x,y)))
pts+=[(x,.03+.05*r.random(),z_sup(x,0)) for x in np.linspace(-6.5,6.5,120)]
siembra(pts,(.55,1.15),(.55,.1),5)
piedra((3.6,3.2,.15),.4,RS,3); piedra((-4.4,5.4,.3),.8,RS,8); piedra((5.6,6.4,.6),1.2,RS,12)
# cielo de temporal al fondo
import cv2; sys.path.insert(0,'/tmp/m/mo'); from capa import ruido
c=ruido(1024,3,21).astype('f4'); c2=ruido(1024,9,5); c=np.clip((c*.7+c2*.3-.25)/.6,0,1); y_=np.linspace(0,1,1024)[:,None]; im=(.012+.085*c**2.2)*(.35+.65*y_)+.05*np.exp(-((y_-.93)/.09)**2); im=np.stack([im*.80,im*.93,im*1.08],-1); cv2.imwrite('/tmp/m/dun/cielo.png',(np.clip(im,0,1)**(1/2.2)*255).astype('u1')[...,::-1])
mc=bpy.data.materials.new('cielo'); mc.use_nodes=True; nt=mc.node_tree; nt.nodes.clear(); ti=nt.nodes.new('ShaderNodeTexImage'); ti.image=bpy.data.images.load('/tmp/m/dun/cielo.png'); em=nt.nodes.new('ShaderNodeEmission'); em.inputs[1].default_value=.8; ou=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(ti.outputs[0],em.inputs[0]); nt.links.new(em.outputs[0],ou.inputs[0]); mc.cycles.emission_sampling='NONE'
ci=malla('cielo',[(-34,40,-1.5),(34,40,-1.5),(34,40,27),(-34,40,27)],[(0,1,2,3)],[(0,0),(1,0),(1,1),(0,1)]); pon(ci,mc,suave=False); ci.visible_diffuse=False; ci.visible_glossy=False
frio=[foco((-5,3,7),(0,1,0),520,FR,2.2),foco((6,10,6),(0,1,0),500,FR,2.),foco((0,-8,1.5),(0,0,-1.6),55,FR,3.)]
fue=[punto((HX,HY,HZ+.24),16,CA,.06),punto((HX+.02,HY-.05,HZ+.42),7,(1,.62,.30),.05)]
esc=[foco((-3.5,-2.2,2.4),(0,0,-.9),260,(.80,.88,1.),.9)]
camara((0,-7.0,.62),(0,0,-.36),54)
dispara('corte',dict(frio=frio,fuego=fue,rasa=esc),2880,2880,96,(.004,.006,.010))
