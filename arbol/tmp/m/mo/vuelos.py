# vuelos.py: recorridos de cámara sobre la isla real. V[nombre]=función(k 0..1, t s) → (cam, sol, parámetros, tono)
import sys; sys.path.insert(0,'/tmp/m/mo')
from isla import *; from plano3d import senda
TO=dict(exp=.80,sat=.60,gam=1.22)
B=dict(cb=(.30,.35,.40),luz=1.6,amb=.42,ex=1.0,nubes=.6,olas=1.3,bruma=1/24000)
S=lambda *K:senda([tuple(x) for x in K]); V={}
def vuelo(n,K,fov,so,p,to={}): # K: (k, ox,oy,oz, mx,my,mz[, fov])
    g=S(*K); ss=S(*so) if isinstance(so,list) else (lambda k:so)
    def f(k,t):
        q=g(k); s=ss(k); pp={a:(v(k) if callable(v) else v) for a,v in p.items()}; return cam(q[:3],q[3:6],fov(k) if callable(fov) else fov),sol(s[0],s[1]),{**B,**pp,'t':t},to
    m=ss(.5); x={**B,**p}['nubes']; x=x(.5) if callable(x) else x; p.setdefault('sc',(m[0]%360,m[1],x)); V[n]=f
vuelo('h01c',[(0,20800,29500,52000,20800,28900,0),(.22,20900,29900,50000,20900,28600,0),(.62,30500,38500,15000,22000,27000,200),(1,35500,34500,3600,22600,27600,300)],44,(290,19),dict(luz=2.0,nubes=.25,bruma=1/60000,olas=.8))
vuelo('h01d',[(0,17600,40900,430,20500,35800,330),(.35,21300,37000,900,23000,31500,420),(.7,25400,32900,860,22700,28400,400),(1,26200,30600,560,22500,28200,400)],50,(300,15),dict(niebla=.9,techo=330,nubes=.7))
vuelo('h01e',[(0,25900,30050,430,22500,28150,420),(1,25300,29700,470,22420,28100,430)],34,(300,13),dict(niebla=lambda k:1.0+.8*k,techo=430,nubes=.8,bruma=1/16000))
vuelo('h04e',[(0,29500,21500,900,22500,26500,150),(.3,35500,17500,1700,22500,26500,100),(.65,52000,6500,4200,22500,26500,0),(1,82000,-13500,9500,22500,26500,0)],40,(282,16),dict(luz=1.9,nubes=.6,bruma=1/70000,olas=1.0,lejos=600000,ex=1.1))
if __name__=='__main__':
    from multiprocessing import Pool
    def f(a):
        n,k,D=a; c,s,p,to=V[n](k,k*D); c=c.copy(); c[12:]=c[12:]/3; return tono(pinta(c,s,W=640,H=360,ss=2,**p),**{**TO,**to})
    A=[(n,k,5) for n in sys.argv[1].split(',') for k in (0.,.3,.65,1.)]
    with Pool(3) as p: r=p.map(f,A,1)
    cv2.imwrite('/tmp/m/p.jpg',(np.vstack([np.hstack(r[i:i+4]) for i in range(0,len(r),4)])[...,::-1]*255).astype('u1'))
