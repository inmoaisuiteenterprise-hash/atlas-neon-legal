# dun9.py: expediente 06 (apertura y cierre)
from dunlib import *
import dunlib
EA=dict(cx=.50,cy=.52,z=1.05,px=.05,py=.0,pz=0.); EB=dict(cx=.52,cy=.56,z=1.45,px=-.04,py=0,pz=.15)
def _q(n): return os.path.exists(f'/tmp/m/m3/{n}_lam.npy')
@functools.lru_cache(4)
def _lam(n): return capa._aces(np.clip(np.load(f'/tmp/m/m3/{n}_lam.npy').astype(f32)*1.2,0,None),2.1).astype(f32)
def abre(t,T):
    k=suave(t/T,.1); n=int(round((t-.50)*30)); n=0 if n<1 else min(22,n) # medio segundo para leer la etiqueta y la tapa gira a un paso por fotograma: sin dobles imágenes
    if n and not _q('exp%02d'%n): n=22
    return fin(mesa3('exp%02d'%n,dict(lam=1.2,frio=1.2) if n==0 else dict(lam=1.2),**{q:mz(EA[q],EB[q],k) for q in EA}).im,.8)
