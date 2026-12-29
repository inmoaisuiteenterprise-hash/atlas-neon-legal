# ardido.py: SUSCRÍBETE arde con la simulación de incendio.py, deja hierba quemada de verdad y la cámara atraviesa su humo hasta la última brasa
from util import *
from fuego import Ru
from scipy.ndimage import distance_transform_edt
import letras_fuego as LF, quema as Q, incendio as I
_a={}
def _sim():
    if 'O' not in _a: _a['O']=[np.load(D+'rel/inc_%d.npy'%k,mmap_mode='r') for k in (1,2)]
    return _a['O']
def _lee(t):
    O=_sim(); f=min(max(t*30,0),O[0].shape[0]-1.001); n=int(f); u=f-n; return [(o[n].astype(f32) if u<.02 else o[n]*(1-u)+o[n+1].astype(f32)*u)/255 for o in O]
def _mapa(c): # pantalla → palabra: homografía de los puntos reales más un resto suave (la ladera no es plana)
    S=Q.sitios(); P=np.concatenate(LF.puntos_(Q.TXT)[0]).astype(np.float32); V=S-c[:3]; z=V@c[9:12]; k=z>30; V,z,P=V[k],z[k],P[k]; S2=np.stack([c[13]+c[12]*(V@c[3:6])/z,c[14]-c[12]*(V@c[6:9])/z],1).astype(np.float32); Hm,_=cv2.findHomography(S2,P,0)
    e=P-cv2.perspectiveTransform(S2[None],Hm)[0]; gx,gy=np.meshgrid(np.linspace(0,W-1,49),np.linspace(0,H-1,28)); G=np.stack([gx,gy],-1).reshape(-1,1,2); d2=((G-S2[None])**2).sum(-1); es=float(np.ptp(S2[:,0]))*.045+6; w=np.exp(-(d2-d2.min(1,keepdims=True))/(2*es*es)); r=(w@e)/w.sum(1)[:,None]*np.exp(-np.clip(np.sqrt(d2.min(1))-es,0,None)/(4*es))[:,None]
    q=cv2.perspectiveTransform(np.stack([XX,YY],-1).reshape(1,-1,2).astype(np.float32),Hm)[0].reshape(H,W,2); R=cv2.resize(r.reshape(28,49,2).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC); return q+R
