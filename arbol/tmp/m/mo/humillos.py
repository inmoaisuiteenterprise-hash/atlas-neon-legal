# humillos.py: ocho hilos de humo frío simulados (fluido) → rel/humillos.npy (8, fotogramas, 420, 160, [densidad, luz]). Salen de la hierba recién apagada.
import numpy as np,cv2
from scipy import fft as sf
f32=np.float32; K=8; w1=160; W=K*w1; H=448; NF=200; PRE=110; by=425
def sim():
    XX,YY=np.meshgrid(np.arange(W,dtype=f32),np.arange(H,dtype=f32)); u=np.zeros((H,W),f32); v=u.copy(); d=u.copy(); r=np.random.default_rng(21); kx=sf.rfftfreq(W)*2*np.pi; ky=sf.fftfreq(H)*2*np.pi; k2=kx[None]**2+ky[:,None]**2; k2[0,0]=1
    q=[(lambda a:cv2.resize(a/a.std(),(W,H),interpolation=cv2.INTER_CUBIC))(cv2.GaussianBlur(r.normal(0,1,(H//2,W//2)).astype(f32),(0,0),s)) for s in (14,6,2.5)]; rem=lambda a,dx,dy:cv2.remap(a,XX+f32(dx),YY+f32(dy),1,borderMode=cv2.BORDER_WRAP)
    S=np.zeros((H,W),f32)
    for k in range(K):
        for j in range(3): x=(k+.5)*w1+(j-1)*11+r.uniform(-4,4); S+=r.uniform(.5,1.)*np.exp(-((XX-x)/5.)**2-((YY-by)/4.)**2)
    bo=np.clip(np.minimum(XX%w1,w1-XX%w1)/14,0,1); fin=np.clip((H-YY-6)/8,0,1)
    O=np.lib.format.open_memmap('/tmp/m/rel/humillos.npy','w+','u1',(K,NF,420,w1,2))
    for n in range(-PRE,NF):
        for ss in range(2):
            dt=1/60; t=(n+PRE)/30+ss*dt; no=np.clip(.7+.5*rem(q[1],t*20,t*45)+.4*rem(q[0],-t*30,9),.03,2); d+=dt*16*S*no; v-=dt*(760*np.clip(d,0,1.2)+300*S); g=dt*420*np.clip(d*4,0,1); u+=g*(.8*rem(q[0],t*12,t*120)+.7*rem(q[1],0,t*160)+.25*rem(q[2],3,t*190)); v+=g*.4*rem(q[1],50,t*140)
            w=cv2.Sobel(v,5,1,0)/8-cv2.Sobel(u,5,0,1)/8; aw=np.abs(w); gx=cv2.Sobel(aw,5,1,0); gy=cv2.Sobel(aw,5,0,1); l=np.sqrt(gx*gx+gy*gy)+1e-3; u+=dt*20*gy/l*w; v-=dt*20*gx/l*w
            f=np.exp(-dt*1.2)*(.86+.14*bo); u*=f; v*=f; U,V=sf.rfft2(u),sf.rfft2(v); di=(kx[None]*U+ky[:,None]*V)/k2; u=sf.irfft2(U-kx[None]*di,s=(H,W)).astype(f32); v=sf.irfft2(V-ky[:,None]*di,s=(H,W)).astype(f32)
            mx,my=XX-u*dt,YY-v*dt; d=cv2.remap(d,mx,my,cv2.INTER_CUBIC); u,v=cv2.remap(u,mx,my,1),cv2.remap(v,mx,my,1); d=(np.maximum(d,0)*np.exp(-dt*(.28+2.2*np.clip((170-YY)/170,0,1)**2))*(bo**.12)*fin).astype(f32)
        if n>=0:
            s=np.zeros_like(d)
            for i in range(1,9): s+=cv2.warpAffine(d,np.float32([[1,0,-i*3.],[0,1,i*4.]]),(W,H))
            b=cv2.GaussianBlur(d,(0,0),2.); gx=cv2.Sobel(b,5,1,0)/8; gy=cv2.Sobel(b,5,0,1)/8; lu=np.clip((.35+.65*np.exp(-s*.35))*(.6+3.5*np.clip(-gx*.6+gy*.78,-.12,.2)),0,1); a=1-np.exp(-d*2.4)
            for k in range(K): O[k,n,:,:,0]=(a[14:434,k*w1:(k+1)*w1]*255); O[k,n,:,:,1]=(lu[14:434,k*w1:(k+1)*w1]*255)
        if n%50==0: print(n,round(float(d.max()),2),round(float(np.abs(v).max())),flush=True)
if __name__=='__main__':
    sim(); O=np.load('/tmp/m/rel/humillos.npy',mmap_mode='r'); cv2.imwrite('/tmp/m/p2.jpg',np.vstack([np.hstack([(O[k,n,:,:,0]/255.*(60+190*(O[k,n,:,:,1]/255.))) for k in range(K)]) for n in (0,90,199)]))
