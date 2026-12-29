from barcos import *; q=os.environ['VAR']; K=float(PV or 1)
def sol_(az,el,en,col,ang=3.): d=bpy.data.lights.new('s','SUN'); d.energy=en; d.color=col; d.angle=math.radians(ang); o=bpy.data.objects.new('s',d); a,e=math.radians(az),math.radians(el); v=Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e))); o.rotation_euler=v.to_track_quat('Z','Y').to_euler(); bpy.context.collection.objects.link(o); return o
limpia()
def _ro(P): t=np.linspace(0,2,30); return [tuple(float(np.interp(k,(0,1,2),[p[i] for p in P])) for i in range(3)) for k in t]
if q=='agosto': # el barco que pasó: tres palos, atardecer a su espalda; de proa y girando
    n=velero(3); sol_(70,9,3.2,(1.,.62,.34)); sol_(-90,30,.5,(.6,.75,1.)); orto((0,-600,30),(0,0,17),80)
    for g in ([-90,-60,0] if PV else [-90,-86,-82,-78,-74,-70,-65,-60,-54,-48,-42,-36,-30,-24,-18,-12,-6,0,6,12]): n.rotation_euler=(0,0,math.radians(g)); sprite('agosto_%03d'%(g+90),int(900*K),int(900*K),24,(.09,.12,.18))
if q=='dundo': # el Dundonald, cuatro palos
    n=velero(4,78.,yard=30); sol_(-130,35,2.6,(1.,.90,.76)); orto((-60,-600,60),(0,0,20),100); n.rotation_euler=(math.radians(-5),0,math.radians(-18)); sprite('dundo',int(1800*K),int(1300*K),32,(.20,.26,.34))
if q=='vela': # el bote de madera: de proa desde lo alto, y de costado
    n=bote_madera(); sol_(60,16,3.6,(1.,.76,.50)); sol_(-120,30,.35,(.6,.75,1.))
    for f,g,p in (('vela_proa',-68,(0,-60,9)),('vela_lado',12,(0,-60,3)),('vela_popa',100,(0,-60,8))): n.rotation_euler=(math.radians(3),0,math.radians(g)); orto(p,(0,0,1.55),6.4); sprite(f,int(1100*K),int(1000*K),40,(.13,.17,.23))
if q=='remo': # bote de lona con tres hombres remando: ocho posturas
    b=bote(True,ml=lona('lb',((.13,.108,.080),(.27,.232,.178),(.40,.355,.28)),hilo=700.)); sol_(50,20,3.0,(1.,.80,.58)); sol_(-120,30,.35,(.6,.75,1.)); W2=madera_mar('rm'); e=bpy.data.objects.new('todo',None); bpy.context.collection.objects.link(e); b.parent=e
    for vis,g,p in (('a',72,(0,-60,9)),('v',-72,(0,-60,9)),('t',0,(0,-3,60))):
        for k in range(1 if PV else 8):
            fa=2*math.pi*k/8; T=[]; 
            for i,x in enumerate((-.72,.05,.78)):
                T.append(hombre(x,0,.24,0,'remo',i,fa+i*.25,i==1)); s=1 if i%2 else -1; T.append(pon(tubo(_ro([(x+.34+.10*math.sin(fa),-s*.12,.80+.04*math.cos(fa)),(x+.36+.17*math.cos(fa),s*.60,.515),(x+.42+.42*math.cos(fa),s*1.42,.04-.13*math.sin(fa)*(math.sin(fa)>0)+.16*(math.sin(fa)<0)*abs(math.sin(fa)))]),lambda u:.017+.030*min(1,max(0,(u-.74)/.06))*(1-.35*max(0,(u-.9)/.1)),8,'re'),W2))
            for o in T: o.parent=e
            e.rotation_euler=(math.radians(2*math.sin(fa)),0,math.radians(g)); orto(p,(0,0,.45),4.0); sprite('remo_%s%d'%(vis,k),int(800*K),int(620*K),32,(.13,.17,.23))
            for o in T:
                for c in list(o.children)+[o]: bpy.data.objects.remove(c)
if q=='palos': # lo que queda fuera del agua: los palos, vencidos, con vergas y jirones
    n=velero(4,78.,velas=False,yard=38); r=random.Random(3); V=vela_mat('jir',(.36,.34,.30))
    for o in list(n.children):
        if o.name.startswith(('cas','fr','cub','Cube','bot')): bpy.data.objects.remove(o)
    n.rotation_euler=(math.radians(9),math.radians(-7),math.radians(-28)); sol_(-60,35,2.2,(.62,.78,1.),8); orto((0,-600,14),(4,0,27),84); sprite('palos',int(1900*K),int(1300*K),32,(.05,.07,.11))
if q=='once': # los de la orilla, quietos
    M=[hombre(-3.2+.64*i+.12*math.sin(i*4),.5*math.sin(i*2.3),0,-90+22*math.sin(i*1.9),'pie',i,0,i%3==0) for i in range(11)]; sol_(110,14,3.,(1.,.78,.54)); sol_(-90,40,.5,(.6,.75,1.)); orto((0,-40,2),(0,0,.95),8.2); sprite('once',int(1800*K),int(520*K),40,(.12,.16,.22))
