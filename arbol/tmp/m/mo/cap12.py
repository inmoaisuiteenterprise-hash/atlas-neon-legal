import cap10
from cap08 import *
from cap08 import _c
import cap11
P={}
def plano(f): P[f.__name__]=f; return f
vuelo('h12a',[(0,20000,17800,130,22400,13800,240),(1,20300,14600,170,22000,11300,220)],46,(300,20),dict(luz=1.7,nubes=.8,bruma=1/18000,olas=1.7))
vuelo('h12b',[(0,33800,20600,190,30300,18800,60),(1,33200,17100,150,30300,15700,60)],46,(60,20),dict(luz=1.7,nubes=.8,bruma=1/18000,olas=1.4))
def bala(im,t,a=1.): return zoom(im,1.05,.5,.5,.014*a*math.sin(t*1.5),0,16*a*math.sin(t*1.9))
@plano
def H12a(t,D): # dos barcos, dos costas
    n=cl('v144_0'); m=cl('v110_0')
    if t<2.2: 
        if n: return fin(grada(bala(zoom(Clip(n,.4)(t),1.17,.42,.0),t),.30,1.22,.86,tin=(1.04,1.,.90)),.95)
        return fin(bala(aire('h12b',t/6,t,gr=dict(sat=.7,exp=1.12)),t),.8)
    if t<5.0: k=(t-2.2)/2.8; return fin(bala(aire('h12b',.25+.6*k,t,gr=dict(sat=.7,exp=1.12)),t),.8)
    u=t-5.0; return fin(grada(zoom(Clip('v026_0',2.)(u),1.62+.05*u/2.6,.04,.50,rol=.060),.30,1.25,.80,tin=(1.02,1.,.94)),.95)
@plano
def H12b(t,D): # el bote, la choza, el poste
    if t<3.9: k=suave(t/3.9,.1); im,o=G('c038',[(0,.55,.72,1.65,-.09,0,.2),(1,.46,.60,1.12,.09,0,0)],k,.45,.6,.6,.42,.95,(.52,.62,.72),(1.,.86,.66)); return im
    if t<6.3: k=suave((t-3.9)/2.4,.1); im,o=F('f054',[(0,.40,.45,1.10,.08,0,0),(1,.50,.52,1.35,-.08,0,.3)],k,.5,1.25,.80); return fin(bruma(im,o,t,.4),.9)
    k=suave((t-6.3)/(D-6.3),.08); q=math.sin(t*2.3)*.5+math.sin(t*5.1)*.25; o=gr('f050',[(0,.50,.60,1.05,.09,0,0),(1,.50,.52,1.30,-.09,0,.3)],k); im=viento(o,t); im=foto(o,.45,1.2,.80) if im is None else grada(im,.45,1.2,.80); return rec(fin(poste(im,mz(1180,1020,k),mz(820,900,k),mz(1.,1.45,k),t),.9),t)
def viento(o,t): # ráfagas que doblan la hierba: solo se mueve lo cercano
    n=cv2.resize(nube(t*330,t*40,2.2,14),(W,H))-.5; d=up(sm(.25,.75,o.d).astype(f32)); a=d*sm(H*.30,H*.55,YY); dx=(n*44+7*np.sin(t*4+XX/140+YY/90))*a; dy=(n*11)*a; im=cv2.remap(o.im.astype(f32),(XX+dx).astype(f32),(YY+dy).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); return im*(1+.45*n*a)[...,None]
