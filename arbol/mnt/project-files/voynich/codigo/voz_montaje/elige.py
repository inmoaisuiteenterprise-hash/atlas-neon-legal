"""Mide las 6 tomas de cada bloque (quiebros, final, ritmo, texto) y ordena. Escribe /tmp/v/eleccion.json"""
import json,glob,os,re,sys,difflib,numpy as np,soundfile as sf
sys.path[:0]=['/mnt/project-files/naufragios_1864/codigo','/mnt/project-files/naufragios_1864/codigo/montaje_24-12']
from escucha import SR,lee,limpia; from quiebro import uno; from multiprocessing import Pool
NU={'2017':'dos mil diecisiete','2018':'dos mil dieciocho','2019':'dos mil diecinueve','2003':'dos mil tres','51':'cincuenta y uno','1667':'mil seiscientos sesenta y siete','35':'treinta y cinco','35000':'treinta y cinco mil','14':'catorce','10':'diez','600':'seiscientos','1637':'mil seiscientos treinta y siete','1639':'mil seiscientos treinta y nueve','1665':'mil seiscientos sesenta y cinco','1912':'mil novecientos doce','1921':'mil novecientos veintiuno','1926':'mil novecientos veintiséis','1930':'mil novecientos treinta','1944':'mil novecientos cuarenta y cuatro','2024':'dos mil veinticuatro','160':'ciento sesenta','12':'doce','11':'once','7':'siete','4':'cuatro','2':'dos','3':'tres','16':'dieciséis','17':'diecisiete','15':'quince','28':'veintiocho','6':'seis','60':'sesenta','25':'veinticinco','50':'cincuenta','254':'doscientos cincuenta y cuatro','31':'treinta y uno','1':'uno','1907':'mil novecientos siete','5':'cinco','19':'diecinueve'}
N=lambda s:re.sub(r'[^\wáéíóúñü ]','',' '.join(NU.get(w.strip('.,;:?¿'),w) for w in s.lower().replace('-',' ').split())).split()
def f(p):
    x=limpia(lee(p)); n=int(.05*SR); e=[20*np.log10(np.sqrt((x[i:i+n]**2).mean())+1e-9) for i in range(0,len(x)-n,n)]; o='/tmp/v/corte/'+os.path.basename(p); sf.write(o,x,SR); return os.path.basename(p)[:-4],uno(o)[1],e[-1]-max(e),len(x)/SR
if __name__=='__main__':
    os.makedirs('/tmp/v/corte',exist_ok=True); GG='/tmp/v/cc/'+(sys.argv[1] if len(sys.argv)>1 else '*'); Q={r[0]:r[1:] for r in Pool(os.cpu_count()).map(f,sorted(glob.glob(GG+'/tomas/*.wav')),chunksize=2)}; R={}
    for m in sorted(glob.glob(GG+'/metricas.json')):
        for b in json.load(open(m))['bloques']:
            if f"{b['id']}_t0" not in Q: continue
            A=N(b['texto']); ac={t['toma']:difflib.SequenceMatcher(None,A,N(t['transcripcion']),autojunk=False).ratio() for t in b['tomas']}; md=np.median([Q[f"{b['id']}_t{t['toma']}"][2] for t in b['tomas']]); mac=max(ac.values()); L=[]
            for t in b['tomas']:
                q,z,d=Q[f"{b['id']}_t{t['toma']}"]; g=[(round(w[0],1),round(12*np.log2(w[2]/w[1]),1)) for w in q if abs(12*np.log2(w[2]/w[1]))>=3.44]; sev=sum(abs(12*np.log2(w[2]/w[1]))-1.15 for w in q)
                p=1.5*len(g)+.06*sev+1.6*max(0,z+45)/35+14*(mac-ac[t['toma']])+(3 if t['atasco'] else 0)+6*max(0,abs(d/md-1)-.06); L.append(dict(t=t['toma'],p=round(p,2),g=g,z=round(z),d=round(d,2),ac=round(ac[t['toma']],3),tr=t['transcripcion']))
            L.sort(key=lambda l:l['p']); R[b['id']]=dict(texto=b['texto'],L=L,frases=b['frases'],eleg=b['elegida']); B=N(L[0]['tr'])
            print(b['id'],' '.join(f"t{l['t']}:{l['p']}/{l['d']}s" for l in L[:3]),[(' '.join(A[a:c]),' '.join(B[u:v])) for o,a,c,u,v in difflib.SequenceMatcher(None,A,B,autojunk=False).get_opcodes() if o!='equal'])
    if len(sys.argv)>1 and os.path.exists('/tmp/v/eleccion.json'): R={**json.load(open('/tmp/v/eleccion.json')),**R} # solo mide la tanda pedida
    json.dump(R,open('/tmp/v/eleccion.json','w'),ensure_ascii=False,indent=1)
