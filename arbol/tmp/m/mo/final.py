# final.py: cierre en el despacho. La carpeta 05 ya está cerrada: cae el sello, el farol se apaga y su humo dibuja un interrogante sobre el expediente 06
import numpy as np,cv2,os,math; from capa import *; import capa,velita
F=os.environ.get('FINP','/home/user/desp/fin3/'); NV=(0,.12,.30,.55,.80,1.,1.2); _f={}
F1=F
X0,Y0,X1,Y1=450,0,1560,1960 # trozo en que se mueve el sello
SX,SY=789,1655; MX0,MY0,MX1,MY1=SX-384,SY-192,SX+384,SY+192
TS=16.75; TJ=18.45; TM=21.45; TA=21.70; TO=26.0 # cae el sello; corte al cajón; vuelta a la mesa; el farol empieza a morir (lo sacude el golpe del cajón); se entreabre el 06
F2=os.environ.get('FINP2','/home/user/desp/fin2/')
def png(n,F=F):
    clave=n if F is F1 else 'B'+n
    if clave not in _f:
        if len(_f)>9: _f.pop(next(iter(_f)))
        im=cv2.imread(F+n+'.png',-1); assert im is not None,F+n; im=im[...,:3]; _f[clave]=im[...,::-1].astype(f32)/(65535 if im.dtype==np.uint16 else 255)
    return _f[clave]
def pluma(h,w,p): a=np.minimum(np.minimum.outer(np.arange(h),np.full(w,1e9)),np.minimum.outer(np.full(h,1e9),np.arange(w))); a=np.minimum(a,np.minimum.outer(np.arange(h)[::-1],np.full(w,1e9))); a=np.minimum(a,np.minimum.outer(np.full(h,1e9),np.arange(w)[::-1])); return ease_(np.clip(a/p,0,1)).astype(f32)[...,None]
ease_=lambda k:k*k*(3-2*k)
def nivel(w,m='',F=F1): # interpola entre los revelados
    i=min(len(NV)-2,max(0,int(np.searchsorted(NV,w))-1)); k=(w-NV[i])/(NV[i+1]-NV[i]); a=png('n%s%d'%(m,i),F); return a.copy() if k<=1e-3 else a*(1-k)+png('n%s%d'%(m,i+1),F)*k
def luz(t): # el farol: viva, tres sacudidas y se apaga
    u=t-TA
    if u<0: return 1+.035*math.sin(t*8.3)+.025*math.sin(t*13.1+1)
    if u>1.05: return 0.
    return max(0.,(1-(u/1.05)**1.6)*(1-.42*math.exp(-((u-.18)/.07)**2)+.10*math.exp(-((u-.34)/.06)**2)-.55*math.exp(-((u-.62)/.08)**2)))
def cuadro(t): # imagen de la mesa en el lienzo grande
    w=luz(t); im=nivel(w); n=int(round((t-TS)*30))
    if n>=11:
        a=pluma(MY1-MY0,MX1-MX0,40); q=nivel(w,'m'); q=cv2.resize(q,(MX1-MX0,MY1-MY0)) if q.shape[:2]!=(MY1-MY0,MX1-MX0) else q; im[MY0:MY1,MX0:MX1]=im[MY0:MY1,MX0:MX1]*(1-a)+q*a
    if 0<=n<=27: q=png('t%02d'%n); h_,w_=q.shape[:2]; a=pluma(h_,w_,30); a[:40]=a[40:41]; a=a*ease_(np.clip((w_-np.arange(w_))/390.,0,1))[None,:,None].astype(f32); im[Y0:Y0+h_,X0:X0+w_]=im[Y0:Y0+h_,X0:X0+w_]*(1-a)+q*a
    return im
def mesa2(t): # la mesa despejada; el 06 se entreabre y de dentro sale luz
    im=nivel(luz(t),'',F2); n=int(round((t-TO)*30))
    if n>=0: q=png('t%02d'%min(36,n),F2); h_,w_=q.shape[:2]; a=pluma(h_,w_+80,50)[:,:w_]; im[900:900+h_,1960:1960+w_]=im[900:900+h_,1960:1960+w_]*(1-a)+q*a
    return im
