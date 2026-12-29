# el armazón solo, sobre la hierba, al amanecer: la rama encaja en las costillas
from bote import *; limpia(); r=random.Random(3)
f=lambda x,y:.16*ru(x*.5,y*.5,2)+.04*ru(x*2.5,y*2.5)-.02
terreno(f,-7,7,-4,16,200,tierra()); e=bote(False); e.location=(0,.2,.12); e.rotation_euler=(.10,.02,math.radians(24))
matas(8,.34,4); P=[]
for _ in range(2600):
    x=r.uniform(-7,7); y=-2.6+17*r.random()**1.7; c=math.cos(-.42);s_=math.sin(-.42); u=(x*c-(y-.2)*s_); v=(x*s_+(y-.2)*c)
    if abs(u)<1.45 and abs(v)<.55 and r.random()<.93: continue
    P.append((x,y,f(x,y)))
siembra(P,(.45,.95),(.35,.1)); R=roca(); [piedra((r.uniform(-4,4),r.uniform(1.2,7),.05),r.uniform(.1,.4),R,i) for i in range(9)]
fondo('manana',17,36,1.9,.42); sol=[foco((5,9,2.2),(0,0,.2),900,(1.,.66,.36),1.2)]; cielo=[foco((-4,-2,7),(0,1,0),420,(.62,.78,1.),3.)]
camara((1.0,-3.7,1.0),(-.05,.35,.36),38)
dispara('armazon',dict(sol=sol,cielo=cielo),2880,1620,96,(.03,.045,.07))
