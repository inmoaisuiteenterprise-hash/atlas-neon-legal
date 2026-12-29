# une_ch.py: intermedios de la casa en ruinas. Doble resolución (cantos suaves) y mezcla continua en hierba y arena, donde la comprobación exacta fallaba
import sys,json,ctypes,os,numpy as np,cv2
sys.path.insert(0,'/home/user/desp/codigo'); L=ctypes.CDLL('/tmp/m/ch/libune_ch.so'); W,H=1920,1080; S=2; fp=lambda a:a.ctypes.data_as(ctypes.c_void_p); G=np.diag([1.,-1,-1,1]); cf=ctypes.c_float; f32=np.float32
_NB=[(d,e) for d in range(-2,3) for e in range(-2,3) if d or e]
def rellena(I,ok,Z): # lo que en los dos vecinos queda sucio por un canto se toma de la misma superficie, por profundidad
    ok=ok.copy(); h,w=ok.shape
    for _ in range(8):
        y,x=np.nonzero(~ok)
        if not len(y): break
        z=Z[y,x]; T=np.zeros((len(y),3),f32); q_=np.zeros(len(y),f32)
        for d,e in _NB: yy,xx=np.clip(y+d,0,h-1),np.clip(x+e,0,w-1); q=ok[yy,xx]*(np.abs(Z[yy,xx]-z)<.03*z+.01)/(d*d+e*e); T+=I[yy,xx]*q[:,None]; q_+=q
        m=q_>.12
        if not m.any(): break
        I[y[m],x[m]]=T[m]/q_[m][:,None]; ok[y[m],x[m]]=True
    return I
class Sec:
    def __init__(s,D): s.D=D; s.J=json.load(open(D+'cam.json')); s.f=[l/36*W*S for l in s.J['lente']]; s.E={int(k):np.array(v)@G for k,v in s.J['cam'].items()}; s.T=np.fromfile(D+'tris.bin',f32); s.Z={}; s.C={}; s.N=s.J['N']
    def prof(s,k,g=True):
        if k in s.Z: return s.Z[k]
        Z=np.zeros((H*S,W*S),f32); M=np.linalg.inv(s.E[k])[:3].copy(); L.prof(fp(s.T),ctypes.c_long(len(s.T)//9),fp(M),cf(s.f[k]),W*S,H*S,fp(Z))
        if g:
            if len(s.Z)>2: s.Z.pop(next(iter(s.Z)))
            s.Z[k]=Z
        return Z
    def color(s,k):
        if k not in s.C:
            if len(s.C)>3: s.C.pop(next(iter(s.C)))
            s.C[k]=cv2.imread(s.D+'c%04d.png'%k)
        return s.C[k]
    def desde(s,k,a,Zk):
        mx,my,v=(np.zeros((H*S,W*S),f32) for _ in range(3)); R=(np.linalg.inv(s.E[a])@s.E[k])[:3].copy(); L.mapa(fp(Zk),fp(R),cf(s.f[k]),cf(s.f[a]),W*S,H*S,fp(s.prof(a)),fp(mx),fp(my),fp(v)); mx=(mx+.5)/S-.5; my=(my+.5)/S-.5
        bd=np.minimum(np.minimum(mx,W-1-mx),np.minimum(my,H-1-my)); return cv2.remap(s.color(a),mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(f32),v,bd
    def hace(s,k): # BGR
        k=min(max(k,0),s.N-1); ll=s.J['llenos']
        if k in ll: g=np.exp(-np.arange(-2,3)**2/(2*.42**2)); g/=g.sum(); return cv2.sepFilter2D(s.color(k),-1,g,g) # misma nitidez que los intermedios: sin pulso cada 8
        a=max(x for x in ll if x<k); b=min(x for x in ll if x>k); u=(k-a)/(b-a); Zk=s.prof(k,False); A,va,ba=s.desde(k,a,Zk); B,vb,bb=s.desde(k,b,Zk)
        p=lambda d,q:np.clip(d/(60*q+1),0,1)*.999+.001; wa=va*(1-u)*p(ba,u); wb=vb*u*p(bb,1-u); wa=cv2.GaussianBlur(wa,(0,0),1.2)*(va>.3)+wa*(va<=.3)+1e-7; wb=cv2.GaussianBlur(wb,(0,0),1.2)*(vb>.3)+wb*(vb<=.3)+1e-7; q=(wa/(wa+wb))[...,None]; I=A*q+B*(1-q); mal=np.maximum(va,vb)<=.06; I=rellena(I,~(mal&(Zk>14)&(Zk<36)),Zk)
        ci=mal&(Zk>=36) # rendijas por las que solo se ve cielo: su color es suave, se toma del cielo limpio de alrededor
        if ci.any():
            g=((~mal)&(Zk>=36)).astype(f32); r=lambda x:cv2.resize(x,(W//2,H//2),interpolation=cv2.INTER_AREA); n=cv2.GaussianBlur(r(I*g[...,None]),(0,0),14); m=cv2.GaussianBlur(r(g),(0,0),14); n2=cv2.GaussianBlur(r(I*g[...,None]),(0,0),70)*1e-3; m2=cv2.GaussianBlur(r(g),(0,0),70)*1e-3; C=cv2.resize((n+n2)/(m+m2+1e-9)[...,None],(W*S,H*S)); I[ci]=C[ci]
        return np.clip(cv2.resize(I,(W,H),interpolation=cv2.INTER_AREA)+.5,0,255).astype(np.uint8)
