"""prueba.py IDs... [-n 4]: hoja de fotogramas de cada plano → /tmp/w/pr.jpg"""
import sys,json,cv2,numpy as np,time; from multiprocessing import Pool
def uno(x):
    import planos,traceback; i,t,D=x
    try: a=time.time(); im=planos.P[i](t,D); im=(np.clip(im,0,1)*255).astype('u1')[...,::-1].copy(); im=cv2.resize(im,(960,540),interpolation=3); cv2.putText(im,f'{i} {t:.1f} {time.time()-a:.1f}s',(12,34),0,.9,(0,255,255),2); return im
    except Exception: print(i,t,traceback.format_exc()[-700:]); return np.zeros((540,960,3),'u1')
if __name__=='__main__':
    v=sys.argv[1:]; n=4
    if '-n' in v: k=v.index('-n'); n=int(v[k+1]); del v[k:k+2]
    TL={r['id']:r for r in json.load(open('/tmp/m/tl.json'))}; L=[]
    for i in v: D=(TL[i]['z']-TL[i]['a'])/30; L+=[(i,D*(q+.12)/(n-1+.24) if n>1 else D/2,D) for q in range(n)]
    with Pool(4) as p: R=p.map(uno,L,chunksize=1)
    c=min(n,4) if n>1 else 3
    while len(R)%c: R.append(R[0]*0)
    m=np.vstack([np.hstack(R[k:k+c]) for k in range(0,len(R),c)]); s=min(1,2000/m.shape[1]); cv2.imwrite(__import__('os').environ.get('SAL','/tmp/w/pr.jpg'),cv2.resize(m,None,fx=s,fy=s,interpolation=3),[1,88])
