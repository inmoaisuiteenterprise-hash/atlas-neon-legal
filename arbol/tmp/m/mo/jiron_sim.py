# jiron_sim.py: jirón de nube prendido en una roca. Fluido 2D: el viento arranca bucles, la turbulencia los deshace; al acabar H14c la roca lo suelta
import numpy as np,cv2,sys; f32=np.float32
def sim(sal,corta,N,sem=4,w=640,h=400,px=80,py=360,pre=0):
    r=np.random.default_rng(sem); u=np.zeros((h,w),f32); v=np.zeros((h,w),f32); d=np.zeros((h,w),f32); Y,X=np.mgrid[0:h,0:w].astype(f32)
    kx=np.fft.rfftfreq(2*w)*2*np.pi; ky=np.fft.fftfreq(2*h)*2*np.pi; K=2*np.cos(kx)[None]+2*np.cos(ky)[:,None]-4; K[0,0]=1
    al=np.clip((py-Y)/330,0,1.2); vi=1.0+2.7*al**.7 # viento: flojo junto al suelo, más fuerte arriba
    ps=[] 
    for q in range(3): z=np.fft.ifft2(np.fft.fft2(r.normal(0,1,(1024,1024)))*np.exp(-(np.hypot(*np.meshgrid(np.fft.fftfreq(1024)*1024,np.fft.fftfreq(1024)*1024))/(9,20,44)[q]-1)**2*3)).real; ps.append((z/z.std()).astype(f32))
    O=np.zeros((N,h,w,2),np.uint8); ad=lambda a,U,V,o=0:cv2.remap(a,X-U,Y-V,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE if o else cv2.BORDER_CONSTANT)
    for n in range(-pre,N):
        for sub in range(2):
            T=n+sub*.5; dt=.5; U=(u+vi)*dt; V=v*dt; u,v=ad(u,U,V,1),ad(v,U,V,1)
            d1=ad(d,U,V); d0=cv2.remap(d1,X+U,Y+V,cv2.INTER_CUBIC); mi=cv2.erode(d,np.ones((3,3)));ma=cv2.dilate(d,np.ones((3,3))); dc=d1+.5*(d-d0); d=np.clip(dc,cv2.remap(mi,X-U,Y-V,cv2.INTER_LINEAR),cv2.remap(ma,X-U,Y-V,cv2.INTER_LINEAR))
            for q,(e,vq,am) in enumerate(((1,2.2,.085),(1,2.9,.085),(1,3.4,.060))): # empuje turbulento sin divergencia, arrastrado por el viento
                p=cv2.remap(ps[q],np.mod(X-T*vq,1023).astype(f32),np.mod(Y+T*.5*vq,1023).astype(f32),cv2.INTER_LINEAR); esc=(1024/2/np.pi)/(9,20,44)[q]; g=sm_(d)*am*esc*.55; u+=cv2.Sobel(p,5,0,1)/8*g; v-=cv2.Sobel(p,5,1,0)/8*g
            v-=.030*dt*np.minimum(d,1.2) # algo más ligera que el aire: sube
            em=1. if n<corta else max(0,1-(n-corta)/14); a=(.75+.45*np.sin(T*.21)*np.sin(T*.083+1)+.25*r.normal())*em; a*=min(1,.25+max(n,0)/70)
            rx,ry=34,9; g=np.exp(-((X-px-8*np.sin(T*.05))/rx)**2-((Y-py)/ry)**2); d+=g*.13*max(0,a)*dt*2; v-=g*.10*a*dt
            d*=(.9975-.0022*np.clip((X-px)/500,0,1)-.10*sm_((X-w+90)/80))
            u*=.994; v*=.994; d=cv2.GaussianBlur(d,(0,0),.42)
            D=cv2.Sobel(u,5,1,0,ksize=1)*.5+cv2.Sobel(v,5,0,1,ksize=1)*.5; E=cv2.copyMakeBorder(D,0,h,0,w,cv2.BORDER_REFLECT); P=np.fft.irfft2(np.fft.rfft2(E)/K*1.,s=(2*h,2*w))[:h,:w].astype(f32); u-=cv2.Sobel(P,5,1,0,ksize=1)*.5; v-=cv2.Sobel(P,5,0,1,ksize=1)*.5
        if n>=0:
            t=np.zeros_like(d); # luz desde arriba a la izquierda, atravesando la propia nube
            for i in range(1,9): t+=cv2.warpAffine(d,np.float32([[1,0,4.*i],[0,1,5.*i]]),(w,h))
            l=np.exp(-t*.20); O[n,...,0]=np.clip(1-np.exp(-1.7*d),0,1)*255; O[n,...,1]=cv2.GaussianBlur(l,(0,0),2.2)*255
    np.save(sal,O); return O
def sm_(x): x=np.clip(x,0,1); return x*x*(3-2*x)
if __name__=='__main__':
    c,N,k=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); sim('/tmp/m/rel/jiron%d.npy'%k,c,N,sem=4+k*7)
