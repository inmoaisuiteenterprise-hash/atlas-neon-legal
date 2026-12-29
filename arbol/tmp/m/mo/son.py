# son.py: música y ambientes por síntesis propia. python3 son.py [hasta_segundos] → son/mus.npy, son/amb.npy, son/mezcla.wav
import numpy as np,json,sys,math
from scipy.signal import fftconvolve,butter,sosfilt,sosfiltfilt
from functools import lru_cache
from cintas import lecho,trozo,cinta
DES=4.4 # la voz empieza 4,4 s más tarde: despacho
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
PART=dict(H01=([Dm,Bb,Gm,A7],6.7,.55,.35,'m',.35,1.0),H02=([Dm,Dq,Bb,F,Gm,Dm],9.,.35,0,'a',.42,.9),H03=([Bb,F,C,Dm],8.,.45,0,'m',.45,.95),H04=([Gm,Dm,Eb,A7],7.,.6,.5,'r',.30,.95),H05=([Dm,Bbm,Gm,A7],7.,.9,0,'',.55,1.15),H06=([Dq,Eb,Dm,Bb],8.,.25,.45,'r',.25,.85),H07=([Bb,Gm,Dm,A7,Eb],8.5,.7,.3,'a',.45,1.),H08=([F,C,Dm,Bb,Gm,Dm],8.,.5,0,'m',.45,.95),H09=([Dm,F,C,Gm,Bb,C],8.,.8,0,'a',.55,1.1),H10=([Gm,Dm,Eb,Dm,Bb,A7],8.5,.3,.3,'r',.28,.85),H11=([Dm,Gm,Eb,A7],7.,.75,.6,'m',.40,1.),H12=([Bb,Dm,Gm,Dq],8.,.4,0,'r',.32,.9),H13=([Dm,Eb,Bbm,A7],8.,.7,.5,'m',.38,1.),H14=([Bb,F,Gm,Dm,Bb,F,C,F],9.5,.3,0,'a',.45,1.05))
MOT=[(0,69),(1.5,65),(3.,62),(4.5,64),(9.,69),(10.5,65),(12,67),(15,64)] # tres notas que bajan y una pregunta
# revelaciones: instante en que vuelve la música tras el silencio
REV={}
def rev(i,d): REV[i]=VOZ[i]+d
REV['H01']=13.0; rev('H04b',4.2); rev('H05c',1.6); rev('H07e',3.9); rev('H10f',5.6); rev('H11e',.35); rev('H13e',4.6); rev('H14g',14.6)
def musica():
    b=np.zeros((2,N),f32); sec=np.zeros((2,N),f32); per=np.zeros((2,N),f32); caps=sorted(PART)
    for ci,c in enumerate(caps):
        a=T[[i for i in T if i[:3]==c][0]][0]; z=T[[i for i in T if i[:3]==c][-1]][1]
        if a>FIN: break
        ac,s,pu,tc,pi,br,nv=PART[c]; n=max(1,round((z-a)/s)); s=(z-a)/n
        for i in range(n):
            if a+i*s>FIN: break
            q=ac[i%len(ac)]; t0=a+i*s; k=i/max(1,n-1); w=nv*(.72+.38*math.sin(math.pi*min(1,k*1.05))**.8)
            for j,m in enumerate(q): pon(b,cuerda(m,s,br+.18*k-(.12 if j>2 else 0),1.6 if i else 1.0,2.2),t0-.4,w*(.34 if j==0 else .26 if j==1 else .15))
            if i%4==2 and br>.4: pon(b,cuerda(q[-1]+12,s*.9,.2,3,3,3),t0,w*.07)
            be=60/66
            if pu:
                for e in range(int(s/be*2)):
                    if e%8 in ((0,3,6) if pu>.6 else (0,4)): pon(per,pulso(q[0] if q[0]>=33 else q[0]+12,pu*(1 if e%8==0 else .6)),t0+e*be/2,.5)
            if tc:
                for e in range(int(s/be)): pon(per,tic(tc*(.55 if e%2 else .4),2300 if e%2 else 1750),t0+e*be,.10,(.35 if e%2 else -.35))
            if pi=='a': 
                for e in range(int(s/be*1)): 
                    if (e+i)%3!=2: pon(sec,piano(q[2+(e*2+i)%3]+12,.45+.15*((e%4)==0)),t0+e*be+R.normal(0,.012),.20,(.3*math.sin(e)))
            if pi=='r' and i%2==0: pon(sec,piano(q[4]+12,.55),t0+.2,.26,-.2); pon(sec,piano(q[3]+12,.4),t0+be*3+.2,.2,.25)
        if pi=='m':
            tt=a+.6
            while tt<z-5:
                for d,m in MOT: 
                    if tt+d*60/66<z-1: pon(sec,piano(m+(0 if (d<8) else 0),.62),tt+d*60/66,.30,.12); pon(sec,piano(m-12,.4),tt+d*60/66+.02,.14,-.2)
                tt+=20*60/66
    x=b+sec*1.0; x=x*.8+sala(x,3.8)*.62+per+sala(per,1.6)*.12
    g=np.ones(N,f32); t=np.arange(N)/SR
    for i,r in REV.items():
        if r<FIN+3: g*=1-.42*np.clip((t-(r-2.1))/.8,0,1)*(1-np.clip((t-r)/.9,0,1)) # Ilias, 24-12: la música nunca se calla; antes de una revelación solo se recoge
    x*=g; dr=np.zeros((2,N),f32)
    for i,r in REV.items(): pon(dr,sub(),r,1.)
    x=filt(filt(x,45,o=2),b=8000); return x,filt(dr,30,o=2),g
