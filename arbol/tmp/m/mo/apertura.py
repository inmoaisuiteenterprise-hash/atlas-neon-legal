# apertura.py: sonido del comienzo (T = segundos del vídeo): despacho → carpeta → mapa → la isla que se levanta → vuelo → título de humo. Cintas CC0 y graves propios.
import numpy as np
from scipy.signal import butter,sosfilt
from cintas import *
db=lambda x:10**(x/20)
def apertura(dur=33.4):
    N=int(dur*SR); t=np.arange(N)/SR; O=np.zeros((2,N),f32); ramp=lambda *p: np.interp(t,[q[0] for q in p],[q[1] for q in p])
    def pon(x,a,pan=0.):
        i=int(a*SR); n=min(len(x),N-i); p=np.broadcast_to(pan,len(x))[:n]; th=(p+1)*np.pi/4; O[0,i:i+n]+=x[:n]*np.cos(th)*1.2; O[1,i:i+n]+=x[:n]*np.sin(th)*1.2
    def cama(nom,s,hp,lp,d,env): O[:]+=lecho(nom,s,dur,hp,lp,db(d))*env
    def aire(a,d,nivel,f0,f1,forma,pan=.5,sem=3): # aire liso cuyo brillo sube: sin notas ni silbidos
        k=int(d*SR); u=np.arange(k)/k; r=np.random.default_rng(sem)
        for q in (0,1):
            w=sosfilt(butter(1,90,'high',fs=SR,output='sos'),r.standard_normal(k+4096)); b=[sosfilt(butter(2,c,'low',fs=SR,output='sos'),w)[4096:]*np.sqrt(500/c) for c in np.geomspace(f0,f1,6)]; z=u*5; x=sum(y*np.clip(1-np.abs(z-n),0,1) for n,y in enumerate(b)); x=x/np.sqrt((x**2).mean())*db(nivel); p=(2*u-1)*pan*(1 if q else -1); i=int(a*SR); m=min(k,N-i); O[q,i:i+m]+=(x*forma(u)*(1+.35*p))[:m]
    def grave(a,d,f0,f1,nivel,cae,sube=60): k=int(d*SR); q=np.arange(k)/SR; g=np.sin(2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-q*5))/SR)*np.exp(-q*cae)*(1-np.exp(-q*sube)); g[-2000:]*=np.linspace(1,0,2000); pon((g/np.abs(g).max()*db(nivel)).astype(f32),a)
    def rafaga(nom,s,a,d,de,a_,nivel,hp=200,lp=4200,cen=.5):
        x=fil(cinta(nom)[int(s*SR):int((s+d)*SR)],hp,lp); k=len(x); u=np.arange(k)/k; x=x/np.sqrt((x**2).mean())*db(nivel)*np.exp(-((u-cen)/.19)**2)*np.sin(np.pi*u)**.5; pon(x,a,de+(a_-de)/(1+np.exp(-(u-cen)*11)))
    seno=lambda u:np.sin(np.pi*u)**1.5
    # 1 · despacho: aire quieto y el mar muy lejos detrás de la ventana
    cama('Low_Wind',4,60,500,-43,ramp((0,0),(.6,1),(12.5,1),(14.5,0))); cama('Distant_Waves',12,45,600,-46,ramp((0,0),(1.5,1),(13,1),(15,0)))
    aire(.3,3.4,-39,260,700,seno,.5,5)
    # 2 · carpeta que se abre (3,35–5,35)
    pon(trozo('Turning_Mag',6.9,1.25,.06,.3,.7,140,5200,-24),3.45,.1)
    pon(trozo('Turning_Mag',.82,.62,.04,.15,1.,200,6000,-28),4.45,.15); grave(5.25,.5,72,60,-24,11,300)
    # 3 · la cámara entra en el papel
    aire(5.4,2.9,-30,220,2200,lambda u:np.where(u<.8,(u/.8)**2.4,np.exp(-(u-.8)*12)),.6,8)
    # 4 · el papel se levanta y se vuelve isla (13,0–15,8)
    aire(11.8,3.1,-25,160,3200,lambda u:np.where(u<.8,(u/.8)**2.2,np.exp(-(u-.8)*11)),.8,9);
    x=trozo('large_piece',.36,2.2,.004,.5,.42,40,900,-24); pon(x,13.4,-.2)
    # 5 · la isla: viento con cuerpo, mar abajo, ráfagas que cruzan
    ei=ramp((13.2,0),(15.6,1),(dur-1.2,1),(dur,0)); ra=.65+.35*np.interp(t,np.linspace(0,dur,40),np.random.default_rng(97).random(40))
    cama('Chill_Wind',12,110,4600,-30,ei*ra); cama('Cold_Arctic',10,50,900,-32,ei); cama('Steady_Ocean',8,45,2600,-33,ei*ramp((13,.4),(18,1),(26,.75),(32,1)))
    for nom,s,a,d,de,a_,nv in (('Dry_Wind',20,15.0,2.4,-.9,.9,-24),('Winter_Wind',9,18.6,2.6,.9,-.8,-27),('Dry_Wind',47,22.4,2.6,-.8,.9,-26)): rafaga(nom,s,a,d,de,a_,nv)
    # 6 · las letras de humo: aire caliente y peso; al final se atraviesan
    aire(25.4,3.2,-30,180,1200,seno,.4,12); grave(26.6,2.4,49,41,-22,1.6); aire(30.0,2.6,-22,240,3400,lambda u:np.where(u<.72,(u/.72)**2.6,np.exp(-(u-.72)*9)),.8,13)
    return O
if __name__=='__main__':
    x=apertura(); print('pico',20*np.log10(np.abs(x).max()))
    for i in range(33): print(i,round(20*np.log10(np.sqrt((x[:,i*SR:(i+1)*SR]**2).mean())+1e-9),1),end=' | ')