_h={}
def humo(im,o,t):
    n=(t-TA-.80)*30
    if n<0: return im
    if not _h: _h['d'],_h['l']=[np.load('/tmp/m/rel/humo06_%s.npy'%k,mmap_mode='r') for k in 'dl']
    n0=min(int(n),len(_h['d'])-1); P=o.P; d=float(o.q[1133+30+o.mg,3053+o.mg]); e=P[2]*(1+P[3]*(d-P[6])); S=1.65; A=np.float32([[e*S,0,(3264-1050*S-P[0])*e+P[4]*(d-P[6])+W/2],[0,e*S,(505-330*S-P[1])*e+P[5]*(d-P[6])+H/2]])
    c,s=P[7],P[8]; R=np.float32([[c,s,W/2-c*W/2-s*H/2],[-s,c,H/2+s*W/2-c*H/2]]); A=(np.vstack([R,[0,0,1]])@np.vstack([A,[0,0,1]]))[:2]
    a,l=[cv2.warpAffine(_h[k][n0].astype(f32)/255,A,(W,H),flags=cv2.INTER_CUBIC).clip(0,1) for k in 'dl']; a=(cv2.GaussianBlur(a,(0,0),.7)*.92)[...,None]; l=l[...,None]
    co=np.array([.115,.118,.128],f32)+np.array([.74,.70,.655],f32)*l**1.15; return im*(1-a)+co*a
def cierre(t,D): # del recorte del comienzo a toda la mesa, con profundidad; ya viene en movimiento y no llega a pararse
    if TJ<=t<TM: return png('c%03d'%int(round((t-TJ)*30)),'/home/user/desp/fin/caj/')
    velita.T[0]=t; velita.VIDA[0]=luz(t)**.7 if luz(t)>0 else 0.
    if t<TJ:
        u=t-16.6; k=1-(1-min(1.,u/5.6))**2; z=2.1*(1.055/2.1)**k; w_=.006; sp=lambda x:w_*math.log1p(math.exp(x/w_)) # llega con la velocidad del viaje de vuelta y la va perdiendo
        dx,dy=.5/z+.006,0.992-.5/z; dx0,dy0=.5/2.1+.006,0.992-.5/2.1; cx=.2857+sp(dx-.2857)-sp(dx0-.2857); cy=.7476-sp(.7476-dy)+sp(.7476-dy0)
        b=.020*(1-math.cos(math.pi*min(1.,u/5.6)))*.5+.0035*max(0,u-3)*min(1,max(0,u-3)/2.6); z*=1+.0040*max(0,u-3)*min(1,max(0,u-3)/2.6)
        return mesa3('fin',None,cx=cx,cy=cy,z=z,px=b,py=0,pz=0,rol=0,img=cuadro(t)).im
    k=suave((t-TM)/(D-TM),.05); e=1-math.exp(-(t-TM)/1.1) # sube del cajón a la mesa y sigue avanzando, despacio, hacia el 06
    n=int(round((t-TO)*30)); nom='fin2'; med=None
    if 'fin2' in capa._ms: _h_['med']=capa._ms['fin2'][3]
    if n>=0: # con la tapa abriéndose, la profundidad de cada cuadro
        n=min(36,n); nom='fin2t%d'%n
        if nom not in capa._ms:
            if 'z' not in _h_: Z=np.load(D_M+'fin2_z.npy').astype(f32); _h_['z']=Z; q=1/Z; _h_['mm']=(float(q.min()),float(q.max())); _h_['med']=float(np.median((q-q.min())/(q.max()-q.min())))
            Z=_h_['z'].copy(); Z[900:1960,1960:3840]=np.load(F2+'tz_%02d.npy'%n); a0,a1=_h_['mm']; q=np.clip((1/Z-a0)/(a1-a0+1e-9),0,1); q=np.ascontiguousarray(np.pad(q,capa._MG,mode='reflect').astype(f32)); hh,ww=q.shape; bb=[np.zeros((hh,ww),np.uint8) for _ in range(3)]; capa._RJ.bordes(capa._p(q),ww,hh,capa._ct.c_float(.004),2,*map(capa._p,bb)); capa._ms.clear(); capa._ms[nom]=({},q,bb,_h_['med'])
        med=_h_['med']
    o=mesa3(nom,None,d0=med,cx=.497+.050*k,cy=.525-.034*e+.004*k,z=1.090+.090*k,px=-.014+.030*k,py=.014*(1-e)-.004*k,pz=0,rol=0,img=mesa2(t)); lo=float(sm(TA+.2,TA+2.2,t)); return humo(o.im*(1-lo*(.14+.32*(1-_vi_()))),o,t)
def _vi_():
    if 'v' not in _h_: _h_['v']=np.exp(-(((XX-W*.60)/(W*.42))**2+((YY-H*.45)/(H*.55))**2))[...,None].astype(f32)
    return _h_['v']
_h_={}; D_M='/tmp/m/m3/'
