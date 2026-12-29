"""pide.py: reparte los planos entre N trabajos según fotogramas. python3 pide.py nombre N [IDs...] > pedido.json"""
import json,sys
TL=json.load(open('/tmp/m/tl.json')); nom,N=sys.argv[1],int(sys.argv[2]); S=set(sys.argv[3:])
L=sorted([(l['z']-l['a']+l['cola'],l['id']) for l in TL if not S or l['id'] in S],reverse=True); G=[[0,[]] for _ in range(N)]
for n,i in L: g=min(G,key=lambda g:g[0]); g[0]+=n; g[1].append(i)
D='/mnt/project-files/voynich/codigo/motor'
print(json.dumps(dict(nombre=nom,trabajos=[dict(id='p%02d'%k,bpy='no',cmd=f'bash {D}/obra.sh '+' '.join(v),saca=['/tmp/m/pz/*.mp4']) for k,(n,v) in enumerate(G) if v]),indent=0)); print(max(g[0] for g in G),min(g[0] for g in G),file=sys.stderr)
