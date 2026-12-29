# matorral de ramas torcidas y, en medio, lo único recto: un poste con letras
from kit import *; limpia(); r=random.Random(21); C=corteza(); T_=noisemat('musgo',((.010,.013,.006),(.030,.042,.014),(.070,.085,.028),(.10,.07,.04)),(.3,.48,.62,.8),2.4,(.8,1.),1.,.05)
f=lambda x,y:.16*ru(x*.5,y*.5,1)+.05*ru(x*2.4,y*2.4)+.10*max(0,abs(x)-1.2)
terreno(f,-6,6,-2,12,240,T_)
MU=noisemat('cortm',((.028,.022,.016),(.10,.085,.06),(.055,.075,.022),(.15,.135,.10)),(.3,.48,.60,.78),4.,(.75,1.),1.,.02)
def tronco(x,y,sem): # rata: varios brazos que se abren y se curvan hacia el claro
    q=random.Random(sem); z=f(x,y)-.05
    for i in range(q.randrange(3,5)):
        a=q.uniform(0,6.28); h=q.uniform(1.8,3.2); dx=q.uniform(.5,1.6)*(-1 if x>0 else 1); P=camino((x,y,z),(x+dx+.5*math.cos(a),y+.8*math.sin(a),z+h),40,.16,sem*7+i,-.02); R0=q.uniform(.05,.10); pon(tubo(P,lambda u,R0=R0:R0*(1-.72*u),12,'tr',.4,sem+i),MU)
        for k in range(7): j=q.randrange(12,38); d=Vector((q.gauss(0,1),q.gauss(0,1),q.gauss(.7,.6))).normalized(); l=q.uniform(.5,1.2); S=camino(P[j],P[j]+d*l,26,.13,sem+i*9+k); pon(tubo(S,lambda u:.020*(1-.75*u),7,'rm',.3,k),MU); HOJ.append((S[-1],S[11]))
HOJ=[]
for i,(x,y) in enumerate(((-1.7,.6),(1.75,.9),(-2.4,2.6),(2.5,2.9),(-1.6,4.2),(1.9,5.0),(-3.4,5.4),(3.6,6.4),(-.9,7.6),(1.2,8.4),(-2.6,8.6),(0.2,10.4),(3.0,9.6),(-4.2,1.2),(4.2,1.8),(-1.4,6.2),(.9,6.6),(-.2,9.),(2.2,7.4),(-3.,7.2),(-.9,11.2),(1.6,11.2))): tronco(x,y,i+3)
hm=[mat('hj%d'%i,c,.45) for i,c in enumerate(((.022,.045,.012),(.040,.070,.018),(.075,.095,.028)))]; V_=[];F_=[];K_=[]
for p,q_ in HOJ:
    for _ in range(64):
        o=(p if r.random()<.75 else q_)+Vector((r.gauss(0,.062),r.gauss(0,.062),r.gauss(.01,.05)))
        if abs(o.x-.1)<.9 and o.y<3.4: continue
        if o.y<1.0: continue; a=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(.4,.6))).normalized(); b=a.cross(Vector((r.gauss(0,1),r.gauss(0,1),1))).normalized(); l=r.uniform(.040,.075); w=l*.24; n=len(V_); V_+=[tuple(o),tuple(o+a*l*.5+b*w),tuple(o+a*l),tuple(o+a*l*.5-b*w)]; F_.append((n,n+1,n+2,n+3)); K_.append(r.randrange(3))
h=malla('hojas',V_,F_); [h.data.materials.append(m) for m in hm]; h.data.polygons.foreach_set('material_index',K_)
matas(7,.45,6); P=[]
for _ in range(900):
    x,y=r.uniform(-5,5),r.uniform(-1.2,10)
    if abs(x)<.55+.2*r.random() and y<4.2: continue
    P.append((x,y,f(x,y)))
