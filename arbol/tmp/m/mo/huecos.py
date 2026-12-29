import numpy as np
m=np.fromfile('/tmp/m/son/mus.f32','f4').reshape(2,-1).mean(0); sr=48000
w=sr//2; n=len(m)//w; e=20*np.log10(np.sqrt((m[:n*w].reshape(n,w)**2).mean(1))+1e-9)
print('dur',len(m)/sr,'mediana',np.median(e),'p5',np.percentile(e,5))
D=len(m)/sr; b=0
for i in range(n):
    if e[i]<np.median(e)-12: print('%.1f'%(i*.5),'%.1f'%e[i],end=' | ')
print()