# ---- ambientes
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
AMB={ # ambiente principal por plano
**{i:'sala .6' for i in 'H02b H02f H03e H04a H04f H04g H06a H06b H08a H08b H08c H08f H08g H09c H09e H10a H10g H11b H11f H11g H13b H13g H14a H14b'.split()},
**{i:'viento .8|mar .3' for i in 'H02c H02h H02i H03a H04e H05f H05g H06d H06e H07a H07c H07d H07e H07f H07g H10b H12d H14c H14d H14f'.split()},
**{i:'mar .9|viento .3' for i in 'H02a H02d H02e H02g H03b H09f H09h H10c H12a H14e'.split()},
**{i:'tormenta .9|lluvia .5' for i in 'H05a H05b H05c H12e H13f'.split()},**{i:'bosque .9' for i in 'H03d H04b H04c H08e H12c'.split()},
**{i:'fuego .8' for i in 'H05e H07b H10h'.split()},**{i:'orilla .9' for i in 'H05d H06c H06g H07h H09a H09b H09g H11d H11e H13c H13d H12b H14g'.split()},**{i:'lluvia .8|viento .4' for i in 'H06f H09d H10d H10e H10f'.split()},
'H07i':'viento .7|orilla .35','H03c':'sala .5|mar .3','H03f':'mar .6','H08d':'fuego .7','H13a':'viento .8','H13e':'sala .6','H11a':'sala .8','H11c':'sala .3','H14h':'orilla .9|sala .7'}
def ambientes():
    o=np.zeros((2,N),f32); t0=0
    for r in TL:
        a,z=r['a']/30,r['z']/30
        if a>FIN: break
        for p in ([] if r['id']=='H01' else AMB.get(r['id'],'sala .5').split('|')):
            q,g=p.split(); n=int((z-a+1.4)*SR); L=int(60*SR); b=amb(q,L); i=int((a*7919)%max(1,60-(z-a)-1.5)*SR); s=np.take(b,np.arange(i,i+n)%L,axis=1)*env(n,.7,.7); s=s*np.interp(np.arange(n)/SR,[0,9.4,12.6],[1,1,0] if q=='orilla' else [0,.15,1]).astype(f32) if r['id']=='H14h' else s; pon(o,s,a-.7,float(g))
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
fx('H02a',0,lambda:ola(4.5),.6); fx('H02f',.1,lambda:papel(.8,5),.4); fx('H03a',-.3,lambda:soplo(2.,7,180,1800),.6); fx('H04a',.1,lambda:papel(.7,6),.35); fx('H04g',.9,lambda:papel(1.2,8),.5); fx('H04g',3.1,lambda:golpe(45,.6,.6),.30)
fx('H05a',1.15,lambda:trueno(5.5),1.); fx('H05a',3.35,lambda:trueno(5.),.9); fx('H05b',0,lambda:ola(4.),.9); fx('H05c',.4,lambda:trueno(4.),.8); fx('H05c',.2,lambda:golpe(30,1.8,1.2),.8); fx('H05e',3.45,cerilla,.9)
fx('H07f',.6,lambda:soplo(2.2,21,120,1000),.6)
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
CIE=15.64 # a mitad de la tapa que se cierra (el viaje del comienzo al revés)
fx('H14h',CIE-.75,lambda:papel(1.5,2),1.1); fx('H14h',16.48,lambda:golpe(35,.5,.5),.60) # tapa que vuelve y cae
def tampon(): # sello de caucho: aire de la caída, golpe seco de madera sobre cartón y el despegue de la tinta
    n=int(1.0*SR); t=np.arange(n)/SR; o=filt(ruido(n,81),300,1600)*(np.exp(-((t-.24)/.07)**2)*.22); u=np.clip(t-.30,0,None)*(t>=.30); m=(t>=.30)
    o+=m*(np.sin(2*np.pi*82*u*(1+.35*np.exp(-u*45)))*np.exp(-u*17)*.95+np.sin(2*np.pi*236*u)*np.exp(-u*42)*.30)+m*filt(ruido(n,82),220,2400)*np.exp(-u*46)*.75
    w=np.clip(t-.47,0,None)*(t>=.47); return (o+(t>=.47)*filt(ruido(n,83),1400,5200)*np.exp(-w*60)*.13).astype(f32)
