from pl import *
# folio 75r: dónde está cada palabra (x0,y0,x1,y1 en anchos de hoja)
ESP=[(.8675,.386,.9445,.406),(.818,.363,.897,.383),(.523,.408,.602,.428),(.7255,.197,.822,.217),(.698,.461,.790,.487)] # las que la clave lee «espera»
CUA=[(.250,.372,.335,.395),(.527,.379,.604,.402),(.604,.379,.680,.403),(.689,.381,.765,.405)] # la misma palabra, cuatro veces
def cj(o,b,g=.004): return caja(o,b[0]-.002,b[1],b[2]+.002,b[3],g)
RO=(.80,.05,.02)
@plano('V01a')
def _(t,D):
    a=tw('V01a','No se ha')
    return pagina('194',t,D,[(0,.30,.44,.20,-.62,-.30,.05),(.45,.44,.50,.34,-.52,-.12,.02),(1,.52,.60,.62,-.40,.10,-.02)],[(0,.18,.40,.10),(.5,.40,.44,.20),(1,.40,.50,.30)],1.25,som=lambda o:cabeza(o,1.02-.36*S(a-.8,D+.6,t),.66,.42,-.22,.13,.93*S(a-.9,a+.9,t)),ap=.8)
@plano('M01a')
def _(t,D):
    a=tw('M01a','una palabra'); b=tw('M01a','veintisiete'); e=tw('M01a','Espera'); T=[a,b,b+.45,b+.8,b+1.1]; k=S(a-.4,b+.4,t); c=S(e-.15,e+.35,t)
    def mu(o): # las letras tiemblan mientras la máquina busca; se paran al encontrarla
        q=(1-S(a-.2,b+.4,t))*S(.2,1.4,t); n=ruido(1024,5,4); X=np.mod(o.x*900+t*60,1024).astype(int); Y_=np.mod(o.y*900-t*45,1024).astype(int); return (n[Y_,X]-.5)*.030*q,(n[X,Y_]-.5)*.024*q
    f=[S(z,z+.35,t)*(1 if i==0 else 1-.85*S(e-.5,e+.3,t)) for i,z in enumerate(T)]
    x0,y0,x1,y1=ESP[0]; h=(x1-x0)/ancho('espera',1.)
    def gl(o): return sum(brilla(o,cj(o,q)*(1-c if i==0 else 1),ROJO,.30*z) for i,(q,z) in enumerate(zip(ESP,f)))+(lambda A:A[...,None]*np.array(ROJO,f32)*.8+up3(B(cv2.resize(A,(W//4,H//4),interpolation=3),7))[...,None]*np.array(ROJO,f32)*.8)(frase(o,'espera',x0-.002,y0-.60*h+.012,h*1.06,fr=np.clip((t-e+.15)/.75,0,1)))
    return pagina('134',t,D,[(0,.60,.62,1.02,-.30,.12),(b/D*.92,.74,.36,.62,-.34,.02),(min(.94,(e+.1)/D),.905,.395,.24,-.30,-.05),(1,.905,.395,.215,-.28,-.06)],[(0,.45,.55,.40),(.5,.72,.36,.32),(1,.93,.40,.17)],1.15,mueve=mu,queda=lambda o:1-c*cj(o,ESP[0]),tinte=lambda o:[(cj(o,q)*z,RO) for q,z in zip(ESP,f)],glow=gl,som=lambda o:focos(o,[((q[0]+q[2])/2,(q[1]+q[3])/2,.075,z*.95) for q,z in zip(ESP,f)],.80*k),ap=.7)
@plano('M01b')
def _(t,D):
    b=tw('M01b','Y por qué'); T=[.6,1.1,1.6,2.1,b+1.4]; f=[1-S(z,z+.7,t) for z in T[::-1]]; k=1-.75*S(0,1.6,t)
    return pagina('134',t,D,[(0,.80,.36,.52,-.30,-.05),(1,.64,.50,.98,-.42,.14)],[(0,.88,.40,.24,1.),(.6,.80,.42,.34,.95),(1,.93,.34,.28,.40)],1.15,glow=lambda o:sum(brilla(o,cj(o,q),ROJO,.30*z) for q,z in zip(ESP,f)),tinte=lambda o:[(cj(o,q)*z,RO) for q,z in zip(ESP,f)],som=lambda o:np.maximum(focos(o,[((q[0]+q[2])/2,(q[1]+q[3])/2,.075,z*.95) for q,z in zip(ESP,f)],.80*k),mano(o,1.32-.52*S(b-.6,D+.4,t),.80-.26*S(b-.6,D+.4,t),-2.75,.36,.55,t,.07,.92*S(b-.8,b+.4,t))),ap=.8)
@plano('V01b')
def _(t,D):
    b=tw('V01b','Y son las')
    return pagina(Y(205),t,D,[(0,.70,.23,.62,-.42,.25,.05),(.45,.44,.165,.42,-.40,.10,.02),(1,.52,.165,.36,-.34,-.08,-.01)],[(0,.86,.24,.10,.9),(.40,.40,.17,.12,.85),(1,.55,.175,.13,.8)],1.05,som=lambda o:cabeza(o,.90-.16*S(b-.4,D,t),.36-.05*S(b-.4,D,t),.17,-.35,.13,.9*S(b-.6,b+.6,t)),ap=.6)
@plano('V01c')
def _(t,D):
    M=[(.62,.13),(.89,.13),(.13,.39),(.36,.38),(.60,.38),(.86,.38),(.14,.63),(.39,.62),(.62,.62),(.87,.62)]; b=tw('V01c','Los dos'); T=[-.2+i*(b-.25)/10 for i in range(10)]
    return pagina(TX+'meses.png',t,D,[(0,.56,.38,1.14,-.26,-.10),(.5,.51,.38,1.08,-.26,.0),(1,.30,.17,.66,-.34,.12)],[(0,.70,.25,.50),(.5,.55,.36,.50),(1,.27,.15,.26)],1.35,som=lambda o:focos(o,[(x,y,.125,S(z,z+.2,t)*(1-.55*S(z+.35,z+1.,t))) for (x,y),z in zip(M,T)]+[(.25,.13,.22,.33*S(b-.1,b+.5,t)*(1-.8*S(b+1.2,D,t)))],.88),ap=.5)
