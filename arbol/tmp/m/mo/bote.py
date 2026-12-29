"""bote.py: el bote de ramas y lona, medido sobre la foto real (Te Papa MU000523/005/0052 y 354847): costillas torcidas, borda de rama y lona cosida"""
from kit import *; from kit import _nodo
LG,MA,PU=2.9,.56,.52 # largo, media manga, puntal
def seccion(s): k=max(0,1-abs(2*s-1)**2.6); return MA*(k**.75+.03),PU*(.86+.42*abs(2*s-1)**2.2),-.02-.0*s+.16*abs(2*s-1)**3 # media manga, altura de borda, fondo
def casco(s,a): # s 0..1 a lo largo; a -1..1 de borda a borda
    b,h,f=seccion(s); w=abs(a)**.85; return Vector(((s-.5)*LG,math.copysign(b*math.sin(w*math.pi/2)**.8,a) if a else 0,f+(h-f)*(1-math.cos(w*math.pi/2))**.92))
def bote(con_lona=True,ma=None,ml=None,sem=2,recorte=None,asoma=.02,cose=True,trav=(.30,.52,.74)):
    e=bpy.data.objects.new('bote',None); bpy.context.collection.objects.link(e); r=random.Random(sem); C=ma or corteza('cbote'); L=[]
    for i in range(15): # costillas
        s=.05+.9*i/14; P=[casco(s+.012*ru(a*2,i,1),a)*1+Vector((.018*ru(a*3+i,4.),.0,.012*ru(a*4,i+9.))) for a in np.linspace(-1.04,1.04,26)]; P=[Vector((p.x,p.y*.965,p.z+.015)) for p in P]; q=.013+.007*r.random(); L.append(pon(tubo(P,lambda u,q=q,i=i:q*(1+.25*math.sin(u*23+i)),8,'cost',.5,i),C))
    for a,q in ((-1,.022),(1,.022),(-.62,.014),(.62,.014),(-.3,.013),(.3,.013),(0,.026)): # bordas, varengas, quilla
        P=[casco(s,a)*1+Vector((0,.014*ru(s*5,a*3+2),.016*ru(s*6,a*5))) for s in np.linspace(.0,1.,44)]; L.append(pon(tubo(P,lambda u,q=q:q*(1+.22*math.sin(u*37+a*9)),9,'larg',.45,int(a*50)),C))
    for s in trav: y=seccion(s)[0]*.98; z=seccion(s)[1]-.10; L.append(rama(((s-.5)*LG,-y,z),((s-.5)*LG+.03,y,z),.021,C,.03,int(s*100)))
    for i in range(9): s=.12+.095*i; L.append(rama(casco(s,-.95),casco(s+.07,-.05)+Vector((0,0,.03)),.009,C,.05,50+i)); L.append(rama(casco(s,.95),casco(s+.07,.05)+Vector((0,0,.03)),.009,C,.05,70+i))
    if con_lona:
        M=ml or lona('lb')
        def f(u,v):
            s=u if recorte is None else recorte[0]+(recorte[1]-recorte[0])*u; a=(v*2-1)*1.05; p=casco(s,max(-1,min(1,a))); n=Vector((0,math.copysign(1,a)*abs(a)**.6,-max(0,1-abs(a))**.5)); hu=.012*math.sin(s*15*math.pi*.9333)**2*(1-abs(a)**4); q=p+n*(asoma+.004-hu+.006*ru(s*14,a*5)); 
            if abs(a)>1: q.z+=(abs(a)-1)*.3; q.y-=math.copysign(.02,a)
            return q
        L.append(tela(f,240,120,M,'lona',.003))
        if recorte is None: # las dos puntas: la lona da la vuelta y se cierra contra un palo
            for s0,x in ((0,-.024),(1,.024)):
                def cie(u,w,s0=s0,x=x): a=1-u; p=casco(s0,a); y=abs(p.y)+.026; return Vector((p.x+x*math.sin(w*math.pi)*1.4-x*.35,y*(1-2*w),p.z-(.02*u)))
                L.append(tela(cie,60,12,M,'punta',.003)); P=[casco(s0,a) for a in np.linspace(1,0,20)]; L.append(pon(tubo([(q.x+x*.9,.0,q.z+(.05 if i==0 else 0)) for i,q in enumerate(P)],.024,9,'pal',.3,3),C))
        if cose: # puntadas a lo largo de la borda
            H=noisemat('hilo',((.30,.25,.18),(.55,.48,.36),(.70,.63,.50)),(.3,.5,.7),30.,(.7,.9),.5,.002)
            for a in (-1,1):
                for i in range(74): s=.03+.94*i/73; p=casco(s,a*.985); L.append(pon(tubo([p+Vector((-.004,a*.032,-.045)),p+Vector((.0,a*.040,-.01)),p+Vector((.004,a*.030,.028)),p+Vector((.006,a*.0,.034))],.0026,5,'pt'),H))
    for o in L: o.parent=e
    return e
