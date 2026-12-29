# capa.py: cámara con profundidad sobre grabados y fotos, atmósfera (bruma, lluvia, nieve, brasas), luz que se mueve, etalonaje y letra
import cv2,numpy as np,math,os
from functools import lru_cache
W,H=1920,1080; D='/tmp/m/'; f32=np.float32; cv2.setNumThreads(1)
sm=lambda a,b,x:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1)); mz=lambda a,b,k:a+(b-a)*k
def ease(k): k=min(1,max(0,k)); return k*k*k*(k*(6*k-15)+10)
def suave(k,e=.18): # avance casi constante; entra y sale del plano en movimiento (entre .8 y 1.1 de la velocidad media), sin parones
    k=min(1,max(0,k)); return .8*k+.2*(k*k*(3-2*k))
YY,XX=np.mgrid[0:H,0:W].astype(f32); hY,hX=np.mgrid[0:H//4,0:W//4].astype(f32)*4+1.5
up=lambda a:cv2.resize(a,(W,H),interpolation=cv2.INTER_LINEAR)
@lru_cache(8)
def ruido(n=1024,cel=8,sem=1,octs=5): # nube tileable, media .5
    r=np.random.default_rng(sem); fx=np.fft.fftfreq(n)*n; k=np.hypot(*np.meshgrid(fx,fx)); k[0,0]=1; s=np.where((k>=cel*.6)&(k<cel*2**octs),k**-1.75,0.); z=np.real(np.fft.ifft2(np.fft.fft2(r.normal(0,1,(n,n)))*s)); return np.clip(.5+z/z.std()*.21,0,1).astype(f32)
def nube(ox,oy,esc,sem=1,cel=4): # campo 1/4 de resolución que se desplaza (ox,oy en px de pantalla)
    n=ruido(1024,cel,sem); return cv2.remap(n,np.mod((hX+ox)/esc,1024).astype(f32),np.mod((hY+oy)/esc,1024).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def uso(t,n): open('/tmp/m/usos/u%d.txt'%os.getpid(),'a').write('%s %s\n'%(t,n)) # qué material sale de verdad, para créditos
def describa(a): # quita la trama de imprenta de las fotos de 1909 sin perder los bordes
    s=max(1.2,a.shape[1]/1900*1.5); b=cv2.GaussianBlur(a,(0,0),s).astype(f32); g=cv2.GaussianBlur(b,(0,0),s*2.2); b=np.clip(b+(b-g)*.55,0,255)
    # rejilla de baja frecuencia (choque entre trama y escaneo): filtro guiado, sobre todo en cielos y zonas claras lisas
    e=.5; q=cv2.resize(b,None,fx=e,fy=e,interpolation=cv2.INTER_AREA)/255; I=q.mean(2); r=int(a.shape[1]/3840*30)*2+1; bx=lambda x:cv2.blur(x,(r,r)); m=bx(I); v=bx(I*I)-m*m; k=v/(v+.055**2); k=bx(k); c=bx(m*(1-v/(v+.055**2))); l=k*I+c
    w=np.clip((cv2.GaussianBlur(I,(0,0),r/3)-.42)/.25,0,1)*.9+.1; w=w*np.clip(1.25-v/.012,0,1); d=cv2.GaussianBlur(w*(l-I),(0,0),.8); return np.clip(b+255*cv2.resize(d,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_LINEAR)[...,None],0,255).astype(np.uint8)
def lisa(a): # cielo y mar quemados: se quita del todo la rejilla de imprenta; y se aclara una mancha negra de la copia en la colina
    I=a.astype(f32).mean(2)/255; e=.25; q=cv2.resize(I,None,fx=e,fy=e,interpolation=cv2.INTER_AREA); M=np.clip((cv2.GaussianBlur(q,(0,0),7)-.80)/.06,0,1); M=np.minimum(M,np.clip((q-.70)/.08,0,1)); b=lambda x,s_:cv2.GaussianBlur(x,(0,0),s_); L=b(q*M,16)/(b(M,16)+1e-3); up_=lambda x:cv2.resize(x,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_LINEAR); M=up_(b(M,1.5)); I2=I*(1-M)+up_(L)*M
    h,w=I.shape; X,Y=np.meshgrid(np.arange(w)/w,np.arange(h)/h)
    z=np.clip((.40-X)/.02,0,1)*np.clip((Y-.465)/.01,0,1)*np.clip((.66-Y)/.03,0,1); z=cv2.resize(z.astype(f32),(q.shape[1],q.shape[0]),interpolation=cv2.INTER_AREA); q3=cv2.morphologyEx(q,cv2.MORPH_CLOSE,np.ones((13,13),np.uint8)); q3=b(cv2.erode(q3,np.ones((5,5))),2); M3=z*np.clip((q3-.66)/.06,0,1); M3=np.minimum(M3,np.clip((q-.50)/.08,0,1)); L3=b(q*M3,14)/(b(M3,14)+1e-3); M3=up_(b(M3,1.2)); I2=I2*(1-M3*.92)+up_(L3)*M3*.92 # la misma rejilla en el agua de la izquierda
    m=(np.clip((X-.40)/.03,0,1)*np.clip((.575-X)/.05,0,1)*np.clip((Y-.27)/.03,0,1)*np.clip((.47-Y)/.05,0,1)*np.clip((.45-I2)/.15,0,1)).astype(f32); I2=I2+m*(.035+.55*np.maximum(I2-.18,0)); return np.clip(np.repeat(I2[...,None]*255,3,2),0,255).astype(np.uint8)
import dosplanos
MOTAS={'f014':[(664,340,20),(690,340,20),(716,338,14),(577,333,14),(1206,124,8)],'f043':[(618,635,11),(828,716,7),(1025,590,8),(1250,600,18),(680,825,7),(652,893,8),(1168,186,7),(490,621,10)]} # motas del impreso, en base 1400 de ancho
def limpia(a,nom):
    m=np.zeros(a.shape[:2],np.uint8); e=a.shape[1]/1400
    for x,y,r in MOTAS[nom]: cv2.circle(m,(int(x*e),int(y*e)),int(r*e),255,-1)
    b=np.ascontiguousarray(a).copy(); d=int((46 if nom!='f014' else -92)*e); q=np.roll(b,d,1); 
    if nom=='f014': f=.125; lo=lambda x:cv2.resize(x,None,fx=f,fy=f,interpolation=cv2.INTER_AREA); al=lambda x:cv2.resize(x,(b.shape[1],b.shape[0]),interpolation=cv2.INTER_CUBIC).astype(f32); m2=(lo(cv2.dilate(m,np.ones((9,9),np.uint8)))>0).astype(np.uint8)*255; base=al(cv2.GaussianBlur(cv2.inpaint(lo(b),m2,7,cv2.INPAINT_TELEA),(0,0),4)); q=np.clip(q-al(cv2.GaussianBlur(lo(q),(0,0),4))+base,0,255)
    g=cv2.GaussianBlur(m,(0,0),2.5*e).astype(f32)[...,None]/255; g=np.clip(g*1.6,0,1); return (b*(1-g)+q*g).astype(np.uint8) # parche con el agua de al lado, misma trama
def donde(o,U,V): # punto de la foto → píxel de pantalla
    e=np.hypot(o.u-U,o.v-V); j,i=np.unravel_index(int(e.argmin()),e.shape); j=min(max(j,1),e.shape[0]-2); i=min(max(i,1),e.shape[1]-2); J=np.array([[o.u[j,i+1]-o.u[j,i-1],o.u[j+1,i]-o.u[j-1,i]],[o.v[j,i+1]-o.v[j,i-1],o.v[j+1,i]-o.v[j-1,i]]])/8.; q=np.linalg.solve(J,[U-o.u[j,i],V-o.v[j,i]]); return i*4+1.5+q[0],j*4+1.5+q[1]
SUAV={'f042':75,'f043':45,'f055':60,'f045':60} # bosques: la profundidad de cada rama deformaba el fondo; se usa la del conjunto
FILO={'f002':(.020,.010),'f039':(.013,0),'f043':(.017,0),'f045':(.012,0),'f046':(.011,0),'f047':(.012,0),'f056':(.011,0)} # filo impreso de la foto: fracción que se quita a la derecha y abajo
TOPE=2.6
def blanda(d,tope=TOPE): # fotos: un salto brusco de profundidad estira la imagen al mover la cámara; se suaviza hasta que la pendiente quede por debajo del tope, y si no basta se aplana
    h,w=d.shape; g=lambda q:float(np.percentile(np.hypot(cv2.Sobel(q,5,1,0)/8,cv2.Sobel(q,5,0,1)/8)[::4,::4],99.7))*w; s=w/170; k=1.; b=d
    for _ in range(5):
        if g(b)<=tope: return b
        b=cv2.resize(cv2.GaussianBlur(cv2.resize(d,(w//4,h//4),interpolation=cv2.INTER_AREA),(0,0),s/4,borderType=cv2.BORDER_REPLICATE),(w,h),interpolation=cv2.INTER_CUBIC); s*=1.45
    k=min(1.,tope/max(g(b),1e-6)); return .4+(b-.4)*k
@lru_cache(12)
def carga(nom,recorte=None,suav=3.): # nom: 'g017' o 'f039' o ruta. → (rgb u8, prof f32 mismo encuadre a 1/3)
    uso('foto',nom); ru=nom if '/' in nom else D+('gc/%s.jpg'%nom[1:] if nom[0]=='c' else 'fo/%s.jpg'%nom); a=cv2.imread(ru)[...,::-1]; a=limpia(a,nom) if nom in MOTAS else a; a=describa(a) if nom[0]=='f' else a; a=lisa(a) if nom=='f014' else a; pr=nom.rsplit('.',1)[0]+'_z.npy' if '/' in nom else D+'pr/%s.npy'%nom
    d=np.load(pr) if os.path.exists(pr) else np.full((64,64),.5,f32)
    if nom in FILO and not recorte: recorte=(0,0,1-FILO[nom][0],1-FILO[nom][1]); fil=True
    else: fil=False
    if recorte: h,w=a.shape[:2]; x0,y0,x1,y1=recorte; q=(int(x0*w),int(y0*h),int(x1*w),int(y1*h)); dh,dw=d.shape; d=d[int(y0*dh):max(int(y0*dh)+4,int(y1*dh)),int(x0*dw):max(int(x0*dw)+4,int(x1*dw))]; a=a[q[1]:q[3],q[0]:q[2]]
    h,w=a.shape[:2]; suav=SUAV.get(nom,suav); d=cv2.resize(d,(w//3,h//3),interpolation=cv2.INTER_CUBIC); d=cv2.GaussianBlur(d,(0,0),suav*w/3840+.6); d=blanda(d) if nom[0]=='f' or '/dun/fo' in nom else d; r=dosplanos.Cap((np.ascontiguousarray(a),np.clip(d,0,1).astype(f32))); r.nom=None if recorte and not fil else nom; r.dos=not recorte and (nom[0]=='c' or 'perros/' in nom); return r
class V: pass
def vista(cap,cx=.5,cy=.5,z=1.,px=0.,py=0.,pz=0.,d0=.4,rol=0.): # grabados: figuras recortadas y fondo completado; fotos: relieve continuo. Nunca se ve más allá del borde
    if getattr(cap,'dos',False): return dosplanos.vista(cap,cap.nom,_vista,cx,cy,z,px,py,pz,d0,rol)
    cx,cy,z=dosplanos.encuadra(cap[0],cx,cy,z,px,py,pz,d0,rol); return _vista(cap,cx,cy,z,px,py,pz,d0,rol)
def _vista(cap,cx=.5,cy=.5,z=1.,px=0.,py=0.,pz=0.,d0=.4,rol=0.): 
    """cx,cy centro (0..1); z=1 llena el ancho o el alto; px,py desplazamiento lateral de cámara (fracción de pantalla por unidad de profundidad); pz avance"""
    a,d=cap; h,w=a.shape[:2]; k=max(W/w,H/h)*z; X=(hX-W/2); Y=(hY-H/2)
    if rol: c,s=math.cos(rol),math.sin(rol); X,Y=X*c-Y*s,X*s+Y*c
    dd=np.full(hX.shape,d0,f32)
    for i in range(5):
        q=dd-d0; e=k*(1+pz*q); U=cx*w+(X-px*W*q)/e; Vv=cy*h+(Y-py*W*q)/e; dn=cv2.remap(d,(U/3).astype(f32),(Vv/3).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); dd=dd*.35+dn*.65
    o=V(); o.im=cv2.remap(a,up(U.astype(f32)),up(Vv.astype(f32)),cv2.INTER_CUBIC if k>.9 else cv2.INTER_AREA if False else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT).astype(f32)/255; o.d=dd; o.u=U/w; o.v=Vv/h; return o
def gris(im): return im@np.array([.3,.59,.11],f32)
def duo(im,neg=(.030,.045,.062),pos=(.93,.86,.74),gam=1.25,lo=.10,hi=.88): # grabado: tinta azul noche sobre papel tibio
    g=np.clip((gris(im)-lo)/(hi-lo),0,1)**gam; return np.array(neg,f32)+(np.array(pos,f32)-np.array(neg,f32))*g[...,None]
def grada(im,sat=.55,con=1.12,exp=.85,som=(.015,.03,.045),tin=(1.03,1.,.94)):
    g=gris(im)[...,None]; x=(g+(im-g)*sat)*exp; x=.5+(x-.5)*con-.03; q=.045; x=np.where(x>.4,x,q*np.log1p(np.exp(np.clip(x/q,-30,30)))); return x*np.array(tin,f32)+np.array(som,f32)*(1-np.clip(g,0,1))
def luz(o,lx,ly,r,amb=.25,fz=1.1,col=(1.08,.98,.84),prof=0.,dl=.5,asp=1.): # foco: centro en 0..1 de pantalla; prof>0: ilumina solo planos cercanos a dl
    dx=(hX/W-lx)*1.78; dy=(hY/H-ly)*asp; q=np.exp(-(dx*dx+dy*dy)/(r*r)); 
    if prof>0: q=q*np.exp(-((o.d-dl)/prof)**2)
    return up((amb+fz*q).astype(f32))[...,None]*(np.array(col,f32)*.5+np.array([.92,.98,1.08],f32)*.5)
def bruma(im,o,t,fz=.7,col=(.60,.65,.68),vel=(38,-5),esc=2.6,lejos=.55,sem=3,um=(.30,.86),dmin=0.): # niebla que pasa entre los planos: más densa al fondo
    n=.78*nube(t*vel[0],t*vel[1],esc*1.9,sem)+.22*nube(t*vel[0]*1.6+400,t*vel[1]*1.6,esc*.9,sem+1); a=sm(um[0],um[1],n)*sm(lejos+.35,lejos-.35,o.d)*fz+sm(lejos,0,o.d)*fz*.22; a=up(np.clip(a,0,.97).astype(f32))[...,None]; return im*(1-a)+np.array(col,f32)*a
@lru_cache(16)
def _gotas(sem,n,largo,ang,gr): # azulejo de lluvia
    r=np.random.default_rng(sem); a=np.zeros((1400,2200),np.uint8)
    for _ in range(n): x,y,l=r.uniform(0,2200),r.uniform(0,1400),largo*r.uniform(.6,1.3); v=int(r.uniform(60,210)); [cv2.line(a,(int((x+ex)*8),int((y+ey)*8)),(int((x+ex+math.sin(ang)*l)*8),int((y+ey+math.cos(ang)*l)*8)),v,gr,cv2.LINE_AA,3) for ex in(0,-2200) for ey in(0,-1400)]
    return cv2.GaussianBlur(a,(0,0),.6+gr*.35)
def lluvia(im,t,fz=.35,ang=.22,luzc=(.75,.82,.9)):
    s=0
    for i,(n,l,v,g) in enumerate(((1500,34,1500,1),(500,70,2300,1),(110,150,3300,2))): b=_gotas(i+1,n,l,ang,g); q=np.roll(b,(int(t*v)%1400,int(t*v*math.tan(ang))%2200),(0,1))[:H,:W]; s=s+q.astype(f32)*(.5+.25*i)
    return im+np.clip(s/255,0,1)[...,None]*fz*np.array(luzc,f32)*(.35+.65*np.clip(cv2.resize(cv2.blur(cv2.resize(im,(240,135)),(9,9)),(W,H))*1.6,0,1))
def chispas(im,t,n=70,ori=(.5,1.05),abre=.5,sem=5,col=(1.,.55,.18),fz=1.,viento=.05,alto=1.2):
    r=np.random.default_rng(sem); c=np.zeros((H//2,W//2),np.uint8); p=r.uniform(0,1,(n,6))
    for a in p:
        vid=1.6+2.6*a[0]; k=((t+a[1]*vid)%vid)/vid; x=(ori[0]+(a[2]-.5)*abre*(.3+k)+viento*k+.018*math.sin(t*3*a[3]+a[4]*9))*W/2; y=(ori[1]-alto*k*(.5+.6*a[5]))*H/2; cv2.circle(c,(int(x*8),int(y*8)),int((.5+1.3*a[3])*8*(1-k*.5)),int(255*math.sin(math.pi*min(1,k*1.05))**.7*(.6+.4*math.sin(t*17+a[4]*30))),-1,cv2.LINE_AA,3)
    g=c.astype(f32)/255; g=g+.8*cv2.GaussianBlur(g,(0,0),4)*3; return im+cv2.resize(g,(W,H))[...,None]*np.array(col,f32)*fz
def nieve(im,t,n=420,sem=8,fz=.7,viento=120): # aguanieve: cada copo deja el trazo corto de su propia velocidad; lo cercano, más grande y más tenue
    r=np.random.default_rng(sem); c=np.zeros((H,W),np.uint8); lej=np.zeros((H,W),np.uint8); p=r.uniform(0,1,(n,5))
    for a in p:
        z=.3+a[0]**2*1.9; vx=viento*z+26*z*math.cos(t*1.1+a[3]*7); vy=(170+110*a[4])*z; x=(a[1]*2100+t*viento*z+24*z*math.sin(t*1.1+a[3]*7))%2100-90; y=(a[2]*1240+t*(170+110*a[4])*z)%1240-80; e=1/45
        q=c if z>1.1 else lej; cv2.line(q,(int(x*8),int(y*8)),(int((x-vx*e)*8),int((y-vy*e)*8)),int((95 if z>1.1 else 150)+60*a[4]),2 if z>1.1 else 1,cv2.LINE_AA,3)
    return im+((cv2.GaussianBlur(c,(0,0),1.9).astype(f32)+cv2.GaussianBlur(lej,(0,0),.8))/255)[...,None]*fz*np.array([.85,.9,.95],f32)
_rv=(((XX/W-.5)*1.15)**2+((YY/H-.5)*1.05)**2)*2.1; _vi=(1-.55*(_rv/(1+_rv**5)**.2)**1.3).astype(f32)[...,None]
def fin(im,vin=1.): return np.clip(im*(1-vin+vin*_vi),0,1)
def u8(im): return (np.clip(im,0,1)*255+_tr).astype(np.uint8)
_tr=np.random.default_rng(1).uniform(0,.999,(H,W,1)).astype(f32) # tramado fijo: evita bandas, no se mueve
def halo(im,um=.62,s=18,fz=.5):
    q=cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA); q=cv2.GaussianBlur(np.clip(q-um,0,None),(0,0),s/4); return im+cv2.resize(q,(W,H))*fz
_ms={}
import ctypes as _ct
_RJ=_ct.CDLL('/tmp/m/mo/libreja.so'); _p=lambda a:a.ctypes.data_as(_ct.c_void_p); _MG=140
def _aces(x,gam): return np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)**(1/gam)
def _fondo(im,Dp,hue,S): # lo que se destapa al mover la cámara: se continúa el fondo de alrededor, sin tomar nada del objeto que lo tapaba
    if not hue.any(): return im,Dp
    h,w=H,W; bu=lambda a,i=cv2.INTER_AREA: cv2.resize(a,(w,h),interpolation=i); v=(~hue).astype(np.float32); vv=bu(v); I=bu(np.clip(im,0,1.2)*v[...,None])/np.maximum(vv,1e-3)[...,None]; dd=bu(np.where(hue,0,Dp).astype(np.float32))/np.maximum(vv,1e-3); ok=vv>.6
    ok=cv2.erode(ok.astype(np.uint8),np.ones((3,3),np.uint8))>0; e=np.ones((49,49),np.uint8); mn=cv2.erode(np.where(ok,dd,9).astype(np.float32),e); mx=cv2.dilate(np.where(ok,dd,-9).astype(np.float32),e); pe=(ok&((dd<mn+.22*(mx-mn))|(mx-mn<.02))).astype(np.float32)
    A=np.concatenate([I,dd[...,None]],-1).astype(np.float32)*pe[...,None]; P_=[(A,pe)]
    while min(P_[-1][1].shape)>12: a,q=P_[-1]; P_.append((cv2.pyrDown(a),cv2.pyrDown(q)))
    a,q=P_[-1]; r=a/np.maximum(q,1e-4)[...,None]
    for a,q in P_[-2::-1]: r=cv2.pyrUp(r,dstsize=(q.shape[1],q.shape[0])); c=np.clip(q*1.6,0,1)[...,None]; r=r*(1-c)+a/np.maximum(q,1e-4)[...,None]*c
    R=cv2.resize(r,(w*S,h*S),interpolation=cv2.INTER_LINEAR); im=np.ascontiguousarray(im.astype(np.float32)).copy(); im[hue]=R[...,:3][hue]; B_=cv2.resize(cv2.GaussianBlur(cv2.resize(im,(w//2,h//2),interpolation=cv2.INTER_AREA),(0,0),2.),(w*S,h*S),interpolation=cv2.INTER_LINEAR); hf=np.ascontiguousarray(np.clip(im-B_,-.09,.05).astype(np.float32)); hu8=np.ascontiguousarray(hue.astype(np.uint8)); _RJ.grano(_p(hu8),_p(np.ascontiguousarray(Dp)),_p(hf),w*S,h*S,_p(im)); Dp=Dp.copy(); Dp[hue]=R[...,3][hue]; return im,Dp
HIERBA=('armazon','cruz','rama','poste','remo','brasa','corte') # escenas con hierba: profundidad suavizada, para que las hojas finas no se rompan al moverse la cámara
def mesa3(nom,pesos,cx=.5,cy=.5,z=1.06,px=0.,py=0.,pz=0.,d0=None,rol=0.,exp=1.,gam=2.1,img=None):
    """imagen de Cycles por luces: pesos {luz:fuerza}; la cámara se mueve con profundidad exacta: lo cercano tapa a lo lejano (reja.c)"""
    import velita
    px*=.72; py*=.72
    if nom not in _ms or (img is None and not _ms[nom][0]):
        if len(_ms)>1: _ms.clear()
        import glob; Z=np.load(f'{D}m3/{nom}_z.npy').astype(f32); L={} if img is not None else {os.path.basename(f)[len(nom)+1:-4]:np.load(f).astype(f32) for f in glob.glob(f'{D}m3/{nom}_*.npy') if not f.endswith('_z.npy')}; L=velita.quita(nom,L); h,w=next(iter(L.values())).shape[:2] if L else Z.shape
        assert img is not None or Z.shape==(h,w),(nom,'falta la profundidad exacta',Z.shape)
        q=1/Z; q=(q-q.min())/(q.max()-q.min()+1e-9); q=cv2.GaussianBlur(q,(0,0),26*w/2160) if nom.startswith(HIERBA) else q; med=float(np.median(q)); q=np.ascontiguousarray(np.pad(q,_MG,mode='reflect').astype(f32)); hh,ww=q.shape; b=[np.zeros((hh,ww),np.uint8) for _ in range(3)]; _RJ.bordes(_p(q),ww,hh,_ct.c_float(.004),2,*map(_p,b)); _ms[nom]=(L,q,b,med)
    L,q,b,med=_ms[nom]; hh,ww=q.shape; h,w=hh-2*_MG,ww-2*_MG; a=img if img is not None else _aces(np.clip(sum(L[k]*f32(v) for k,v in pesos.items() if v)*exp,0,None),gam).astype(f32); d0=med if d0 is None else d0
    S=2; WW,HH=W*S,H*S; k=max(W/w,H/h)*z; P=np.array([cx*w,cy*h,k*S,pz,px*WW,py*HH,d0,math.cos(rol),math.sin(rol)],f32); U,V_,Dp=(np.empty((HH,WW),f32) for _ in range(3)); _RJ.pinta(_p(q),ww,hh,_MG,*map(_p,b),_p(P),WW,HH,_p(U),_p(V_),_p(Dp),1); hue=Dp<-1e8; U[hue]=0; V_[hue]=0
    im=cv2.remap(a,U,V_,cv2.INTER_CUBIC if k*S>.9 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); im,Dp=_fondo(im,Dp,hue,S); g=max(1.5,min(5.,k*S*1.15)); m=(cv2.morphologyEx(Dp,cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8))>.0028).astype(np.uint8); m=cv2.dilate(m,np.ones((5,5),np.uint8)) # contornos: se suaviza el escalón del píxel
    yy,xx=np.nonzero(m); 
    if len(yy): sua=cv2.GaussianBlur(im,(0,0),g); mm=np.clip(cv2.GaussianBlur(m.astype(f32),(0,0),g*.8)*1.5,0,1)[...,None]; im=im*(1-mm)+sua*mm
    im=cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA); im=np.clip(im,0,1)
    if nom in velita.BASE: im=velita.pon(nom,im,q,_MG,P/np.array([1,1,S,1,S,S,1,1,1],f32),w,h,lambda x:_aces(np.clip(x*exp,0,None),gam))
    o=V(); o.P=P/np.array([1,1,S,1,S,S,1,1,1],f32); o.q=q; o.mg=_MG; o.im=im.astype(f32); o.d=cv2.resize(Dp,(hX.shape[1],hX.shape[0]),interpolation=cv2.INTER_AREA); o.u=cv2.resize(U,(hX.shape[1],hX.shape[0]),interpolation=cv2.INTER_AREA)/w; o.v=cv2.resize(V_,(hX.shape[1],hX.shape[0]),interpolation=cv2.INTER_AREA)/h; return o

def grabado(o,frio=(.56,.70,.86),cal=(1.0,.86,.66),osc=(.022,.034,.048),gam=1.15): # grabado iluminado: cielo y lejanía fríos, primer término cálido
    g=gris(o.im); g=np.clip((g-.10)/.80,0,1)**gam; d=up(sm(.15,.75,o.d).astype(f32))[...,None]; p=np.array(frio,f32)*(1-d)*.80+np.array(cal,f32)*d*.92; return np.array(osc,f32)+(p-np.array(osc,f32))*g[...,None]
