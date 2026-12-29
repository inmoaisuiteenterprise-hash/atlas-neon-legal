import json,sys,subprocess,os
base=sys.argv[1]; res={}
for c in sys.argv[2:]:
    wavs=[]
    for parte in ('cast','prueba'):
        d=f"{base}/{c}_{parte}"; m=json.load(open(d+'/metricas.json'))
        wavs+= [f"{d}/tomas/{b['id']}_t{b['elegida']}.wav" for b in m['bloques']]
    idi='en' if '_en' in c else 'es'
    out=subprocess.run(['python3',os.path.dirname(__file__)+'/analiza_voz.py',c,idi]+wavs,capture_output=True,text=True).stdout
    d=json.loads(out); res[c]=d
    print(c, d['f0_mediana_hz'], d['f0_p10_p90_hz'], d['rango_st_p10_p90'], d['variacion_st_media_por_frase'], d['hnr_db'], d['jitter_pct'], d['shimmer_pct'], d['formantes_med_hz'], d['bandas_db_rel'], d['centroide_hz'], d['sibilancia_db'], d['segundos'])
json.dump(res,open(base+'/acustica.json','w'),ensure_ascii=False,indent=1)