def farolfin(): # la llama se sacude, se ahoga y la mecha sisea
    n=int(4.2*SR); t=np.arange(n)/SR; a=sum(np.exp(-((t-c)/.055)**2)*g for c,g in ((.18,.8),(.36,.45),(.62,1.),(.86,.6))); x=filt(ruido(n,84),90,620)*a*.8
    q=np.clip(t-1.0,0,None)*(t>=1.); return (x+(t>=1.)*(filt(ruido(n,85),2600,8200)*np.exp(-q*2.1)*.16*(1+.4*np.sin(37*t))+filt(ruido(n,86),180,900)*np.exp(-((q-.12)/.16)**2)*.5)).astype(f32)
fx('H14h',16.75,tampon,1.5,-.15)
def guarda(): # el expediente cae en su hueco, se recuesta y las carpetas se acomodan
    n=int(1.5*SR); t=np.arange(n)/SR; o=filt(ruido(n,91),350,2600)*np.exp(-((t-.36)/.13)**2)*.20
    for c,g,f in ((.50,1.,96),(.67,.28,120),(.95,.55,140),(1.03,.18,170)): u=np.clip(t-c,0,None); m=t>=c; o=o+m*g*(np.sin(2*np.pi*f*u*(1+.3*np.exp(-u*50)))*np.exp(-u*26)*.55+filt(ruido(n,int(f)),260,3200)*np.exp(-u*44)*.65)
    return (o+filt(ruido(n,93),900,5200)*np.exp(-((t-.86)/.09)**2)*.12).astype(f32)
def cajon(): # madera que corre por su guía y topa; el tirador de latón tintinea
    n=int(2.2*SR); t=np.arange(n)/SR; k=np.clip(t/.86,0,1); r=filt(ruido(n,95),70,520)*(k**1.3)*(t<.86)*lfo(n,31,4,.65,1.)*.75+filt(ruido(n,96),700,2600)*(k**1.6)*(t<.86)*.12; u=np.clip(t-.86,0,None); m=t>=.86
    return (r+m*(np.sin(2*np.pi*58*u*(1+.4*np.exp(-u*40)))*np.exp(-u*9)*1.0+np.sin(2*np.pi*131*u)*np.exp(-u*19)*.5+filt(ruido(n,97),160,1900)*np.exp(-u*30)*.9+(np.sin(2*np.pi*2140*u)*.05+np.sin(2*np.pi*3310*u)*.03)*np.exp(-u*9))).astype(f32)
