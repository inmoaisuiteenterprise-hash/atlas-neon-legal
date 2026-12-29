from cap08 import *
from cap08 import _c
import cap11
P={}
def plano(f): P[f.__name__]=f; return f
@plano
def H13a(t,D): # el General Grant; la casa de Musgrave recupera techo, humo y luz
    if t<3.9: k=suave(t/3.9,.1); o=gr('f056',[(0,.42,.45,1.08,.09,0,0),(1,.55,.52,1.32,-.09,0,.3)],k); im=noche(foto(o,.5,1.2,1.),(.72,.86,1.02),.80,1.25); return fin(lluvia(bruma(im,o,t,.5,(.36,.42,.48)),t,.30,.35),.95)
    if t<7.0: k=suave((t-3.9)/3.1,.1); im,o=F('f054',[(0,.62,.50,1.45,-.08,0,.2),(1,.50,.48,1.12,.08,0,0)],k,.5,1.2,.80); a=sm(6.4,7.0,t); b=gr('c017',[(0,.44,.52,1.15,-.045,0,0),(1,.42,.50,1.6,.045,0,.10)],0.); return fin(im*(1-a)+grabado(b,(.42,.52,.62),(1.,.84,.6))*.8*a,.9)
    k=suave((t-7.)/(D-7.),.1); o=gr('c017',[(0,.44,.52,1.15,-.045,0,0),(1,.42,.50,1.6,.045,0,.10)],k); e=sm(7.6,9.4,t); im=grabado(o,(.42,.52,.62),(1.,.84,.6))*luz(o,.5,.5,.6,.45,.6); xd=(.44-mz(.44,.42,k))*mz(1.15,1.6,k); im=im+(np.exp(-(((o_u(o)-.445)/.035)**2+((o_v(o)-.66)/.06)**2))*e*fuerza(t))[...,None]*np.array([1.1,.55,.16],f32)*.8; return fin(im,.9)
def o_u(o): return up(o.u.astype(f32))
def o_v(o): return up(o.v.astype(f32))
@plano
def H13b(t,D): # el bulldog sale del diario y se junta con el nuevo relato
    if 'g' not in _c: b=cv2.imread(D_+'tex/bulldog.jpg'); _c['g']=(ME.foto(cv2.imread(D_+'tex/pag043.jpg'),2400,mar=320,relieve=.6),ME.foto(b,2000,borde=0,mar=300,relieve=.5))
    if t<2.9: k=suave(t/2.9,.1); return lee('043',[(0,.40,.06,1300,44,-14),(1,.52,.05,1050,32,2)],k,t,[(mz(.2,.6,k),-.06,280,700,2.)],am=.25)
    m,cj=_c['g'][1]; q=ruta([(0,1750,1050,math.log(1500),40,16),(1,900,860,math.log(1650),26,-3)]); k=suave((t-2.9)/(D-2.9),.12); return fin(ME.pinta(m,q(k),q(min(1,k+.01)),[(mz(2000,900,k),450,460,1250,1.75)],ambiente=.5,coc_=24),.8)
def duela(car,L_,amb=.12): # tabla con relieve: car = lista de 5 opacidades; devuelve función de encuadre
    if 'd' not in _c:
        r=lambda n,f=1:cv2.imread(D_+'tex/'+n,f); t_=r('tabla.jpg').astype(f32)[...,::-1]/255; _c['d']=(t_,np.load(D_+'tex/tabla_h.npy').astype(f32),[r(f'carbon{i}.png',0).astype(f32)/255 for i in range(5)])
    return _c['d']
def tabla(t,cx,cy,z,rol,car,lx,ly,lz,amb=.10,f=2.2,luzc=(1.12,.92,.68)):
    A,h,C=duela(0,0); m=np.zeros(A.shape[:2],f32)
    M=cv2.getRotationMatrix2D((cx,cy),math.degrees(rol),z); M[:,2]+=(W/2-cx,H/2-cy); w=lambda x,b=cv2.BORDER_REFLECT:cv2.warpAffine(x,M,(W,H),flags=cv2.INTER_LINEAR if z>.7 else cv2.INTER_AREA,borderMode=b); a=w(A); hh=w(h); m=sum(w(C[i],cv2.BORDER_CONSTANT)*car[i] for i in range(5) if car[i]>0) if any(car) else np.zeros((H,W),f32); m=np.asarray(m,f32); V_=(YY-H/2)/z+cy; cur=np.clip((V_-550)/620,-1,1); a=np.clip(a*1.25,0,1)*(1-.95*np.clip(m*1.15,0,1)*np.clip(.86+.14*hh,.5,1))[...,None]; return textura(a.astype(f32),(hh*2.4*z-cur*cur*150*z).astype(f32),lx,ly,lz,luzc,amb,.06,.8,f)
