# texfina.py: tres relieves finos periódicos con mipmaps (altura en m, tono): copas del bosque de rata, matas de hierba, roca partida
import numpy as np,cv2
from scipy.spatial import cKDTree
D='/tmp/m/rel/'; N=1024; f32=np.float32
def fb(s,k0,p,sem):
    r=np.random.default_rng(sem); f=np.fft.fft2(r.normal(0,1,(N,N))); k=np.hypot(*np.meshgrid(np.fft.fftfreq(N)*N,np.fft.fftfreq(N)*N)); k[0,0]=1; f*=k**-p*(k>=k0); z=np.real(np.fft.ifft2(f)); return (z/z.std()*s).astype(f32)
def mal(paso,sem,am=.85):
    r=np.random.default_rng(sem); n=int(N/paso); g=np.stack(np.meshgrid(np.arange(n),np.arange(n)),-1).reshape(-1,2)+.5+am*(r.random((n*n,2))-.5); return (g*(N/n))%N,r
P=np.stack(np.meshgrid(np.arange(N),np.arange(N)),-1).reshape(-1,2).astype(float)
def matas(paso,rmin,rmax,hv,sem,exp): # rmin..rmax en px; devuelve altura relativa y tono por mata
    q,r=mal(paso,sem); R=r.uniform(rmin,rmax,len(q)); hb=r.uniform(1-hv,1,len(q)); to=r.random(len(q)); d,i=cKDTree(q,boxsize=N).query(P,k=5); u=np.clip(1-(d/R[i])**2,0,1)**exp*hb[i]*(R[i]/rmax)**.6; j=u.argmax(1); k=np.arange(len(P)); return u[k,j].reshape(N,N).astype(f32),to[i[k,j]].reshape(N,N).astype(f32)
def guarda(n,h,t):
    o=[np.stack([h,t],-1).astype(f32)]
    while o[-1].shape[0]>4: o.append(cv2.resize(o[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    np.save(D+n+'.npy',np.concatenate([x.ravel() for x in o])); print(n,h.min(),h.mean(),h.max())
a,t=matas(12,7.,11.5,.45,1,.55); b,t2=matas(5,2.4,4.2,.6,2,.5); h=a*5.2+b*1.1*np.clip(a*2,.3,1)+fb(.22,60,1.2,3); guarda('copas',np.maximum(h,0),np.clip(t*.75+.25*t2,0,1)) # 512 m, 0,5 m
a,t=matas(9,4.5,8.5,.6,4,.75); b,t2=matas(4,1.8,3.2,.6,5,.8); m=np.clip(fb(.24,16,1.7,6)+.80,.2,1.25); h=(a*.85+b*.25)*m+fb(.05,40,1.,7); guarda('hierba',np.maximum(h,0),np.clip(.6*t+.4*t2,0,1)) # 128 m, 0,125 m
q,r=mal(34,8,.95); d,i=cKDTree(q,boxsize=N).query(P,k=2); ca=(d[:,1]-d[:,0]).reshape(N,N); ni=r.random(len(q))[i[:,0]].reshape(N,N); q,r=mal(11,9,.95); d,i=cKDTree(q,boxsize=N).query(P,k=2); cb=(d[:,1]-d[:,0]).reshape(N,N); nj=r.random(len(q))[i[:,0]].reshape(N,N)
h=ni*2.3+nj*.7+np.clip(ca/7,0,1)**.6*.7+np.clip(cb/3,0,1)**.6*.35+fb(.30,4,1.5,10); guarda('roca',np.maximum(h,0).astype(f32),np.clip(.5*ni+.3*nj+.2+fb(.12,20,1.,11),0,1).astype(f32)) # 256 m, 0,25 m
