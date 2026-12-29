from util import *; import mesa as ME,os
from fuego import *
from fuego import _uv
from bosque import arde_bosque
from cap04 import rec
from cap05 import AMB,CASA,punto,pantalla
from cap06 import pag
P={}; _c={}; D_=D
def plano(f): P[f.__name__]=f; return f
NO=dict(noche=.72,luz=.95,amb=.46,cb=(.22,.30,.42),nubes=.7,bruma=1/22000); FR=dict(tin=(.95,1.,1.08),sat=.45,exp=1.1)
vuelo('h07a',[(0,18750,39500,90,20300,37900,330),(.5,19300,38900,290,20900,37200,470),(1,20100,37800,560,22000,35400,470)],54,(292,16),dict(luz=1.6,nubes=.7,bruma=1/14000,niebla=.4,techo=420,det=1.4))
def anochece(im,t): # hierba ardiendo filmada de día → anochecer: el humo pierde el verde, la llama da la luz
    im=np.clip(im,0,1); r,g,b=im[...,0],im[...,1],im[...,2]; fu=sm(.06,.62,(r-b)*1.25-.35*np.abs(g-b))*sm(.26,.70,r)*sm(1.0,1.5,r/(g+.02)); fu=cv2.GaussianBlur(fu,(0,0),1.6); y=gris(im); y=y+(y-cv2.GaussianBlur(y,(0,0),2.2))*.9; y=np.clip((y-.10)*1.25,0,1)**1.35
    l=cv2.resize(cv2.GaussianBlur(cv2.resize(fu,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),16),(W,H)); al=np.clip(l*2.2,0,1.3)*(.92+.08*math.sin(t*13)+.05*math.sin(t*29+1))
    o=y[...,None]*(np.array([.30,.36,.44],f32)+al[...,None]*np.array([.95,.50,.20],f32)); L=np.clip(fu**1.25*(.25+2.6*r*r),0,2.6)[...,None]; ll=1-np.exp(-L*np.array([2.7,.82,.12],f32)); ll=ll*(.62+.55*y[...,None]); gl=l[...,None]*np.array([.30,.12,.035],f32); return 1-(1-np.clip(o,0,1))*(1-np.clip(ll,0,1))*(1-np.clip(gl,0,1))
@plano
def H07a(t,D): # subida a la montaña; la hierba seca prende
    if t<5.65: k=suave(t/5.8,.12); im=aire('h07a',k,t,gr=dict(sat=.62,exp=.92)); return fin(im,.9)
    u=t-5.65; im=anochece(zoom(Clip('v051_0',.0)(u),1.50+.05*u,.10,.16),t); return fin(im,1.)
vuelo('h07b',[(0,18300,40300,60,20700,37300,330),(.55,18000,39300,170,20800,37100,330),(1,17500,38000,420,20900,37200,330)],42,(85,20),NO)
def frente(): # frente de fuego irregular ladera arriba
    if 'f' not in _c: h,w=700,2600; y,x=np.mgrid[0:h,0:w].astype(f32); n=np.tile(ruido(1024,3,8),(1,3))[:h,:w]; n2=np.tile(ruido(1024,14,9),(1,3))[:h,:w]; l=h*.52+(n-.5)*620; _c['f']=(np.exp(-((y-l)/24)**2)*sm(.25,.6,n2)*sm(0,160,x)*sm(w,w-160,x)+.75*sm(.70,.80,n2)*sm(l+30,l+70,y)*sm(l+240,l+130,y)).astype(f32)
    return _c['f']
from jiron_v1 import jiron
@plano
def H07b(t,D): # la ladera arde toda la noche
    k=suave(t/D,.1); im,d,c=aire('h07b',k,t,prof=True,gr=FR); im=arde_bosque(im,d,c,t)
    for j,(px,py,pz) in enumerate(((20300,37600,300),(20900,37300,430),(21350,37500,330))): x,y,z=pantalla(c,(px,py,pz)); im=jiron(im,x,y+10,14+t*21+(0,9,-9)[j],e=(1.45,1.8,1.3)[j],op=.80*sm(.2+.7*j,2.2+.7*j,t),luz=(.40,.27,.18),som=(.085,.08,.095))
    return rec(fin(chispas(im,t,50,(.55,.62),.7,6,fz=.45,alto=.6),.9),t)
