# humo06.py: el humo del farol recién apagado sube, la corriente lo lleva a la izquierda y, sobre el expediente 06, se enrosca en un interrogante que se deshace. Fluido 2D (mismo motor que humot.py)
import numpy as np,cv2,math,sys
from scipy import fft as sf
from PIL import Image,ImageDraw,ImageFont
f32=np.float32; W,H=1240,800; NF=270; BX,BY=1050,330 # boca del farol en este lienzo
def sm(a,b,x): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
def curva(P,n=400): # spline por los puntos, a paso constante
    P=np.array(P,float); t=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; from scipy.interpolate import CubicSpline as C; f=C(t,P); q=f(np.linspace(0,t[-1],n)); return q
COLA=[(1050, 330), (1045, 280), (1012, 236), (930, 222), (830, 250), (730, 300), (638, 355)]; IZQ=[(638, 355), (607, 295), (543, 268), (472, 283), (429, 330), (422, 379)]; DER=[(638, 355), (642, 410), (606, 464), (552, 502), (525, 541), (520, 588)]; PUNTO=(520, 670)
def trazo(): # un solo hilo de humo: boca del farol, hombro del signo y, desde ahí, hacia los dos lados. Devuelve grosor y hora de llegada
    M=np.zeros((H,W),f32); A=np.full((H,W),9.,f32); D0=np.full((H,W),1e9,f32); YY,XX=np.mgrid[0:H,0:W].astype(f32)
    for P,t0,t1,w0,w1 in ((COLA,.40,1.85,8,15),(IZQ,1.75,2.85,17,19),(DER,1.75,2.95,18,11)):
        q=curva(P,200); tg=np.gradient(q,axis=0); no=np.stack([-tg[:,1],tg[:,0]],1)/np.hypot(*tg.T)[:,None]; L=np.hypot(*np.diff(q,axis=0).T).sum()
        for h_ in range(3): # tres hebras que se cruzan, no un cordón macizo
            for i,(x,y) in enumerate(q):
                k=i/199; w=w0+(w1-w0)*k; o=w*(.72 if P is COLA else .98)*math.sin(k*L/46+h_*2.09+(0 if P is not IZQ else 1.1)); x_,y_=x+no[i,0]*o,y+no[i,1]*o; g=w*(.40 if P is COLA else .31)*(1+.32*math.sin(k*L/29+h_*1.7)); dd=np.hypot(XX-x_,YY-y_); M=np.maximum(M,np.clip((g-dd)/3+.5,0,1)*(.6 if P is COLA else 1)); m=dd<D0; A[m]=t0+(t1-t0)*k+.10*h_; D0=np.minimum(D0,dd)
    dd=np.hypot(XX-PUNTO[0],YY-PUNTO[1]); an=np.linspace(0,2*math.pi*1.6,90); M=np.maximum(M,np.max([np.clip((6.5+2.5*math.sin(a_*1.3)-np.hypot(XX-PUNTO[0]-(3+2.05*a_)*math.cos(a_+.6),YY-PUNTO[1]-(3+2.05*a_)*.88*math.sin(a_+.6)))/3+.5,0,1) for a_ in an],0)); m=dd<60; A[m]=2.95+dd[m]*.022; A=cv2.GaussianBlur(np.minimum(A,4.2),(0,0),5); so=np.clip(1-XX/1.,0,1)*0+np.clip((XX-652)/60,0,1); return M.astype(f32),A,so.astype(f32) # so: cola suelta, ondula más
