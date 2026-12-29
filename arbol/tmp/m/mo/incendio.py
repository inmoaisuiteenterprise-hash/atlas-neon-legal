# incendio.py: toda la palabra arde en una sola simulación (temperatura, humo, viento común) → rel/inc_{capa}.npy (fotogramas, alto, ancho, 2)
import numpy as np,cv2,sys; sys.path.insert(0,'/tmp/m/mo'); cv2.setNumThreads(1)
from scipy import fft as sf
import letras_fuego as LF, quema as Q
PRUEBA=len(sys.argv)>3; f32=np.float32; K=180; MX,ARR,ABA=170,300,70 # px por letra y márgenes
L_,AN=LF.puntos_(Q.TXT); W=sf.next_fast_len(int((AN+.4)*K+2*MX)); H=sf.next_fast_len(int(1.35*K+ARR+ABA)); H+=H%2; W+=W%2
Y0=ARR+int(1.12*K) # fila de la línea base (y=0)
def px(q): return q[...,0]*K+W/2, Y0-q[...,1]*K
ENC=lambda qx:.45+4.0*(qx/AN+.5)            # cuándo prende
MUR=lambda qx:9.0+1.7*(qx/AN+.5)            # cuándo se apaga
def sim(capa,n0=0,n1=405,paso=1):
    r=np.random.default_rng(50+capa); X,Y=np.meshgrid(np.arange(W,dtype=f32),np.arange(H,dtype=f32)); rem=lambda a,dx,dy,b=cv2.BORDER_WRAP:cv2.remap(a,X+dx,Y+dy,1,borderMode=b)
    kx=sf.rfftfreq(W)*2*np.pi; ky=sf.fftfreq(H)*2*np.pi; k2=(kx[None]**2+ky[:,None]**2).astype(f32); k2[0,0]=1
    def ru(s): a=cv2.GaussianBlur(np.tile(r.normal(0,1,(H//2,W//2)).astype(f32),(1,1)),(0,0),s,borderType=cv2.BORDER_REFLECT); return cv2.resize(a/a.std(),(W,H),interpolation=cv2.INTER_CUBIC)
    q=[ru(s) for s in (22,9,4,1.8)]
    S=np.zeros((H,W),f32); QX=np.zeros((H,W),f32)
    P=np.concatenate(L_); x,y=px(P); o=r.permutation(len(P))
    for i in o:
        d2=((X-x[i]-r.uniform(-4,4))/r.uniform(6,10))**2; ya=int(y[i]); a,b=max(0,ya-26),ya+27; s_=f32(r.uniform(.65,1.05))*np.exp(-d2[a:b]-((Y[a:b]-y[i]-r.uniform(-3,3))/r.uniform(4.5,7.))**2); S[a:b]=np.maximum(S[a:b],s_)
    QX=(X-W/2)/K; en,mu=(ENC(QX) if not PRUEBA else QX*0),MUR(QX); vi=[.5+.5*np.clip(q[1],-1.6,1.6)/1.6,.5+.5*np.clip(q[0],-1.6,1.6)/1.6]
    u=np.zeros((H,W),f32); v=u.copy(); T=u.copy(); Z=u.copy(); bo=np.clip(np.minimum(np.minimum(X,W-X)/40,np.minimum(Y/60,(H-Y)/8)),0,1)
    O=np.lib.format.open_memmap(f'/tmp/m/rel/inc_{capa}.npy','w+','u1',(n1,H,W,2)); SS=3; dt=1/30/SS
    for n in range(n1):
        aT=np.zeros((H,W),f32); aZ=np.zeros((H,W),f32)
        for ss in range(SS):
            t=n/30+ss*dt; vt=float(LF.viento(t))*330 # viento común, px/s
            e=np.clip((t-en-.35*vi[0])/.8,0,1); m=np.clip((t-mu-1.0*vi[0]+.2)/1.5,0,1); act=e*(1+.55*np.exp(-((t-en-.8)/.5)**2))*(1-m)**1.3
            fl=np.clip(.80+.40*rem(q[1],-t*35,t*45)+.24*rem(q[0],t*18,-t*15)+.50*rem(q[2],t*50,t*90)+.22*rem(q[3],-t*30,t*80),.16,2.)
            T+=dt*34*S*act*fl*np.clip(1.4-T,0,1.4); Z+=dt*(2.0*S*act+1.1*S*e*np.clip(m*4,0,1)*np.clip(1-(t-mu-2.2)/2.2,0,1))
            tw=np.clip(T*1.8,0,1); v-=dt*(2700*T+95*np.clip(Z,0,1.5)); u+=dt*(vt-u)*2.2
            tu=dt*tw; u+=tu*(1050*rem(q[1],t*30,t*190)+900*rem(q[2],-t*40,t*230)+520*rem(q[3],0,t*260)); v+=tu*(520*rem(q[1],333,t*170)+420*rem(q[2],777,t*230))
            w=cv2.Sobel(v,5,1,0)/8-cv2.Sobel(u,5,0,1)/8; aw=np.abs(w); gx=cv2.Sobel(aw,5,1,0); gy=cv2.Sobel(aw,5,0,1); l=np.sqrt(gx*gx+gy*gy)+1e-3; u+=dt*6*gy/l*w; v-=dt*6*gx/l*w
            f=np.exp(-dt*5.0)*(.7+.3*bo); u*=f; v*=f; U,V=sf.rfft2(u),sf.rfft2(v); di=(kx[None]*U+ky[:,None]*V)/k2; u=sf.irfft2(U-kx[None]*di,s=(H,W)).astype(f32); v=sf.irfft2(V-ky[:,None]*di,s=(H,W)).astype(f32)
            mx,my=X-u*dt,Y-v*dt; T=np.maximum(cv2.remap(T,mx,my,cv2.INTER_CUBIC),0); Z=np.maximum(cv2.remap(Z,mx,my,1),0); u,v=cv2.remap(u,mx,my,1),cv2.remap(v,mx,my,1)
            T=(np.maximum(T-dt*(2.2+3.0*T**3),0)*np.exp(-dt*2.2)*bo).astype(f32); Z=(Z*np.exp(-dt*.55)*bo).astype(f32); aT+=T/SS; aZ+=Z/SS
        O[n,...,0]=np.clip(aT/1.3*255,0,255); O[n,...,1]=np.clip(aZ/1.6*255,0,255)
        if n%15==0: print(n,round(float(T.max()),2),round(float(-v.min())),flush=True)
def luz_llama(T,ex=1.): # radiancia de cuerpo negro aproximada + respuesta de cámara: naranja en los bordes, amarillo y casi blanco en el corazón
    L=np.clip(T,0,1.2)**2.3*5.2*ex; return 1-np.exp(-L[...,None]*np.array([1.,.36,.070],f32))
if __name__=='__main__': print(W,H,Y0,AN,flush=True); sim(int(sys.argv[1]),0,int(sys.argv[2]))
