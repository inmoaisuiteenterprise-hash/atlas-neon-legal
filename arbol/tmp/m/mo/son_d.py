# son.py: música y ambientes por síntesis propia. python3 son.py [hasta_segundos] → son/mus.npy, son/amb.npy, son/mezcla.wav
import numpy as np,json,sys,math
from scipy.signal import fftconvolve,butter,sosfilt,sosfiltfilt
from functools import lru_cache
from cintas import lecho,trozo,cinta
SR=48000; TL=json.load(open('/tmp/m/tl.json')); T={r['id']:(r['a']/30,r['z']/30) for r in TL}; VOZ={r['id']:r['voz'] for r in TL}; TOT=TL[-1]['z']/30
FIN=min(TOT,float(sys.argv[1])) if len(sys.argv)>1 else TOT; N=int(FIN*SR); f32=np.float32; R=np.random.default_rng(11)
def filt(x,a=None,b=None,o=2):
    if a and b: s=butter(o,[a,b],'band',fs=SR,output='sos')
    elif a: s=butter(o,a,'high',fs=SR,output='sos')
    else: s=butter(o,b,'low',fs=SR,output='sos')
    return sosfilt(s,x,axis=-1).astype(f32)
def pon(b,x,t,g=1.,pan=0.):
    i=int(t*SR)
    if i>=b.shape[1]: return
    if x.ndim==1: x=np.stack([x*math.cos((pan+1)*math.pi/4),x*math.sin((pan+1)*math.pi/4)])*1.41
    j=max(0,-i); i=max(0,i); n=min(x.shape[1]-j,b.shape[1]-i)
    if n>0: b[:,i:i+n]+=x[:,j:j+n]*g
hz=lambda m:440*2**((m-69)/12)
def env(n,a,r): e=np.ones(n,f32); a=min(int(a*SR),n//2); r=min(int(r*SR),n//2); e[:a]=np.sin(np.linspace(0,np.pi/2,a))**2; e[n-r:]=np.cos(np.linspace(0,np.pi/2,r))**2; return e
def cuerda(m,d,brillo=.5,at=2.2,rel=2.8,voces=4): # sección de cuerda grave: sierras suaves desafinadas, arco que respira
    n=int((d+rel)*SR); t=np.arange(n)/SR; f=hz(m); o=np.zeros((2,n),f32); rg=np.random.default_rng(int(m*7+d*10))
    for v in range(voces):
        c=rg.normal(0,5.); ph=2*np.pi*f*2**(c/1200)*t+.0035*f/ (4.6+v*.2)*np.sin(2*np.pi*(4.6+v*.23)*t+v)*np.clip(t-1,0,1); s=0
        for h in range(1,9): 
            if f*h<6000: s=s+np.sin(h*ph+v*h)*h**-1.0*math.exp(-(h-1)*(1.05-brillo*.75))
        p=(v/(voces-1)-.5)*1.5; o[0]+=s*math.cos((p+1)*math.pi/4); o[1]+=s*math.sin((p+1)*math.pi/4)
    b=1+.16*np.sin(2*np.pi*.13*t+m); return (o*env(n,at,rel)*b/voces*.5).astype(f32)
@lru_cache(64)
def piano(m,v=.7,d=5.): # piano de fieltro
    n=int(d*SR); t=np.arange(n)/SR; f=hz(m); s=np.zeros(n)
    for h in range(1,12):
        fh=f*h*math.sqrt(1+.00035*h*h)
        if fh<7500: s+=np.sin(2*np.pi*fh*t+h)*h**-.9*math.exp(-(h-1)*(.62-.25*v))*(np.exp(-t*(.55+.16*h)*(f/220)**.45)*.75+.25*np.exp(-t*(2.8+.5*h)))
    k=filt(np.random.default_rng(m).normal(0,1,n)*np.exp(-t*70),120,900)*.25; return ((s*np.minimum(1,t/.006)+k)*env(n,.002,.6)*.32*v).astype(f32)
def pulso(m,v=1.): n=int(.9*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*hz(m)*t+1.5*np.exp(-t*30))*np.exp(-t*4.6)*np.minimum(1,t/.012)*v*.5+np.sin(4*np.pi*hz(m)*t)*np.exp(-t*7)*.10*v).astype(f32)
def tic(v=1.,f=2100): n=int(.12*SR); t=np.arange(n)/SR; return (filt(R.normal(0,1,n),f*.8,f*1.3)*np.exp(-t*85)*v+.25*np.sin(2*np.pi*f*.42*t)*np.exp(-t*60)*v).astype(f32)
def sub(): n=int(4.2*SR); t=np.arange(n)/SR; f=36+26*np.exp(-t*2.6); return (np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*1.05)*np.minimum(1,t/.02)).astype(f32)
def arco(d=3.,m=74): n=int(d*SR); t=np.arange(n)/SR; return cuerda(m,d,.2,d*.7,.25,3)[:,:n]*np.linspace(0,1,n)**2
_ri=None
def sala(x,seg=3.4,hum=1.):
    n=int(seg*SR); t=np.arange(n)/SR; r=np.random.default_rng(5).normal(0,1,(2,n))*np.exp(-t*6.9/seg)*np.minimum(1,t/.03); r=filt(r,160,4200); r/=np.sqrt((r**2).sum(1,keepdims=True)); return np.stack([fftconvolve(x[c],r[c])[:x.shape[1]] for c in (0,1)]).astype(f32)*hum
