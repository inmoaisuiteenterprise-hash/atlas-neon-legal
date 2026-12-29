# mira.py H01a:.1,.5 ... → hoja de fotogramas a tamaño medio
import sys,json,importlib,glob,time; sys.path.insert(0,'/tmp/m/mo'); from capa import *
from multiprocessing import Pool
TL={r['id']:r for r in json.load(open('/tmp/m/tl.json'))}
def todos():
    P={}
    for f in sorted(glob.glob('/tmp/m/mo/dun[0-9]*.py')):
        n=f.split('/')[-1][:-3]
        P.update(importlib.import_module(n).P)
    return P
def seg(f,t,D):
    try: return u8(f(t,D))
    except Exception: import traceback; print('FALLO',traceback.format_exc()[-500:],flush=True); return np.zeros((H,W,3),np.uint8)
def g(a):
    global PP
    try: PP
    except NameError: PP=todos()
    i,k=a; D_=(TL[i]['z']-TL[i]['a'])/30; t0=time.time(); im=seg(PP[i],k*D_,D_); return cv2.resize(im,(960,540),interpolation=cv2.INTER_AREA),i,k,round(time.time()-t0,2)
if __name__=='__main__':
    n=int(sys.argv[1]); A=[(x.split(':')[0],float(k)) for x in sys.argv[2:] for k in x.split(':')[1].split(',')]
    with Pool(4) as p: r=p.map(g,A,1)
    print([(x[1],x[3]) for x in r]); L=[x[0] for x in r]
    while len(L)%n: L.append(np.zeros((540,960,3),np.uint8))
    o=np.vstack([np.hstack(L[i:i+n]) for i in range(0,len(L),n)])[...,::-1]; k=min(1,1920/o.shape[1]); cv2.imwrite('/tmp/m/p.jpg',cv2.resize(o,None,fx=k,fy=k,interpolation=cv2.INTER_AREA),[1,90])
