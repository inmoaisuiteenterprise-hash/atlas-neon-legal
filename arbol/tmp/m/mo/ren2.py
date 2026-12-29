# ren.py: rinde planos a piezas exactas (reanudable). python3 ren.py [-j 4] [-f] IDs|todo
import sys,os,subprocess,json,time; sys.path.insert(0,'/tmp/m/mo'); os.environ.setdefault('OMP_NUM_THREADS','1')
import multiprocessing as _mp; _x=_mp.get_context('spawn'); Process,Queue,SimpleQueue=_x.Process,_x.Queue,_x.SimpleQueue # spawn: cada obrero lee el código del disco; con fork heredaba módulos viejos
from mira import TL,todos,u8
O='/tmp/m/pz/'; os.makedirs(O,exist_ok=True); PAR=60
def trozos(i): r=TL[i]; n=r['z']-r['a']+r.get('cola',0); return [(i,a,min(n,a+PAR)) for a in range(0,n,PAR)]
def enc(f): return subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','fast','-crf','13','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','1',f],stdin=subprocess.PIPE)
def obrero(q,r):
    import glob; T0=time.time(); P=todos()
    while True:
        x=q.get()
        if x is None: return
        if max(os.path.getmtime(f) for f in glob.glob('/tmp/m/mo/*.py'))>T0: r.put(x); os._exit(7) # el código ha cambiado: se arranca de nuevo
        i,a,b=x; SUB=10
        if not os.path.exists(f'{O}{i}_{a:05d}.mp4') and b-a>SUB and os.environ.get('SUB'): # trozos cortos: nada se pierde si hay que parar
            os.makedirs(O+'s',exist_ok=True); D=(TL[i]['z']-TL[i]['a'])/30; L=[]
            for a2 in range(a,b,SUB):
                f=f'{O}s/{i}_{a2:05d}.mp4'; L.append(f)
                if not os.path.exists(f):
                    p=enc(f+'.t.mp4')
                    for n in range(a2,min(b,a2+SUB)): p.stdin.write(u8(P[i](n/30,D)).tobytes())
                    p.stdin.close(); assert p.wait()==0; os.rename(f+'.t.mp4',f)
            f=f'{O}{i}_{a:05d}.mp4'; t=f+'.txt'; open(t,'w').write(''.join(f"file '{q}'\n" for q in L)); subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',t,'-c','copy',f+'.t.mp4'],check=True); os.remove(t); os.rename(f+'.t.mp4',f); [os.remove(q) for q in L]; print(i,a,b,'ok',time.strftime('%T'),flush=True); continue
        D=(TL[i]['z']-TL[i]['a'])/30; f=f'{O}{i}_{a:05d}.mp4'
        if os.path.exists(f): continue
        t=time.time()
        try:
            p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','fast','-crf','13','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','1',f+'.t.mp4'],stdin=subprocess.PIPE)
            for n in range(a,b): g=u8(P[i](n/30,D)); assert g.shape==(1080,1920,3),(i,n,g.shape); p.stdin.write(g.tobytes())
            p.stdin.close(); assert p.wait()==0; os.rename(f+'.t.mp4',f); print(i,a,b,round((time.time()-t)/(b-a),2),'s/f',flush=True)
        except Exception as e: import traceback; print('FALLO',i,a,e,traceback.format_exc()[-400:],flush=True)
if __name__=='__main__':
    v=sys.argv[1:]; j=4; fz=False
    if v[0]=='-j': j=int(v[1]); v=v[2:]
    if v[0]=='-f': fz=True; v=v[1:]
    if v==['todo']: P=todos(); v=[i for i in TL if i in P]
    import glob
    if fz: [os.remove(f) for i in v for f in glob.glob(O+i+'_*.mp4')]
    from collections import deque
    L=deque(x for i in v for x in trozos(i)); q,r=Queue(1),SimpleQueue(); nace=lambda:Process(target=obrero,args=(q,r)); ps=[nace() for _ in range(j)]; [p.start() for p in ps]
    import queue
    while True:
        while True:
            if r.empty(): break
            L.appendleft(r.get())
        for k,p in enumerate(ps):
            if p.exitcode is not None and p.exitcode!=0:
                if p.exitcode!=7: print('MURIO',p.exitcode,flush=True); time.sleep(15)
                ps[k]=nace(); ps[k].start()
        if L:
            try: q.put(L[0],timeout=1); L.popleft()
            except queue.Full: pass
        else:
            time.sleep(3)
            if r.empty() and q.empty(): break
    for _ in range(j): q.put(None)
    [p.join() for p in ps]; print('FIN',flush=True)
