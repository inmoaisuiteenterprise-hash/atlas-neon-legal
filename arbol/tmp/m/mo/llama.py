# llama.py: llama pequeña que prende a lo largo de un tizón (fluido con temperatura a buena resolución) → rel/llama.npy (90, 640, 768). Se dibuja sin ampliar.
import numpy as np,cv2
from scipy import fft as sf
f32=np.float32; W,H=768,720; NF=90; by=640
def sim():
    XX,YY=np.meshgrid(np.arange(W,dtype=f32),np.arange(H,dtype=f32)); u=np.zeros((H,W),f32); v=u.copy(); T=u.copy(); r=np.random.default_rng(9); kx=sf.rfftfreq(W)*2*np.pi; ky=sf.fftfreq(H)*2*np.pi; k2=kx[None]**2+ky[:,None]**2; k2[0,0]=1
    q=[(lambda a:cv2.resize(a/a.std(),(W,H),interpolation=cv2.INTER_CUBIC))(cv2.GaussianBlur(r.normal(0,1,(H//4,W//4)).astype(f32),(0,0),s)) for s in (16,7,3)]; rem=lambda a,dx,dy:cv2.remap(a,XX+f32(dx),YY+f32(dy),1,borderMode=cv2.BORDER_WRAP)
    S=np.zeros((H,W),f32)
    for j in range(15): x=W/2+(j-7)*22+r.uniform(-7,7); y=by+(x-W/2)*.22; S+=r.uniform(.45,1.)*np.exp(-((XX-x)/13.)**2-((YY-y)/9.)**2)*(1-.5*abs(j-7)/7)
    S=np.clip(S,0,1); bo=np.clip(np.minimum(XX,W-XX)/30,0,1); O=np.lib.format.open_memmap('/tmp/m/rel/llama.npy','w+','u1',(NF,640,W))
    for n in range(NF):
        e=min(1,(n+4)/26)**1.3
        for ss in range(6):
            dt=1/180; t=n/30+ss*dt; no=np.clip(.62+.6*rem(q[1],t*30,t*80)+.4*rem(q[0],-t*50,9),.0,2); T+=dt*36*S*no*e*np.clip(1.35-T,0,1.4); v-=dt*4200*T; g=dt*2600*np.clip(T*1.6,0,1); u+=g*(.75*rem(q[0],t*20,t*420)+.45*rem(q[1],0,t*620)+.18); v+=g*.3*rem(q[0],70,t*380)
            w=cv2.Sobel(v,5,1,0)/8-cv2.Sobel(u,5,0,1)/8; aw=np.abs(w); gx=cv2.Sobel(aw,5,1,0); gy=cv2.Sobel(aw,5,0,1); l=np.sqrt(gx*gx+gy*gy)+1e-3; u+=dt*9*gy/l*w; v-=dt*9*gx/l*w
            f=np.exp(-dt*1.9)*(.8+.2*bo); u*=f; v*=f; U,V=sf.rfft2(u),sf.rfft2(v); di=(kx[None]*U+ky[:,None]*V)/k2; u=sf.irfft2(U-kx[None]*di,s=(H,W)).astype(f32); v=sf.irfft2(V-ky[:,None]*di,s=(H,W)).astype(f32)
            mx,my=XX-u*dt,YY-v*dt; T=cv2.remap(T,mx,my,cv2.INTER_CUBIC); T=T+.10*(cv2.GaussianBlur(T,(0,0),1.6)-T); u,v=cv2.remap(u,mx,my,1),cv2.remap(v,mx,my,1); T=(np.maximum(T-dt*(1.5+1.5*T*T),0)*bo**.2*np.clip((H-YY-4)/20,0,1)).astype(f32)
        O[n]=np.clip(T/1.25*255,0,255).astype('u1')[60:700]
        if n%15==0: print(n,T.max(),np.abs(v).max(),flush=True)
if __name__=='__main__':
    from hogueras import color
    sim(); O=np.load('/tmp/m/rel/llama.npy',mmap_mode='r'); cv2.imwrite('/tmp/m/p2.jpg',np.hstack([(np.clip(color(O[n]/255.),0,1)*255)[...,::-1].astype('u1') for n in (12,26,50,80)]))
