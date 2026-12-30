"""ren.py: rinde planos a piezas (reanudable). python3 ren.py [-j 4] [-f] IDs|todo"""
import sys,os,subprocess,json,time,glob; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); os.environ['OMP_NUM_THREADS']='1'
import multiprocessing as mp
O='/tmp/m/pz/'; PAR=60
def TLd(): return {r['id']:r for r in json.load(open('/tmp/m/tl.json'))}
def u8(im,_c={}):
    import numpy as np
    if 't' not in _c: _c['t']=np.random.default_rng(1).uniform(0,.999,(1080,1920,1)).astype('f4')
    return (np.clip(im,0,1)*254.999+_c['t']).astype(np.uint8)
def hace(x):
    i,a,b,D=x; f=f'{O}{i}_{a:05d}.mp4'
    if os.path.exists(f): return
    t=time.time()
    try:
        import planos; p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','fast','-crf','13','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','1',f+'.t.mp4'],stdin=subprocess.PIPE)
        for n in range(a,b): p.stdin.write(u8(planos.P[i](n/30,D)).tobytes())
        p.stdin.close(); assert p.wait()==0; os.rename(f+'.t.mp4',f); print(i,a,b,round((time.time()-t)/(b-a),2),'s/f',flush=True)
    except Exception: import traceback; print('FALLO',i,a,traceback.format_exc()[-500:],flush=True)
if __name__=='__main__':
    v=sys.argv[1:]; j=4; fz=False
    if v[0]=='-j': j=int(v[1]); v=v[2:]
    if v[0]=='-f': fz=True; v=v[1:]
    TL=TLd()
    if v==['todo']: import planos; v=[i for i in TL if i in planos.P]
    if fz: [os.remove(f) for i in v for f in glob.glob(O+i+'_*.mp4')]
    L=[(i,a,min(n,a+PAR),(TL[i]['z']-TL[i]['a'])/30) for i in v for n in [TL[i]['z']-TL[i]['a']+TL[i]['cola']] for a in range(0,n,PAR)]
    from concurrent.futures import ProcessPoolExecutor as PP
    for v_ in (j,2,1): # si el sistema mata un proceso por memoria, se sigue con menos a la vez
        L=[x for x in L if not os.path.exists(f'{O}{x[0]}_{x[1]:05d}.mp4')]
        if not L: break
        try:
            with PP(v_,mp_context=mp.get_context('spawn'),max_tasks_per_child=12) as p: list(p.map(hace,L))
        except Exception as e: print('REINTENTO',v_,repr(e)[:80],flush=True)
    print('FIN',flush=True)
