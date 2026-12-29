# hogueras.py: doce hogueras simuladas (fluido con temperatura) → rel/hogueras.npy (12, fotogramas, 200, 128). Con ellas se escriben las letras.
import numpy as np,cv2,sys
from scipy import fft as sf
f32=np.float32; K=12; w1=128; H=256; W=K*w1; NF=int(sys.argv[1]) if __name__=='__main__' and len(sys.argv)>1 else 240; PRE=30
def sim():
    XX,YY=np.meshgrid(np.arange(W,dtype=f32),np.arange(H,dtype=f32)); u=np.zeros((H,W),f32); v=u.copy(); T=u.copy(); r=np.random.default_rng(5); by=218
    kx=sf.rfftfreq(W)*2*np.pi; ky=sf.fftfreq(H)*2*np.pi; k2=kx[None]**2+ky[:,None]**2; k2[0,0]=1
    q=[(lambda a:cv2.resize(a/a.std(),(W,H),interpolation=cv2.INTER_CUBIC))(cv2.GaussianBlur(r.normal(0,1,(H//2,W//2)).astype(f32),(0,0),s)) for s in (10,5,2.5)]; rem=lambda a,dx,dy:cv2.remap(a,XX+dx,YY+dy,1,borderMode=cv2.BORDER_WRAP)
    S=np.zeros((H,W),f32); pal=np.zeros((H,W),f32)
    for k in range(K):
        cx=(k+.5)*w1
        for j in range(5): x=cx+(j-2)*9+r.uniform(-3,3); S+=r.uniform(.6,1.)*np.exp(-((XX-x)/6.5)**2-((YY-by-r.uniform(-3,3))/5.)**2)
    S=np.clip(S,0,1); borde=np.clip(np.minimum(XX%w1,w1-XX%w1)/10,0,1)
    O=np.lib.format.open_memmap('/tmp/m/rel/hogueras.npy','w+','u1',(K,NF,200,w1))
    for n in range(-PRE,NF):
        for ss in range(4):
            t=(n+PRE)/30+ss/120; dt=1/120; no=np.clip(.75+.45*rem(q[1],t*30,t*60)+.4*rem(q[0],-t*50,t*20),.05,2)
            T+=dt*34*S*no*np.clip(1.35-T,0,1.4); v-=dt*2500*T; tur=dt*2600*np.clip(T*1.6,0,1); u+=tur*(.8*rem(q[1],t*20,t*330)+.6*rem(q[2],0,t*380)); v+=tur*.35*rem(q[0],7,t*300)
            w=cv2.Sobel(v,5,1,0)/8-cv2.Sobel(u,5,0,1)/8; aw=np.abs(w); gx=cv2.Sobel(aw,5,1,0); gy=cv2.Sobel(aw,5,0,1); l=np.sqrt(gx*gx+gy*gy)+1e-3; u+=dt*14*gy/l*w; v-=dt*14*gx/l*w
            f=math_exp=np.exp(-dt*2.2)*(.8+.2*borde); u*=f; v*=f; U,V=sf.rfft2(u),sf.rfft2(v); di=(kx[None]*U+ky[:,None]*V)/k2; u=sf.irfft2(U-kx[None]*di,s=(H,W)).astype(f32); v=sf.irfft2(V-ky[:,None]*di,s=(H,W)).astype(f32)
            mx,my=XX-u*dt,YY-v*dt; T=cv2.remap(T,mx,my,cv2.INTER_CUBIC); u,v=cv2.remap(u,mx,my,1),cv2.remap(v,mx,my,1); T=(np.maximum(T-dt*(1.5+1.2*T*T),0)*np.exp(-dt*np.clip((by-70-YY)/40,0,4))*borde**.3).astype(f32)
        if n>=0: 
            a=np.clip(T/1.25*255,0,255).astype('u1')[40:240]
            for k in range(K): O[k,n]=a[:,k*w1:(k+1)*w1]
        if n%30==0: print(n,T.max(),np.abs(v).max(),flush=True)
def color(T): # temperatura 0..1 → luz de llama (rojo hondo, naranja, amarillo, casi blanco)
    x=np.clip(T,0,1.2)[...,None]; return np.concatenate([1.5*np.clip(x*1.9,0,1)**1.7,1.15*np.clip((x-.16)*1.35,0,1)**1.6,.62*np.clip((x-.48)*1.7,0,1)**2.],-1).astype(f32)
if __name__=='__main__':
    sim(); O=np.load('/tmp/m/rel/hogueras.npy',mmap_mode='r')
    cv2.imwrite('/tmp/m/p.jpg',np.vstack([np.hstack([(np.clip(color(O[k,n]/255.),0,1)*255)[...,::-1].astype('u1') for k in range(K)]) for n in (5,25,45,NF-1)]))
