"""Une las tomas elegidas de «Humo visto» en una sola escucha (sin cambiar tempo ni tono).
Uso: python3 escucha.py DIR_TOMAS SALIDA_BASE [bloque=ruta.wav ...]"""
import sys,subprocess,json,numpy as np
SR=24000
SEL=dict(h01_1=0,h01_2=1,h02_1=0,h02_2=1,h02_3=1,h02_4=0,h03_1=1,h03_2=1,h03_3=0,h04_1=1,h04_2=0,h05_1=1,h05_2=2,h05_3=3,
 h06_1=3,h06_2=1,h07_1=3,h07_2=2,h07_3=3,h07_4=2,h08_1=1,h08_2=2,h08_3=0,h08_4=2,h09_1=0,h09_2=1,h09_3=0,h10_1=1,h10_2=1,
 h10_3=3,h10_4=3,h11_1=1,h11_2=1,h11_3=1,h12_1=0,h12_2=2,h13_1=3,h13_2=3,h13_3=2,h13_4=1,h14_1=3,h14_2=2,h14_3=3,h14_4=2,h14_5=1,h14_6=1)
# silencio tras cada bloque: 0,8 s normal, 1,8 s entre capítulos, más largo en las revelaciones
PAUSA=dict(h01_1=.65,h01_2=5.6,h02_1=.55,h02_2=.7,h02_3=.5,h02_4=2.3,h03_1=.6,h03_2=.45,h03_3=2.7,h04_1=.7,h04_2=2.1,h05_1=.9,h05_2=.5,h05_3=2.2,h06_1=.65,h06_2=2.1,h07_1=1.0,h07_2=.55,h07_3=1.1,h07_4=3.4,h08_1=.6,h08_2=.45,h08_3=.7,h08_4=2.2,h09_1=.7,h09_2=.5,h09_3=2.4,h10_1=.55,h10_2=.9,h10_3=1.9,h10_4=2.5,h11_1=.45,h11_2=1.4,h11_3=2.1,h12_1=.6,h12_2=2.4,h13_1=.7,h13_2=1.3,h13_3=1.1,h13_4=2.5,h14_1=.5,h14_2=1.3,h14_3=.7,h14_4=.45,h14_5=1.4,h14_6=22)
def lee(p):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout
    return np.frombuffer(r,np.float32).astype(np.float64)
def limpia(x):
    """Quita el silencio sobrante, deja aire y funde los bordes (15 ms y 130 ms)."""
    n=240; e=np.array([np.sqrt((x[k:k+n]**2).mean()) for k in range(0,len(x)-n,n)]); on=np.where(e>e.max()*10**(-45/20))[0]
    a=max(0,on[0]*n-1200); b=min(len(x),(on[-1]+1)*n+3600); x=x[a:b].copy()
    x[:360]*=np.linspace(0,1,360); m=3120; x[-m:]*=.5+.5*np.cos(np.linspace(0,np.pi,m)); return x
def rms(x):
    e=np.array([np.sqrt((x[k:k+1200]**2).mean()) for k in range(0,len(x)-1200,1200)]); return np.sqrt((e[e>e.max()*.1]**2).mean())
if __name__=='__main__':
    D,S=sys.argv[1:3]; alt=dict(a.split('=') for a in sys.argv[3:]); ids=list(SEL); out=[np.zeros(SR//2)]; t=.5; idx=[]
    for i,b in enumerate(ids):
        x=limpia(lee(alt.get(b) or f'{D}/humo_{b[1:3]}/tomas/{b}_t{SEL[b]}.wav')); x*=.1/rms(x)
        ult=i==len(ids)-1; p=PAUSA.get(b,2.0 if ult else 1.8 if ids[i+1][:3]!=b[:3] else .8)
        idx.append((b,round(t,2),round(t+len(x)/SR,2))); out+=[x,np.zeros(int(p*SR))]; t+=len(x)/SR+int(p*SR)/SR
    y=np.concatenate(out).astype(np.float32)
    f='loudnorm=I=-14:TP=-2:LRA=11'
    r=subprocess.run(['ffmpeg','-hide_banner','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f+':print_format=json','-f','null','-'],input=y.tobytes(),capture_output=True).stderr.decode()
    j=json.loads(r[r.rindex('{'):r.rindex('}')+1]); g=-14-float(j['input_i'])
    # ganancia fija y limitador suave de picos: conserva la dinámica de la lectura
    af=f'aresample=96000,volume={g:.2f}dB,alimiter=limit=0.80:attack=4:release=60:level=0,aresample=48000'
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',af,'-c:a','pcm_s24le',S+'.wav'],input=y.tobytes(),check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',S+'.wav','-b:a','192k',S+'.mp3'],check=True)
    json.dump(idx,open(S+'.json','w')); print('duración',round(t,1),'s','ganancia',round(g,2),'pico entrada',j['input_tp'])
    for c in range(1,15):
        s=next(k for k in idx if k[0].startswith(f'h{c:02d}')); print(c,f'{int(s[1]//60)}:{int(s[1]%60):02d}')
