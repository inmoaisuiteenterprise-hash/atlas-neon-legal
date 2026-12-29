# la caseta del depósito por dentro: estante con latas y galleta, mantas, trajes y botas, cajas de cerillas, y un papel clavado
from kit import *; limpia(); r=random.Random(31)
TB=[noisemat('tb%d'%i,(tuple(x*.4 for x in a),a,b),(.28,.5,.74),1.7,(.6,.92),.6,.008,estira=(.6,9.,9.)) for i,(a,b) in enumerate((((.17,.13,.09),(.34,.27,.19)),((.13,.10,.07),(.28,.22,.155)),((.20,.155,.11),(.38,.31,.22))))]
TV=[noisemat('tv%d'%i,(tuple(x*.4 for x in a),a,b),(.28,.5,.74),1.7,(.6,.92),.6,.008,estira=(9.,9.,.6)) for i,(a,b) in enumerate((((.17,.13,.09),(.34,.27,.19)),((.13,.10,.07),(.28,.22,.155)),((.20,.155,.11),(.38,.31,.22))))]
x=-2.2
while x<2.2: w=r.uniform(.15,.21); caja(w-.006,.04,2.7,TV[r.randrange(3)],(x+w/2,1.6+r.uniform(-.004,.004),1.3),b=.004); x+=w
for s in (-1,1):
    y=-2.4
    while y<1.6: w=r.uniform(.15,.21); caja(.04,w-.006,2.7,TV[r.randrange(3)],(s*2.2,y+w/2,1.3),b=.004); y+=w
