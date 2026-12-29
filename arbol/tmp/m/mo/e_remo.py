# remo tallado con restos del barco: la madera guarda agujeros de clavos
from kit import *; limpia(); r=random.Random(6); f=lambda x,y:.06*ru(x*.8,y*.8,2)+.02*ru(x*4,y*4)
terreno(f,-3,3,-1.6,4,220,noisemat('grava',((.025,.025,.027),(.085,.08,.075),(.19,.18,.165)),(.3,.5,.72),6.,(.35,.85),1.,.04)); R=roca('rr',True)
for i in range(420): x,y=r.uniform(-2.4,2.4),r.uniform(-1.2,3); piedra((x,y,f(x,y)),r.uniform(.012,.05),R,i%37,2)
M=madera_mar('remo',(.12,.10,.08),(.40,.35,.285)); v=[];F=[]; n=140; k=28; L=2.5
for i in range(n+1): # caña a la izquierda, pala a la derecha, tallada a cuchillo
    u=i/n; p=max(0,min(1,(u-.62)/.10)); p=p*p*(3-2*p); w=.030*(1-p)+.088*p*(1-.16*((u-.85)/.15)**2); t=.028*(1-p)+.013*p; 
    if u>.975: w*=.82
    for j in range(k): a=2*math.pi*j/k; c,s=math.cos(a),math.sin(a); e=1+.05*ru(u*26,c*1.3,s*1.3+2,3); v.append(((u-.5)*L,w*c*e,t*(abs(s)**(1-.45*p))*math.copysign(1,s)*e))
for i in range(n):
    for j in range(k): F.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j))
F+=[tuple(range(k))[::-1],tuple(n*k+j for j in range(k))]; o=pon(malla('remo',v,F),M,(-.15,.12,.115),(6,-1.2,9)); cor=[]
for x,y in ((.32,.028),(.62,-.030),(.93,.034),(-.35,.002),(1.10,-.020)): bpy.ops.mesh.primitive_cylinder_add(radius=.0085,depth=.2,vertices=20); c=bpy.context.object; c.hide_render=True; c.parent=o; c.location=(x,y,0); b=o.modifiers.new('c','BOOLEAN'); b.object=c; b.operation='DIFFERENCE'; b.solver='EXACT'
OX=mat('oxido',(.075,.028,.012),.95)
for x,y in ((.32,.028),(.62,-.030),(.93,.034),(-.35,.002),(1.10,-.020)): # cerco de óxido
    a=pon(torno('cerco',[(.0088,0),(.012,.0009),(.016,0)],30),OX,(x,y,.0125 if x>.3 else .0275)); a.parent=o
piedra((-1.05,-.10,.01),.13,R,5); piedra((.95,.30,.0),.12,R,9)
matas(6,.3,5); siembra([(r.uniform(-2.6,2.6),r.uniform(1.,3.4),0) for _ in range(260)],(.5,1.1),(.3,.1),3)
luz=[foco((-1.6,2.6,.9),(.2,.1,.1),60,(1.,.80,.55),.18)]; cielo=[foco((1.5,-1.4,3.4),(0,.2,0),80,(.60,.78,1.),1.6)]
camara((.35,-1.45,1.05),(.10,.16,.09),36,f=8,foco=(.5,.12,.13)); dispara('remo',dict(luz=luz,cielo=cielo))
