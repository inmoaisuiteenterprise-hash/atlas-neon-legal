# humot.py: las letras del título son humo de un fluido simulado (velocidad sin divergencia, empuje, torbellinos, viento). Guarda densidad y luz por fotograma en rel/humot_{d,l}.npy
import numpy as np,cv2,sys,math
from scipy import fft as sf
from PIL import Image,ImageDraw,ImageFont
f32=np.float32; W,H=1800,900; NF=int((28.0-20.4)*30)+1; X=1300; BY=640; TXT='HUMO VISTO'; SAL='humot'; VEL=620; FINA=6.6
if len(sys.argv)>1 and sys.argv[1]=='oscurna': W,H,NF,X,BY,TXT,SAL,VEL,FINA=1500,800,int(7.6*30),1080,560,'OSCURNA','humos',760,5.2
AM=14. if SAL=='humot' else 15.; TE=1.25 if SAL=='humot' else 1.35
if 1: _=0 # ancho de letras y línea de centro
def texto():
    f=ImageFont.truetype('/tmp/out/f/NewsreaderDisplay-Medium.ttf',300); s=TXT; ws=[f.getlength(c)+30 for c in s]; f=ImageFont.truetype('/tmp/out/f/NewsreaderDisplay-Medium.ttf',int(300*X/sum(ws))); ws=[f.getlength(c)+15 for c in s]; im=Image.new('L',(W,H)); d=ImageDraw.Draw(im); x=(W-sum(ws)+15)/2
    for c,w in zip(s,ws): d.text((x,BY),c,255,f,'lm',stroke_width=5 if SAL=='humot' else 2,stroke_fill=255); x+=w
    return np.asarray(im,f32)/255
