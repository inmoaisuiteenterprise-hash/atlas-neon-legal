# capas3.py: fotos y grabados con profundidad en dos capas. Las figuras se recortan y se mueven enteras (sin estirarse); lo que destapan es el fondo, completado con su propia trama.
import cv2,math,os,ctypes as ct,numpy as np
f32=np.float32; W,H=1920,1080; _c={}; _RJ=ct.CDLL('/tmp/m/mo/libreja.so'); _p=lambda a:a.ctypes.data_as(ct.c_void_p); MG=160; EP=.05
def nitida(d,h,w): # la profundidad sale a 512 px y con el contorno en rampa: se convierte en escalón
    n=max(1,round(w/1400)); a,b=w//n,h//n; d=cv2.GaussianBlur(cv2.resize(d.astype(f32),(a,b),interpolation=cv2.INTER_CUBIC),(0,0),1.5)
    r=max(3,int(a/512*2.6)); e=np.ones((2*r+1,2*r+1),np.uint8)
    for _ in range(2): mx,mn=cv2.dilate(d,e),cv2.erode(d,e); s=mx-mn>EP; d=np.where(s,np.where(d-mn>.36*(mx-mn),mx,mn),d).astype(f32)
    return cv2.medianBlur(d,5)
def fondo(a,q): # quita lo que sobresale de su entorno en horizontal y lo cubre en cada fila con la trama vecina, en espejo
    h,w=q.shape; m=.62*w; bg=q.copy(); an=int(w*.30)|1
    g=cv2.copyMakeBorder(q,0,0,an,an,cv2.BORDER_REFLECT); op=cv2.dilate(cv2.erode(g,np.ones((1,an),np.uint8)),np.ones((1,an),np.uint8))[:,an:-an]
    M=(q-op>EP).astype(np.uint8); M=cv2.dilate(M,np.ones((9,9),np.uint8)); n=a.shape[1]/w; A=a.copy(); hh,ww=a.shape[:2]; Mg=cv2.resize(M,(ww,hh),interpolation=0); x=np.arange(ww)
    for y in range(hh):
        f=Mg[y]
        if not f.any(): continue
        z=np.diff(np.r_[0,f,0].astype(np.int8)); I=np.where(z==1)[0]; F=np.where(z==-1)[0]
        lb=np.r_[0,F]; rb=np.r_[I,ww] # tramos de fondo visible: [lb[k],rb[k]) queda a la izquierda del hueco k
        for k_,(i,j) in enumerate(zip(I,F)):
            t=np.arange(i,j); ni,nd=i-lb[k_],rb[k_+1]-j
            if max(ni,nd)<8: k2=int(np.argmax(rb-lb)); l0,l1=lb[k2],rb[k2]; 
            if max(ni,nd)<8 and l1-l0<8: continue
            if max(ni,nd)<8: u=(t-i)%(2*(l1-l0)); A[y,i:j]=a[y,l0+np.minimum(u,2*(l1-l0)-1-u)]; continue
            u=t-i; v_=j-1-t; mi=u%(2*max(ni,1)); mi=np.minimum(mi,2*max(ni,1)-1-mi); md=v_%(2*max(nd,1)); md=np.minimum(md,2*max(nd,1)-1-md); iz=i-1-mi; de=j+md # espejo dentro del tramo vecino, ida y vuelta
            izq=(u<=v_) if min(ni,nd)>=min(160,(j-i)//2+1) else np.full(len(t),ni>nd); A[y,i:j]=a[y,np.where(izq,iz,de)]
    op=np.minimum(q,op); sin=np.where(M>0,op,q); sin=cv2.GaussianBlur(sin,(0,0),max(6,w*.012)); return A,sin
# retoques a mano: silueta exacta de una figura dentro de una ventana (en píxeles de la lámina) y costuras blancas del escaneo
_S=[(280,165),(372,158),(440,265),(492,228),(508,330),(522,385),(548,450),(582,560),(622,635),(648,640),(612,560),(606,400),(594,350),(636,300),(636,225),(700,130),(750,68),(822,88),(818,180),(735,282),(770,310),(790,390),(804,480),(806,618),(860,612),(965,660),(1008,760),(984,860),(905,920),(955,1000),(968,1100),(930,1200),(905,1290),(325,1290),(378,1200),(436,1080),(498,1000),(538,880),(470,845),(438,760),(396,650),(350,560),(366,480),(356,372),(280,295)]
SIL={'c047':((2080,900,2480,1330),[(2080+x/3,900+y/3) for x,y in _S])}
COS={'c041':[(1445,-53,0,1)],'c040':[(390,2,0,1),(1141,2,0,1),(1400,3,0,1)],'c044':[(331,39,0,1),(2768,39,0,1)]+[(x,39,0,.42) for x in (807,1081,1121,1341,1429,1508,1603)],'c042':[(290,26,.15,1),(1043,22,.3,1),(1392,20,.5,1),(1453,40,.5,1),(2726,26,0,1)],'c047':[(1293,6,0,.36),(1512,6,0,.36)],'c038':[(1083,-13,.4,1),(1244,-17,.4,1),(1340,-12,.2,1),(1509,-15,.2,1),(332,-15,0,1)],'c031':[(1103,-1,0,1),(1517,1,0,1)],'c020':[(675,-6,0,1)]} # x arriba, inclinación, tramo vertical
def retoca(a,q,nom):
    n=a.shape[1]/q.shape[1]
    if nom=='c025': # costura horizontal de la doble página
        a=a.copy(); ww=a.shape[1]
        for x in range(ww): c=int(round(1339+12*x/ww)); a[c-6:c+7,x]=a[c-20:c-7,x]
    if nom in COS:
        a=a.copy(); hh=a.shape[0]
        for x,m,u0,u1 in COS[nom]:
            for y in range(int(u0*hh),int(u1*hh)): c=int(round(x+m*y/hh)); a[y,c-6:c+7]=a[y,c-20:c-7]
    if nom in SIL:
        (x0,y0,x1,y1),p=SIL[nom]; m=np.zeros(q.shape,np.uint8); cv2.fillPoly(m,[np.int32(np.array(p)/n*8)],1,shift=3); an=int(q.shape[1]*.30)|1; g=cv2.copyMakeBorder(q,0,0,an,an,cv2.BORDER_REFLECT); op=cv2.dilate(cv2.erode(g,np.ones((1,an),np.uint8)),np.ones((1,an),np.uint8))[:,an:-an]; w=(slice(int(y0/n)-40,int(y1/n)),slice(int(x0/n)-60,int(x1/n)+60)); q=q.copy(); fi=float(np.median(q[w][m[w]>0])); q[w]=np.where(m[w]>0,fi,np.minimum(q[w],op[w]+.01))
    return a,q
class Cap(tuple): pass
def prepara(a,d,nom):
    if nom not in _c:
        if len(_c)>3: _c.pop(next(iter(_c)))
        h,w=a.shape[:2]; q=nitida(d,h,w); a,q=retoca(a,q,nom); B,qb=fondo(a,q); Q=np.ascontiguousarray(np.pad(q,MG,mode='reflect').astype(f32)); hh,ww=Q.shape; b=[np.zeros((hh,ww),np.uint8) for _ in range(3)]; _RJ.bordes(_p(Q),ww,hh,ct.c_float(.02),1,*map(_p,b)); _c[nom]=(a,Q,b,q.shape,B,np.clip(cv2.resize(qb,(w//3,h//3)),0,1))
    return _c[nom]
def _tope(x,a,b,s): # límite suave: se acerca al borde sin frenar en seco
    if b-a<1e-3: return (a+b)/2
    s=(s**-3+(4/(b-a))**3)**(-1/3) # el margen encoge con el hueco: antes saltaba al centro de golpe
    f=lambda u:u if u>s else s*math.exp(u/s-1)
    y=a+f(x-a); return b-f(b-y)
def encuadra(a,cx,cy,z,px,py,pz,d0,rol): # la cámara nunca enseña más allá del borde de la imagen
    h,w=a.shape[:2]; k=max(W/w,H/h)*z; c,s=abs(math.cos(rol)),abs(math.sin(rol)); hx,hy=W/2*c+H/2*s,H/2*c+W/2*s; Q=[-d0*.95,(1-d0)*.9]
    mx=lambda a,b:(a+b)/2+math.sqrt((a-b)**2/4+196) # máximo suave: el límite no cambia de lado de golpe cuando el desplazamiento cruza el cero
    mn=lambda a,b:-mx(-a,-b)
    def lim(k): e=[k*(1+pz*q) for q in Q]; return mn(*((-hx-px*W*q)/f for q,f in zip(Q,e))),mx(*((hx-px*W*q)/f for q,f in zip(Q,e))),mn(*((-hy-py*H*q)/f for q,f in zip(Q,e))),mx(*((hy-py*H*q)/f for q,f in zip(Q,e)))
    L,R,T,B=lim(k); m=max((R-L)/w,(B-T)/h)*1.012; g=m if m>1.05 else 1+.05*math.exp((m-1.05)/.05) if m>.8 else 1.
    k*=g; L,R,T,B=lim(k); return _tope(cx*w,-L,w-R,.02*w)/w,_tope(cy*h,-T,h-B,.02*h)/h,z*g
def vista(cap,nom,vieja,cx=.5,cy=.5,z=1.,px=0.,py=0.,pz=0.,d0=.4,rol=0.):
    a,d=cap; cx,cy,z=encuadra(a,cx,cy,z,px,py,pz,d0,rol); a,Q,b,(h,w),B,qb=prepara(a,d,nom); hh,ww=Q.shape; S=1; k=max(W/w,H/h)*z; P=np.array([cx*w,cy*h,k,pz,px*W,py*H,d0,math.cos(rol),math.sin(rol)],f32); U,V,Dp=(np.empty((H,W),f32) for _ in range(3)); _RJ.pinta(_p(Q),ww,hh,MG,*map(_p,b),_p(P),W,H,_p(U),_p(V),_p(Dp),1)
    o=vieja((B,qb),cx,cy,z,px,py,pz,d0,rol); hue=(Dp<-1e8); fd=cv2.resize(o.d,(W,H)); n=a.shape[1]/w
    alfa=cv2.GaussianBlur((~hue).astype(f32),(0,0),1.0); alfa=np.clip(alfa*2-1,0,1) # el recorte pierde un píxel: sin halo del fondo viejo
    U[hue]=0; V[hue]=0; im=cv2.remap(a,(U+.5)*n-.5,(V+.5)*n-.5,cv2.INTER_CUBIC if k/n>.9 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT).astype(f32)/255
    o.im=o.im+(im-o.im)*alfa[...,None]; s=(o.d.shape[1],o.d.shape[0]); hs=cv2.resize(hue.astype(np.uint8),s,interpolation=0)>0; q=lambda x,y,i=0:np.where(hs,y,cv2.resize(x,s,interpolation=i)).astype(f32); o.d=cv2.GaussianBlur(q(Dp,o.d),(0,0),1.); o.u=q(U/w,o.u); o.v=q(V/h,o.v); return o