# ---- partitura: capítulo → (acordes, s por acorde, pulso, tictac, piano, brillo, nivel)
Dm=(38,50,57,62,65);Bb=(34,46,53,62,65);Gm=(31,43,55,58,62);A7=(33,45,52,61,64);F=(41,48,57,60,65);C=(36,48,55,60,64);Eb=(39,51,55,58,63);Dq=(38,50,57,62,64);Am=(33,45,57,60,64);Bbm=(34,46,53,61,65);D=(38,50,57,62,66);G=(31,43,55,59,62)
# revelaciones: instante en que vuelve la música tras el silencio
REV={}
def rev(i,d): REV[i]=VOZ[i]+d

# «Dundonald»: tema propio en mi menor, compás de 6/8 que mece como una barca; armonio de marinero, cuerda grave, piano de fieltro y tambor de casco
Em=(40,52,59,64,67);Cm7=(36,48,55,64,67);Am_=(33,45,57,60,64);B7=(35,47,54,59,63);Gma=(31,43,55,59,62);Dma=(38,50,57,62,66);Fs=(30,42,54,57,61);Cma=(36,48,55,60,64);Eq=(40,52,59,64,66);Ema=(40,52,59,64,68);Fma=(29,41,53,57,60);Bb_=(34,46,53,58,62)
# acordes, segundos por acorde, tambor, tictac, melodía, brillo, nivel, armonio
PART=dict(D01=([Em,Cma,Gma,B7],4.8,.85,.2,'m',.50,1.05,.7),D02=([Em,Am_,Fma,B7,Em,Cma],7.2,.75,.3,'',.42,1.0,.25),D03=([Am_,Em,Cma,B7],7.2,.55,.3,'r',.38,.95,.2),D04=([Gma,Dma,Em,Cma,Am_,B7],7.2,.45,0,'a',.42,.95,.45),D05=([Em,Cma,Am_,Em,Gma,B7],7.2,.35,0,'m',.38,.95,.6),
 D06=([Gma,Cma,Em,Dma],4.8,.6,.25,'a',.52,1.0,.7),D07=([Em,Bb_,Am_,B7],7.2,.7,.45,'r',.40,1.0,.25),D08=([Am_,Cma,Em,Fs,B7],4.8,.95,.5,'',.55,1.12,.2),D09=([Em,Cma,Fs,B7],4.8,.9,.2,'r',.50,1.1,.3),D10=([Am_,Gma,Dma,Em],7.2,.5,.2,'a',.40,.95,.4),D11=([Gma,Dma,Em,Cma,Gma,B7],4.8,.9,0,'m',.58,1.12,.85),D12=([Cma,Gma,Dma,Em],7.2,.5,0,'m',.50,1.0,.8),D13=([Em,Cma,Gma,Dma,Am_,B7],7.2,.2,0,'m',.34,.95,.6))
NE=.40 # corchea; 6/8 → 2,4 s por compás
MOT=[(0,64,2),(2,67,1),(3,71,2),(5,69,1),(6,67,2),(8,66,1),(9,64,3),(12,64,2),(14,67,1),(15,72,2),(17,71,1),(18,66,6)] # sube como la ola y no llega a cerrar
REV={}
def rev(i,d): REV[i]=VOZ[i]+d
FI={r['id']:r['fin'] for r in TL}
rev('D01g',-.15); rev('D04e',-.15); rev('D05i',-.1); rev('D08e',-.1); rev('D09h',-.1); rev('D11h',-.1); rev('D11i',-.1); rev('D13a',-.1); REV['D13g']=FI['D13g']+1.2
def armonio(m,d,v=.5): # lengüetas de metal con fuelle: dos voces que baten despacio
    n=int((d+.5)*SR); t=np.arange(n)/SR; f=hz(m); o=np.zeros((2,n),f32)
    for q,(c,p) in enumerate(((-4.,-.5),(4.5,.5),(0,0))):
        ph=2*np.pi*f*2**(c/1200)*t; s=sum(np.sin(h*ph+h*q)*h**-1.15*(1 if h%2 else .62) for h in range(1,10) if f*h<5200); o[0]+=s*math.cos((p+1)*math.pi/4); o[1]+=s*math.sin((p+1)*math.pi/4)
    fu=.72+.28*np.sin(np.pi*np.clip((t%4.8)/4.8,0,1))**.7; return (filt(o,110,3000)*env(n,.35,.5)*fu*.16*v).astype(f32)
