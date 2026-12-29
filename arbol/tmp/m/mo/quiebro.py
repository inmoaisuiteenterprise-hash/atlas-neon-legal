# saltos bruscos (≥10 % en 15 ms) dentro de un tramo sonoro, vistos por Praat; más tramos con subarmónicos (voz partida)
import parselmouth as pm,numpy as np,soundfile as sf,json,glob,os
from multiprocessing import Pool
def uno(p):
    x,sr=sf.read(p); s=pm.Sound(x,sr); r=[]; A=[]
    for w in ('ac','cc'):
        q=(s.to_pitch_ac if w=='ac' else s.to_pitch_cc)(time_step=.005,pitch_floor=65,pitch_ceiling=350); A.append((q.xs(),q.selected_array['frequency'],q.selected_array['strength']))
    t,f,st=A[0]; g=np.interp(t,A[1][0],A[1][1]); I=s.to_intensity(65,.005); e=np.interp(t,I.xs(),I.values[0]); mx=np.percentile(e,95); v=(f>0)
    d=np.diff(np.r_[0,v.astype(int),0]); a,b=np.flatnonzero(d==1),np.flatnonzero(d==-1)
    for i,j in zip(a,b):
        if j-i<16: continue
        k=np.arange(i+5,j-8); y=np.abs(np.log2(f[k+3]/f[k])*12); z=np.where((g[k+3]>0)&(g[k]>0),np.abs(np.log2(np.maximum(g[k+3],1)/np.maximum(g[k],1))*12),0)
        m=(y>1.65)&(z>1.65)&(e[k]>mx-14)&(e[k+3]>mx-14)
        if m.any(): q=k[m][np.argmax(y[m])]; r.append((round(float(t[q]),2),round(float(f[q])),round(float(f[q+3])),round(float(e[q]-mx),1),round(float(min(st[q],st[q+3])),2)))
    return os.path.basename(p)[:-4],r
if __name__=='__main__':
    R=Pool(3).map(uno,sorted(glob.glob('/tmp/m/voz/fr/*.wav')))
    print('limpias',sum(not r for _,r in R)); [print(n,r) for n,r in R if r]