def sim():
    r=np.random.default_rng(6); XX,YY=np.meshgrid(np.arange(W,dtype=f32),np.arange(H,dtype=f32)); u=np.zeros((H,W),f32); v=u.copy(); d=u.copy(); T=u.copy(); kx=sf.rfftfreq(W)*2*np.pi; ky=sf.fftfreq(H)*2*np.pi; k2=kx[None]**2+ky[:,None]**2; k2[0,0]=1
    q=[(lambda a:cv2.resize(a/a.std(),(W,H),interpolation=cv2.INTER_CUBIC))(cv2.GaussianBlur(r.normal(0,1,(H//4,W//4)).astype(f32),(0,0),s)) for s in (5,5,14,14,2.2,2.2)]
    M,A,so=trazo(); Mb=cv2.GaussianBlur(M,(0,0),2.4); Mg=Mb*(1-.75*so); Cn=np.clip(cv2.GaussianBlur(cv2.dilate(M,np.ones((61,61),np.uint8)),(0,0),8)-Mb*1.3,0,1)*(1-so)
    Dn=np.lib.format.open_memmap('/tmp/m/rel/humo06_d.npy','w+','u1',(NF,H,W)); Ln=np.lib.format.open_memmap('/tmp/m/rel/humo06_l.npy','w+','u1',(NF,H,W))
    for n in range(NF):
        for ss in range(2):
            dt=1/60; tt=n/30+ss*dt
            em=float(sm(0,.12,tt)*(.60*math.exp(-tt/.8)+.16*(1-sm(3.4,6.0,tt)))) # bocanada y luego hilo
            g=np.exp(-((XX-BX-4*math.sin(tt*5))/15)**2-((YY-BY)/9)**2); d+=g*em*dt*16; T+=g*em*dt*17
            fo=1-float(sm(6.3,7.3,tt)); so_=1-float(sm(2.9,4.5,tt)) # el signo aguanta; la cola se deshace antes
            v-=dt*(430*T*(1-.80*Mg)*(1-.5*Cn)-10*np.clip(d-T,0,1)*(1-Mg)); al=np.clip((640-YY)/500,0,1); vi=-(16+95*al**.8)*(1+.35*math.sin(1.1*tt+.5)) # corriente hacia la izquierda, mayor arriba
            u+=dt*1.7*(vi-u)*np.clip(d*2,0,1)*(1-.8*fo*Mg)
            no=np.clip(.75+.4*cv2.remap(q[0],XX+tt*20,YY+tt*50,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP),0,2)
            fr=np.clip((tt-A-.10*q[2]*.6)/.45,0,1); fu=dt*5.6*fo*Mb*np.clip(.72+.55*cv2.remap(q[2],XX+tt*30,YY+tt*46,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP),.12,1.7)*(1-so*(1-so_))*fr*no*(1.0-np.clip(d,0,1.0)); d+=fu; T+=fu*.8*(1-.5*np.clip(T,0,1))
            s1=np.float32([[1,0,tt*26],[0,1,-tt*70]]); a=cv2.warpAffine(q[0],s1,(W,H),borderMode=cv2.BORDER_WRAP); b=cv2.warpAffine(q[4],s1,(W,H),borderMode=cv2.BORDER_WRAP); c=cv2.warpAffine(q[1],s1,(W,H),borderMode=cv2.BORDER_WRAP); G=dt*400*np.clip(d*2,0,1)*(1.25-.25*Mg); u+=G*(a*.8+b*.45); v+=G*c*.7
            w=cv2.Sobel(v,5,1,0,ksize=3)/8-cv2.Sobel(u,5,0,1,ksize=3)/8; aw=np.abs(w); gx=cv2.Sobel(aw,5,1,0,ksize=3); gy=cv2.Sobel(aw,5,0,1,ksize=3); l=np.sqrt(gx*gx+gy*gy)+1e-3; u+=dt*34*gy/l*w; v-=dt*34*gx/l*w
            k=np.exp(-dt*(1.0+(7.5*Mg+3.*Cn)*fo)).astype(f32); u*=k; v*=k
            U,V=sf.rfft2(u,workers=2),sf.rfft2(v,workers=2); di=(kx[None]*U+ky[:,None]*V)/k2; u=sf.irfft2(U-kx[None]*di,s=(H,W),workers=2).astype(f32); v=sf.irfft2(V-ky[:,None]*di,s=(H,W),workers=2).astype(f32)
            mx=(XX-(u+vi*.35*(1-.86*np.maximum(Mg,np.clip(Cn*.8,0,1))*fo))*dt).astype(f32); my=(YY-v*dt).astype(f32); d=cv2.remap(d,mx,my,cv2.INTER_CUBIC); T=np.maximum(cv2.remap(T,mx,my,cv2.INTER_LINEAR),0)*float(np.exp(-dt*1.5)); u,v=cv2.remap(u,mx,my,cv2.INTER_LINEAR),cv2.remap(v,mx,my,cv2.INTER_LINEAR)
            bo=np.clip((90-np.minimum(np.minimum(XX,W-1-XX),YY))/90,0,1)**2; d=(np.maximum(d,0)*np.exp(-dt*(.50-.34*Mg*fo+2.6*Cn*fo+1.1*(1-fo)+6*bo))).astype(f32)
        p=cv2.resize(d,(W//2,H//2),interpolation=cv2.INTER_AREA); s=np.zeros_like(p) # luz: el aplique de la pared, arriba, y la lámpara, a la izquierda
        for i in range(1,13): s+=cv2.warpAffine(p,np.float32([[1,0,i*2.0],[0,1,i*2.6]]),(W//2,H//2))*.8
        s=cv2.resize(cv2.GaussianBlur(s,(0,0),1.2),(W,H)); b=cv2.GaussianBlur(d,(0,0),1.5); gx=cv2.Sobel(b,5,1,0,ksize=3)/8; gy=cv2.Sobel(b,5,0,1,ksize=3)/8; re=np.clip(.5+4.2*(gx*.62+gy*.78),0,1); lu=np.clip((.30+.70*np.exp(-s*.42))*(.55+.75*re),0,1)
        Dn[n]=np.clip((1-np.exp(-d*2.6))*255,0,255).astype('u1'); Ln[n]=(lu*255).astype('u1')
        if n%30==0: print(n,round(float(d.max()),2),round(float(np.abs(v).max())),flush=True)
if __name__=='__main__':
    cv2.setNumThreads(3); sim()