y=-2.4
while y<1.7: w=r.uniform(.15,.22); caja(4.5,w-.008,.04,TB[r.randrange(3)],(0,y+w/2,-.02),b=.004); y+=w
for x in (-2.12,-.1,2.12): caja(.09,.09,2.7,TV[1],(x,1.54,1.3),b=.008)
def balda(x0,x1,z,p=.42): caja(x1-x0,p,.032,TB[1],((x0+x1)/2,1.58-p/2,z),(0,r.uniform(-.3,.3),0),b=.005); [caja(.04,p-.04,.16,TV[1],(x,1.58-p/2,z-.09),b=.005) for x in (x0+.12,x1-.12)]
balda(-2.05,-.18,1.62); balda(-2.05,-.18,1.10); balda(.02,2.0,1.72)
LA=noisemat('lata',((.07,.04,.025),(.24,.21,.185),(.42,.40,.37)),(.25,.45,.7),4.,(.25,.6),.25,.004); LA.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.85
ET=[noisemat('et%d'%i,(tuple(k*.55 for k in c),c,tuple(k*1.35 for k in c)),(.3,.5,.72),7.,(.7,.95),.3,.002) for i,c in enumerate(((.36,.075,.05),(.30,.25,.15),(.10,.16,.17)))]
def lata(x,y,z,R=.052,h=.115,e=0): pon(torno('la',[(0,0),(R,0),(R*1.03,.004),(R,.008),(R,h-.008),(R*1.03,h-.004),(R,h),(R*.94,h-.004),(0,h-.005)],40),LA,(x,y,z)); pon(torno('et',[(R*1.012,.014),(R*1.012,h-.014)],40),ET[e],(x,y,z),(0,0,r.uniform(0,360)))
z=1.636
for i in range(12):
    x=-1.92+.128*i
    for j in range(2): lata(x+r.uniform(-.01,.01),1.34+.12*j,z,e=i//4)
    if i%4<3: lata(x+.055+r.uniform(-.008,.008),1.38,z+.116,e=i//4)
SA=lona('saco',((.13,.10,.065),(.27,.215,.145),(.40,.33,.235)),hilo=420.,bump=.8) # sacos y cajón de galleta
GA=noisemat('galleta',((.22,.13,.06),(.47,.32,.17),(.62,.47,.29)),(.3,.5,.72),22.,(.8,1.),.6,.003)
caja(.66,.34,.05,TB[2],(-1.62,1.36,1.14),b=.004)
for a in ((.66,.02,.17,-1.62,1.19,1.20),(.02,.34,.17,-1.95,1.36,1.20),(.02,.34,.17,-1.29,1.36,1.20)): caja(a[0],a[1],a[2],TB[2],a[3:],b=.003)
for i in range(44): bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=.052,depth=.013); o=bpy.context.object; bisel(o,.003,2); pon(o,GA,(-1.62+r.uniform(-.27,.27),1.36+r.uniform(-.11,.11),1.20+.0035*i*.6+r.uniform(0,.02)),(r.uniform(-28,28),r.uniform(-28,28),0))
MA=[noisemat('ma%d'%i,(tuple(k*.5 for k in c),c,tuple(k*1.4 for k in c)),(.3,.5,.72),9.,(.9,1.),.9,.006,esp=.1) for i,c in enumerate(((.095,.085,.075),(.055,.062,.080),(.12,.085,.055)))]
for i in range(6): # mantas dobladas
    o=tela(lambda u,w,i=i:(-1.02+.70*u+.01*math.sin(i*3),1.18+.36*w,1.135+.052*i+.024*(1-(abs(2*w-1))**6)**.5+.005*ru(u*7,w*5,i)),50,30,MA[i%3],gr=.045)
for i in range(3): # trajes colgados
    X=.45+.52*i; caja(.02,.09,.02,LA,(X,1.52,1.52),b=.004)
    def tr(u,w,X=X,i=i): a=(u-.5); an=.15+.11*w**.5 if w>.0 else .15; ho=.06*(1-w)*(abs(a)*2)**2; return (X+a*2*an*(1.0+.02*math.sin(w*9)),1.48-.055*math.cos(a*math.pi)-.028*math.sin(u*21+i)*w-.012*math.sin(u*43+i*3)*w,1.53-ho-.86*w+.01*ru(u*4,w*4,i))
    tela(tr,90,80,MA[(i+1)%3],gr=.01)
    for s in (-1,1): pon(tubo([(X+s*.15,1.46,1.46),(X+s*.21,1.43,1.28),(X+s*.225,1.42,1.05),(X+s*.215,1.41,.86)],lambda u:.052-.012*u,16,'manga',.22,i+s),MA[(i+1)%3])
CU=noisemat('cuero',((.010,.007,.005),(.038,.022,.014),(.085,.055,.036)),(.3,.5,.72),6.,(.30,.65),.4,.004)
def bota(x,y,g): # bota de media caña: suela, tacón, empeine y caña
    e=bpy.data.objects.new('b',None); bpy.context.collection.objects.link(e); n=30; v=[];f=[]; K=[(0,.0,.105,.045,.052),(.35,.0,.0,0,0)]
    P=[(-.10,.115,.036,.050),(-.06,.105,.042,.060),(0,.085,.045,.062),(.06,.066,.046,.050),(.12,.052,.045,.036),(.165,.044,.034,.026),(.19,.040,.016,.012)] # empeine: x, z centro, medio ancho, medio alto
    for X,Z,A_,B1 in P:
        for k in range(n): a=2*math.pi*k/n; v.append((X,A_*math.cos(a),max(.022,Z-.02+B1*math.sin(a))))
    for i in range(len(P)-1):
        for k in range(n): f.append((i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k))
    f+=[tuple(range(n))[::-1],tuple((len(P)-1)*n+k for k in range(n))]; a_=pon(malla('emp',v,f),CU); a_.modifiers.new('s','SUBSURF').render_levels=2; a_.parent=e
    b_=pon(tubo([(-.045,0,.06),(-.048,0,.14),(-.050,0,.24),(-.047,0,.33)],lambda u:.056+.014*u,24,'cana',.06,x),CU); b_.parent=e; s_=caja(.30,.092,.022,mat('suela',(.02,.014,.010),.8),(.045,0,.011),b=.010); s_.parent=e; e.location=(x,y,0); e.rotation_euler=(0,0,math.radians(g)); return e
for i in range(4): bota(.42+.42*i,1.30+.02*math.sin(i*3),-88+6*math.sin(i*5)); bota(.55+.42*i,1.31,-94+5*math.cos(i*4))
TP='/tmp/m/dun/tapa_cerillas.png'; CJ=mat('caja_c',rug=.85,img=TP,esp=.2); CL=noisemat('cj',((.12,.09,.05),(.30,.23,.14),(.42,.34,.23)),(.3,.5,.72),12.,(.8,1.),.3,.002); RS=mat('rasca',(.045,.018,.012),.95)
def cajita(x,y,z,g=0): # caja de cerillas de canto, con su tapa impresa hacia nosotros
    w,h,p=.105,.062,.034; e=bpy.data.objects.new('cj',None); bpy.context.collection.objects.link(e); o=caja(w,p,h,CL,(0,0,h/2),b=.0015); o.parent=e; q=malla('tp',[(-w/2+.001,-p/2-.0008,.001),(w/2-.001,-p/2-.0008,.001),(w/2-.001,-p/2-.0008,h-.001),(-w/2+.001,-p/2-.0008,h-.001)],[(0,1,2,3)],[(0,0),(1,0),(1,1),(0,1)]); pon(q,CJ,suave=False); q.parent=e; t=malla('ra',[(-w/2+.004,-p/2+.004,h+.0006),(w/2-.004,-p/2+.004,h+.0006),(w/2-.004,p/2-.004,h+.0006),(-w/2+.004,p/2-.004,h+.0006)],[(0,1,2,3)]); pon(t,RS,suave=False); t.parent=e; e.location=(x,y,z); e.rotation_euler=(0,0,math.radians(g))
for j in range(3):
    for i in range(8): cajita(.55+.112*i+r.uniform(-.002,.002),1.30+r.uniform(-.004,.004),1.737+.0625*j,r.uniform(-2.5,2.5))
import mesa3d; mesa3d.T='/tmp/m/dun/'
o=papel('aviso.png',.30,(0,0,0),0,.010,.03,3,60,rug=.9); o.rotation_euler=(math.radians(90),math.radians(-1.6),0); o.location=(-.10,1.488,1.98); caja(.012,.012,.012,LA,(-.10,1.48,2.16),b=.003)
sol=[foco((-.6,-5.2,3.4),(.05,1.5,1.15),1500,(1.,.80,.52),.16,34)]; rell=[foco((.4,-1.8,2.45),(0,1.4,1.1),30,(.80,.88,1.),1.6)]
for s in (-1,1): caja(1.72,.04,2.8,TV[0],(s*1.40,-2.42,1.3)) # la puerta deja pasar una franja de sol
caja(4.6,4.6,.05,TB[0],(0,-.3,2.68))
camara((.02,-2.05,1.36),(.0,1.5,1.16),28)
dispara('caseta',dict(sol=sol,relleno=rell),2880,1620,96,(.010,.011,.013))
