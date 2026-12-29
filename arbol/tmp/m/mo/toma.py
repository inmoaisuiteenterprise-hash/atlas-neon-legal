# toma.py: arranque en una sola toma. Un recorrido C2 único: expediente → mapa de 1866 → la isla real sale del papel → vuelo → título de humo
import os; os.environ.setdefault('SESGO','.15')
from capa import *; import capa,math,glob,sys
import mesa as ME; from plano3d import muestra,proyecta,niveles,ejes,FO
from vuelos import TO,tono,pinta as isla_,cam,sol,B
from scipy.interpolate import make_interp_spline,PchipInterpolator
import functools
sys.path.insert(0,'/home/user/desp/codigo'); import ruta as RU
FPS=30; ES=RU.ES; CRZ=tuple(RU.CRZ); TX_=tuple(RU.TXT); PICO=tuple(RU.PICO); DES=RU.DES
aX=lambda x:PICO[0]+(x-CRZ[0])*ES; aY=lambda y:PICO[1]+(y-CRZ[1])*ES
def senda_(t): u,v,z,lr,ph,ps,gi,f=RU.par(t+DES); return u,v,z*ES,lr,ph,ps,2*math.degrees(math.atan(960/f)) # t = tiempo de la narración
LZ=[ # t, luz, nubes, bruma(1/x), olas, niebla, techo, exp, sol az, sol el, sat
 (8,2.0,.25,60000,.8,0,160,1.,290,24),(11.5,1.9,.35,42000,1.,0,250,1.,292,21),(14,1.65,.6,26000,1.3,.75,330,1.,297,16),(19,1.7,.75,26000,1.3,.8,400,1.,300,13.5),(23,1.75,.8,24000,1.3,1.05,405,1.,301,13),(28.5,1.75,.8,24000,1.3,1.05,400,1.,302,13)]
_lz=PchipInterpolator([x[0] for x in LZ],[x[1:] for x in LZ])
def camara_(t): # → tupla del plano (px del mapa) y cámara de la isla (m)
    u,v,z,lr,ph,ps,fo=senda_(t); r=math.exp(lr); P,S=math.radians(ph),math.radians(ps); X,Y,R=aX(u),aY(v),r*ES
    o=(X-math.sin(S)*math.cos(P)*R,Y+math.cos(S)*math.cos(P)*R,z+math.sin(P)*R); return (u,v,lr,ph,ps),cam(o,(X,Y,z),fo),o
# --- papel
@functools.lru_cache(1)
def lejos_():
    a=cv2.imread(D+'tex/mapa.jpg')[...,::-1]; a=np.rot90(a,-1).copy().astype(f32)/255; TY,TX=a.shape[:2]; r=np.random.default_rng(4); g=a.mean(2); h=ME._ruido(r,TY,TX,2.4,.10)+ME._ruido(r,TY,TX,160,10)+cv2.GaussianBlur(g,(0,0),1.2)*1.5; return ME._monta(a*1.12,h,(0,0,TX,TY),r,TY,TX)
CR=(2350,1500,5400,5000) # recorte cercano x0,y0,ancho,alto (px girados)
@functools.lru_cache(1)
def cerca_():
    x0,y0,w,h_=CR; t=np.load(D+'mapa_tinta.npy',mmap_mode='r'); t=np.array(t[9060-x0-w:9060-x0,y0:y0+h_]); t=np.rot90(t,-1).copy().astype(f32)/255; TY,TX=t.shape; r=np.random.default_rng(4); ru=lambda s,a:ME._ruido(r,TY,TX,s,a)
    ti=np.clip(t*(.90+ru(4,.07)),0,1); fib=ME._fibras(r,TY,TX,30000); h=ru(2.4,.20)+ru(6,.12)+ru(30,.26)+fib*.9-cv2.GaussianBlur(ti,(0,0),2.2)*5+ru(420,22)
    e=cv2.imread(D+'tex/mapa.jpg')[...,::-1]; e=cv2.dilate(e,np.ones((25,25))); e=cv2.GaussianBlur(e,(0,0),14); e=np.rot90(e,-1).copy(); q=.375; e=e[int(y0*q):int((y0+h_)*q),int(x0*q):int((x0+w)*q)]; e=cv2.resize(e,(TX,TY),interpolation=cv2.INTER_LINEAR).astype(f32)/255
    al=(.98+ru(60,.018)+ru(3,.012)-fib*.05+ru(300,.02))*(1-cv2.GaussianBlur(ti,(0,0),1.)*.90); return ME._monta(e*al[...,None]*1.08,h,(0,0,TX,TY),r,TY,TX)
