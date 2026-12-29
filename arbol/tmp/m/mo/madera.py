# madera.py: tabla vieja labrada a azuela, con veta de crecimiento, nudos, grietas y desgaste
import numpy as np,cv2
f32=np.float32
def _r(r,h,w,sy,sx,H,W):
    a=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(f32),(0,0),sigmaX=sx,sigmaY=sy); a=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC); return (a-a.mean())/a.std()
def tabla(W=3000,H=1300,sem=5,juntas=(330,985),nudos=((520,1120,62),(2560,170,54),(2050,1150,40),(860,120,34))):
    r=np.random.default_rng(sem); Y,X=np.mgrid[0:H,0:W].astype(f32); al=np.zeros((H,W,3),f32); hh=np.zeros((H,W),f32); ex=(-60,)+tuple(juntas)+(H+60,)
    fina=_r(r,H,150,.7,1.,H,W); fina2=_r(r,H//2,40,.8,1.,H,W); g1=_r(r,14,18,1.4,1.6,H,W); g2=_r(r,60,26,1.6,1.4,H,W); man=_r(r,20,30,2,2,H,W); lento=_r(r,9,14,1,1.3,H,W)
    for i in range(len(ex)-1): # cada tabla lleva su propia veta
        y0,y1=ex[i],ex[i+1]; m=(Y>=y0)&(Y<y1); q=(Y-(y0+y1)/2+90*(i-.8))/1.; an=q*q/900.*(.55+.2*i)+q*.16+g1*7+g2*1.3+X*.0016*(1-2*(i%2)); osc=np.zeros((H,W),f32)
        for kx,ky,ra in nudos:
            if not y0<=ky<y1: continue
            d=np.sqrt(((X-kx)/2.3)**2+(Y-ky)**2+g2*30); k=np.exp(-(d/(ra*2.0))**2); an=an*(1-k)+k*(d*.42+g2*.6); osc=np.maximum(osc,np.clip((ra*.62-d)/9,0,1))
        f=an*.42; s=f-np.floor(f); tarda=s**2.6*(1-np.clip((s-.93)/.07,0,1)) # madera tardía: sube despacio y cae de golpe
        tarda=cv2.GaussianBlur(tarda,(0,0),1.3); b=np.array([.250,.176,.118],f32)*(1+.07*(i-1)); c=b*(1-.52*tarda[...,None]*(.75+.12*np.clip(man,-2,2))[...,None])*(1+.055*fina+.05*fina2+.10*man+.05*lento)[...,None]; c=c*(1-.72*osc[...,None])+np.array([.030,.017,.010],f32)*osc[...,None]
        al[m]=c[m]; hh[m]=(tarda*1.5+fina*.40+fina2*.5-osc*3+(i-1)*3)[m]
    # golpes de azuela: facetas anchas y suaves
    az=np.zeros((H//4,W//4),f32); hy,hx=np.mgrid[0:H//4,0:W//4].astype(f32)
    for _ in range(150):
        cx,cy=r.uniform(0,W/4),r.uniform(0,H/4); a,b=r.uniform(28,55),r.uniform(16,30); u=(hx-cx)/a; v=(hy-cy)/b; d=np.clip(1-u*u-v*v,0,1); az=np.maximum(az*.97,d*r.uniform(5,11)*(1+.6*u))
    hh-=cv2.resize(cv2.GaussianBlur(az,(0,0),2.2),(W,H),interpolation=cv2.INTER_CUBIC)
    g=np.zeros((H,W),np.uint8)
    for _ in range(26): # grietas de secado, siguen la fibra
        x,y=r.uniform(-100,W),r.uniform(0,H); l=int(r.uniform(16,60)); p=[]; vy=0
        for j in range(l): vy=vy*.85+r.normal(0,.45); y+=vy; x+=9; p.append((x,y))
        for j in range(l-1): cv2.line(g,tuple(int(q*8) for q in p[j]),tuple(int(q*8) for q in p[j+1]),int(230*np.sin(np.pi*(j+.5)/l)**.6),1 if l<42 else 2,cv2.LINE_AA,3)
    g=cv2.GaussianBlur(g,(0,0),.9).astype(f32)/255; hh-=g*7; al*=(1-.8*g)[...,None]
    bx=_r(r,8,90,1,1.6,8,W)[3]
    for y in juntas:
        d=np.abs(Y-y-bx[None]*2.2); s=np.exp(-(d/5.)**2); hh-=20*s+6*np.exp(-(d/20)**2); al*=(1-.9*s)[...,None]*(1-.25*np.exp(-(d/26)**2))[...,None]
    for y in juntas+(H-60,60): # clavos de hierro y su lágrima de óxido
        for x in range(190,W,870):
            x2,y2=x+r.uniform(-40,40),y+(-58 if y>H/2 else 58); d=np.hypot(X-x2,Y-y2); k=np.clip((13-d)/2,0,1); al=al*(1-k[...,None])+np.array([.055,.046,.042],f32)*k[...,None]*(1+.15*fina2[...,None]); hh=hh*(1-k)+k*(4+3*np.sqrt(np.clip(1-(d/14)**2,0,1))); o=np.exp(-((X-x2)/(9+.04*np.clip(Y-y2,0,None)))**2)*np.exp(-np.clip(Y-y2,0,None)/55)*(Y>y2-8)*(1-k); al*=1-o[...,None]*np.array([.35,.55,.68],f32)
    return np.clip(al,.004,1),cv2.GaussianBlur(hh,(0,0),.7)
