"""linea.py: un plano por frase, con identificador fijo: V<parte><letra> según guion_v5, M<parte><letra> las frases nuevas de v6. Escribe /tmp/m/tl.json"""
import json,sys,os; sys.path.insert(0,'/mnt/project-files/voynich/codigo'); import guion_v5,guion
ID={t:'V%02d%s'%(i,chr(97+j)) for i,(_,l) in enumerate(guion_v5.B,1) for j,(t,_) in enumerate(l)}; ID[guion.B[0][1][3][0]]='V01b'
for i,(_,l) in enumerate(guion.B,1):
    n=0
    for t,_ in l:
        if t not in ID: ID[t]='M%02d%s'%(i,chr(97+n)); n+=1
def linea(T):
    L=[]
    for i,q in enumerate(T):
        ant=T[i-1]['fin'] if i else 0; hueco=q['ini']-ant; a=0 if i==0 else int(round((q['ini']-(hueco-.25 if ID[q['texto']]=='V01h' else min(.35,hueco*.45)))*30)); L.append(dict(id=ID[q['texto']],a=a,voz=q['ini'],fin=q['fin'],txt=q['texto']))
    FIN=int((T[-1]['fin']+19.5)*30)
    for i,l in enumerate(L): l['z']=L[i+1]['a'] if i+1<len(L) else FIN; l['cola']=10 if i+1<len(L) else 0
    return L
def provisional(): # duraciones aproximadas hasta tener la voz nueva
    V={q['texto']:q for q in json.load(open('/mnt/project-files/voynich/voz/tiempos.json'))}; t=.35; T=[]
    for i,(_,l) in enumerate(guion.B,1):
        for j,(x,_) in enumerate(l): d=V[x]['fin']-V[x]['ini'] if x in V else len(x)/14.6; T.append(dict(texto=x,ini=t,fin=t+d,parte=i)); t+=d+(2.1 if j==len(l)-1 else V[x]['pausa'] if x in V else .8)
    return T
if __name__=='__main__':
    T=json.load(open('/mnt/project-files/voynich/voz/tiempos.json')); T=T if any('inteligencia artificial. Y hay' in q['texto'] for q in T) else provisional(); L=linea(T); json.dump(L,open('/tmp/m/tl.json','w'),ensure_ascii=False,indent=0); print(len(L),L[-1]['z']/30)
    if '-v' in sys.argv: [print(l['id'],round((l['z']-l['a'])/30,1),l['txt'][:80]) for l in L]
