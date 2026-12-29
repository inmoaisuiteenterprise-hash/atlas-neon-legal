"""paltiempos.py: tiempos por palabra; alinea la puntuación con los silencios medidos de la voz → /tmp/m/pal.json"""
import json,numpy as np,re,subprocess
from functools import lru_cache
raw=subprocess.run(['ffmpeg','-v','error','-i','/tmp/v/m/narra.wav','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout; a=np.frombuffer(raw,'f4'); h=160; e=20*np.log10(np.sqrt((a[:len(a)//h*h].reshape(-1,h)**2).mean(1))+1e-9)
if __name__=='__main__':
    T=json.load(open('/tmp/m/tl.json')); O={}; print(np.percentile(e,[1,5,10,20,50]))
    for l in T:
        x=l['txt']; i0,i1=int(l['voz']*100),int(l['fin']*100); q=np.convolve(e[i0:i1],np.ones(5)/5,'same')<-40; S=[];k=0
        while k<len(q):
            if q[k]:
                j=k
                while j<len(q) and q[j]: j+=1
                if j-k>=10 and k>5 and j<len(q)-3: S.append((k/100,j/100))
                k=j
            else: k+=1
        P=[m.end() for m in re.finditer(r'[.,:?]+(?=\s)',x)]; D=l['fin']-l['voz']; n=len(x)
        @lru_cache(None)
        def f(i,j):
            if i==len(P): return (.12*(len(S)-j),())
            c,r=f(i+1,j); o=(c+.55,(None,)+r)
            for k in range(j,len(S)):
                c,r=f(i+1,k+1); v=abs((S[k][0]+S[k][1])/2-D*P[i]/n)+c+.12*(k-j)
                if v<o[0]: o=(v,(k,)+r)
            return o
        A=[(0,0.)]
        for p,k in zip(P,f(0,0)[1]):
            if k is not None: A+=[(p-1,S[k][0]),(p+1,S[k][1])]
        A.append((n,D)); O[l['id']]=dict(d=l['voz']-l['a']/30,A=A,n=len(P),ok=sum(k is not None for k in f(0,0)[1]))
    json.dump(O,open('/tmp/m/pal.json','w')); print(sum(o['n'] for o in O.values()),sum(o['ok'] for o in O.values())); print(O['V01c'],O['V02e'])