import h01b
def paso_(t):
    q=sm(6.35,7.75,t); q_=1-float(sm(8.25,8.75,t))
    def p(I,U,V):
        if q<=0: return I
        inc=(1-q)*1.9; es=1+(1-q)*1.3; x=(U-(TX_[0]-350)-inc*(V-TX_[1]))*1.16+550; y=(V-(TX_[1]+375+(1-q)*170))/es*1.16+320; m=cv2.remap(cv2.GaussianBlur(h01b.sombra(),(0,0),.8+(1-q)*16),x.astype(f32),y.astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); return I*(1-m*.86*min(1,q*1.6)*q_)
    return p
_luz=PchipInterpolator([2,4,5.5,7.2,8.6,10.8],[(-2300,-2500,2600,1.0),(-900,-900,900,1.5),(-900,-820,380,1.9),(-160,-1150,430,1.9),(130,-1080,560,1.9),(300,-1300,900,2.0)])
def papel_(t):
    c,_,_=camara_(t); cb,_,_=camara_(t+1/30); r=math.exp(c[2]); w=float(sm(math.log(6200),math.log(4300),c[2])); q=0
    if w>0: # el recorte cercano no llega a todo el mapa: hacia sus bordes entra el mapa entero, sin costura
        U,V,_,coc,pu,a=muestra(cerca_(),c,cb,r,org=CR[:2],coc_=mz(14,24,sm(3.6,5,t))); bo=np.minimum(np.minimum(U-CR[0],CR[0]+CR[2]-U),np.minimum(V-CR[1],CR[1]+CR[3]-V)); w=(w*sm(60,420,bo))[...,None].astype(f32); q=a*w
    if np.min(w)<1: U,V,_,coc,pu,a=muestra(lejos_(),c,cb,r,esc=.375,coc_=14); q=q+a*(1-w)
    a=q[...,:3]/255; nx=(q[...,3]-128)/90; ny=(q[...,4]-128)/90; L=_luz(t); LU,LV,LZ,G=TX_[0]+L[0],TX_[1]+L[1],L[2],L[3]; Rr=max(1050,LZ*2.6); vx,vy=LU-U,LV-V; d2=vx*vx+vy*vy
    I=(G*np.clip((nx*vx+ny*vy+LZ)/(np.sqrt(d2+LZ*LZ)*np.sqrt(1+nx*nx+ny*ny)),0,None)/(LZ/math.sqrt(LZ*LZ+(.45*Rr)**2))/(1+d2/(Rr*Rr))**1.7).astype(f32); I=paso_(t)(I,U,V)
    a=a*(I[...,None]*np.array([1.10,.97,.80],f32)+np.array([.030,.040,.052],f32))+np.array([.006,.010,.014],f32); return np.clip(1-np.exp(-1.75*a),0,1)**.92
# --- despacho: fotogramas de Blender, ya completados (f0000.png…)
def vuelta(T): # cierre: los mismos fotogramas del comienzo con la mesa ya sin archivados (franja de arriba, r3/)
    n=int(round(T*30)); im=despacho(T); p=f'/home/user/desp/r3b/s{n:04d}.png'
    if n>184: return im
    q=cv2.imread(p); assert q is not None,p; q=q[...,2::-1].astype(f32)/255; h=q.shape[0]; a=np.clip((h-np.arange(h)-.5)/40,0,1)[:,None,None].astype(f32); im[:h]=im[:h]*(1-a)+q*a; return im
def despacho(T): # r5/: con la cubierta del 05 sin la raya de sal
    n=int(round(T*30)); q=cv2.imread(f'/home/user/desp/{"r5" if n<=184 else "r"}/f{n:04d}.png'); assert q is not None,n; return q[...,2::-1].astype(f32)/255
