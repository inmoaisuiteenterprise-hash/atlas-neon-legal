import json
G='/mnt/project-files/naufragios_1864/'; F=json.load(open(G+'guion/guion_v4_frases.json')); A=json.load(open(G+'voz/Humo_visto_voz_escucha.json')); N=json.load(open('/tmp/m/voz/voz.json')); n={b:(a,e) for b,a,e in N}; TL=[]
for f in F:
    b,a,e=[x for x in A if x[1]<=f['inicio']+.35][-1]; TL.append([f['id'],round(n[b][0]+max(0,f['inicio']-a),2),f['texto']])
TOT=n['h14_6'][1]+22; R=[]
for i,(d,t,x) in enumerate(TL): a=0 if i==0 else round((t-.18)*30); z=round((TL[i+1][1]-.18)*30) if i+1<len(TL) else round(TOT*30); R.append(dict(id=d,a=a,z=z,voz=t,txt=x))
json.dump(R,open('/tmp/m/tl.json','w'),ensure_ascii=False,indent=0); print(R[-1]['z']/30); [print(r['id'],round(r['a']/30,1),round((r['z']-r['a'])/30,1),end=' | ') for r in R]
