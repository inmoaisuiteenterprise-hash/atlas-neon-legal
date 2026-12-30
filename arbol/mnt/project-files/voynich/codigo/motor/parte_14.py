"""El expediente nº 07: se abre con la voz ya hablando (V01h) y se cierra, se sella y se guarda (V11f)"""
from esp import *; import glob
from pl import capa
import velita; velita.BASE.pop('fin',None) # nuestra carpeta no lleva lámpara de llama
M3='/tmp/m/m3/'; aces=lambda x,e=1.45,g=2.1:capa._aces(np.clip(x*e,0,None),g).astype(f32)
for n_ in('fin','fins','caj','cajz'):
    if not os.path.exists(M3+n_+'_mecha.json') and os.path.exists(M3): json.dump([],open(M3+n_+'_mecha.json','w'))
@functools.lru_cache(3)
def _pose(k): # una posición de la tapa, revelada
    if k==0: return cv2.resize(sum(np.load(M3+f'exp00_{l}.npy').astype(f32) for l in('lam','frio')),(1920,1080),interpolation=cv2.INTER_AREA)
    return np.load(M3+'exp%02d_lam.npy'%k).astype(f32)
@functools.lru_cache(2)
def _flujo(a): # cuánto se mueve cada punto entre dos posiciones, para no ver doble
    g=[cv2.resize((np.clip(aces(_pose(k),1.6),0,1)*255).astype(np.uint8),(960,540),interpolation=cv2.INTER_AREA)[...,1] for k in(a,a+1)]; d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setFinestScale(1)
    return [cv2.resize(cv2.GaussianBlur(d.calc(u,v,None),(0,0),2),(1920,1080))*2 for u,v in((g[0],g[1]),(g[1],g[0]))]
def _entre(a,g):
    F,G=_flujo(a); h,w=1080,1920; yy,xx=np.mgrid[0:h,0:w].astype(f32); R=lambda I,f,k:cv2.remap(I,xx-f[...,0]*k,yy-f[...,1]*k,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); return R(_pose(a),F,g)*(1-g)+R(_pose(a+1),G,1-g)*g
def expe(t,D,K,p,luz=1.,exp=1.35): # p: posición de la tapa 0..22 con decimales: la mezcla de dos posiciones hace de estela
    a=int(min(21,max(0,math.floor(p)))); g=min(1.,max(0.,p-a)); im=_entre(a,g) if .01<g<.99 else _pose(a+(g>=.99)); im=aces(im*luz,exp); cx,cy,z,px,py,pz,rol=(ruta(K,suave(t/D,.12))+[0]*7)[:7]
    o=capa.mesa3('exp%02d'%(max(1,min(22,int(round(p))))),None,cx=cx+.001*math.sin(t*.6),cy=cy+.001*math.sin(t*.45),z=z,px=px,py=py,pz=pz,rol=rol+.002*math.sin(t*.4),img=im); q=o.im
    q=1-(1-q)*(1-np.clip(motas(t*3,36,4,(.45,.4),.6,.05),0,1)); return q*voy._vi[...,None]
@plano('V01h')
def _(t,D):
    b=tw('V01h','La respuesta'); a=1.; u=(t-a)/.6; p=0. if u<=0 else 3*u**4.5 if u<1 else float(min(22,3+round((t-a-.6)*30))); lu=.32+.68*S(0,.8,t)
    return expe(t,D,[(0,.50,.52,1.16,0,0,0,-.006),(.30,.50,.50,1.05,0,0,0,0),(min(.8,b/D),.52,.50,1.28,.01,.004,0,.002),(1,.55,.52,2.05,.02,.006,0,.010)],p,lu*(1-.55*S(b+.3,D+.2,t)))
# ---------- cierre
def _caj():
    I=[]
    for n in('cajz','caj'): I.append(aces(sum(np.load(M3+f'{n}_{l}.npy').astype(f32)*w for l,w in(('lam',1.),('frio',1.))),1.35))
    return I
@functools.lru_cache(1)
def cajon():
    A,C=_caj(); h,w=A.shape[:2]; s=w/1280.; QA=np.float32([(193,165),(991,185),(978,295),(214,271)])*s # etiqueta con la carpeta en alto
    g=lambda x:(np.clip(x,0,1)*255).astype(np.uint8); f=cv2.SIFT_create(4000); m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[np.int32(np.float32([(185,155),(1000,178),(985,303),(205,280)])*s)],255); k1,d1=f.detectAndCompute(g(A.mean(2)),m); k2,d2=f.detectAndCompute(g(C.mean(2)),None); q=[a for a,b in cv2.BFMatcher().knnMatch(d1,d2,k=2) if a.distance<.75*b.distance]; Hc,ok=cv2.findHomography(np.float32([k1[a.queryIdx].pt for a in q]),np.float32([k2[a.trainIdx].pt for a in q]),cv2.RANSAC,3.); print('cajón',len(q),int(ok.sum())); return A,C,QA,Hc,s