fx('H14h',18.45,guarda,1.9,.05); fx('H14h',18.45+1.75,cajon,1.35,-.05); fx('H14h',21.70,farolfin,2.0,.3); fx('H14h',22.55,lambda:soplo(4.6,87,160,900),.75,.1); fx('H14h',26.0,lambda:papel(1.4,2),1.0,.15); fx('H14h',26.1,lambda:arco(3.2,62),.30)
fx('H07i',.15,hoguera,.9); fx('H07i',8.0,apaga,.55); fx('H07i',11.7,bajada,.55); fx('H07i',14.35,brasa,.75); fx('H07i',15.35,prende,.55)
fx('H08d',2.9,yunque,.35,-.2); fx('H08d',3.75,yunque,.40,.1); fx('H08d',4.6,yunque,.42,0); fx('H10f',5.4,lambda:pizarra(1.),.6); fx('H12e',2.6,lambda:ola(4.),.9); fx('H13f',1.2,lambda:trueno(5.),1.); fx('H13f',4.4,lambda:trueno(5.),.8)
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
    raw=subprocess.run(['ffmpeg','-v','error','-i','/tmp/m/voz/voz.wav','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout; v=np.frombuffer(raw,f32); c_=int((T['H07i'][0]+6.85-DES)*SR); print('corte de voz, nivel',np.abs(v[c_-2400:c_+2400]).max()); v=np.concatenate([v[:c_],np.zeros(int(3.5*SR),f32),v[c_:]])[:N]; v=np.concatenate([np.zeros(int(DES*SR),f32),v])[:N]; v=np.pad(v,(0,N-len(v))); k=duck(v)
    mu,dr,g=musica(); print('música',round(time.time()-t0)); am=ambientes(); ef=np.zeros((2,N),f32); [pon(ef,f(),t,q,p) for f,t,q,p in FX if t<FIN]; ef=ef*.85+sala(ef,1.8)*.25; print('ambiente',round(time.time()-t0))
    hab=k>.6; mu*=db(-20.5)/rms(mu,g>.9); am*=db(-33)/rms(am,np.ones(N,bool)); dr*=db(-13); ef*=db(-15)
    mu=nivela(mu); mu*=1-.50*k; am*=1-.35*k; ef*=1-.30*k # −4,7 dB la música bajo la voz, −3,7 el ambiente
    fi=np.clip((TOT-np.arange(N)/SR-1.)/39.,0,1)**1.2; mu*=fi; am*=np.clip((TOT-np.arange(N)/SR)/6.,0,1)
    from apertura import apertura; ap=apertura(32.17+1.2); vc=np.interp(np.arange(len(ap[0])),np.arange(len(k)),k); ap*=(1-.45*vc); na=min(N,ap.shape[1]); am[:,:na]+=ap[:,:na]
    v=voz_eq(v); mu.astype(f32).tofile('/tmp/m/son/mus.f32'); y=np.stack([v,v])*.985+mu+dr+am+ef; y[:,:int(.03*SR)]*=np.linspace(0,1,int(.03*SR))
    y.T.astype(f32).tofile('/tmp/m/son/y.f32'); print('pico',20*np.log10(np.abs(y).max()),'música bajo voz',20*np.log10(rms(mu,hab)),'voz',20*np.log10(rms(np.stack([v,v]),np.abs(v)>.01)))
    subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','/tmp/m/son/y.f32','-af','volume=0dB,alimiter=limit=0.79:attack=3:release=60:level=false','-ar','48000','-c:a','pcm_s24le','/tmp/m/son/mezcla.wav'])
    print(subprocess.run("ffmpeg -hide_banner -nostats -i /tmp/m/son/mezcla.wav -af ebur128=framelog=quiet:peak=true -f null - 2>&1 | grep -E 'I:|LRA:|Peak:'",shell=True,capture_output=True,text=True).stdout,round(time.time()-t0))