vuelo('h07c',[(0,20300,38600,1500,20900,37000,300),(.42,21600,36500,1700,23000,31000,250),(1,23300,33800,1500,29000,13500,150)],52,(85,22),{**NO,'fx':20900,'fy':37300,'fr':700,'fi':.05})
@plano
def H07c(t,D): # desde arriba: el resplandor, y la cámara se vuelve al norte
    k=ease(t/D*1.02); im,d,c=aire('h07c',k,t,prof=True,gr=FR)
    if k<.6: im=arde_bosque(im,d,c,t+7.8)
    return fin(im,.9)
vuelo('h07d',[(0,36500,33500,8200,23000,26500,0),(1,35500,20500,5200,24500,18500,0)],44,[(0,250,14.),(1,292,20.)],dict(luz=2.1,amb=.58,nubes=.0,bruma=1/90000,cb=(.20,.26,.32),olas=.4))
@plano
def H07d(t,D): # el relieve medido por satélite: la luz rasante lo descubre y aparecen sus curvas
    k=suave(t/D,.1); im,d,c=aire('h07d',k,t,prof=True,gr=dict(sat=.55,exp=.92)); X,Y,Z=mundo(d,c); fr=mz(48000,2000,ease((t-.2)/2.6)); a=cv2.resize(sm(fr-1500,fr+1500,Y).astype(f32),(W,H)); im2=curvas(im*.80,d,c,50.,.62); return fin(mezcla(im,im2,a)+(np.exp(-((cv2.resize(Y.astype(f32),(W,H))-fr)/450)**2)*(cv2.resize(Z.astype(f32),(W,H))>2)*.30)[...,None]*np.array([.8,.9,1.],f32),.9)
