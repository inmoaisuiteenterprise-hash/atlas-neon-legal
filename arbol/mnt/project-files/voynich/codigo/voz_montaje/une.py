"""Une la narración del Voynich (guion v8): busca cada frase en su bloque grabado. Lee /tmp/v/eleccion.json y /tmp/v/corte. Escribe /tmp/v/m/narra.wav y tiempos.json"""
import sys,json,subprocess,numpy as np,soundfile as sf
sys.path[:0]=['/mnt/project-files/voynich/codigo','/mnt/project-files/naufragios_1864/codigo']
from guion import B
from escucha import rms
SR=24000; E=json.load(open('/tmp/v/eleccion.json'))
NT={} # tomas nuevas elegidas a mano: bloque -> toma
US=json.load(open('/mnt/project-files/voynich/codigo/voz_montaje/tomas_usadas.json')); US={k:v for k,v in US.items() if k!='z01_1'}
for b in E:
    if b[0]=='n': US[b]=NT[b] if b in NT else E[b]['L'][0]['t']
DE={q['texto']:(b,i) for b in US for i,q in enumerate(E[b]['frases'])}
PA={'Le he dado':1.1,'Al final sabrás':.9,'Hasta aquí':.8,'Luego le di':1.0,'La máquina que acababa':1.3,'Le enseñé':1.2,'Ciento cuarenta':1.2,'Le pregunté también':1.3,'Y hay un signo':1.2,'Luego miró':1.5,'Entonces le pedí':1.4,'Entrené':1.7,'Y busqué':1.3,'Está en dos':1.6,'Le pasé':1.7,'Y hay un renglón':1.9,'No es una traducción':1.2,'Me había pasado':1.6,'Para salir':1.2,'Si me obligan':1.4,'No está maldito':1.2,'Es la que':1.6,'Quizá ese sea':2.0,'Y más de cinco mil':1.1,'Y hay un círculo':1.3,'En otra hoja':1.2,'Un nombre que alguien':1.0,'Diez meses':1.0,'Pero sigue haciendo':4.2,'Han pasado más':1.5,'Y en una de ellas':1.4,'Enero y febrero':1.4,'Imagina una carta':1.5,'Pasa año y medio':1.4,'Lo que Baresch':1.2,'El anciano era':1.6,'Murió tres':1.6,'Marci había enviado':1.7,'Lo había intentado él':1.6,'Fue un amigo':1.1,'No eran letras':1.4,'Se abrió cuando':1.2,'Un sabio inglés':1.2,'Si es así':1.5,'La tercera':1.3,'Que cinco personas':1.6,'La segunda':1.5,'Marci olvidó':1.2,'Como si alguien':1.0,'En los márgenes':.7}
def seg(x,tx,fr): # fr: tiempos medidos en otra toma del mismo bloque, como guía
    if len(tx)==1: return [(0,len(x)/SR)]
    n=240; e=np.array([np.sqrt((x[i:i+n]**2).mean()) for i in range(0,len(x)-n,n)]); s=e<e.max()*10**(-32/20); g=[];a=None
    for i,q in enumerate(np.r_[s,False]):
        if q and a is None:a=i
        if not q and a is not None:
            if i-a>=12 and a>5: g.append((a*.01,i*.01))
            a=None
    c=np.array([(fr[i]['fin']+fr[i+1]['ini'])/2 for i in range(len(fr)-1)])/fr[-1]['fin']*(len(x)/SR-.15); m=len(c); D=np.full((m,len(g)),1e9); K={}
    for j in range(m):
        for q,(u,v) in enumerate(g):
            co=((u+v)/2-c[j])**2*3-2.2*min(v-u,.9)
            if j:
                p,K[j,q]=min([(D[j-1][r],r) for r in range(q)],default=(1e9,0)); co+=p
            D[j][q]=co
    q=int(np.argmin(D[-1])); r=[q]
    for j in range(m-1,0,-1): q=K[j,q]; r.append(q)
    r=r[::-1]; return list(zip([0]+[g[q][1]-.05 for q in r],[g[q][0]+.08 for q in r]+[len(x)/SR]))
t=.35; out=[np.zeros(int(t*SR))]; T=[]; C={}
def bloque(b):
    if b not in C:
        r=E[b]; tx=[q['texto'] for q in r['frases']]; k=[l for l in r['L'] if l['t']==US[b]]; x,_=sf.read(f"/tmp/v/corte/{b}_t{US[b]}.wav"); x=x*.1/rms(x); C[b]=(x,seg(x,tx,r['frases']))
    return C[b]
for s,(tit,ls) in enumerate(B,1):
    G=[v for v,_ in ls]
    for j,g in enumerate(G):
        b,i=DE[g]; x,S=bloque(b); a,z=S[i]; y=x[int(a*SR):int(z*SR)].copy(); f1=int(.012*SR); f2=int(.05*SR); y[:f1]*=np.linspace(0,1,f1); y[-f2:]*=np.linspace(1,0,f2)
        fin=j+1==len(G); sig=DE[G[j+1]] if not fin else None; nat=S[i+1][0]-z if sig==(b,i+1) else 0
        p=next((v for q,v in PA.items() if g.startswith(q)),0); p=max(p,2.1) if fin else max(p,nat,.45) if nat else max(p,.8)
        if g=='Espera.': p=6.5 # el último plano se queda solo
        if fin and s==len(B): p=2.
        T.append(dict(parte=s,titulo=tit,ini=round(t,3),fin=round(t+len(y)/SR,3),texto=g,toma=b,pausa=round(p,2))); out+=[y,np.zeros(int(p*SR))]; t+=(len(y)+int(p*SR))/SR
json.dump(T,open('/tmp/v/m/tiempos.json','w'),ensure_ascii=False,indent=0); print('unida',round(t,1),flush=True)
y=np.concatenate(out).astype(np.float32); O='/tmp/v/m/narra.wav'
def lufs(cmd,inp=None):
    r=subprocess.run(['ffmpeg','-hide_banner','-nostats']+cmd+['-af','ebur128=peak=true:framelog=quiet','-f','null','-'],input=inp,capture_output=True).stderr.decode(); r=r[r.rindex('Summary:'):]; q=lambda k:r.split(k)[1].split()[0]; return dict(input_i=q('I:'),input_tp=q('Peak:'))
R=['-f','f32le','-ar',str(SR),'-ac','1','-i','-']; g=-14-float(lufs(R,y.tobytes())['input_i'])
for _ in range(6):
    subprocess.run(['ffmpeg','-v','error','-y']+R+['-af',f'aresample=96000,volume={g:.2f}dB,alimiter=limit=0.77:attack=4:release=60:level=0,aresample=48000','-c:a','pcm_s24le',O],input=y.tobytes(),check=True)
    j=lufs(['-i',O]); dg=-14-float(j['input_i']); g+=dg
    if abs(dg)<.06: break
json.dump(T,open('/tmp/v/m/tiempos.json','w'),ensure_ascii=False,indent=0)
print('dura',round(t,1),j['input_i'],j['input_tp'])
u=0
for q in T:
    if q['parte']!=u: u=q['parte']; print(f"{int(q['ini']//60)}:{q['ini']%60:04.1f} {q['titulo']}")
    d=q['fin']-q['ini']; w=len(q['texto'])/d
    if w>19 or w<9.5: print('   ritmo',round(w,1),q['toma'],round(d,1),q['texto'][:60])
