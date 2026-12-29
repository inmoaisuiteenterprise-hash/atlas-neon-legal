# quema.py: la palabra quemada sobre la hierba, con brasas, y el descenso hasta la última brasa
from util import *
from fuego import Ru
import letras_fuego as LF, isla
OJO=np.array([17480.,44700.,140.]); CEN=np.array([17250.,48250.,197.]); ANCHO=2620.; TXT='SUSCRÍBETE'; EX=1.
_q={}
def alt(x,y): h=isla.base()[0]; return float(cv2.remap(np.ascontiguousarray(h[int((y-isla.Y5)/5)-4:int((y-isla.Y5)/5)+6,int((x-isla.X5)/5)-4:int((x-isla.X5)/5)+6]),np.float32([[ (x-isla.X5)/5-.5-(int((x-isla.X5)/5)-4)]]),np.float32([[(y-isla.Y5)/5-.5-(int((y-isla.Y5)/5)-4)]]),1)[0,0])*EX
def suelo(q): # punto de la palabra → terreno real, por el rayo que sale del ojo
    L,an=LF.puntos_(TXT); s=ANCHO/an; v=CEN+np.array([-q[0]*s,0,q[1]*s])-OJO; v/=np.linalg.norm(v); r=2300.
    while r<7000:
        p=OJO+v*r
        if alt(p[0],p[1])>=p[2]: return p
        r+=4.
    return None
def sitios(): # cada hoguera, en su punto del terreno real; si el rayo pasa por encima de la cresta, en el plano de la ladera
    if 's' not in _q:
        L,an=LF.puntos_(TXT); s=ANCHO/an; o=[]
        for x in np.concatenate(L): p=suelo(x); o.append(p if p is not None else CEN+np.array([-x[0]*s,0,x[1]*s]))
        _q['s']=np.array(o); _q['f']=sum(suelo(x) is None for x in np.concatenate(L)[::3])
    return _q['s']
def mascara(): # trazo quemado en coordenadas de la palabra: 400 px por letra de alto
    if 'm' not in _q:
        L,an=LF.puntos_(TXT); K=400; w,h=int((an+.5)*K),int(1.7*K); a=np.zeros((h,w),np.uint8)
        for P in L:
            for x,y in P: cv2.circle(a,(int((x*K+w/2)*8),int((h*.55-y*K)*8)),int(.052*K*8),255,-1,cv2.LINE_AA,3)
        _q['m']=(cv2.GaussianBlur(a.astype(f32)/255,(0,0),6),K,w,h,ANCHO/an)
    return _q['m']
def campo(d,c): # por píxel: distancia al trazo (0..1) y coordenadas del mundo
    a,K,w,h,s=mascara(); X=XX+.5-c[13]; Y=YY+.5-c[14]; R=c[3:12]; v=[R[i]*X-R[3+i]*Y+R[6+i]*c[12] for i in range(3)]; n=np.sqrt(v[0]**2+v[1]**2+v[2]**2); P=[c[i]+v[i]/n*d for i in range(3)]
    k=(CEN[1]-OJO[1])/np.maximum(P[1]-OJO[1],50); qx=-(OJO[0]+(P[0]-OJO[0])*k-CEN[0])/s; qy=(OJO[2]+(P[2]-OJO[2])*k-CEN[2])/s
    m=cv2.remap(a,(qx*K+w/2).astype(f32),(h*.55-qy*K).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)*((d<30000)&(P[2]>1.5)&(P[1]>46600)&(P[1]<50600)); return m,P,qx
def rf(sem,P,e): return cv2.remap(ruido(1024,6,sem),np.mod((P[0]-17000)*e,1024).astype(f32),np.mod((P[1]*.8+P[2]*.9-40000)*e,1024).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def quemado(im,d,c,t,prende,brasa,E,ult): # prende(qx) 0..1 lo ya quemado; brasa 0..1; E última brasa; ult su fuerza
    im=im*(1-.50*np.exp(-d/420.))[...,None]; m,P,qx=campo(d,c); px=np.clip(d/c[12],.01,9); f=lambda e:np.clip(1.6-px*e*.9,0,1) # cada detalle se apaga cuando ya no cabe en un píxel
    n1,n2,n3=rf(3,P,.35),rf(5,P,1.7),rf(9,P,9.); b=m+(n1-.5)*.55*f(.35)+(n2-.5)*.35*f(1.7)+(n3-.5)*.16*f(9.); q=sm(.34,.60,b)*prende(qx)
    ce=(.55+.9*(n2-.5)*f(1.7)+.9*(n3-.5)*f(9.)); osc=np.stack([.030*ce,.027*ce,.025*ce],-1); ch=sm(.10,.40,b)*prende(qx); g=gris(im)[...,None]
    im=im*(1-.45*ch[...,None])+ch[...,None]*.45*g*np.array([.62,.44,.28],f32); im=im*(1-.955*q[...,None])+np.clip(osc,0,1)*q[...,None]*1.3 # borde tostado, centro carbonizado
    v=.5+.5*np.sin(t*2.3+n1*19+n2*7); n4=rf(13,P,.8); n5=rf(15,P,3.3); cc=sm(.60,.86,n4*.55+n5*.45*f(3.3)+.26*(1-f(3.3)))*(.55+.45*v)
    r=np.sqrt((P[0]-E[0])**2+(P[1]-E[1])**2+(P[2]-E[2])**2) if E is not None else 1e9+0*d
    vivo=brasa*cc*q*.95; hu=np.exp(-(r/3.4)**2)*ult*(.10+1.55*sm(.42,.74,n5*.45+rf(17,P,14.)*.35+rf(19,P,40.)*.25))*(.86+.14*math.sin(t*3.1)); lz=np.clip(vivo+hu,0,1.6)
    o=im+lz[...,None]*np.array([1.15,.34,.06],f32)+np.clip(lz-.62,0,1)[...,None]*np.array([.5,.75,.30],f32)
    luzE=ult*np.exp(-(r/16.)**1.2)*.9; o=o+(luzE*(.04+1.8*gris(im)))[...,None]*np.array([1.,.40,.10],f32)
    s=cv2.resize((lz).astype(f32),(W//4,H//4),interpolation=cv2.INTER_AREA); return o+(up(cv2.GaussianBlur(s,(0,0),5))*.45+up(cv2.GaussianBlur(s,(0,0),26))*.45)[...,None]*np.array([1.,.36,.08],f32)
