# el estante del depósito: dos docenas de cajas de cerillas
from kit import *; import mesa3d; mesa3d.T='/tmp/m/dun/'; limpia()
def textu(n,img,rug=.82): m=mat(n,rug=rug,img='/tmp/m/dun/'+img,esp=.25); return rugoso(m,40,.20,8,dist=.006)
r=random.Random(5)
TB=noisemat('tabla',((.035,.022,.013),(.10,.066,.038),(.20,.14,.085)),(.3,.5,.72),2.,(.6,.95),.8,.010,estira=(.7,8.,8.)); RO=mat('rojo',(.16,.022,.012),.7); PA=noisemat('rasca',((.03,.022,.018),(.07,.05,.04),(.12,.09,.07)),(.3,.5,.7),30.,(.8,1.),.6,.002); PB=mat('bandeja',(.42,.34,.22),.8)
for z in (-.06,1.02): caja(5.4,1.1,.09,TB,(0,.35,z),b=.01)
for i in range(9): caja(.62,.05,2.6,TB,(-2.5+.625*i,.92,.6),b=.008)
T1=textu('tapa','tapa_cerillas.png')
def cajita(x,y,z,g,ab=0.):
    e=bpy.data.objects.new('c',None); bpy.context.collection.objects.link(e); O=[caja(.50,.30,.155,RO,(0,0,.0775),b=.004)]
    o=malla('t',[(-.245,-.1515,.004),(.245,-.1515,.004),(.245,-.1515,.151),(-.245,-.1515,.151)],[(0,1,2,3)],[(.10,.60),(.90,.60),(.90,.92),(.10,.92)]); pon(o,T1,suave=False); O.append(o)
    o=malla('t2',[(-.245,-.147,.1562),(.245,-.147,.1562),(.245,.147,.1562),(-.245,.147,.1562)],[(0,1,2,3)],[(0,0),(1,0),(1,1),(0,1)]); pon(o,T1,suave=False); O.append(o)
    if ab: O.append(caja(.49,.28,.125,PB,(ab,0,.078),b=.003))
    for o in O: o.parent=e
    e.location=(x,y,z); e.rotation_euler=(0,0,math.radians(g))
n=0
for c in range(6):
    for f in range(4): cajita(-1.42+.565*c+r.uniform(-.012,.012),.12+r.uniform(-.02,.02),-.015+.1565*f,r.uniform(-2.5,2.5),.13 if (c,f)==(4,3) else 0.); n+=1
print('cajas',n)
haz=[foco((-2.6,-2.6,2.2),(0,.1,.3),150,(1.,.80,.55),.28)]; frio=[foco((2.8,-1.8,2.6),(0,0,.3),60,(.52,.70,1.),1.6)]
camara((-.35,-3.05,1.25),(.0,.12,.33),50,f=9,foco=(0,0,.35)); dispara('cajas',dict(haz=haz,frio=frio))