def sim():
    YY_=np.arange(H,dtype=f32)[:,None]
    M=texto(); Mb=cv2.GaussianBlur(M,(0,0),2.4); Cn=np.clip(cv2.GaussianBlur(cv2.dilate(M,np.ones((9,61),np.uint8)),(0,0),7)-Mb*1.3,0,1); Cn*=np.clip((YY_-(BY-112))/34,0,1); XX,YY=np.meshgrid(np.arange(W,dtype=f32),np.arange(H,dtype=f32)); u=np.zeros((H,W),f32); v=u.copy(); d=u.copy(); T=u.copy(); alt=np.clip((BY+90-YY)/520,0,1)**.45
    kx=sf.rfftfreq(W)*2*np.pi; ky=sf.fftfreq(H)*2*np.pi; k2=kx[None]**2+ky[:,None]**2; k2[0,0]=1; r=np.random.default_rng(4)
    def rz(s): return cv2.GaussianBlur(r.normal(0,1,(H//4,W//4)).astype(f32),(0,0),s)
    q=[(lambda a:cv2.resize(a/a.std(),(W,H),interpolation=cv2.INTER_CUBIC))(rz(s)) for s in (5,5,14,14,2.2,2.2)]
    Dn=np.lib.format.open_memmap('/tmp/m/rel/%s2_d.npy'%SAL,'w+','u1',(NF,H,W)); Ln=np.lib.format.open_memmap('/tmp/m/rel/%s2_l.npy'%SAL,'w+','u1',(NF,H,W)); pre=0
    for n in range(NF):
        t=n/30
        for ss in range(2):
            dt=1/60; tt=t+ss*dt
            fr=np.clip((tt*VEL-(XX-(W-X)/2)*.62-YY*.0+90*q[2])/260,0,1); ap=np.clip((FINA-tt)/.9,0,1) # se encienden de izquierda a derecha
            no=.72+.42*cv2.remap(q[0],XX+tt*25,YY+tt*60,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); fu=dt*(8.5 if SAL=='humot' else 5.5)*(Mb if TE==1 else cv2.GaussianBlur(Mb,(0,0),2 if SAL=='humot' else 3))*fr*np.clip(no+.55*np.clip(cv2.warpAffine(q[4],np.float32([[1,0,0],[0,1,-tt*70]]),(W,H),borderMode=cv2.BORDER_WRAP),-1.5,1.5),.0,2.2)*ap*(1.25-np.clip(d,0,1.25)); d+=fu; T+=fu*1.15*(1-.5*np.clip(T,0,1)) # nace caliente
            rac=1+.75*np.sin(1.35*tt+.4+XX*.0032)*np.sin(.62*tt+1.1)+1.1*np.exp(-((tt-3.7-XX/2600)/.42)**2)+3.4*float(np.clip((tt-FINA+.45)/.8,0,1)) # rachas que cruzan de lado a lado; la última se lleva el título
            v-=dt*(470*T*(1-.90*Mb)*(1-.5*Cn)-16*np.clip(d-T,0,1)*(1-Mb)); u+=dt*1.55*(118*alt*rac-u)*np.clip(d*1.8,0,1)*(1-.80*Mb*ap) # sube mientras está caliente; al enfriarse lo arrastra el viento, más fuerte cuanto más alto
            g=dt*(420+150*(rac-1))*TE*np.clip(d*2,0,1)*(1-(.75 if TE==1 else .35)*Mb); s1=np.float32([[1,0,-tt*30],[0,1,-tt*85]]); a=cv2.warpAffine(q[0],s1,(W,H),borderMode=cv2.BORDER_WRAP); b=cv2.warpAffine(q[4],s1*np.float32([[1,1,1.5],[1,1,1.5]]),(W,H),borderMode=cv2.BORDER_WRAP); u+=g*(a*.8+b*.5); a=cv2.warpAffine(q[1],s1,(W,H),borderMode=cv2.BORDER_WRAP); v+=g*a*.7
            w=cv2.Sobel(v,cv2.CV_32F,1,0,ksize=3)/8-cv2.Sobel(u,cv2.CV_32F,0,1,ksize=3)/8; aw=np.abs(w); gx=cv2.Sobel(aw,cv2.CV_32F,1,0,ksize=3); gy=cv2.Sobel(aw,cv2.CV_32F,0,1,ksize=3); l=np.sqrt(gx*gx+gy*gy)+1e-3; u+=dt*38*gy/l*w; v-=dt*38*gx/l*w
            fr_=np.exp(-dt*(1.1+(AM*Mb+12*Cn)*ap)); fr_=fr_.astype(f32); u*=fr_; v*=fr_
            U,V=sf.rfft2(u,workers=2),sf.rfft2(v,workers=2); di=(kx[None]*U+ky[:,None]*V)/k2; u=sf.irfft2(U-kx[None]*di,s=(H,W),workers=2).astype(f32); v=sf.irfft2(V-ky[:,None]*di,s=(H,W),workers=2).astype(f32)
            mx,my=XX-(u+(105*alt+16)*(1+.55*math.sin(1.35*tt+.4)*math.sin(.62*tt+1.1)+.9*math.exp(-((tt-3.9)/.6)**2)+2.2*min(1,max(0,(tt-FINA+.45)/.8)))*(1-.95*np.maximum(Mb,np.clip(Cn*1.15,0,1))*ap))*dt,YY-v*dt; # viento de fondo: crece con la altura
            mx=mx.astype(f32); my=my.astype(f32); d=cv2.remap(d,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT); T=np.maximum(cv2.remap(T,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT),0)*float(np.exp(-dt*1.25)); u,v=cv2.remap(u,mx,my,cv2.INTER_LINEAR),cv2.remap(v,mx,my,cv2.INTER_LINEAR)
            d=(np.maximum(d,0)*np.exp(-dt*(.52-.36*Mb+9.*Cn*ap+.75*np.clip((BY-230-YY)/420,0,1)+7*np.clip((XX-W+150)/150,0,1)**2+1.6*float(np.clip((tt-FINA)/.7,0,1))))).astype(f32)
        # luz: sombra propia hacia el sol (arriba a la derecha) y volumen por el gradiente
        p=cv2.resize(d,(W//2,H//2),interpolation=cv2.INTER_AREA); s=np.zeros_like(p); 
        for i in range(1,15): s+=cv2.warpAffine(p,np.float32([[1,0,-i*2.2],[0,1,i*2.8]]),(W//2,H//2))*.8
        s=cv2.resize(cv2.GaussianBlur(s,(0,0),1.2),(W,H)); b=cv2.GaussianBlur(d,(0,0),1.5); gx=cv2.Sobel(b,cv2.CV_32F,1,0,ksize=3)/8; gy=cv2.Sobel(b,cv2.CV_32F,0,1,ksize=3)/8; b0=cv2.GaussianBlur(d,(0,0),5); gx+=.35*(cv2.Sobel(b0,cv2.CV_32F,1,0,ksize=3)/8); re=np.clip(.5+4.2*(-gx*.62+gy*.78),0,1); lu=np.clip((.30+.70*np.exp(-s*.42))*(.55+.75*re),0,1)
        Dn[n]=np.clip((1-np.exp(-d*2.6))*255,0,255).astype('u1'); Ln[n]=(lu*255).astype('u1')
        if n%30==0: print(n,d.max(),np.abs(v).max(),flush=True)
if __name__=='__main__':
    cv2.setNumThreads(2)
    sim(); D=np.load('/tmp/m/rel/%s2_d.npy'%SAL,mmap_mode='r'); L=np.load('/tmp/m/rel/%s2_l.npy'%SAL,mmap_mode='r'); o=[]
    for n in (18,45,75,110,150,215): a=D[n].astype(f32)[...,None]/255; l=L[n].astype(f32)[...,None]/255; im=np.full((H,W,3),(95,100,100),f32)*(1-a)+a*(np.array([120,122,128],f32)+np.array([120,125,130],f32)*l); o.append(cv2.resize(np.clip(im,0,255).astype('u1'),(900,450)))
    cv2.imwrite('/tmp/m/p.jpg',np.vstack([np.hstack(o[i:i+2]) for i in (0,2,4)]))