# --- isla
def tierra(t,prof=True,ss=1):
    _,c,_=camara_(t); L=_lz(min(max(t,8),28.5)); M_=_lz(18.); p=dict(B); p.update(sc=(M_[7]%360,M_[8],.7),luz=L[0],nubes=L[1],bruma=1/L[2],olas=L[3],niebla=L[4],techo=L[5],ex=float(max(.0,sm(8.75,10.7,t))),t=t); o,d=isla_(c,sol(L[7],L[8]),None,W=W,H=H,ss=ss,prof=True,**p); return o,d,c
def etal(o): o=tono(o,**TO); o=o*(1+.6*np.exp(-gris(o)/.13))[...,None]; return halo(grada(o,sat=.76,con=1.18,exp=1.,som=(.0,.008,.018),tin=(1.03,1.,.95)),.7,30,.5)
def cubre(d,c,t): # el papel pegado al relieve que crece
    q=2; dd=d[::q,::q]; X=XX[::q,::q]+.5-c[13]; Y=YY[::q,::q]+.5-c[14]; R=c[3:12]; v=[R[i]*X-R[3+i]*Y+R[6+i]*c[12] for i in range(3)]; n=np.sqrt(v[0]**2+v[1]**2+v[2]**2); wx,wy=[c[i]+v[i]/n*dd for i in (0,1)]
    u=(wx-PICO[0])/ES+CRZ[0]-CR[0]; w=(wy-PICO[1])/ES+CRZ[1]-CR[1]; u,w=[cv2.resize(a.astype(f32),(W,H)) for a in (u,w)]; pu=math.exp(senda_(t)[3])/FO; k=min(3,max(0,int(round(math.log2(max(pu,1)))))); a=cerca_()[k][...,:3]; z=.5**k; a=cv2.remap(a,u*z,w*z,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(f32)/255; rr=np.hypot(u+CR[0]-CRZ[0],w+CR[1]-CRZ[1]); return a,rr
# --- título
from PIL import Image,ImageDraw,ImageFont
HU={}
TIT=dict(c=(22500.,28150.),z=470.,an=2050.,giro=-67.) # rótulo anclado en la cresta, en metros
def titulo(im,d,c,t): # las letras son humo simulado (humot.py), en un plano clavado en la cresta; el relieve las tapa
    if t<20.6 or t>28.: return im
    if not HU: HU['d'],HU['l'],HU['n']=[np.load(D+'rel/%s.npy'%n,mmap_mode='r') for n in ('humot2_d','humot2_l','ruido')]
    n=min((t-20.6)*30,len(HU['d'])-1.001); i=int(n); f=n-i; de,lu=[(HU[q][i].astype(f32)*(1-f)+HU[q][i+1].astype(f32)*f)/255 for q in 'dl']
    G=math.radians(TIT['giro']); e=np.array([math.cos(G),math.sin(G),0]); nn=np.array([math.sin(G),-math.cos(G),0]); h,w=de.shape; s=TIT['an']/w; o=np.array([*TIT['c'],TIT['z']])-nn*650
    P=np.array([o+e*s*(x-w/2)+np.array([0,0,1])*s*(640-y) for x,y in ((0,0),(w,0),(w,h),(0,h))]); q=P-c[:3]; z=q@c[9:12]
    if z.min()<30: return im
    S=np.column_stack([c[13]+c[12]*(q@c[3:6])/z,c[14]-c[12]*(q@c[6:9])/z]).astype(f32); M=np.linalg.inv(cv2.getPerspectiveTransform(np.float32([(0,0),(w,0),(w,h),(0,h)]),S)); D_=M[2,0]*XX+M[2,1]*YY+M[2,2]; U=((M[0,0]*XX+M[0,1]*YY+M[0,2])/D_).astype(f32); Vv=((M[1,0]*XX+M[1,1]*YY+M[1,2])/D_).astype(f32)
    a=cv2.remap(de,U,Vv,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT); l=cv2.remap(lu,U,Vv,cv2.INTER_LINEAR)
    k=lambda e_,vx,vy:cv2.remap(HU['n'],(U*e_+t*vx)%1023,(Vv*e_+t*vy)%1023,cv2.INTER_LINEAR); r=.75*k(.42,-9,14)+.38*k(1.1,-14,30) # grano del humo, que también sube
    rz=1/np.sqrt(((XX-c[13])/c[12])**2+((YY-c[14])/c[12])**2+1); nd=nn@c[:3]*0+nn@(o-c[:3]); ra=[(c[3+j]*(XX-c[13])-c[6+j]*(YY-c[14])+c[9+j]*c[12])/c[12]*rz for j in range(3)]; tp=nd/(ra[0]*nn[0]+ra[1]*nn[1]+ra[2]*nn[2]+1e-9); a=a*np.clip((d-tp)/170+.5,0,1)
    a=np.clip(a*(1.+.40*r),0,1)*sm(20.6,20.9,t); l=np.clip(l*1.05+.13*r,0,1)[...,None]; co=np.array([.40,.43,.46],f32)*(1-l)+np.array([1.02,.965,.87],f32)*l; so=cv2.resize(cv2.GaussianBlur(cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),11),(W,H)); kk=c[12]*float(np.clip(1000/max(float(z.mean()),500),0,1)); so=(.35*so+.65*cv2.warpAffine(so,np.float32([[1,0,-.030*kk],[0,1,.055*kk]]),(W,H),borderMode=cv2.BORDER_REPLICATE))*np.where(d<4*float(z.mean()),1.,.45).astype(f32); a=1-(1-np.clip(a,0,1))**1.4; im=im*(1-.58*np.clip(so*1.5,0,1))[...,None]; a=(a*.97)[...,None]; return im*(1-a)+co*a
