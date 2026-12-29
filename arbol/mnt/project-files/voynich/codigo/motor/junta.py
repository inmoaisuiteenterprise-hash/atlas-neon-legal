"""junta.py: une las piezas con encadenados de 1/3 s. python3 junta.py salida.mp4 [desde hasta] [audio]"""
import sys,os,json,subprocess,glob,numpy as np
TL=json.load(open('/tmp/m/tl.json')); O='/tmp/m/pz/'; W,H=1920,1080
def lee(i,n):
    for f in sorted(glob.glob(O+i+'_?????.mp4')):
        p=subprocess.Popen(['ffmpeg','-v','error','-i',f,'-f','rawvideo','-pix_fmt','yuv420p','-'],stdout=subprocess.PIPE)
        while True:
            b=p.stdout.read(W*H*3//2)
            if len(b)<W*H*3//2: break
            yield np.frombuffer(b,np.uint8)
def junta(sal,ini=0,fin=None,audio=None,crf='17'):
    L=[l for l in TL if l['z']>ini and l['a']<(fin or 1e9)]; c=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','yuv420p','-s','1920x1080','-r','30','-i','-']+(['-ss',str(L[0]['a']/30),'-i',audio] if audio else [])+['-c:v','libx264','-preset','medium','-crf',crf,'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g','60','-movflags','+faststart']+(['-c:a','aac','-b:a','256k','-shortest'] if audio else [])+[sal]
    p=subprocess.Popen(c,stdin=subprocess.PIPE); cola=[]; tot=0
    for l in L:
        n=l['z']-l['a']; k=0; nc=[]
        for f in lee(l['id'],n):
            if k<n:
                if k<len(cola): u=(k+1)/(len(cola)+1); u=u*u*(3-2*u); f=(cola[k]*(1-u)+f*u+.5).astype(np.uint8)
                p.stdin.write(f.tobytes()); tot+=1
            else: nc.append(f.astype(np.float32))
            k+=1
        assert k==n+l['cola'],(l['id'],k,n+l['cola']); cola=nc
    p.stdin.close(); assert p.wait()==0; print('LISTO',sal,tot/30)
if __name__=='__main__': a=sys.argv; junta(a[1],int(a[2]) if len(a)>2 else 0,int(a[3]) if len(a)>3 else None,a[4] if len(a)>4 else None)