def casco(v=1.): # golpe hondo de madera de barco
    n=int(1.5*SR); t=np.arange(n)/SR; return ((np.sin(2*np.pi*54*t*(1+.30*np.exp(-t*30)))*np.exp(-t*5.)+.35*np.sin(2*np.pi*111*t)*np.exp(-t*10))*np.minimum(1,t/.006)*.8*v+filt(np.random.default_rng(3).normal(0,1,n),90,620)*np.exp(-t*20)*.30*v).astype(f32)
def musica():
    b=np.zeros((2,N),f32); sec=np.zeros((2,N),f32); per=np.zeros((2,N),f32)
    for ci,c in enumerate(sorted(PART)):
        a=T[[i for i in T if i[:3]==c][0]][0]; z=T[[i for i in T if i[:3]==c][-1]][1]; z=min(z,TOT-3)
        if a>FIN: break
        ac,s,pu,tc,pi,br,nv,ar=PART[c]; n=max(1,round((z-a)/s)); s=(z-a)/n; ne=s/round(s/NE/6)/6 # la corchea se ajusta para que el compás cuadre con el acorde
        for i in range(n):
            q=ac[i%len(ac)] if not (c=='D13' and i==n-1) else Em; t0=a+i*s; k=i/max(1,n-1); w=nv*(.74+.36*math.sin(math.pi*min(1,k*1.05))**.8)
            if t0>FIN: break
            for j,m in enumerate(q): pon(b,cuerda(m,s,br+.18*k-(.12 if j>2 else 0),1.3 if i else (.12 if c=='D01' else .9),2.0),t0-(.35 if i else 0),w*(.34 if j==0 else .25 if j==1 else .13))
            if ar: 
                for m in q[2:]: pon(sec,armonio(m,s,ar),t0-.1,.26*w,(m%5-2)*.12)
            if i%4==2 and br>.4: pon(b,cuerda(q[-1]+12,s*.9,.2,2.4,2.6,3),t0,w*.06)
            comp=round(s/(6*ne))
            for e in range(comp):
                tt=t0+e*6*ne
                if pu: pon(per,casco(pu),tt,.55); pon(per,casco(pu*.55),tt+3*ne,.42); (pu>.8 and pon(per,casco(pu*.35),tt+5*ne,.4))
                if tc: [pon(per,tic(tc*(.5 if h%3 else .75),1900 if h%3 else 1450),tt+h*ne,.09,(.4 if h%2 else -.4)) for h in range(6)]
                if pi=='a': [pon(sec,piano(q[(2,3,4,3)[h//1%4]]+(12 if h%2 else 0),.42+.14*(h==0)),tt+h*ne+R.normal(0,.010),.17,.3*math.sin(h+e)) for h in ((0,2,3,5) if (e+i)%2 else (0,1,3,4))]
            if pi=='r' and i%2==0: pon(sec,piano(q[4]+12,.55),t0+.1,.25,-.2); pon(sec,piano(q[3]+12,.42),t0+3*ne,.2,.25); pon(sec,piano(q[2]+12,.36),t0+5*ne,.16,.1)
        if pi=='m':
            tt=a+(0. if c=='D01' else 6*ne); lar=c in ('D05','D13'); ne2=ne*(1.5 if lar else 1.)
            while tt<z-4:
                for d,m,l in MOT:
                    if tt+d*ne2<z-1.2: pon(sec,piano(m+(12 if c=='D11' else 0),.64),tt+d*ne2,.30,.12); pon(sec,piano(m-12,.42),tt+d*ne2+.02,.15,-.2); (ar>.65 and pon(sec,armonio(m,l*ne2*.95,.7),tt+d*ne2,.20,-.15))
                tt+=30*ne2
    x=b+sec; x=x*.8+sala(x,3.2)*.55+per+sala(per,1.8)*.16; g=np.ones(N,f32); t=np.arange(N)/SR
    for i,r in REV.items():
        if r<FIN+3: g*=1-.45*np.clip((t-(r-1.5))/.7,0,1)*(1-np.clip((t-r)/.7,0,1))
    x*=g; dr=np.zeros((2,N),f32); [pon(dr,sub(),r,1.) for r in REV.values()]; return filt(filt(x,40,o=2),b=8000),filt(dr,30,o=2),g


def ruido(n,s=0): return np.random.default_rng(s).normal(0,1,(2,n)).astype(f32)
def lfo(n,f,s,lo=.4,hi=1.): 
    k=max(4,int(n/SR*f)+4); y=np.random.default_rng(s).uniform(0,1,k); x=np.linspace(0,k-1.001,n); i=x.astype(int); u=x-i; u=u*u*(3-2*u); return (lo+(hi-lo)*(y[i]*(1-u)+y[i+1]*u)).astype(f32)
@lru_cache(12)
def amb(q,n):
    x=ruido(n,hash(q)%999 if False else sum(map(ord,q)))
    d=n/SR
    if q=='mar': return lecho('Steady_Ocean',0,d,45,5200,.12)+lecho('Distant_Waves',9,d,40,700,.06)
    if q=='tormenta': return lecho('Hurricane',3,d,40,2600,.12)+lecho('Steady_Ocean',20,d,45,3800,.13)+lecho('Blizzard_wind_cold',4,d,200,4000,.05)
    if q=='viento': return lecho('Chill_Wind',10,d,90,3800,.09)+lecho('Dry_Wind',22,d,120,2600,.08)+lecho('Low_Wind',2,d,45,400,.06)
    if q=='lluvia': return filt(x,1400,7000)*lfo(n,.4,6,.7,1.)*.30+filt(x,200,900)*.12
    if q=='bosque': return lecho('Winter_Wind',4,d,160,3000,.08,11.)+lecho('Low_Wind',9,d,60,500,.05)
    if q=='sala': return lecho('Low_Wind',5,d,60,500,.085)
    if q=='orilla': return lecho('Water_Lapping',6,d,140,6000,.07)+lecho('Slow_Waves',2,d,60,4200,.07)
    if q=='fuego':
        t=np.arange(n)/SR; y=filt(x,60,420)*lfo(n,3.,9,.5,1.1)*.40; r=np.random.default_rng(4); c=np.zeros((2,n),f32)
        for _ in range(int(n/SR*13)): i=r.integers(0,max(1,n-3000)); k=int(r.uniform(150,1800)); c[:,i:i+k]+=r.normal(0,1,k)*np.exp(-np.arange(k)/k*6)*r.uniform(.1,1)**3*np.array([[r.uniform(.4,1)],[r.uniform(.4,1)]])
        return y+filt(c,700,6500)*1.1
    if q=='bajo': t=np.arange(n)/SR; return np.stack([np.sin(2*np.pi*(41.2+.15*c)*t)*lfo(n,.2,c+3,.5,1) for c in(0,1)]).astype(f32)*.35
    raise KeyError(q)

AMB={**{i:'mar .8|viento .25' for i in 'D01a D01b D01e D01f D02c D06a D06g D07a D07b D07c D07d D08a D08b D08d D08e D08i D08j D09e D11a D11c D11e D11f D11g D11h D12b D13f'.split()},**{i:'tormenta .9|lluvia .4' for i in 'D02d D02e D02f D02g D02h'.split()},**{i:'mar .8|tormenta .25' for i in 'D02i D03a D03b D09a D09f D09g'.split()},
**{i:'viento .8|mar .25' for i in 'D01d D01g D03c D03e D03f D03g D03h D04a D04c D04d D04e D04f D04g D04h D04i D05c D05d D05g D05h D05i D05j D06b D07h D07i D08f D09b D09j D13d'.split()},**{i:'orilla .8' for i in 'D01c D06c D06d D06e D06f D07e D07f D08k D09c D11i D12a D12c D13a D13b D13c D06b'.split()},
**{i:'fuego .8|viento .3' for i in 'D05b D08c D09d'.split()},**{i:'bosque .9' for i in 'D10a D10b D10c D10d D10e'.split()},**{i:'sala .8' for i in 'D02a D02b D03d D04b D05a D05e D07g D08g D08h D09i D10f D10g D10h D10i D11b D12d D12e D13e'.split()},'D05f':'tormenta .6|lluvia .6','D13g':'sala .8','D09h':'mar .5','D11d':'mar .7|viento .4'}
def ambientes():
    o=np.zeros((2,N),f32); t0=0
    for r in TL:
        a,z=r['a']/30,r['z']/30
        if a>FIN: break
        for p in ([] if 0 else AMB.get(r['id'],'sala .5').split('|')):
            q,g=p.split(); n=int((z-a+1.4)*SR); L=int(60*SR); b=amb(q,L); i=int((a*7919)%max(1,60-(z-a)-1.5)*SR); s=np.take(b,np.arange(i,i+n)%L,axis=1)*env(n,.7,.7);  pon(o,s,a-.7,float(g))
    return o
# ---- efectos
def trueno(d=5.): n=int(d*SR); t=np.arange(n)/SR; x=ruido(n,77); return (filt(x,28,170)*(np.exp(-t*.8)*(1-np.exp(-t*14)))*lfo(n,5,8,.4,1.3)*2.2+filt(x,200,1800)*np.exp(-t*7)*.7).astype(f32)
def papel(d=.7,s=1): a,l=[(.82,.62),(3.1,.7),(6.9,1.1),(9.2,.8)][s%4]; x=trozo('Turning_Mag',a,l,.04,.18,.85,180,6500,.30); return x*.30/ (np.abs(x).max()+1e-9)
def soplo(d=1.6,s=2,a=250,b=1800): n=int(d*SR); t=np.linspace(0,1,n); return (filt(ruido(n,s),a,b)*np.sin(np.pi*t**1.6)**2*.6).astype(f32)
def golpe(m=40,d=1.4,r=.3): n=int(d*SR); t=np.arange(n)/SR; return (np.stack([np.sin(2*np.pi*hz(m)*t*(1+.4*np.exp(-t*40)))*np.exp(-t*7)]*2)*.8+filt(ruido(n,int(m)),150,1400)*np.exp(-t*38)*r).astype(f32)
def yunque(): n=int(2.2*SR); t=np.arange(n)/SR; return np.stack([sum(np.sin(2*np.pi*f*t+c)*np.exp(-t*k)*g for f,k,g in((740,3.2,.5),(1185,3.8,.42),(2030,5,.3),(2990,7,.2),(4410,11,.1)))+R.normal(0,1,n)*np.exp(-t*160)*.4 for c in(0,1)]).astype(f32)*.45
def cerilla(): n=int(1.5*SR); t=np.arange(n)/SR; return (filt(ruido(n,9),1800,7500)*(np.exp(-((t-.12)/.07)**2)*.5+np.where(t>.2,np.exp(-(t-.2)*3.2),0)*.8)+filt(ruido(n,10),120,600)*np.where(t>.2,np.exp(-(t-.2)*2.2),0)*.6).astype(f32)
def ola(d=4.): n=int(d*SR); t=np.linspace(0,1,n); x=ruido(n,31); return (filt(x,70,900)*np.exp(-((t-.32)/.15)**2)*1.2+filt(x,900,6000)*np.exp(-((t-.45)/.2)**2)*.5).astype(f32)
def pizarra(d=.8): n=int(d*SR); return (filt(ruido(n,14),2200,5200)*lfo(n,22,3,.1,1)*env(n,.05,.2)*.35).astype(f32)
FX=[] # (función, instante, ganancia, pan)
def fx(i,d,f,g=1.,p=0.): FX.append((f,T[i][0]+d,g,p))
def hoguera(): # el fuego de la invitación: crece mientras escribe la palabra y se apaga con ella
    n=int(11.6*SR); t=np.arange(n)/SR; e=np.interp(t,[0,.35,4.2,7.9,9.6,11.2],[0,.35,1.,1.,.26,0]); return amb('fuego',60*SR)[:,5*SR:5*SR+n]*e.astype(f32)
def apaga(): # siseo de la hierba húmeda al apagarse, de izquierda a derecha
    n=int(3.4*SR); t=np.arange(n)/SR; x=filt(ruido(n,51),1500,6200)*lfo(n,14,6,.35,1.)*np.interp(t,[0,.5,1.5,3.4],[0,1.,.55,0]); p=np.clip(t/2.4,0,1)*math.pi/2; return (x*np.stack([np.cos(p),np.sin(p)])*.34).astype(f32)
def bajada(): n=int(3.3*SR); t=np.arange(n)/SR; x=lecho('Low_Wind',14,3.3,60,900,.5)[:,:n]+.5*filt(ruido(n,52),180,1100); return (x*np.interp(t,[0,1.9,2.6,3.3],[0,1.,.8,0])**1.5).astype(f32)
def brasa(): # el tizón de cerca: crujidos secos y pequeños
    n=int(2.6*SR); o=np.zeros((2,n),f32); r=np.random.default_rng(8)
    for _ in range(26): i=int(r.uniform(.1,2.4)*SR); k=int(r.uniform(90,900)); m=min(k,n-i); o[:,i:i+m]+=(r.normal(0,1,m)*np.exp(-np.arange(m)/k*7)*r.uniform(.15,1)**2)*np.array([[r.uniform(.5,1)],[r.uniform(.5,1)]])
    return (filt(o,900,7000)*.9+filt(ruido(n,53),90,380)*np.linspace(0,.16,n)*np.interp(np.arange(n)/SR,[0,2.1,2.6],[1,1,0])).astype(f32)
def prende(): n=int(1.6*SR); t=np.arange(n)/SR; return (filt(ruido(n,54),110,900)*np.interp(t,[0,.16,.5,1.6],[0,1.,.45,0])*.7).astype(f32)
def tampon(): # sello de caucho: aire de la caída, golpe seco de madera sobre cartón y el despegue de la tinta
    n=int(1.0*SR); t=np.arange(n)/SR; o=filt(ruido(n,81),300,1600)*(np.exp(-((t-.24)/.07)**2)*.22); u=np.clip(t-.30,0,None)*(t>=.30); m=(t>=.30)
    o+=m*(np.sin(2*np.pi*82*u*(1+.35*np.exp(-u*45)))*np.exp(-u*17)*.95+np.sin(2*np.pi*236*u)*np.exp(-u*42)*.30)+m*filt(ruido(n,82),220,2400)*np.exp(-u*46)*.75
    w=np.clip(t-.47,0,None)*(t>=.47); return (o+(t>=.47)*filt(ruido(n,83),1400,5200)*np.exp(-w*60)*.13).astype(f32)
def farolfin(): # la llama se sacude, se ahoga y la mecha sisea
    n=int(4.2*SR); t=np.arange(n)/SR; a=sum(np.exp(-((t-c)/.055)**2)*g for c,g in ((.18,.8),(.36,.45),(.62,1.),(.86,.6))); x=filt(ruido(n,84),90,620)*a*.8
    q=np.clip(t-1.0,0,None)*(t>=1.); return (x+(t>=1.)*(filt(ruido(n,85),2600,8200)*np.exp(-q*2.1)*.16*(1+.4*np.sin(37*t))+filt(ruido(n,86),180,900)*np.exp(-((q-.12)/.16)**2)*.5)).astype(f32)
def guarda(): # el expediente cae en su hueco, se recuesta y las carpetas se acomodan
    n=int(1.5*SR); t=np.arange(n)/SR; o=filt(ruido(n,91),350,2600)*np.exp(-((t-.36)/.13)**2)*.20
    for c,g,f in ((.50,1.,96),(.67,.28,120),(.95,.55,140),(1.03,.18,170)): u=np.clip(t-c,0,None); m=t>=c; o=o+m*g*(np.sin(2*np.pi*f*u*(1+.3*np.exp(-u*50)))*np.exp(-u*26)*.55+filt(ruido(n,int(f)),260,3200)*np.exp(-u*44)*.65)
    return (o+filt(ruido(n,93),900,5200)*np.exp(-((t-.86)/.09)**2)*.12).astype(f32)
def cajon(): # madera que corre por su guía y topa; el tirador de latón tintinea
    n=int(2.2*SR); t=np.arange(n)/SR; k=np.clip(t/.86,0,1); r=filt(ruido(n,95),70,520)*(k**1.3)*(t<.86)*lfo(n,31,4,.65,1.)*.75+filt(ruido(n,96),700,2600)*(k**1.6)*(t<.86)*.12; u=np.clip(t-.86,0,None); m=t>=.86
    return (r+m*(np.sin(2*np.pi*58*u*(1+.4*np.exp(-u*40)))*np.exp(-u*9)*1.0+np.sin(2*np.pi*131*u)*np.exp(-u*19)*.5+filt(ruido(n,97),160,1900)*np.exp(-u*30)*.9+(np.sin(2*np.pi*2140*u)*.05+np.sin(2*np.pi*3310*u)*.03)*np.exp(-u*9))).astype(f32)

def cr(nom,a,d,hp=80,lp=7000,pico=-6): return lambda:trozo(nom,a,d,.03,.25,1.,hp,lp,pico)
fx('D01a',0,lambda:ola(4.),.7); fx('D01a',.0,lambda:golpe(28,2.2,.5),.6); fx('D01b',.2,cr('Big_Wood_Creaks',2,1.6),.35,.3); fx('D01e',.3,cr('Shaking_Heavy',1,1.4),.35,-.2); fx('D01f',.2,lambda:ola(3.5),.5)
fx('D01g',3.9,lambda:papel(1.3,2),.8); fx('D02a',.35,lambda:papel(1.2,3),1.2); fx('D02a',1.35,lambda:papel(.8,1),.7); fx('D02a',4.8,lambda:ola(4.5),.6); fx('D02b',.2,lambda:papel(.8,5),.5); fx('D02c',.4,cr('Big_Wood_Creaks',5,2.),.35,-.3)
fx('D02d',3.45,lambda:trueno(5.),1.); fx('D02d',6.2,lambda:trueno(4.),.8); fx('D02e',1.7,lambda:trueno(5.),.9); fx('D02e',4.4,cr('Creaky_Wooden_Slam',.3,2.2,40,5000),.9); fx('D02e',4.6,lambda:golpe(27,2.,1.),1.); fx('D02e',6.7,lambda:trueno(5.),.8); fx('D02f',.2,lambda:ola(4.5),1.); fx('D02g',3.6,lambda:trueno(4.),.7); fx('D02h',4.6,lambda:golpe(64,.5,.5),.35)
fx('D03b',1.2,cr('Bridle',1.,1.4),.4); fx('D03f',.1,cr('Light_Wood_Creaks',1,1.6),.4); fx('D03g',4.8,lambda:soplo(1.8,7,140,1200),.6); fx('D04b',.1,cr('Light_Wood_Creaks',4,1.5),.3); fx('D04e',.1,lambda:soplo(2.4,9,90,800),.8); fx('D04h',.2,lambda:soplo(2.8,12,120,900),.4)
fx('D05b',.35,cerilla,1.1); fx('D05b',2.6,lambda:prende(),.6); fx('D05d',.3,cr('Shaking_Heavy',3,1.),.35); fx('D05e',.3,lambda:papel(.8,6),.4); fx('D05f',0,lambda:soplo(2.2,14,60,700),.8); fx('D05g',1.,cr('Crackling_and_Crunching',2,1.8,100,4000),.4); fx('D05g',4.2,cr('Crackling_and_Crunching',5,1.8,100,4000),.4)
fx('D06b',.2,cr('Wood_Sticks',1,1.6),.45); fx('D06c',.4,cr('Heavy_Fabric',2,1.6),.5); fx('D06d',.5,cr('Light_Wood_Creaks',7,1.),.4)
def puntada(k): return lambda:trozo('Heavy_Fabric',1.+.37*k%4,.34,.02,.12,1.25,300,6000,-8)
[fx('D06f',1.3+.62*k,puntada(k),.34,-.35+.07*k) for k in range(12)]
fx('D06g',.2,lambda:ola(3.),.6); fx('D07b',.2,lambda:soplo(2.5,15,100,900),.4); fx('D07d',.3,lambda:soplo(2.6,16,120,1300),.6); fx('D07e',.2,cr('Creaky_Wooden_Slam',.3,1.2),.4); fx('D07g',.9,lambda:tic(1.,1500),.5); fx('D08c',.1,lambda:prende(),1.); fx('D08e',.05,cr('Big_Wood_Creaks',2,1.8),.5); fx('D08g',.2,lambda:papel(.9,3),.5); fx('D08h',.2,lambda:papel(.8,5),.4)
fx('D09a',1.6,lambda:ola(4.),1.); fx('D09a',2.1,cr('Creaky_Wooden_Slam',.3,2.),.6); fx('D09d',1.3,lambda:prende(),.7); fx('D09f',.4,lambda:ola(3.6),.9); fx('D09f',4.5,lambda:ola(3.),1.1); fx('D09f',5.1,cr('Wood_Sticks',2,1.6),.6); fx('D09g',2.6,lambda:ola(2.6),1.2); fx('D09h',.05,apaga,1.1); fx('D09i',4.9,lambda:cerilla()*.8,.6)
fx('D10a',.3,cr('Crackling_and_Crunching',1,1.6),.45); fx('D10b',.6,cr('Wood_Sticks',3,1.6),.5); fx('D10b',4.2,cr('Crackling_and_Crunching',8,2.),.45); fx('D10c',2.8,lambda:golpe(50,.6,.6),.3); fx('D10d',3.1,lambda:golpe(33,1.8,.4),.6); fx('D10f',.1,cr('Creaky_Wooden',.2,1.8),.5); fx('D10g',.5,lambda:golpe(33,1.4,.3),.4); fx('D10h',.2,lambda:papel(1.,2),.6)
fx('D11a',3.0,cr('Shaking_Heavy',2,1.8),.5); fx('D11c',.2,lambda:soplo(3.,17,100,1200),.6); fx('D11e',.2,lambda:ola(3.6),.6); fx('D11h',2.2,lambda:ola(3.),.6); fx('D12a',.4,cr('Shaking_Heavy',1,3.),.7); fx('D12a',3.6,cr('Shaking_Heavy',4,2.6),.6); fx('D12c',.4,lambda:golpe(45,.6,.6),.35); fx('D12d',.35,cerilla,1.); fx('D12e',.2,lambda:papel(.9,2),.5); fx('D12e',5.45,lambda:papel(1.,1),.9); fx('D12e',5.95,lambda:golpe(40,.8,.6),.45)
fx('D13g',.1,lambda:prende(),.35); fx('D13g',3.9,lambda:soplo(3.4,18,70,900),.7); fx('D13g',9.1,tampon,1.2,-.1); fx('D13g',12.3,guarda,1.8,.05); fx('D13g',15.7,cajon,1.35,-.05); fx('D13g',17.9,lambda:papel(1.4,2),1.0,.15); fx('D13g',18.2,lambda:arco(3.2,64),.30)
# voz: detector con agarre
def duck(v,hold=.75,att=.14,rel=.42):
    h=480; e=np.abs(v[:len(v)//h*h]).reshape(-1,h).max(1)>.02; c=np.zeros(len(e)); H=int(hold*100); q=np.flatnonzero(e); 
    for i in q: c[max(0,i-12):i+30]=1
    i=0; idx=np.flatnonzero(c) # une huecos cortos
    for a,b in zip(idx[:-1],idx[1:]):
        if 1<b-a<=H: c[a:b]=1
    y=np.zeros(len(c)); g=0
    for k in range(len(c)): g+=(c[k]-g)*(1/(att*100) if c[k]>g else 1/(rel*100)); y[k]=g
    return np.interp(np.arange(len(v)),np.arange(len(y))*h,y).astype(f32)
db=lambda x:10**(x/20)
def rms(x,m): return float(np.sqrt((x[:,m]**2).mean())) if m.any() else 1.
def pico_eq(x,f,g,q): # filtro de campana
    A=10**(g/40); w=2*np.pi*f/SR; al=math.sin(w)/2/q; b=np.array([1+al*A,-2*math.cos(w),1-al*A]); a=np.array([1+al/A,-2*math.cos(w),1-al/A]); return sosfilt([[*(b/a[0]),*(a/a[0])]],x).astype(f32)
def voz_eq(v): return pico_eq(pico_eq(v,220,-2.,1.),3000,1.6,.9) # voz seca, sin cola de sala: un poco más de presencia
def nivela(x,obj=-21.5): # sube los pasajes que se quedan casi vacíos: ventana de 1,2 s, sin tocar los que ya están llenos
    h=2400; n=x.shape[1]//h; e=np.sqrt((x[:,:n*h]**2).reshape(2,n,h).mean((0,2))+1e-12); w=np.hanning(27); w/=w.sum(); e=np.sqrt(np.convolve(np.pad(e**2,13,'edge'),w,'valid')); ga=np.clip(10**(obj/20)/np.maximum(e,1e-6),1,4.5)**.85; ga=np.convolve(np.pad(ga,13,'edge'),w,'valid'); return (x*np.interp(np.arange(x.shape[1]),(np.arange(n)+.5)*h,ga)).astype(f32)
if __name__=='__main__':
    import subprocess,time; t0=time.time()
    raw=subprocess.run(['ffmpeg','-v','error','-i','/tmp/v/narra.wav','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout; v=np.frombuffer(raw,f32)[:N]; v=np.pad(v,(0,N-len(v))); k=duck(v)
    mu,dr,g=musica(); print('música',round(time.time()-t0),flush=True); am=ambientes(); ef=np.zeros((2,N),f32); [pon(ef,f(),t,q,p) for f,t,q,p in FX if t<FIN]; ef=ef*.85+sala(ef,1.8)*.25; print('ambiente',round(time.time()-t0),flush=True)
    hab=k>.6; mu*=db(-20.5)/rms(mu,g>.9); am*=db(-33)/rms(am,np.ones(N,bool)); dr*=db(-13); ef*=db(-15); mu=nivela(mu); mu*=1-.54*k; am*=1-.38*k; ef*=1-.34*k
    fi=np.clip((TOT-np.arange(N)/SR-.6)/39.,0,1)**1.1; mu*=fi; am*=np.clip((TOT-np.arange(N)/SR)/5.,0,1); v=voz_eq(v)*.985; r=mu+dr+am+ef; r[:,:480]*=np.linspace(0,1,480)
    # voz clara en la tele: lo demás baja solo donde tapa la banda de la voz
    h=4800; M=N//h; s=butter(4,[300,5000],'bandpass',fs=SR,output='sos'); niv=lambda x:np.convolve((sosfilt(s,x)[:M*h].reshape(M,h)**2).mean(1),np.ones(7)/7,'same'); ev=niv(v); ha=ev>3e-5; S=lambda r:10*np.log10(ev/(niv(r.mean(0))+1e-12))[ha]; q=S(r); print('voz sobre lo demás, antes',np.median(q),np.percentile(q,5)); S0=10*np.log10(ev/(niv(r.mean(0))+1e-12)); red=np.where(ha,np.clip(10-S0,0,7.),0.); red=np.array([red[max(0,i-6):i+9].max() for i in range(M)]); w=np.hanning(13); w/=w.sum(); red=np.convolve(red,w,'same'); r=r*(10**(-np.interp(np.arange(N),(np.arange(M)+.5)*h,red)/20)).astype(f32); q=S(r); print('después',np.median(q),np.percentile(q,5),q.min())
    y=np.stack([v,v])+r; y.T.astype(f32).tofile('/tmp/m/son/y.f32'); e=np.sqrt((r[:,:N//SR*SR].reshape(2,-1,SR)**2).mean((0,2))); print('segundos casi mudos',[i for i in np.flatnonzero(e<db(-52)) if i<TOT-8][:20])
    subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','/tmp/m/son/y.f32','-af','volume=0dB,alimiter=limit=0.79:attack=3:release=60:level=false','-ar','48000','-c:a','pcm_s24le','/tmp/m/son/mezcla.wav'])
    print(subprocess.run("ffmpeg -hide_banner -nostats -i /tmp/m/son/mezcla.wav -af ebur128=framelog=quiet:peak=true -f null - 2>&1 | grep -E 'I:|LRA:|Peak:'",shell=True,capture_output=True,text=True).stdout,round(time.time()-t0))