def toma(T): # T = segundos del vídeo
    t=T-DES
    if T<7.15: return despacho(T)
    if t<8.6:
        im=fin(papel_(t),.45)
        if T<7.95: k=float(sm(7.15,7.95,T)); im=despacho(T)*(1-k)+im*k
        return im
    o,d,c=tierra(t); im=etal(o)
    if t<11.4:
        k=sm(8.6,9.25,t); a,rr=cubre(d,c,t); g=gris(im); lg=cv2.GaussianBlur(g,(0,0),1.5)+.05; q=cv2.resize(cv2.GaussianBlur(cv2.resize(lg,(480,270),interpolation=cv2.INTER_AREA),(0,0),16),(W,H)); som=np.clip((lg/q)**1.25,.30,1.45)[...,None]; pa=np.clip(a*som*np.array([.86,.80,.71],f32)*capa._vi**.4,0,1)
        n=up(nube(200,90,2.2,11,3)); fr=sm(9.0,11.3,t)*3700-500; m=sm(fr+300,fr-300,rr+(n-.5)*900)[...,None]; pa=pa*(1+.28*np.exp(-((rr+(n-.5)*900-fr)/190)**2)*sm(9.1,9.6,t))[...,None]; im=pa*(1-m)+im*m
        if t<9.25: im=papel_(t)*(1-k)+im*k
    return fin(titulo(im,d,c,t),mz(.45,.6,sm(8.6,11,t)))
if __name__=='__main__':
    import sys
    if sys.argv[1]=='cam': # holgura sobre el terreno
        h=np.load(D+'sat/dem10.npy')
        for t in np.arange(9,28,1.): o=camara_(t)[2]; print(round(t,1),[round(x) for x in o],'suelo',round(float(h[int(o[1]/10),int(o[0]/10)])),'c',[round(float(x),1) for x in senda_(t)[3:]])
    else:
        from multiprocessing import Pool; T=[float(x) for x in sys.argv[2].split(',')]
        def g(t): return cv2.resize(toma(t),(640,360),interpolation=cv2.INTER_AREA)
        with Pool(3) as p: r=p.map(g,T,1)
        n=int(sys.argv[1]); r+= [r[0]*0]*(-len(r)%n); cv2.imwrite(D+'p.jpg',(np.vstack([np.hstack(r[i:i+n]) for i in range(0,len(r),n)])[...,::-1]*255).astype('u1'))
