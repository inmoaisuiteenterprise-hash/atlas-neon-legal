# cintas.py: grabaciones reales CC0 (USC Cinema / Sunset Editorial, archive.org) como ambientes y foley. Sin silbidos: desilba() baja los picos tonales móviles de las cintas de viento.
import numpy as np,subprocess,os,functools
from scipy.signal import butter,sosfilt,stft,istft
from scipy.ndimage import median_filter,uniform_filter1d
SR=48000; F='/tmp/m/sfx/'; C='/tmp/m/sfx/npy/'; os.makedirs(C,exist_ok=True); f32=np.float32
def desilba(x,n=4096):
    f,t,Z=stft(x,SR,nperseg=n,noverlap=n*3//4); L=np.log(np.abs(Z)+1e-9); g=np.geomspace(60,16000,260); k=np.array([np.interp(g,f,c) for c in uniform_filter1d(L,5,axis=1).T]).T
    m=uniform_filter1d(median_filter(k,(61,1),mode='nearest'),25,axis=0,mode='nearest'); q=np.array([np.interp(f,g,c) for c in m.T]).T; G=np.exp(np.minimum(0,q+.15-uniform_filter1d(L,5,axis=1))); G[f<60]=1; return istft(Z*G,SR,nperseg=n,noverlap=n*3//4)[1][:len(x)]
@functools.lru_cache(40)
def cinta(nom):
    f=[x for x in sorted(os.listdir(F)) if nom in x][0]; c=C+f[:-5]+'.npy'
    if os.path.exists(c): return np.load(c)
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',F+f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,f32)
    if any(q in f for q in ('Wind','WIND','Blizzard','Gusts')): x=desilba(x)
    np.save(c,x.astype(f32)); return x.astype(f32)
def fil(x,a=None,b=None,o=2):
    if a: x=sosfilt(butter(o,a,'high',fs=SR,output='sos'),x)
    if b: x=sosfilt(butter(o,b,'low',fs=SR,output='sos'),x)
    return x.astype(f32)
def trozo(nom,a,d,fi=.02,fo=.12,vel=1.,hp=None,lp=None,pico=None):
    x=cinta(nom)[int(a*SR):int((a+d)*SR)].copy(); i,o=int(fi*SR),int(fo*SR); x[:i]*=np.linspace(0,1,i)**2; x[-o:]*=np.linspace(1,0,o)**2
    if vel!=1: x=np.interp(np.arange(0,len(x)-1,vel),np.arange(len(x)),x)
    x=fil(x,hp,lp); return x/(np.abs(x).max()+1e-9)*10**(pico/20) if pico is not None else x
def lecho(nom,s,d,hp=None,lp=None,rms=.1,sep=19.7): # dos sitios de la misma cinta, uno por oído; da la vuelta con cruce si hace falta
    x=cinta(nom); x=x[int((14 if ('Hurricane' in nom or 'Low_Wind' in nom or 'Cold_Wind_G' in nom) else 5)*SR):len(x)-int((8 if 'Cold_Wind_G' in nom else 4)*SR)]; n=int(d*SR); X=int(1.5*SR); r=np.sin(np.linspace(0,np.pi/2,X)); y=x[:len(x)-X].copy(); y[:X]=x[:X]*r+x[len(x)-X:]*r[::-1]; q=[fil(np.take(y,(np.arange(n)+int(k*SR))%len(y)),hp,lp) for k in (s,s+sep)]; q=np.stack([q[0]+.25*q[1],q[1]+.25*q[0]]); return (q/np.sqrt((q**2).mean())*rms).astype(f32)
