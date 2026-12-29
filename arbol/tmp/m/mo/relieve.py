# relieve.py: prepara rel/h5.npy (5 m), rel/mat.npy (bosque, roca, agua, cielo visible) y texturas finas
import numpy as np,cv2,ctypes,time
from concurrent.futures import ThreadPoolExecutor
D='/tmp/m/'; L=ctypes.CDLL(D+'mo/librel.so'); F=ctypes.POINTER(ctypes.c_float); fp=lambda a:a.ctypes.data_as(F); f=ctypes.c_float; t0=time.time(); f32=np.float32
X0,Y0,X1,Y1=500,480,3900,5560 # recorte en celdas de 10 m
def ej(fn,A,n=4):
    with ThreadPoolExecutor(n) as p: list(p.map(lambda a:fn(*a),A))
if __name__=='__main__':
    h=np.load(D+'sat/dem10.npy')[Y0:Y1,X0:X1]; h=np.where(h<0,0,h).astype(f32); co=cv2.imread(D+'sat/limpia.png')[Y0:Y1,X0:X1,::-1]; w,n=(X1-X0)*2,(Y1-Y0)*2
    M=np.float32([[2,0,.5],[0,2,.5]]); H=np.ascontiguousarray(np.maximum(cv2.warpAffine(h,M,(w,n),flags=cv2.INTER_CUBIC),0)); H[H<.3]=0
    O=np.empty_like(H); B=np.linspace(0,n,17).astype(int); ej(lambda a,b:L.detalle(fp(H),fp(O),w,n,f(5),a,b),[(int(a),int(b)) for a,b in zip(B[:-1],B[1:])]); print('detalle',time.time()-t0,flush=True)
    base=O.copy(); ag=np.zeros_like(O); N=26_000_000
    for v in range(4): ej(lambda i:L.gotas(fp(O),fp(ag),fp(base),w,n,f(5),ctypes.c_long(N//16),v*8+i+1,int(n*i/4),int(n*(i+1)/4)),[(i,) for i in range(4)]); print('gotas',v,time.time()-t0,flush=True)
    va=cv2.resize(cv2.GaussianBlur(np.random.default_rng(8).normal(0,1,(n//40,w//40)).astype(f32),(0,0),2.2),(w,n),interpolation=cv2.INTER_CUBIC); va=np.clip(.55+.28*va/va.std(),.12,1.); O=base+(O-base)*va; O[H<=0]=0; O=np.where(O>0,cv2.GaussianBlur(O,(0,0),.7),0).astype(f32); print('cambio',np.abs(O-H)[H>5].mean(),(O-H).min(),(O-H).max())
    # materiales
    C=cv2.warpAffine(co,M,(w,n),flags=cv2.INTER_CUBIC).astype(f32)/255; g=C@np.array([.3,.59,.11],f32); gm=cv2.GaussianBlur(g,(0,0),1.5); ver=(C[...,1]-C[...,0]*1.0)/(gm+.03); ver=cv2.GaussianBlur(ver,(0,0),1.6); sm=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1)).astype(f32)
    r=np.random.default_rng(5); rz=cv2.resize(cv2.GaussianBlur(r.normal(0,1,(n//4,w//4)).astype(f32),(0,0),2.),(w,n),interpolation=cv2.INTER_CUBIC); rz/=rz.std()
    gx=cv2.Sobel(O,cv2.CV_32F,1,0,ksize=3)/40; gy=cv2.Sobel(O,cv2.CV_32F,0,1,ksize=3)/40; p=np.sqrt(gx*gx+gy*gy); print('verde',np.percentile(ver[H>3],[5,25,50,75,95]))
    alt=O+rz*22; bos=sm(.08,.24,ver)*sm(330,230,alt)*sm(3,8,O)*sm(1.25,.8,p)
    r2=cv2.GaussianBlur(r.normal(0,1,(n//2,w//2)).astype(f32),(0,0),1.1); r2=cv2.resize(r2/r2.std(),(w,n),interpolation=cv2.INTER_CUBIC); gru=cv2.resize(cv2.GaussianBlur(r.normal(0,1,(n//12,w//12)).astype(f32),(0,0),2.),(w,n),interpolation=cv2.INTER_CUBIC); gru/=gru.std(); mata=sm(.9,1.7,r2+.75*gru+1.3*cv2.GaussianBlur(bos,(0,0),14)-.004*(O-120))*sm(6,14,O)*sm(420,300,alt); bos=np.maximum(bos*sm(-2.6,-1.2,r2+.5*gru),mata*.9) # corros de arbusto y claros
    con=O-cv2.GaussianBlur(O,(0,0),4); roc=np.clip(sm(.80,1.15,p+.06*rz)+sm(.45,.8,p)*sm(.8,3.,con+.6*rz+.4*r2)*.85+sm(380,560,alt)*sm(.6,2.,con+.6*rz+.6*r2)*.7+sm(1.9,2.9,gru+.55*r2)*sm(.10,.35,p)*.8+sm(7,2.5,O+rz)*.9,0,1); bos*=1-roc*.9
    la=np.log1p(cv2.GaussianBlur(ag,(0,0),.7)); agu=sm(np.percentile(la[H>3],93),np.percentile(la[H>3],99.3),la); print('agua',agu[H>3].mean(),'bosque',bos[H>3].mean(),'roca',roc[H>3].mean())
    ao=np.ones_like(O)
    for s,k in ((2.5,.55),(9,.42),(36,.34),(120,.22)): 
        q=max(1,int(s/3)); m=cv2.resize(cv2.GaussianBlur(cv2.resize(O,(w//q,n//q),interpolation=cv2.INTER_AREA),(0,0),s/q),(w,n)); ao*=np.clip(1-k*np.clip((m-O)/(s*5*.5),-.35,1.4),.25,1.2)
    ao=np.clip(ao/1.25,0,1); np.save(D+'rel/h5.npy',O); np.save(D+'rel/mat.npy',np.ascontiguousarray((np.stack([bos,roc,agu,ao],-1)*255).astype('u1'))); print('fin',time.time()-t0)
    gx=cv2.Sobel(O,cv2.CV_32F,1,0,ksize=3)/40; gy=cv2.Sobel(O,cv2.CV_32F,0,1,ksize=3)/40; N_=1/np.sqrt(gx*gx+gy*gy+1); s=np.clip((gx*.6+gy*.35+.55)*N_,0,1)*ao
    a=(int((22500/10-X0)*2),int((28150/10-Y0)*2)); v=lambda q:cv2.cvtColor((q[a[1]-450:a[1]+450,a[0]-480:a[0]+480]*255).clip(0,255).astype('u1'),cv2.COLOR_GRAY2BGR); m=np.stack([agu,bos,roc],-1); cv2.imwrite(D+'p.jpg',np.hstack([v(s),(m[a[1]-450:a[1]+450,a[0]-480:a[0]+480]*255).astype('u1')]))