def poste(im,x,y,s,t): # poste caído con hierba blanca atada en la punta
    if 'po' not in _c:
        w,h=1500,420; a=np.zeros((h,w,4),f32); a[...,:3]=np.array([.50,.47,.37],f32); Y,X=np.mgrid[0:h,0:w].astype(f32); r=np.random.default_rng(3); ve=cv2.resize(cv2.GaussianBlur(r.normal(0,1,(h//2,30)).astype(f32),(0,0),1),(w,h),interpolation=cv2.INTER_CUBIC); q=(Y-210-10*np.sin(X/260.))/(25+5*np.sin(X/170.)); m=sm(1.05,.92,np.abs(q))*sm(40,60,X)*sm(1330,1310,X); sh=np.sqrt(np.clip(1-q*q,0,1)); lu=np.clip(.30+.75*(-q*.6+sh*.6),0,1)*(.85+.14*ve/ve.std()); a[...,:3]=np.where((m>0)[...,None],np.array([.34,.29,.235],f32)*lu[...,None],a[...,:3]); a[...,3]=m
        for i in range(330): # manojo de hierba
            an=r.normal(-.15,.42); L=r.uniform(110,260); x0=1270+r.normal(0,16); y0=205+r.normal(0,14); cu=r.normal(.2,.35); p=np.array([[x0+L*k*math.cos(an+cu*k),y0+L*k*math.sin(an+cu*k)+40*k*k] for k in np.linspace(0,1,24)]); mk=np.zeros((h*3,330*3),np.uint8); cv2.polylines(mk,[np.round((p-[1170,0])*3).astype(np.int32)],False,255,5 if i%3 else 7); mf=np.zeros((h,w,1),f32); mf[:,1170:1500,0]=cv2.resize(mk,(330,h),interpolation=cv2.INTER_AREA).astype(f32)/255; c=np.array([.86,.83,.70],f32)*r.uniform(.45,1.05); a[...,:3]=a[...,:3]*(1-mf)+c*mf; a[...,3]=np.maximum(a[...,3],mf[...,0])
        for j in range(7): cv2.line(tmp:=np.zeros((h,w),np.uint8),(1255+j*6,176),(1262+j*6,246),255,4,cv2.LINE_AA); mf=(tmp.astype(f32)/255)[...,None]; a[...,:3]=a[...,:3]*(1-mf)+np.array([.50,.44,.33],f32)*(.6+.1*j)*mf
        _c['po']=a
    a=_c['po']; an=math.radians(-17); e=s*.80; M=np.float32([[e*math.cos(an),-e*math.sin(an),x-e*(900*math.cos(an)-210*math.sin(an))],[e*math.sin(an),e*math.cos(an),y-e*(900*math.sin(an)+210*math.cos(an))]]); 
    w=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_AREA); al=w[...,3]; so=cv2.GaussianBlur(cv2.warpAffine(al,np.float32([[1,0,12*s],[0,1,26*s]]),(W,H)),(0,0),13*s); n=cv2.resize(nube(t*330,t*40,2.2,14),(W,H)); tapa=sm(.50,.68,cv2.resize(ruido(1024,90,77),(W,H))+.12*(n-.5))*sm(-60*s,70*s,YY-(y+(XX-x)*math.tan(an))+30*s)*sm(330*e,250*e,(XX-x)*math.cos(an)+(YY-y)*math.sin(an)); al=(al*(1-.85*tapa))[...,None]; return im*(1-.55*so[...,None])*(1-al)+w[...,:3]*.95*al/np.maximum(w[...,3:],1e-3)*np.minimum(w[...,3:],1)
@plano
def H12c(t,D): return cap10.choza('c',t) # la choza por dentro, tomada por la hierba
@plano
def H12d(t,D): # un rastro en la hierba que el viento borra
    k=suave(t/D,.08); o=gr('f050',[(0,.42,.62,1.55,-.10,0,.2),(1,.58,.50,1.06,.10,0,0)],k); im=grada(viento(o,t),.42,1.2,.82); xs=W*(.50+.16*math.sin(3)+0)+(mz(-60,60,k)); u=(YY-H*.42)/(H*.62); xc=W*mz(.42,.46,k)+np.sin(u*3.1)*210*(.25+u)+u*160; an=np.clip(26+150*u,8,None); n=cv2.resize(nube(t*330,t*40,2.2,14),(W,H)); r=np.exp(-((XX-xc)/an)**2)*sm(0,.06,u)*(1-ease((t-2.2)/3.6)*sm(.3,.7,n+.35*ease((t-3)/3)))
    L=cv2.GaussianBlur(im,(0,0),5); return fin(im,.9)
@plano
def H12e(t,D): # mar de noche, solo olas y lluvia; un relámpago y, debajo, la siguiente ola
    im=noche(zoom(bala(Clip('oscar4',2.)(t),t,1.3),1.80+.12*suave(t/D,.1),.03,.62),(.80,.91,1.0),.52,1.25); im,_=rayo(im,t,[2.75],fz=.8)
    return fin(im,.95)