# pm.py: como mira.py pero dice qué falla
import sys,os,traceback; from mira import *
def g2(a):
    try: return g(a)
    except Exception as e: return np.zeros((540,960,3),np.uint8),a[0],a[1],traceback.format_exc()[-260:]
if __name__=='__main__':
    n=int(sys.argv[1]); A=[(x.split(':')[0],float(k)) for x in sys.argv[2:] for k in x.split(':')[1].split(',')]
    with Pool(int(os.environ.get("NP","3"))) as p: r=p.map(g2,A,1)
    [print(x[1],x[2],x[3]) for x in r if isinstance(x[3],str)]; print('s',sum(x[3] for x in r if not isinstance(x[3],str))/len(r)); L=[x[0] for x in r]
    while len(L)%n: L.append(np.zeros((540,960,3),np.uint8))
    o=np.vstack([np.hstack(L[i:i+n]) for i in range(0,len(L),n)])[...,::-1]; k=min(1,1920/o.shape[1]); cv2.imwrite('/tmp/m/p.jpg',cv2.resize(o,None,fx=k,fy=k,interpolation=cv2.INTER_AREA),[1,88])
