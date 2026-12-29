# fuegot.py: SUSCRÍBETE arde como fluido simulado: temperatura que nace en las letras, sube, se arremolina y se enfría. Guarda la temperatura por fotograma en rel/fuegot.npy
import numpy as np,cv2,sys
from scipy import fft as sf
from PIL import Image,ImageDraw,ImageFont
f32=np.float32; W,H=1920,560; NF=int(sys.argv[1]) if len(sys.argv)>1 else 390; BY=375; X=1800
def texto(gro=5):
    s='SUSCRÍBETE'; F='/tmp/out/f/NewsreaderDisplay-Medium.ttf'; f=ImageFont.truetype(F,300); ws=[f.getlength(c)+34 for c in s]; e=X/sum(ws); f=ImageFont.truetype(F,int(300*e)); im=Image.new('L',(W,H)); d=ImageDraw.Draw(im); x=(W-X)/2
    for c,w in zip(s,ws): d.text((x+17*e,BY),c,255,f,'lm',stroke_width=gro,stroke_fill=255); x+=w*e
    return np.asarray(im,f32)/255
def sim():
    M=texto(); Mb=cv2.GaussianBlur(M,(0,0),1.6); Cn=np.clip(cv2.GaussianBlur(cv2.dilate(M,np.ones((31,31),np.uint8)),(0,0),6)-Mb,0,1); XX,YY=np.meshgrid(np.arange(W,dtype=f32),np.arange(H,dtype=f32)); Z=np.zeros((H,W),f32); u,v,T=Z.copy(),Z.copy(),Z.copy()
    kx=sf.rfftfreq(W)*2*np.pi; ky=sf.fftfreq(H)*2*np.pi; k2=kx[None]**2+ky[:,None]**2; k2[0,0]=1; r=np.random.default_rng(9)
    q=[(lambda a:cv2.resize(a/a.std(),(W,H),interpolation=cv2.INTER_CUBIC))(cv2.GaussianBlur(r.normal(0,1,(H//2,W//2)).astype(f32),(0,0),s)) for s in (9,4,2,1.2,14)]
    rem=lambda a,dx,dy:cv2.remap(a,XX+dx,YY+dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    O=np.lib.format.open_memmap('/tmp/m/rel/fuegot.npy','w+','u1',(NF,H,W))
    for n in range(NF):
        for ss in range(3):
            t=n/30+ss/90; dt=1/90
            fr=np.clip((t*400-(XX-60)+60*q[4])/70,0,1) # prende de izquierda a derecha, 4,8 s
            no=.62+.30*rem(q[0],t*20,t*70)+.34*rem(q[1],-t*30,t*140)+.22*rem(q[2],t*44,t*230)
            T+=dt*30*Mb*fr*np.clip(no,.02,1.6)*np.clip(1.25-T,0,1.3)
            v-=dt*1150*T*(1-.72*Mb); u+=dt*70*T*(1-.8*Mb)
            g=dt*2300*np.clip(T*1.5,0,1)*(1-.7*Mb); u+=g*(rem(q[1],t*10,t*190)*.7+rem(q[2],0,t*260)*.5); v+=g*.5*rem(q[0],9,t*150)
            w=cv2.Sobel(v,5,1,0,ksize=3)/8-cv2.Sobel(u,5,0,1,ksize=3)/8; aw=np.abs(w); gx=cv2.Sobel(aw,5,1,0,ksize=3); gy=cv2.Sobel(aw,5,0,1,ksize=3); l=np.sqrt(gx*gx+gy*gy)+1e-3; u+=dt*30*gy/l*w; v-=dt*30*gx/l*w
            f_=np.exp(-dt*(2.6+7*Mb)); u*=f_; v*=f_
            U,V=sf.rfft2(u,workers=3),sf.rfft2(v,workers=3); di=(kx[None]*U+ky[:,None]*V)/k2; u=sf.irfft2(U-kx[None]*di,s=(H,W),workers=3).astype(f32); v=sf.irfft2(V-ky[:,None]*di,s=(H,W),workers=3).astype(f32)
            mx,my=XX-u*dt,YY-v*dt; T=cv2.remap(T,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT); u,v=cv2.remap(u,mx,my,1),cv2.remap(v,mx,my,1)
            T=np.maximum(T-dt*(1.0+1.6*np.clip((BY-40-YY)/150,0,1.5))*(1-.85*Mb)*(.35+T),0); T*=np.exp(-dt*(3.6*Cn+1.2*Mb)).astype(f32); T=T.astype(f32)
        O[n]=np.clip(T/1.4*255,0,255).astype('u1')
        if n%15==0: print(n,round(float(T.max()),2),round(float(np.abs(v).max())),flush=True)
def color(T): # temperatura 0..1 → luz de fuego
    x=np.clip(T,0,1)[...,None]; return np.concatenate([np.clip(x*2.9,0,1)**1.3*1.25,np.clip((x-.13)*1.75,0,1)**1.5*.95,np.clip((x-.45)*1.7,0,1)**2*.62],-1).astype(f32)
if __name__=='__main__':
    sim(); O=np.load('/tmp/m/rel/fuegot.npy',mmap_mode='r'); o=[]
    for n in [int(NF*k)-1 for k in (.3,.6,1.)]: o.append((np.clip(color(O[n].astype(f32)/255*1.0),0,1)*255)[...,::-1].astype('u1'))
    cv2.imwrite('/tmp/m/p.jpg',np.vstack(o))