@plano
def H13c(t,D): # una duela en la arena; una ola la gira
    im=cap11.playa(t+20,2650,mz(760,700,t/D),mz(.92,1.02,t/D),mz(.05,.01,t/D),0.,mz(1150,430,ease((t-2.4)/1.5))+mz(0,700,ease((t-4.1)/1.7)),lz=(.25,-.45),moj=(430,1-.12*sm(5,8,t)) if t>=4. else None); g=ease((t-3.3)/1.6); A,h,C=duela(0,0); an=mz(-.42,-.13,g); ve=max(.10,abs(math.cos(math.pi*g))); e=.36*mz(1.,1.10,t/D); x=W*.50-20*g; y=H*.47+20*math.sin(g*3.1); cara=g>.5
    a=A*(1-.88*sum(C)[...,None]) if cara else A[:,::-1]*.82; hh,ww=a.shape[:2]; M=np.float32([[e*math.cos(an),-e*ve*math.sin(an),0],[e*math.sin(an),e*ve*math.cos(an),0]]); M[:,2]=np.float32([x,y])-M[:,:2]@np.float32([ww/2,hh/2])
    if 'fo' not in _c: Y,X=np.mgrid[0:hh,0:ww].astype(f32); u=X/ww*2-1; b=hh/2*(1-.17*u*u); _c['fo']=(sm(b+3,b-3,np.abs(Y-hh/2))*sm(0,6,X)*sm(ww,ww-6,X)).astype(f32)
    m=cv2.warpAffine(_c['fo'],M,(W,H),flags=cv2.INTER_AREA); T_=cv2.warpAffine(a.astype(f32),M,(W,H),flags=cv2.INTER_AREA); so=cv2.GaussianBlur(np.roll(m,(24,16),(0,1)),(0,0),16); V_=((YY-y)*math.cos(an)-(XX-x)*math.sin(an))/(hh*e*ve/2); sh=.62+.42*np.sqrt(np.clip(1-(V_*.92)**2,0,1))-.20*V_; mj=sm(2.6,4.2,t); im=grada(im,.8,1.18,1.0)*(1-.62*so*(1-m))[...,None]; im=im*(1-m[...,None])+T_*mz(1.25,.95,mj)*sh[...,None]*m[...,None]+(m*mj*np.clip(sh-.93,0,1)*1.1)[...,None]; return rec(fin(im,.95),t)
@plano
def H13d(t,D): # el carbón se lee dato a dato, siguiendo la veta
    T_=[0.05,1.15,3.25,4.35,7.0]; car=[sm(a,a+.35,t)*(.72+.28*math.exp(-max(0,t-a-1.2)*1.2)) for a in T_]; q=ruta([(0,720,300,1.02,-.035),(.12,760,300,1.05,-.03),(.26,2350,320,.92,.01),(.36,620,640,1.12,.02),(.48,1900,600,.92,-.01),(.70,1960,600,.96,-.01),(.80,2050,900,.94,.012),(1,2000,880,.99,.0)]); c=q(t/D); foc=ruta([(0,700),(.12,740),(.26,2350),(.36,560),(.48,1900),(.70,1950),(.80,2050),(1,2100)])(t/D)[0]; lx=(foc-420-c[0])*c[2]+W/2; return rec(fin(tabla(t,c[0],c[1],c[2],c[3],car,lx,-190,330,.26,3.6),1.),t)
