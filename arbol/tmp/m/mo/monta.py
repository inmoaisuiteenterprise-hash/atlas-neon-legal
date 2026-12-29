# monta.py desde_plano hasta_plano salida.mp4 [crf]: une piezas en orden + mezcla, con fotogramas comprobados
import sys,json,glob,subprocess,os
TL=json.load(open('/tmp/m/tl.json')); ids=[r['id'] for r in TL]; a,b,o=sys.argv[1:4]; crf=sys.argv[4] if len(sys.argv)>4 else '18'; S=TL[ids.index(a):ids.index(b)+1]; L=[]; tot=0
for r in S:
    n=r['z']-r['a']; e=[f"/tmp/m/pz/{r['id']}_{k:05d}.mp4" for k in range(0,n,60)]; f=[x for x in e if not os.path.exists(x)]
    if f: print('FALTAN',f); sys.exit(1)
    L+=e; tot+=n
open('/tmp/m/lista.txt','w').write(''.join(f"file '{x}'\n" for x in L)); t0=S[0]['a']/30; d=tot/30
g=float(os.environ.get('GAN','0')); subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i','/tmp/m/lista.txt','-ss',str(t0),'-t',str(d),'-i','/tmp/m/son/mezcla.wav','-map','0:v','-map','1:a','-af',f'volume={g}dB','-c:v','libx264','-preset','medium','-crf',crf,'-g','90','-bf','2','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',o],check=True)
print(tot,subprocess.run(['ffprobe','-v','error','-count_packets','-show_entries','stream=codec_name,width,height,nb_read_packets,duration','-of','csv=p=0',o],capture_output=True,text=True).stdout,os.path.getsize(o)/1e6)
