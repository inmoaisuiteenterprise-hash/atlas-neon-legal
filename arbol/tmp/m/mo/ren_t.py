# ren_t.py j ID:desde,desde…: rinde solo las piezas indicadas
import sys,ren
from multiprocessing import Process,Queue
if __name__=='__main__':
    j=int(sys.argv[1]); q=Queue()
    for x in sys.argv[2:]:
        i,l=x.split(':'); w=set(map(int,l.split(','))); [q.put(p) for p in ren.trozos(i) if p[1] in w]
    [q.put(None) for _ in range(j)]; ps=[Process(target=ren.obrero,args=(q,)) for _ in range(j)]; [p.start() for p in ps]; [p.join() for p in ps]; print('FIN',flush=True)
