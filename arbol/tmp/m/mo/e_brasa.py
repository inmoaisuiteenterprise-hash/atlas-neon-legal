# el fuego dentro del bote: bloque de tierra con hierba, hueco forrado de piedra y brasas. VAR n: encendida; a: apagada bajo el agua
from bote import *; limpia(); q=os.environ.get('VAR','n'); r=random.Random(12)
e=bote(True,trav=(.24,.80),ml=lona('lb',((.13,.108,.080),(.27,.232,.178),(.40,.355,.28)),hilo=900.,bump=.45))
TI=tierra(); BX,BY,BZ=.05,.0,.055
v=[];f=[]; nu,nv=64,40 # bloque
def blo(u,w): # superficie del terrón: casi un prisma con hueco arriba
    a=u*2*math.pi; c,s=math.cos(a),math.sin(a); k=(abs(c)**5+abs(s)**5)**(-.2); R_=.27*k*(1+.07*ru(c*2,s*2,1))
    if w<.45: t=w/.45; X,Y,Z=R_*c,R_*s*.86,.0+.20*t
    else:
        t=(w-.45)/.55; rr=R_*(1-t)+0; X,Y=rr*c,rr*s*.86; d=math.hypot(X,Y/.9); Z=.20+.02*math.sin(min(1,t*3)*math.pi)-.13*max(0,1-(d/.165)**3)
    return X+.012*ru(X*9,Y*9,Z*9),Y+.012*ru(X*9+5,Y*9,Z*9),Z+.010*ru(X*14,Y*14,Z*9+3)
for j in range(nv+1):
    for i in range(nu): x,y,z=blo(i/nu,j/nv*.999); v.append((BX+x,BY+y,BZ+z))
for j in range(nv):
    for i in range(nu): f.append((j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i))
pon(malla('terron',v,f),TI); RO=roca()
for i in range(13): a=2*math.pi*i/13; piedra((BX+.158*math.cos(a),BY+.140*math.sin(a),BZ+.185+.012*math.sin(i*3)),.036+.010*r.random(),RO,i,4)
for i in range(10): a=2*math.pi*i/10+.2; piedra((BX+.120*math.cos(a),BY+.108*math.sin(a),BZ+.130),.032,RO,i+20,3)
B_=brasa_mat(f=2.6) if q=='n' else noisemat('gris',((.02,.02,.02),(.10,.10,.10),(.34,.33,.32)),(.3,.5,.7),12.,(.6,1.),1.,.01)
for i in range(44): a=r.uniform(0,6.28); d=.105*math.sqrt(r.random()); piedra((BX+d*math.cos(a),BY+.88*d*math.sin(a),BZ+.12+.05*r.random()*(1-d/.12)),.012+.014*r.random(),B_,i+80,3,.8)
CQ=noisemat('ramaq',((.008,.007,.007),(.04,.032,.027),(.16,.15,.14)),(.3,.5,.75),8.,(.7,1.),.9,.01)
for i,a in enumerate((.4,1.7,2.9,4.0,5.3)): rama((BX+.125*math.cos(a),BY+.11*math.sin(a),BZ+.185),(BX-.03*math.cos(a+.3),BY-.02*math.sin(a),BZ+.175),.0085,CQ,.06,300+i)
matas(8,.05,4,True); P=[]
for i in range(120):
    a=r.uniform(0,6.283); c,s=math.cos(a),math.sin(a); k=(abs(c)**5+abs(s)**5)**(-.2); d=r.uniform(.232,.255)*k; P.append((BX+d*c,BY+d*s*.86,BZ+.195))
siembra(P,(.5,1.1),(.1,-.1),9)
W=mat('agua',(.60,.66,.66),.03); b=W.node_tree.nodes['Principled BSDF']; b.inputs['Transmission Weight'].default_value=1; b.inputs['IOR'].default_value=1.33; rugoso(W,9,.35,4,dist=.02) # agua en el fondo del bote
h=.075 if q=='n' else .32; terreno(lambda x,y:h+.004*ru(x*7,y*7,1),-1.3,1.3,-.50,.50,140,W,'charco')
C=corteza()
for i in range(7): x=-.75+.03*i+.05*r.random(); rama((x,-.20+.04*r.random(),.10+.02*i%.05),(x+.09,.24,.10),.010,C,.10,500+i,0,1) # ramitas de reserva
fue=[punto((BX,BY,BZ+.245),5.2,(1.,.42,.12),.05)] if q=='n' else [foco((.5,-.8,1.6),(BX,BY,.2),3,(1.,.7,.45),.3)]
frio=[foco((-2.2,1.8,3.0),(0,0,.2),85,(.55,.74,1.),1.2),foco((2.4,-1.4,2.2),(0,0,.2),26,(.62,.78,1.),.9)]
camara((.34,-.80,1.02),(BX-.01,BY+.03,.19),40,f=9,foco=(BX,BY-.08,.25))
dispara('brasa_'+q,dict(fuego=fue,frio=frio),amb=(.004,.007,.012))