vuelo('h07e',[(0,31700,10400,520,29700,14300,60),(.35,32600,9300,1500,28800,15500,100),(1,35600,4600,4300,28300,16500,0)],50,(20,30),dict(noche=.50,luz=1.0,amb=.50,cb=(.17,.24,.33),nubes=.2,bruma=1/60000))
@plano
def H07e(t,D): # desde el poblado, la luz solo llega hasta la primera colina
    k=suave(t/D,.12); im,d,c=aire('h07e',k,t,prof=True,gr=dict(sat=.45,tin=(.92,1.,1.10),exp=.95)); X,Y,Z=mundo(d,c); V_,ce=cuenca(*POB); r=np.hypot(X-POB[0],Y-POB[1]); fr=30000*ease((t-.7)/3.6)+60; v=cv2.remap(V_,(X/ce).astype(f32),(Y/ce).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*sm(fr,fr*.86,r); v=np.where(Z<1.5,v*.35,v); v=cv2.GaussianBlur(cv2.resize(v.astype(f32),(W,H)),(0,0),2.2); g=gris(im)[...,None]; im=im*.62+(v[...,None]*(.10+2.5*g))*np.array([1.05,.74,.36],f32); im=im+(cv2.GaussianBlur(v,(0,0),24)*.05)[...,None]*np.array([1.,.7,.35],f32); return fin(punto(im,c,None,(*POB,12),26,AMB,1.1,3.),.95)
vuelo('h07f',[(0,31700,8600,2900,25500,24500,300),(.55,31500,9100,2500,25500,25500,560),(1,30750,11900,190,25200,26500,560)],lambda k:21,(120,24),dict(noche=.45,luz=1.25,amb=.52,cb=(.19,.26,.36),nubes=.45,bruma=1/90000))
@plano
def H07f(t,D): # el humo sube tres veces hasta 1.500 m; la cámara baja a la playa y las colinas lo tapan casi entero
    k=float(np.interp(t,[0,3.3,D],[0,.55,1])); k=k if t<3.3 else .55+.45*ease((t-3.3)/(D-3.3)); im,d,c=aire('h07f',k,t,prof=True,gr=dict(sat=.45,tin=(.93,1.,1.09),exp=1.)); b=(FUE[0],FUE[1],300.); x0,y0,z=pantalla(c,b); h=float(np.interp(t,[0,.8,1.0,1.7,1.9,3.0,D],[120,480,440,880,850,1500,1560])); x1,y1,_=pantalla(c,(b[0],b[1],h)); xT,yT,_=pantalla(c,(b[0],b[1],1500.))
    Ls=math.dist(c[:3],b)*.985; ve=cv2.GaussianBlur((d>Ls).astype(f32),(0,0),1.2); im=im+(np.exp(-((XX-x0)**2+((YY-y0)*1.3)**2)/(2*130**2))*ve)[...,None]*np.array([.55,.24,.08],f32)*(.9+.1*math.sin(t*12)); im=humo(im,x0,y0+8,x1+30,min(y1,y0-12),21,t,.92,(.80,.72,.64),4,1.6,46,ver=ve); im=punto(im,c,None if t<4 else d,b,60,(1.,.42,.13),1.2,3.)
    r=np.hypot(*[q for q in (XX-pantalla(c,(*POB,14))[0],YY-pantalla(c,(*POB,14))[1])]); im=punto(im,c,None,(*POB,14),16,AMB,1.1*(1-sm(4.6,5.2,t)),3.)
    al=sm(2.3,3.1,t)
    if al>0: M=cached_txt(); xt=x1+58 if x1<W*.45 else x1-58-840; m=np.float32([[.56,0,xt],[0,.56,yT-60]]); q=cv2.warpAffine(M,m,(W,H)); n=cv2.resize(nube(t*14,-t*20,.9,6),(W,H)); q=cv2.GaussianBlur(q,(0,0),.3+9*(1-al))*al*sm(D+.1,D-.5,t); so=cv2.GaussianBlur(q,(0,0),10); im=im*(1-.45*so)[...,None]; im=im*(1-.92*q[...,None])+(q*(.66+.42*n))[...,None]*np.array([.93,.84,.72],f32)
    return fin(im,.9)
def cached_txt():
    if 't' not in _c: im=Image.new('L',(1500,420)); dr=ImageDraw.Draw(im); f=ft(ND,300); l=f.getlength('1.500 METROS'); f=ft(ND,int(300*1480/l)); dr.text((750,210),'1.500 METROS',255,f,'mm'); _c['t']=np.asarray(im,f32)/255
    return _c['t']
vuelo('h07g',[(0,25200,31800,560,22600,28200,520),(1,24000,30300,900,21500,25500,430)],50,(95,18),dict(noche=.35,luz=1.1,amb=.36,niebla=1.7,techo=430,nubes=.8,bruma=1/30000,cb=(.34,.38,.46)))
@plano
def H07g(t,D): # una cumbre real por encima de las nubes
    k=suave(t/D,.1); return fin(aire('h07g',k,t,gr=dict(sat=.5,tin=(.95,1.,1.07),exp=1.1)),.9)
@plano
def H07h(t,D): # la playa del norte: marea y oscuridad
    k=suave(t/D,.1); o=gr('f043',[(0,.27,.56,1.85,.04,0,.05),(1,.40,.40,1.36,-.04,.01,0)],k); im=noche(o.im,(.52,.72,1.02),.40,1.3); u,v=up(o.u.astype(f32)),up(o.v.astype(f32)); p=.75+.12*math.sin(t*2.3)+.08*math.sin(t*5.1)
    d=np.hypot((u-_BR[0])*1.5,(v-_BR[1])*1.9); g=np.exp(-(d/.085)**2)*p*(1-.55*k); im=im*(1+g[...,None]*np.array([2.6,1.05,.30],f32))+(gris(o.im)*g)[...,None]*np.array([.42,.17,.05],f32) # la hoguera de antes, ya en brasas
    n=ruido(1024,24,9); r_=cv2.remap(n,np.mod(u*5200,1024).astype(f32),np.mod(v*5200+t*6,1024).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); b=np.clip(1-(d/.013)**2+(r_-.5)*1.6,0,1)*np.clip(1-(d/.020)**2,0,1); im=im+(b*(.55+.9*r_)*p)[...,None]*np.array([1.5,.52,.12],f32)
    return fin(bruma(im,o,t,.55,(.10,.14,.21),(30,-4),2.8,.5),1.)
_BR=(.142,.553)
vuelo('h07i',[(0,17900,45050,60,17300,48800,400),(.5,17560,44760,115,17270,48800,470),(1,17300,44450,190,17250,48800,500)],55,(330,20),{**NO,'olas':.5,'luz':.80,'nubes':.7})
def brasa(): # SUSCRÍBETE en trazo grueso y separado, para que se lea ardiendo
    if 'br' not in _c:
        f=ft('NewsreaderDisplay-Bold.ttf',400) if os.path.exists('/tmp/out/f/NewsreaderDisplay-Bold.ttf') else ft(ND,400); l=[f.getlength(x)+34 for x in 'SUSCRÍBETE']; e=2480/sum(l); f=ft('NewsreaderDisplay-Bold.ttf' if os.path.exists('/tmp/out/f/NewsreaderDisplay-Bold.ttf') else ND,int(400*e)); im=Image.new('L',(2600,700)); d=ImageDraw.Draw(im); x=60
        for ch,w in zip('SUSCRÍBETE',l): d.text((x+17*e,330),ch,255,f,'lm',stroke_width=7,stroke_fill=255); x+=w*e
        _c['br']=np.asarray(im,f32)/255
    return _c['br']
def letrero():
    if 'l' not in _c:
        h,w=1000,2600; im=Image.new('L',(w,h)); d=ImageDraw.Draw(im); f=ft(ND,460); l=f.getlength('SUSCRÍBETE'); f=ft(ND,int(460*2440/l)); d.text((w/2,330),'SUSCRÍBETE',255,f,'mm'); f2=ft(ND,250); d.text((w/2,760),'OSCURNA',255,f2,'mm'); a=np.asarray(im,f32)/255; a1=a.copy(); a1[570:]=0; a2=a.copy(); a2[:570]=0; _c['l']=(a1,a2)
    return _c['l']
def _cam_i(t): # deriva suave hasta el ojo de la palabra; luego baja hacia la última brasa a ritmo constante de acercamiento
    import quema as Q
    if 'E' not in _c: _c['E']=Q.suelo((-.20,-.01))
    E=_c['E']; O=Q.OJO; tb=11.6; u=max(0,t-tb); w=lambda x:(x*x/3.0 if x<1.5 else x-.75) # la velocidad crece sin tirón
    k=math.exp(-1.80*w(u)); a=ease(min(1,t/tb)*.92+.04); o=O+np.array([150.,-420.,-45.])*(1-a)+np.array([-14.,-10.,2.])*u*(k>.3)*0
    F=E+np.array([5.,-15.,7.5]); o=F+(o-F)*k; m0=np.array([17290.,48800.,430+60*a]); M=E+np.array([0,0,1.2]); r=sm(0,3.2,u); dm=np.linalg.norm(m0-o); v0=(m0-o)/dm; v1=(M-o)/np.linalg.norm(M-o); v=v0*(1-r)+v1*r; return cam(o,o+v*1000,55,.012*math.sin(t*.5)),E
def llamita(im,a,e): # la llama simulada (llama.py) prende a lo largo del tizón, con dos láminas para que tenga cuerpo, y alumbra la ceniza
    if 'Ll' not in _c: _c['Ll']=[np.load('/tmp/m/rel/llama2_%d.npy'%k,mmap_mode='r') for k in (1,2)]
    g_=.445/(7.2*math.exp(-1.31*min(a,64/30))); ax,ay=985.,598.+4*g_ # crece con la cámara, clavada en el tizón
    def capa_(q,n,sx,sy,inc,dx,esp): O=_c['Ll'][q]; n=min(max(n,0),88.9); i=int(n); S=O[i].astype(f32)*(1-n+i)+O[i+1].astype(f32)*(n-i); S=S[:,::-1] if esp else S; return cv2.warpAffine(S,np.float32([[sx*g_,-inc*g_,ax+dx*g_-sx*g_*384+inc*g_*636],[(-.03 if esp else .03)*g_,sy*g_,ay-sy*g_*636+(.03 if esp else -.03)*g_*384]]),(W,H),flags=cv2.INTER_CUBIC)
    r=lambda S:cv2.GaussianBlur(np.clip(S/255*1.25,0,1.25)**2.3*7.,(0,0),1.6); L=(r(capa_(0,(a-1.05)*34+16,1.75,1.9,0,-20,False))+.55*r(capa_(1,(a-1.05)*34+14,1.55,1.6,.0,30,False)))*(1.35*min(1,.15+e*1.6))
    l=cv2.resize(np.minimum(L,2.).astype(f32),(W//4,H//4),interpolation=cv2.INTER_AREA); fl=min(1.2,.6+9*float(l.mean()))*(1+.05*math.sin(a*27)); im=im*(1+.9*e*fl*np.exp(-(((XX-1000)/(640*g_**.6))**2+((YY-640)/(330*g_**.6))**2))[...,None]*np.array([1.,.66,.34],f32))
    co=np.array([1.,.36,.070],f32); im=1-(1-np.minimum(im,1))*np.exp(-L[...,None]*co); gl=up(cv2.GaussianBlur(l,(0,0),9))*.16+up(cv2.GaussianBlur(l,(0,0),48))*.42; return 1-(1-np.minimum(im,1))*np.exp(-gl[...,None]*np.array([1.,.40,.11],f32))
def _brasa(n): # fotograma de tierra2.py; si aún no está, el más cercano (solo para pruebas)
    for k in range(65):
        for q in (n+k,n-k):
            im=cv2.imread('/tmp/m/te/r2/%04d.png'%q) if os.path.exists('/tmp/m/te/r2/%04d.png'%q) else None
            if im is not None: return im
def cerca(im,t,D): # cruzamos el humo que sale del suelo sin perder de vista la brasa, y aparece de cerca (te/tierra.py); el viento la aviva y prende una llama
    import ardido as A
    a=t-(D-65/30)
    if a>=0:
        n=min(64,int(round(a*30))); im=_brasa(n); im=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC)[...,::-1].astype(f32)/255; im=im**.86*1.12
    u=(a+1.3)/2.3
    if 0<u<1: im=A.humo(im,u,960+25*sm(-.4,.4,a),540+72*sm(-.4,.4,a),1.15*sm(0,.30,u)*(1-sm(.72,1.,u)))
    if a>1.05: im=llamita(im,a,sm(1.05,1.8,a))
    return im
@plano
def H07i(t,D): # señal de fuego: la ladera arde y escribe SUSCRÍBETE, el humo escribe OSCURNA; se apaga, queda la hierba quemada y la última brasa nos lleva a la lámpara de la escena siguiente
    from letras_fuego import viento
    import quema as Q, ardido as A
    if t>D-65/30+.02: return fin(cerca(np.zeros((H,W,3),f32),t,D),.9)
    c,E=_cam_i(t); _,s,p,to=VU['h07i'](.5,t); im,d=pinta(c,s,W=1920,H=1080,ss=2,prof=True,**p); im=tono(im,**{**TO,**to}); im=im*(1+.75*np.exp(-gris(im)/.13))[...,None]; im=halo(grada(im,sat=.36,con=1.16,exp=1.12,som=(.004,.012,.024),tin=(.93,1.,1.10)),.7,30,.5)
    tf=t+.95*sm(2.6,8.6,t); mur=lambda q:8.05+1.7*(q/9.3+.5); vi=1-sm(8.2,10.3,t); ho=yag(d,c) if t<13.4 else None
    im=A.quemado(im,d,c,t,lambda q:sm(.0,1.6,t-(.7+4.0*(q/9.3+.5)))*(.45+.55*sm(-.6,.6,t-mur(q))),sm(7.7,9.3,t)*(1-.62*sm(10.8,13.4,t)),E,sm(9.5,11.5,t)*(.75+.55*sm(13.,16.2,t)))
    if t<13.: im=humoletras(im,d,c,(t-4.9)*30,'humos2',(17250,49950,675),3900,640,t,sm(4.9,5.9,t)*(1-sm(10.0,11.3,t)),(1.04,1.02,.98),(.27,.29,.33),.42*vi*sm(1.5,4.5,t)*(.92+.08*math.sin(t*11)+.05*math.sin(t*27)),suave=1.8+5.*sm(9.5,11.,t))
    if t<13.45: im=A.arde(im,d,c,tf,ho,1-sm(11.9,13.3,t),t)
    if 8.<t<14.2: import letras_fuego as LF; q_=np.concatenate(LF.puntos_(Q.TXT)[0])[:,0]; im=LF.humea(im,t,c,Q.sitios(),mur(q_)+.7,Q.ANCHO/LF.puntos_(Q.TXT)[1])
    if t<12.8: im=chispas(im,t,50,(.5,.60),.9,12,fz=.4*vi+.0,alto=.55,viento=float(viento(t))*.9)
    if t>11.6: q=lambda t_:float(np.linalg.norm(_cam_i(t_)[0][:3]-E)); im=A.acerca(im,c,E,math.log(q(t-1/60)/q(t+1/60)))
    return fin(cerca(im,t,D),.9)
def yag(d,c): # altura en pantalla de la orilla de enfrente
    P=mundo(d[::1],c); m=(P[2]>1.5)&(P[1]>45000); r=np.flatnonzero(m.sum(1)>m.shape[1]*.25); return float(r[-1]*2) if len(r) else H*.6