@plano
def H13e(t,D): # la misma noche: las dos fechas se superponen al trasluz
    if 'pg' not in _c: a=cv2.imread(D_+'tex/pag190.jpg'); s=2.4*2000/a.shape[1]; h_=int(560); a=a[:int(a.shape[0]*.42)]; _c['pg']=(cv2.resize(a,None,fx=4200/a.shape[1],fy=4200/a.shape[1],interpolation=cv2.INTER_CUBIC).astype(f32)[...,::-1]/255)
    if t<2.3: k=suave(t/2.3,.1); return rec(fin(tabla(t,mz(800,620,k),mz(560,610,k),mz(1.0,1.35,k),mz(.03,-.01,k),[.8,.8,1,.8,.8],mz(-100,900,k),-150,300,.10,2.5),1.),t)
    u=t-2.3; e=ease((u-.2)/1.9); pg=_c['pg']; z=mz(1.02,1.16,u/(D-2.3)); X0,Y0=mz(PF[0],1872,ease((u-.2)/2.3)),PF[1]+60; M=np.float32([[z,0,W*.5-X0*z],[0,z,H*.5-Y0*z]]); M[:,2]+=(0,mz(-40,0,e)); 
    if 'pgv' not in _c: # la hoja con los renglones de abajo ya borrados: deja sitio a la fecha del carbón
        q_=cv2.resize(pg,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA); q_=cv2.GaussianBlur(cv2.dilate(q_,np.ones((23,23))),(0,0),12); q_=cv2.resize(q_,(pg.shape[1],pg.shape[0]),interpolation=cv2.INTER_CUBIC)*.93; yy=sm(828,858,np.arange(pg.shape[0],dtype=f32))[:,None,None]; _c['pgv']=pg*(1-yy)+q_*yy
    fa=ease((u-.15)/1.15); p=cv2.warpAffine(pg if fa<=0 else pg*(1-fa)+_c['pgv']*fa,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); A,h,C=duela(0,0); e2=.72*z; cx,cy=1892,668; Mt=np.float32([[e2,0,W*.5-cx*e2+mz(900,0,e)],[0,e2,H*.5-cy*e2+mz(420,150,e)]]); ta=cv2.warpAffine(A,Mt,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101); c=cv2.warpAffine(C[3],Mt,(W,H))*sm(.75,1.45,u); 
    lam=np.exp(-(((XX-W*.5)/(W*.36))**2+((YY-H*.5)/(H*.42))**2))*fuerza(t); f=sm(2.5,3.1,u); fq=sm(2.85,3.65,u); tr=p*np.array([1.02,.84,.58],f32)*(.12+1.30*lam)[...,None]; tr=tr*(.50+.62*ta/ta.mean())*(1-.20*f); im=tr*(1-.80*c*(1-.72*f))[...,None]
    if f>0:
        if 'f10' not in _c: _c['f10']=letra_mask('10 DE MAYO DE 1864',152,1920,1080,(960,540))
        q=_c['f10']; im=im*(1-f)+cv2.GaussianBlur(im,(0,0),13)*.42*f; q=q*sm(1-fq*1.3,1.3-fq*1.3,cv2.resize(ruido(1024,6,61),(W,H))); im=im*(1-q[...,None])+q[...,None]*np.array([1.0,.90,.70],f32)*(.78+.30*lam)[...,None]
    return fin(im,1.)
PF=(1480.,768.)
@plano
def H13f(t,D): # la misma noche, un velero… y quizá otro
    k=suave(t/D,.08); o=gr('c005',[(0,.40,.45,1.12,.10,0,0,.012),(1,.50,.50,1.38,-.10,0,.3,-.012)],k); im=grabado(o,(.40,.52,.66),(.72,.80,.88))*luz(o,.42,.4,.6,.40,.55); 
    if 'c5' not in _c: a=cv2.imread(D_+'gc/005.jpg')[...,::-1]; h,w=a.shape[:2]; _c['c5']=cv2.GaussianBlur(a[int(h*.20):int(h*.62),int(w*.24):int(w*.50)][:,::-1],(0,0),2.4).astype(f32)/255
    b=_c['c5']; h,w=b.shape[:2]; e=330/w; x=mz(90,210,k); y=mz(395,370,k)+6*math.sin(t*1.3); g=cv2.warpAffine(gris(b),np.float32([[e,.02,x],[-.02,e,y]]),(W,H),borderValue=1.); mk=cv2.warpAffine(np.ones((h,w),f32),np.float32([[e,.02,x],[-.02,e,y]]),(W,H)); mk=cv2.GaussianBlur(cv2.erode(mk,np.ones((41,41))),(0,0),16); r=sum(math.exp(-max(0,t-a)*2.4)*(t>=a) for a in (1.35,4.55)); al=(np.clip(.62-g,0,1)*1.7*mk*(.30*sm(2,4,t)+.75*min(1,r)*(t>2)))[...,None]; im=im*(1-al)+np.array([.03,.045,.06],f32)*al; im,_=rayo(im,t,[1.35,4.55],fz=1.15); return fin(lluvia(im,t,.42,.32),1.)
@plano
def H13g(t,D): # registros que no contestan
    k=suave(t/D,.08); e=.5+.5*math.sin(t*.55-1.); return M3('h13g',dict(cal=1.05*fuerza(t*.4),frio=.8),k,dict(cx=.30,cy=.46,z=1.62,px=-.14,py=0,pz=.2,rol=-.01),dict(cx=.49,cy=.47,z=1.20,px=.08,py=0,pz=0,rol=.008))