def arde(im,d,c,ts,orilla=None,hum=1.,t=0.): # fuego, humo, luz sobre la ladera y reflejo en el agua
    A=_lee(ts) # ts: tiempo de la simulación
    if max(float(a[...,0].max()) for a in A)<.02 and max(float(a[...,1].max()) for a in A)<.01: return im
    q=_mapa(c); mx=(q[...,0]*I.K+I.W/2).astype(np.float32); my=(I.Y0-q[...,1]*I.K).astype(np.float32); T=[cv2.remap(a,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT) for a in A]
    r=lambda x:np.clip(x,0,1.2)**2.3*5.2; Lr=(r(T[0][...,0]*1.3)+.75*r(T[1][...,0]*1.3)); Z=np.clip(.6*T[0][...,1]+.6*T[1][...,1],0,2)*1.6
    P=np.concatenate(LF.puntos_(Q.TXT)[0]); px,py=I.px(P); B=cv2.blur((A[0][...,0]+A[1][...,0])*.65,(27,33)); FZ=np.clip(B[np.clip(py-8,0,I.H-1).astype(int),np.clip(px,0,I.W-1).astype(int)]*3.0,0,1.5)
    if FZ.max()>.01: im=LF.alumbra(im*(1-.34*min(1,float(FZ.mean())*1.3)),d,c,t,Q.sitios(),FZ,pot=2100.)
    lo=cv2.resize(np.minimum(Lr,2.2),(W//4,H//4),interpolation=cv2.INTER_AREA); g1,g2,g3=[up(cv2.GaussianBlur(lo,(0,0),s)) for s in (3,12,44)]
    su=(d<20000); g=gris(im); pa=.93+.07*math.sin(t*13)+.05*math.sin(t*29.3); im=im*(1-.45*np.clip(g1*1.3,0,1))[...,None]+((g1*.55+g2*.8+g3*1.3)*pa*(np.minimum(.02+1.5*g,.5)*su*.55+.045))[...,None]*np.array([1.,.40,.10],f32)
    a=(1-np.exp(-1.0*Z))[...,None]*.56*hum; hz=(.085+.075*np.clip(Z,0,1.2))[...,None]*np.array([.85,.95,1.10],f32)+(g2*.40+g3*.55)[...,None]*np.array([.60,.225,.060],f32); im=im*(1-a)+hz*a # el humo se tiñe por debajo con la luz del fuego
    lay=1-np.exp(-Lr[...,None]*np.array([1.,.36,.070],f32)); im=1-(1-np.minimum(im,1))*(1-lay)
    if orilla is not None:
        P_=mundo(d,c); wa=(P_[2]<=1.5).astype(f32); h2,w2=H//2,W//2; Y_,X_=np.mgrid[0:h2,0:w2].astype(f32); yo=orilla/2; k=np.clip((Y_-yo)/170,0,1.6); lh=cv2.resize(lay,(w2,h2),interpolation=cv2.INTER_AREA); e=0; n1=Ru(9,X_*1.1+t*14,Y_*(9-2.5*np.minimum(k,1))+t*22)-.5; n2=Ru(12,X_*3.1+t*26,Y_*17+t*36)-.5; l1=cv2.GaussianBlur(lh,(0,0),1.4,sigmaY=7)
        for j,o in enumerate((-22,-11,0,11,22)): e=e+cv2.remap(l1,(X_+(n1*20+n2*9)*(.2+k)).astype(f32),(yo-(Y_-yo)*1.15+o*(.3+k)+(n1*26+n2*16)*(.3+k)).astype(f32),1)*(.13,.22,.30,.22,.13)[j] # el agua estira la luz en vertical
        br=np.clip(.45+1.9*(Ru(15,X_*1.7+t*18,Y_*13+t*28)-.30),0,1.5)*np.exp(-k*.55); im=im+cv2.resize((e*(wa*br)[...,None]).astype(f32),(W,H))*np.array([.72,.56,.45],f32)
    return im
def _sdf(): # distancia firmada al borde del trazo, en alturas de letra (positivo = dentro)
    if 's' not in _a:
        L,an=LF.puntos_(Q.TXT); K=260; w,h=int((an+1.)*K),int(2.2*K); a=np.ones((h,w),np.uint8)
        for P in L:
            for x,y in P: cv2.circle(a,(int(x*K+w/2),int(h*.62-y*K)),1,0,-1)
        _a['s']=((.056-distance_transform_edt(a)/K).astype(np.float32),K,w,h)
    return _a['s']
def quemado(im,d,c,t,prende,brasa,E,ult):
    im=im*(1-.50*np.exp(-d/420.))[...,None]; _,P,qx=Q.campo(d,c); S,K,w,h=_sdf(); s=Q.ANCHO/LF.puntos_(Q.TXT)[1]; k=(Q.CEN[1]-Q.OJO[1])/np.maximum(P[1]-Q.OJO[1],50); qy=(Q.OJO[2]+(P[2]-Q.OJO[2])*k-Q.CEN[2])/s
    sd=cv2.remap(S,(qx*K+w/2).astype(np.float32),(h*.62-qy*K).astype(np.float32),1,borderMode=cv2.BORDER_CONSTANT,borderValue=-1); sd=np.where((d<30000)&(P[2]>1.5)&(P[1]>46600)&(P[1]<50600),sd,-1).astype(f32)
    pr=prende(qx).astype(f32); ps=np.clip(d/c[12],.01,9); f=lambda m:np.clip(m/ps/2.2-.4,0,1).astype(f32) # un detalle de m metros se apaga cuando ya no cabe en un píxel
    N=lambda sem,e:cv2.remap(ruido(1024,6,sem),np.mod((qx+9)*s*e,1024).astype(np.float32),np.mod((qy+9)*s*e,1024).astype(np.float32),1,borderMode=cv2.BORDER_WRAP); a1,a2,a3,a4=N(21,2.6),N(23,9.),N(25,34.),N(27,90.); a2=(a2-.5)*f(5)+.5; a3=(a3-.5)*f(1.8)+.5; a4=(a4-.5)*f(.7)+.5
    b=sd+(a1-.5)*.085+(a2-.5)*.060+(a3-.5)*.026 # el fuego avanza a mordiscos: lenguas, entrantes y calvas
    isl=sm(.70,.80,a2*.6+a1*.4)*sm(-.13,-.02,sd); q=np.maximum(sm(-.004,.010,b),isl*.9)*pr; hal=np.maximum(sm(-.060,.004,b),isl)*pr
    g=gris(im); bl=up(cv2.GaussianBlur(cv2.resize(g,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),5)); re=np.clip(g/(bl+.015),.25,2.4) # relieve fino de matas y rocas, que sigue ahí debajo de la ceniza
    seco=(g*(.55+.5*a3))[...,None]*np.array([.60,.47,.33],f32); im=im*(1-.80*hal[...,None])+seco*.80*hal[...,None]
    li=np.clip(bl*2.2,.25,1.); cen=sm(.52,.70,a2*.45+a3*.35+a1*.2)*sm(.004,.040,b); neg=(.013+.026*np.clip(re-.55,0,1.5))*li; gr=(.055+.105*np.clip(re-.35,0,1.4))*li*(.6+.8*a4)
    ch=(neg*(1-cen)+gr*cen)[...,None]*np.array([.97,.97,1.0],f32); im=im*(1-q[...,None])+ch*q[...,None]
    v=.5+.5*np.sin(t*2.1+a1*23+a2*11); fre=np.exp(-((b-.002)/.0075)**2)*sm(.54,.74,a2*.55+a3*.45+.12*brasa); den=sm(.66,.80,a3*.55+a4*.25+a2*.20+.05*brasa)*sm(.0,.02,b)*.8; vivo=brasa*(fre*.95+den*.55)*(.45+.55*v)*pr
    r=np.sqrt((P[0]-E[0])**2+(P[1]-E[1])**2+(P[2]-E[2])**2); n5=Q.rf(15,P,3.3); hu=np.exp(-(r/3.0)**2)*ult*(.10+1.55*sm(.42,.74,n5*.45+Q.rf(17,P,14.)*.35+Q.rf(19,P,40.)*.25))*(.86+.14*math.sin(t*3.1)); lz=np.clip(vivo+hu,0,1.6)
    im=im+(1-np.exp(-(lz**1.5*2.2)[...,None]*np.array([1.,.30,.05],f32))); luzE=ult*np.exp(-(r/15.)**1.2)*.9; im=im+(luzE*(.03+1.8*gris(im)))[...,None]*np.array([1.,.40,.10],f32)
    s4=cv2.resize(lz.astype(f32),(W//4,H//4),interpolation=cv2.INTER_AREA); return im+(up(cv2.GaussianBlur(s4,(0,0),4))*.40+up(cv2.GaussianBlur(s4,(0,0),24))*.42)[...,None]*np.array([1.,.34,.07],f32)
def acerca(im,c,E,v): # desenfoque de movimiento del descenso: v = fracción de acercamiento por fotograma
    if v<.004: return im
    V=E-c[:3]; z=V@c[9:12]; x=c[13]+c[12]*(V@c[3:6])/z; y=c[14]-c[12]*(V@c[6:9])/z; o=0; n=7
    for j in range(n): k=1+v*.38*(j/(n-1)-.5); o=o+cv2.warpAffine(im.astype(np.float32),np.float32([[k,0,x*(1-k)],[0,k,y*(1-k)]]),(W,H),flags=1,borderMode=cv2.BORDER_REPLICATE)
    return o/n
def _bocanada():
    if 'h' not in _a:
        n=2048; r=np.random.default_rng(71); Y,X=np.mgrid[0:n,0:n].astype(np.float32); rk=np.fft.rfftfreq(n)[None]; ck=np.fft.fftfreq(n)[:,None]; kk=np.sqrt(rk**2+ck**2); kk[0,0]=1
        def fb(e): a=np.fft.irfft2(np.fft.rfft2(r.normal(0,1,(n,n)))*kk**-e*(kk>2.5/n),s=(n,n)); return ((a-a.mean())/a.std()).astype(np.float32)
        u,v=fb(2.4),fb(2.4); base=0 # volutas: esferas redondeadas a varias escalas, apenas torcidas
        for sem,(ex,am) in enumerate(((2.6,1.),(2.1,.50),(1.7,.24))): q=np.abs(fb(ex)); base=base+am*(1-np.minimum(q,2.2)/1.1)
        base=cv2.remap(base.astype(np.float32),X+u*13,Y+v*13,1,borderMode=cv2.BORDER_WRAP); base=(base-base.mean())/base.std(); _a['h']=np.clip(.5+base*.17,0,1).astype(np.float32)
    return _a['h']
def humo(im,a,x,y,glow): # a: 0..1 travesía. Bancos de humo a distintas distancias que pasan junto a la cámara; la brasa los enciende por dentro
    T=_bocanada(); h,w=H//2,W//2; X=XX[::2,::2]/2-x/2; Y=YY[::2,::2]/2-y/2; o=cv2.resize(im.astype(np.float32),(w,h),interpolation=cv2.INTER_AREA)*0; tr=np.ones((h,w),f32); r=np.sqrt(X*X+Y*Y); R=[]
    for j in range(7):
        s=(j+.5)/7; cen=.16+.66*s; e=(a-cen)/.27
        if abs(e)>=1: continue
        op=(1-e*e)**1.5; esc=1.55*math.exp(-1.15*(a-cen)/.27)*(.75+.09*j); de=cv2.remap(T,((X*esc+300*j*1.7+a*90)).astype(np.float32),((Y*esc+511*j*1.3+a*240)).astype(np.float32),1,borderMode=cv2.BORDER_WRAP); de2=cv2.remap(T,((X*esc-14*esc+300*j*1.7+a*90)).astype(np.float32),((Y*esc+20*esc+511*j*1.3+a*240)).astype(np.float32),1,borderMode=cv2.BORDER_WRAP)
        so=2+7*max(0,e); de=cv2.GaussianBlur(de,(0,0),so*.5); de2=cv2.GaussianBlur(de2,(0,0),so*.5); al=np.clip((de-.72+.80*op)/.75,0,1); al=al*al*(3-2*al)*min(1,op*1.35); R.append((e,al,np.clip(.55+(de-.5)*.8+(de-de2)*1.7,.15,1.2)))
    for e,al,lu in sorted(R,key=lambda q:-q[0]): # delante, lo que está a punto de pasar
        co=(np.array([.035,.045,.062],f32)+lu[...,None]*np.array([.120,.135,.160],f32))+(glow*(np.exp(-(r/62.)**1.3)*1.0+np.exp(-r/150.)*.34)*(.45+.7*lu))[...,None]*np.array([.95,.34,.075],f32); o=o+(tr*al)[...,None]*co; tr=tr*(1-al)
    ci=min(1.,1.25*math.exp(-((a-.565)/.085)**2)); de=cv2.remap(T,(X*1.1+77+a*90).astype(np.float32),(Y*1.1+901+a*240).astype(np.float32),1,borderMode=cv2.BORDER_WRAP); lu=np.clip(.42+(de-.5)*.7,.1,1.) # en el cambio de terreno el humo del fondo se cierra del todo
    co=np.array([.035,.045,.062],f32)+lu[...,None]*np.array([.120,.135,.160],f32)+(glow*(np.exp(-(r/62.)**1.3)*1.0+np.exp(-r/150.)*.34)*(.45+.7*lu))[...,None]*np.array([.95,.34,.075],f32); o=o+(tr*ci)[...,None]*co; tr=tr*(1-ci)
    return im*cv2.resize(tr,(W,H))[...,None]+cv2.resize(o.astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