siembra(P,(.4,1.),(.1,.1),3)
PX,PY=.05,2.35; Z=f(PX,PY)
P0=camino((-.62,2.75,f(-.62,2.75)-.1),(.10,2.55,2.9),44,.07,5); pon(tubo(P0,lambda u:.17*(1-.45*u),22,'tr0',.35,2),MU); J=P0[19]; D_=Vector((.86,-.50,.20)).normalized(); FIN=J+D_*.52
pon(tubo(camino(J-D_*.05,FIN,14,.03,8),lambda u:.105*(1-.12*u)*(1+.35*(1-u)**4),22,'mun',.18,4),MU)
CO=noisemat('corte',((.10,.075,.045),(.26,.20,.125),(.40,.33,.22)),(.3,.52,.74),2.2,(.7,.95),.6,.006); MO=noisemat('verd',((.030,.050,.014),(.070,.105,.030),(.12,.155,.05)),(.3,.5,.7),9.,(.8,1.),1.,.012)
u_=D_.cross(Vector((0,0,1))).normalized(); w_=u_.cross(D_); v=[tuple(FIN+D_*.004)];F=[]
R=11; n=56
for i in range(1,R+1):
    for k in range(n): an=6.2832*k/n; rr=.092*i/R*(1+.05*ru(math.cos(an)*1.2+3,math.sin(an)*1.2)); tilt=.35*rr*math.cos(an-.8); v.append(tuple(FIN+u_*math.cos(an)*rr+w_*math.sin(an)*rr+D_*(.004+tilt*.5+.0012*math.sin(i*2.6)+.003*(math.sin(an*1.+1)>.2)*(i<R))))
for k in range(n): F.append((0,1+k,1+(k+1)%n))
for i in range(R-1):
    for k in range(n): F.append((1+i*n+k,1+(i+1)*n+k,1+(i+1)*n+(k+1)%n,1+i*n+(k+1)%n))
pon(malla('cara',v,F),CO)
q=random.Random(6); VV=[];FF=[]
for i in range(9000): # musgo sobre la rama y colgando del borde del corte
    s=q.random(); an=q.gauss(1.57,.95); rr=.105*(1-.12*s)*(1+.35*(1-s)**4)*1.02; pp=J+D_*.52*s*1.0+u_*math.cos(an)*rr+w_*math.sin(an)*rr
    if s>.86 and q.random()<.4: pp+=D_*q.uniform(0,.02)-w_*q.uniform(0,.03)
    dd=(u_*math.cos(an)+w_*math.sin(an)+Vector((q.gauss(0,.4),q.gauss(0,.4),q.gauss(0,.4)))).normalized(); sd=dd.cross(D_).normalized()*.0022; l=q.uniform(.010,.026); m0=len(VV); VV+=[tuple(pp-sd),tuple(pp+sd),tuple(pp+dd*l)]; FF.append((m0,m0+1,m0+2))
pon(malla('musg',VV,FF),MO,suave=False)
haz=[foco((1.6,7.5,6.5),(FIN.x,FIN.y-.2,FIN.z),1500,(1.,.86,.62),.35,38),foco((1.9,.2,2.6),tuple(FIN),95,(1.,.88,.68),.25,26)]; cielo=[foco((0,3,7),(0,3,0),520,(.66,.84,.95),4.),foco((0,-1.6,1.9),(0,4,1.),30,(.62,.80,.92),1.2)]
camara((.98,.80,1.72),(.10,2.42,1.36),40)
def niebla_():
    m=bpy.data.materials.new('nb'); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); t=n.nodes.new('ShaderNodeTexCoord'); s=n.nodes.new('ShaderNodeSeparateXYZ'); r_=n.nodes.new('ShaderNodeValToRGB'); r_.color_ramp.elements[0].position=.05; r_.color_ramp.elements[0].color=(.006,.010,.009,1); r_.color_ramp.elements[1].position=.95; r_.color_ramp.elements[1].color=(.11,.145,.15,1); e=n.nodes.new('ShaderNodeEmission'); o=n.nodes.new('ShaderNodeOutputMaterial'); n.links.new(t.outputs['Generated'],s.inputs[0]); n.links.new(s.outputs['Z'],r_.inputs[0]); n.links.new(r_.outputs[0],e.inputs[0]); n.links.new(e.outputs[0],o.inputs[0]); m.cycles.emission_sampling='NONE'; return m
fondo_=malla('fondo',[(-22,13,-4),(14,13,-4),(14,13,12),(-22,13,12)],[(0,1,2,3)]); pon(fondo_,niebla_())
dispara('rama',dict(haz=haz,cielo=cielo),2880,1620,96,(.012,.020,.018))
