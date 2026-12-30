"""repasa.py: hojas con cuatro momentos de cada plano y avisos de saltos, parones y oscuridad. python3 repasa.py [IDs]"""
import json,sys,glob,subprocess,numpy as np,cv2; from multiprocessing import Pool
cv2.setNumThreads(1); O='/tmp/m/pz/'; TL=json.load(open('/tmp/m/tl.json')); w,h=480,270
def uno(l):
    n=l['z']-l['a']+l['cola']; F=[]
    for f in sorted(glob.glob(O+l['id']+'_?????.mp4')):
        b=subprocess.run(['ffmpeg','-v','error','-threads','1','-i',f,'-vf',f'scale={w}:{h}:flags=area','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout; F.append(np.frombuffer(b,np.uint8).reshape(-1,h,w,3))
    if not F: return l['id'],None,['FALTA'],[]
    F=np.concatenate(F); G=F.mean(3).astype('f4'); d=np.abs(np.diff(G,axis=0)).mean((1,2)); av=[]
    if len(F)!=n: av.append(f'fotogramas {len(F)}/{n}')
    for k in range(2,len(d)-2):
        v=np.median(np.r_[d[max(0,k-6):k],d[k+1:k+7]])
        if d[k]>3.2 and d[k]>5*v+.8: av.append(f'salto {k/30:.1f}s {d[k]:.1f}/{v:.1f}')
    q=d<.012; r=0
    for k,x in enumerate(q):
        r=r+1 if x else 0
        if r==15: av.append(f'parado {k/30:.1f}s')
    p=np.array([np.percentile(g[::4,::4],95) for g in G[::15]]); os=np.flatnonzero(p<22)
    if len(os): av.append(f'oscuro {len(os)*.5:.1f}s desde {os[0]*.5:.1f}')
    m=len(F); I=[]
    for k in (3,m//3,2*m//3,m-12): J=F[k].copy(); cv2.putText(J,f"{l['id']} {k/30:.1f}",(8,22),0,.65,(255,255,0),2); I.append(J)
    return l['id'],np.hstack(I),av,None
if __name__=='__main__':
    L=[l for l in TL if len(sys.argv)<2 or l['id'] in sys.argv[1:]]; R=Pool(4).map(uno,L,chunksize=1); im=[r[1] for r in R if r[1] is not None]
    for i in range(0,len(im),8): cv2.imwrite(f'/tmp/w/rep_{i//8:02d}.jpg',np.vstack(im[i:i+8])[...,::-1],[1,88])
    for r in R:
        if r[2]: print(r[0],r[2][:6])
    print(len(im),'planos')