def guarda(u): # u: 0 arriba, 1 en su sitio
    A,C,QA,Hc,s=cajon(); h,w=A.shape[:2]; QC=cv2.perspectiveTransform(QA[None].astype(np.float64),Hc)[0]; Q=np.float32(QA*(1-u)+QC*u); Ha=cv2.getPerspectiveTransform(QA,Q); Hb=cv2.getPerspectiveTransform(np.float32(QC),Q)
    CO=np.float32([(-40,137),(1300,171.5),(1186,627),(39,577)])*s; p=cv2.perspectiveTransform(CO[None],Ha)[0]; m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[np.round(p*16).astype(np.int32)],255,cv2.LINE_AA,4); m=m.astype(f32)/255; yy,xx=np.mgrid[0:h,0:w].astype(f32); rail=np.clip((((583+(xx/s-50)*(47/1130.)))*s-yy)/2+.5,0,1) # por debajo del borde del cajón no se ve
    m=m*rail; ve=np.clip((((575+(xx/s-40)*(48/1146.)))*s-yy)/(16*s),0,1); g=(cv2.warpPerspective(ve.astype(f32),Hb,(w,h))*u)[...,None]; F=cv2.warpPerspective(A,Ha,(w,h),borderMode=cv2.BORDER_REPLICATE)*(1-g)+cv2.warpPerspective(C,Hb,(w,h),borderMode=cv2.BORDER_REPLICATE)*g
    arr=np.clip(((p[0,1]+(xx-p[0,0])*(p[1,1]-p[0,1])/(p[1,0]-p[0,0]))-yy)/(3*s)+.5,0,1)[...,None]; fo=C*arr+A*(1-arr); m=m[...,None]; return (fo*(1-m)+F*m).astype(f32)
@functools.lru_cache(1)
def _port(): a=cv2.imread('/tmp/voy/tx/portada_espacio.jpg')[...,::-1].astype(f32)/255; return cv2.resize(a,(960,540),interpolation=cv2.INTER_AREA)
SE,GU,PO=5.35,7.6,11.2 # sello, cajón, portada
@plano('V11f')
def _(t,D):
    def desp(t):
        k=1. if t>=SE else 0.; L={}
        for l in('lam','frio'): L[l]=None
        nom='fins' if t>=SE else 'fin'; tem=math.exp(-max(0,t-SE)*9)*(t>=SE)*.004*math.sin((t-SE)*70); im=escena(nom,t,GU+.6,[(0,.46,.52,1.16,0,.004,0,0),(.55,.44,.565,1.30,0,0,0,0),(1,.43,.555,1.24,0,0,0,0)],dict(lam=.92*S(.0,1.6,t),frio=.35+.75*S(0,1.,t)),1.45,humo=None)
        q=S(SE-.42,SE-.02,t)*(1-S(SE+.10,SE+.55,t)) # la sombra del sello que baja y se va
        if q>.01: X=(hX/W-.55)/(.34-.10*q); Y_=(hY/H-.78-.25*(1-q))/(.30-.10*q); im=im*(1-up(np.exp(-(X*X+Y_*Y_)**2)*.80*q))[...,None]
        return np.roll(im,int(round(tem*H*2)),0) if abs(tem)>1e-4 else im
    def caj(t):
        u=ease((t-GU-.75)/1.15); u=u+.018*math.sin(max(0,t-GU-1.9)*14)*math.exp(-max(0,t-GU-1.9)*6)*(t>GU+1.9); im=guarda(min(1.02,u)); h,w=im.shape[:2]; z=1.02+.10*S(GU,D,t); k=W/w*z; M=np.float32([[k,0,W/2-k*w*.5],[0,k,H/2-k*h*(.47-.0*t)]]); im=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC if k>.95 else cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT); return np.clip(im,0,1)*voy._vi[...,None]*(1-.93*S(PO-1.1,PO+.6,t))
    def port(t):
        k=S(PO,PO+1.3,t); d=t-PO; im=caj(t)*(1-.4*k); ang=.055-.012*d/12; pw=960; cx,cy=W*.685,H*.485+18*(1-k); e=(1.0+.022*d/12)
        P=np.float32([(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)])*np.float32([pw*e,540*e]); c,s=math.cos(ang*.35),math.sin(ang*.35); P=P@np.float32([[c,s],[-s,c]])+np.float32([cx,cy]); M=cv2.getPerspectiveTransform(np.float32([(0,0),(960,0),(960,540),(0,540)]),np.float32(P)); I=cv2.warpPerspective(_port(),M,(W,H)); m=cv2.warpPerspective(np.ones((540,960),f32),M,(W,H)); so=up(B(m[::4,::4],9)); im=im*(1-.7*so*k)[...,None]; im=im*(1-m*k)[...,None]+I*(m*k*(.92+.05*math.sin(t*.9)))[...,None]
        # borde de copia fotográfica
        A=S(PO+.7,PO+1.7,t)
        for j,l in enumerate(('Enviamos','nuestra dirección','al espacio')): im=rotulo(im,l,.055,.40+.085*j,78,A*S(PO+.7+.25*j,PO+1.6+.25*j,t),cen=False)
        im=rotulo(im,'EXPEDIENTE 04',.055,.30,40,A,fu='Kode',col=(.89,.28,.23),cen=False) if 1 else im
        return im*(1-S(D-1.0,D-.05,t))
    return cortes(t,[(0,desp),(GU,caj),(PO+.2,port)],.6)
