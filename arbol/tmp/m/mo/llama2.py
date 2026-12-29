# llama2.py: la llama que prende en el tizón, vista de cerca (mismo fluido que incendio.py) → rel/llama2_{capa}.npy (90, 700, 760)
import numpy as np,cv2,sys; cv2.setNumThreads(1)
from scipy import fft as sf
f32=np.float32; W,H=768,768; NF=90; by=640
def sim(c):
    r=np.random.default_rng(80+c); X,Y=np.meshgrid(np.arange(W,dtype=f32),np.arange(H,dtype=f32)); kx=sf.rfftfreq(W)*2*np.pi; ky=sf.fftfreq(H)*2*np.pi; k2=(kx[None]**2+ky[:,None]**2).astype(f32); k2[0,0]=1
    ru=lambda s:(lambda a:cv2.resize(a/a.std(),(W,H),interpolation=cv2.INTER_CUBIC))(cv2.GaussianBlur(r.normal(0,1,(H//4,W//4)).astype(f32),(0,0),s,borderType=cv2.BORDER_REFLECT)); q=[ru(s) for s in (14,6,2.6,1.2)]; rem=lambda a,dx,dy:cv2.remap(a,X+f32(dx),Y+f32(dy),1,borderMode=cv2.BORDER_WRAP)
    S=np.zeros((H,W),f32)
    for j in range(16): x=W/2+(j-7.5)*19+r.uniform(-6,6); y=by+(x-W/2)*.22; S=np.maximum(S,f32(r.uniform(.5,1.)*(1-.55*(abs(j-7.5)/7.5)**2))*np.exp(-((X-x)/21.)**2-((Y-y)/8.)**2))
    u=np.zeros((H,W),f32); v=u.copy(); T=u.copy(); bo=np.clip(np.minimum(np.minimum(X,W-X)/40,np.minimum(Y/90,(H-Y)/10)),0,1); O=np.lib.format.open_memmap(f'/tmp/m/rel/llama2_{c}.npy','w+','u1',(NF,700,W)); dt=1/150
    for n in range(NF):
        e=min(1,(n+4)/16)**1.2; A=0
        for ss in range(5):
            t=n/30+ss*dt; fl=np.clip(.62+.60*rem(q[1],t*30,t*70)+.45*rem(q[0],-t*50,9)+.25*rem(q[2],t*40,t*120),.08,2.)
            T+=dt*46*S*e*fl*np.clip(1.4-T,0,1.4); v-=dt*6500*T; u+=dt*90*np.clip(T,0,1); g=dt*np.clip(T*1.8,0,1); u+=g*(1150*rem(q[1],t*30,t*330)+1000*rem(q[2],-t*40,t*400)+650*rem(q[3],0,t*430)); v+=g*(600*rem(q[1],333,t*300)+450*rem(q[2],177,t*380))
            w=cv2.Sobel(v,5,1,0)/8-cv2.Sobel(u,5,0,1)/8; aw=np.abs(w); gx=cv2.Sobel(aw,5,1,0); gy=cv2.Sobel(aw,5,0,1); l=np.sqrt(gx*gx+gy*gy)+1e-3; u+=dt*8*gy/l*w; v-=dt*8*gx/l*w
            f=np.exp(-dt*3.0)*(.7+.3*bo); u*=f; v*=f; U,V=sf.rfft2(u),sf.rfft2(v); di=(kx[None]*U+ky[:,None]*V)/k2; u=sf.irfft2(U-kx[None]*di,s=(H,W)).astype(f32); v=sf.irfft2(V-ky[:,None]*di,s=(H,W)).astype(f32)
            mx,my=X-(u+70)*dt,Y-(v-230)*dt; T=np.maximum(cv2.remap(T,mx,my,cv2.INTER_CUBIC),0); u,v=cv2.remap(u,mx,my,1),cv2.remap(v,mx,my,1); T=(np.maximum(T-dt*(1.3+2.2*T**2.),0)*np.exp(-dt*1.3)*bo).astype(f32); A=A+T/5
        O[n]=np.clip(A/1.3*255,0,255)[:700]
sim(int(sys.argv[1]))
