# fuego.py: fuego sobre el relieve (letras o frente), humo en columna, curvas de nivel, cuenca visual
from util import *
def _uv(d,c,desde,hacia,fov,w,h,q=2):
    p=cam(desde,hacia,fov,W=w,H=h); P=mundo(d,c); a=[P[i]-p[i] for i in range(3)]; z=np.maximum(sum(a[i]*p[9+i] for i in range(3)),1); x=sum(a[i]*p[3+i] for i in range(3)); y=-sum(a[i]*p[6+i] for i in range(3)); return (p[13]+x/z*p[12]).astype(f32),(p[14]+y/z*p[12]).astype(f32),P
R=lambda m,u,v:cv2.remap(m,u.astype(f32),v.astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
Ru=lambda s,u,v:cv2.remap(ruido(1024,6,s),np.mod(u,1024).astype(f32),np.mod(v,1024).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def arde(im,d,c,pr,M,prog,t,vida=1.,alt=60,agua=None,fz=1.,calor=1.,uv=None,hal=1.,vivo=0,B=None): # M máscara 0..1; prog 0..1 avanza de izquierda a derecha; vida 1→0 se apaga
    h,w=M.shape if B is None else (700,2600); u,v,P=(uv[0],uv[1],mundo(d,c)) if uv else (lambda P:(P[0]*.12,P[1]*.12-P[2]*.1,P))(mundo(d,c)) if B is not None else _uv(d,c,*pr,w,h); on=lambda uu,vv:sm(-.012,.018,prog-(uu/w+.03*(Ru(5,uu*.5,vv*.5)-.5)))
    tie=uv[2] if uv else (P[2]>1.5)&(P[2]<1200); n1=Ru(3,u*.35,v*.35+t*46)-.5; n2=Ru(4,u*.9,v*.9+t*95)-.5; f=0
    B0=(R(M,u,v)*on(u,v)*tie).astype(f32) if B is None else B.astype(f32); NK=max(9,int(alt*.8)); X=np.arange(W//2,dtype=f32)[None].repeat(H//2,0); Y=np.arange(H//2,dtype=f32)[:,None].repeat(W//2,1); m1=Ru(3,X*1.1,Y*.75+t*150)-.5; m2=Ru(4,X*2.7,Y*1.7+t*270)-.5 # las llamas suben en vertical en pantalla, también por delante del cielo
    for k in range(NK):
        kk=k/(NK-1); s=kk*alt*(1.15+1.5*m1); m=cv2.remap(B0,(X+(m1*.9+m2*.55)*(kk*alt)*.55).astype(f32),(Y+s).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); f=np.maximum(f,m*(1-(kk*.93)**1.25)*(.55+1.5*(m1+.42)*(.5+m2+.5)))
    br=R(M,u,v)*on(u,v) if B is None else B; parp=.86+.14*math.sin(t*11)+.05*math.sin(t*23.7); f=(f*vida).astype(f32); b=br*(.25+.75*vida)*tie*(.55+.9*Ru(8,u*1.3,v*1.3+t*5))
    G=cv2.GaussianBlur((f+b*.4).astype(f32),(0,0),34)*2.3+cv2.GaussianBlur((f+b*.4).astype(f32),(0,0),10)*.7
    U=lambda a:cv2.resize(a.astype(f32),(W,H))[...,None]; g=gris(im)[...,None]; f3,b3,G3=U(f),U(b),U(G)
    o=im+G3*parp*np.array([1.,.44,.13],f32)*(.20+3.2*g)*fz*hal; o=o*(1-np.clip(b3*.5,0,.6)); hot=np.clip(f3*1.35,0,1.6); o=o if not vivo else o*(1-np.clip(hot,0,.8)); hot=hot if not vivo else np.clip(f3*(.55+.95*U(Ru(21,u*.8+n1*40,v*.45+t*70))),0,1.25); o=o+(hot*np.array([1.25,.62,.20],f32)+np.clip(hot-.55,0,1)*np.array([.5,.75,.55],f32))*fz*calor+b3*np.array([.95,.27,.06],f32)*.85
    if agua is not None: # reflejo en el mar: la imagen del fuego, invertida y estirada bajo la orilla
        wa=(P[2]<=1.5).astype(f32); q=(f+b*.5).astype(f32); yo=agua/2; rr=(Ru(9,X*3.+t*20,Y*9+t*30)-.5)*46*np.clip((Y-yo)/160,0,1.4); re=cv2.remap(cv2.GaussianBlur(q,(0,0),3),(X+rr).astype(f32),(yo-(Y-yo)*(1.4 if vivo else .85)+rr*.3).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); re=cv2.GaussianBlur(re,(0,0),1.5,sigmaY=15 if vivo else 9)*wa*(.45+.9*Ru(12,X*2.2+t*18,Y*13+t*34)); o=o+U(re)*np.array([1.1,.50,.17],f32)*1.15*fz
    return o,(u,v,f)
def telon(d,c,y0,x0,z0,m,u0,v0): # plano vertical este-oeste en y=y0: (x0,z0) cae en el píxel (u0,v0) de la máscara; m metros por píxel; lo tapa el relieve
    q=2; dd=d[::q,::q]; X=XX[::q,::q]+.5-c[13]; Y=YY[::q,::q]+.5-c[14]; r=c[3:12]; a=[r[i]*X-r[3+i]*Y+r[6+i]*c[12] for i in range(3)]; n=np.sqrt(a[0]**2+a[1]**2+a[2]**2); t=(y0-c[1])/np.where(np.abs(a[1])<1e-6,1e-6,a[1]); ok=(t>0)&(dd>t*n*.992); return ((c[0]+a[0]*t-x0)/m+u0).astype(f32),(v0-(c[2]+a[2]*t-z0)/m).astype(f32),ok
def ladera(d,c,x0,z0,m,u0,v0,y0,y1): # máscara tendida sobre una ladera que mira al norte: x manda en horizontal, la altura en vertical
    P=mundo(d,c); return ((x0-P[0])/m+u0).astype(f32),(v0-(P[2]-z0)/m).astype(f32),((P[2]>1.5)&(P[1]>y0)&(P[1]<y1))
_hs={}
def humoletras(im,d,c,n,nom,o,ancho,base_,t,a_=1.,luz=(1.02,.965,.87),som=(.40,.43,.46),gh=None,suave=0.): # letras de humo simulado en un plano este-oeste que mira al norte; n = fotograma
    if nom not in _hs: _hs[nom]=[np.load(D+'rel/%s.npy'%q,mmap_mode='r') for q in (nom+'_d',nom+'_l','ruido')]
    HU=_hs[nom]; N=len(HU[0]); n=min(max(n,0),N-1.001); i=int(n); f=n-i; de,lu=[(HU[q][i].astype(f32)*(1-f)+HU[q][i+1].astype(f32)*f)/255 for q in (0,1)]
    if suave>0: de=.62*cv2.GaussianBlur(de,(0,0),suave)+.38*cv2.GaussianBlur(de,(0,0),suave*3.2); lu=cv2.GaussianBlur(lu,(0,0),suave*1.6); de=np.clip(de*1.12,0,1)
    e=np.array([-1.,0,0]); h,w=de.shape; s=ancho/w; o=np.array(o,float); P=np.array([o+e*s*(x-w/2)+np.array([0,0,1.])*s*(base_-y) for x,y in ((0,0),(w,0),(w,h),(0,h))]); q=P-c[:3]; z=q@c[9:12]
    if z.min()<30: return im
    S=np.column_stack([c[13]+c[12]*(q@c[3:6])/z,c[14]-c[12]*(q@c[6:9])/z]).astype(f32); M=np.linalg.inv(cv2.getPerspectiveTransform(np.float32([(0,0),(w,0),(w,h),(0,h)]),S)); D2=M[2,0]*XX+M[2,1]*YY+M[2,2]; U=((M[0,0]*XX+M[0,1]*YY+M[0,2])/D2).astype(f32); V_=((M[1,0]*XX+M[1,1]*YY+M[1,2])/D2).astype(f32)
    a=cv2.remap(de,U,V_,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT); l=cv2.remap(lu,U,V_,cv2.INTER_LINEAR); k=lambda e_,vx,vy:cv2.remap(HU[2],((U*e_+t*vx)%1023).astype(f32),((V_*e_+t*vy)%1023).astype(f32),cv2.INTER_LINEAR); r=(.75*k(.42,-9,14)+.38*k(1.1,-14,30)) if suave<=0 else 1.05*k(.16,-6,9)+.35*k(.40,-9,16)
    tp=np.linalg.norm(o-c[:3]); a=a*np.clip((d-tp*.985)/60+.5,0,1); a=np.clip(a*(1.+.40*r),0,1)*a_; l=np.clip(l*1.05+.13*r,0,1)[...,None]; co=np.array(som,f32)*(1-l)+np.array(luz,f32)*l
    if gh is not None: co=co+np.array([1.0,.40,.12],f32)*(gh*sm(h*.45,h*.95,V_))[...,None]
    a=(a*.96)[...,None]; return im*(1-a)+co*a
def incendio(d,c,pr,cen=(20900,37300),rad=1500.): # frente de fuego que trepa por la ladera, en metros reales: banda irregular en llamas y brasas detrás
    P=mundo(d,c); X,Y,Z=P; n1=Ru(3,X*.045,Y*.045)-.5; n2=Ru(6,X*.16,Y*.16)-.5; n3=Ru(9,X*.55,Y*.55); q=np.hypot(X-cen[0]+500*n1,Y-cen[1]+500*(Ru(5,X*.03,Y*.03)-.5)); val=Z+260*n1+70*n2; fr=60+400*pr; m=np.exp(-((val-fr)/11.)**2)*sm(.22,.50,n3)*sm(-.32,-.10,n2+n1*.6); br=sm(fr-170,fr,val)*sm(fr,fr-14,val)*sm(.72,.92,n3)*.6
    return (np.maximum(m,br)*sm(rad,rad*.75,q)*((Z>6)&(d[::2,::2]<9000))).astype(f32)
def mole(im,d,c,M,cen,ancho,a,mira,col=(.96,.97,1.),lado=(.20,.24,.30),fondo=None,tex=.35,luz=0.,rev=None,sem=41): # letras macizas en pie sobre la isla, siempre enteras: cara, canto y sombra. mira: punto (x,y) hacia el que dan la cara
    if a<=0: return im
    h,w=M.shape; s=ancho/w; cen=np.array(cen,float); q=np.array([mira[0]-cen[0],mira[1]-cen[1]]); q/=np.linalg.norm(q); nn=np.array([q[0],q[1],0.]); e=np.array([-q[1],q[0],0.]); e=e if e@c[3:6]>0 else -e; up_=np.array([0,0,1.]); fo=fondo or ancho*.03
    def hom(k): 
        P=np.array([cen-nn*fo*k+e*s*(x-w/2)+up_*s*(h/2-y) for x,y in ((0,0),(w,0),(w,h),(0,h))])-c[:3]; z=P@c[9:12]
        return cv2.getPerspectiveTransform(np.float32([(0,0),(w,0),(w,h),(0,h)]),np.column_stack([c[13]+c[12]*(P@c[3:6])/z,c[14]-c[12]*(P@c[6:9])/z]).astype(f32)) if z.min()>20 else None
    if hom(0) is None: return im
    m0=M if rev is None else M*rev; n=cv2.resize(ruido(1024,4,sem),(w,max(1,int(w))))[:h]; n=n if n.shape[0]==h else cv2.resize(n,(w,h)); T=m0*(1-tex+2*tex*n); K=9; L_=cv2.INTER_AREA
    sil=0
    for k in range(K,0,-1):
        m=cv2.warpPerspective(m0,hom(k/K),(W,H),flags=L_); sil=np.maximum(sil,m); sh=.55+.45*(1-k/K); im=im*(1-m*a)[...,None]+(m*a*sh)[...,None]*np.array(lado,f32) if k<K else im*(1-.38*np.clip(up(cv2.GaussianBlur(cv2.resize(m,(W//2,H//2)),(0,0),16)),0,1)*a)[...,None]
    m=cv2.warpPerspective(m0,hom(0),(W,H),flags=L_); t_=cv2.warpPerspective(T,hom(0),(W,H),flags=L_); im=im*(1-m*a)[...,None]+(t_*a)[...,None]*np.array(col,f32)
    if luz: g=up(cv2.GaussianBlur(cv2.resize(m,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),10)); im=im+(g*luz*a)[...,None]*np.array(col,f32)
    return im
def emerge(im,d,c,M,cen,ancho,a,mira,t,col=(.93,.90,.82),nie=(.60,.62,.62),rev=None,fz=1.): # letras enteras que se alzan de un banco de niebla: arriba reciben la luz, abajo se pierden en la bruma
    if a<=0: return im
    h,w=M.shape; s=ancho/w; cen=np.array(cen,float); q=np.array([mira[0]-cen[0],mira[1]-cen[1]]); q/=np.linalg.norm(q); e=np.array([-q[1],q[0],0.]); e=e if e@c[3:6]>0 else -e; up_=np.array([0,0,1.]); P=np.array([cen+e*s*(x-w/2)+up_*s*(h/2-y) for x,y in ((0,0),(w,0),(w,h),(0,h))])-c[:3]; z=P@c[9:12]
    if z.min()<20: return im
    ys=np.flatnonzero(M.max(1)>.5); y0,y1=ys[0],ys[-1]; hh=y1-y0; Y=np.arange(h,dtype=f32)[:,None]; N=cv2.resize(ruido(1024,4,41),(w,w))[:h]; m0=M if rev is None else M*rev
    base_=sm(1.16,.90,(Y-y0)/hh+.16*(N-.5)); luz=(1.04-.34*np.clip((Y-y0)/hh,0,1))*(.93+.14*N) # se apaga hacia el pie
    S=np.column_stack([c[13]+c[12]*(P@c[3:6])/z,c[14]-c[12]*(P@c[6:9])/z]).astype(f32); Hm=cv2.getPerspectiveTransform(np.float32([(0,0),(w,0),(w,h),(0,h)]),S); wp=lambda A:cv2.warpPerspective(A.astype(f32),Hm,(W,H),flags=cv2.INTER_AREA)
    m=wp(m0*(.16+.84*base_)); l=wp(m0*(.16+.84*base_)*luz); so=up(cv2.GaussianBlur(cv2.resize(m,(W//2,H//2),interpolation=cv2.INTER_AREA),(0,0),12)); im=im*(1-.42*np.clip(so*1.2,0,1)*a)[...,None]
    im=im*(1-m*a*.97)[...,None]+(l*a*.97*fz)[...,None]*np.array(col,f32)+(up(cv2.GaussianBlur(cv2.resize(l,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),9))*.10*a)[...,None]*np.array(col,f32)
    env=cv2.warpPerspective(np.exp(-((Y-y1-.03*hh)/(.12*hh))**2).repeat(w,1).astype(f32)*sm(0,w*.12,np.arange(w,dtype=f32))[None]*sm(w,w*.88,np.arange(w,dtype=f32))[None],Hm,(W,H)); n1=up(nube(t*22+80,t*-5,2.2,31,4)); n2=up(nube(t*-14+400,t*4,5.,33,4)); f=np.clip(env*(.25+1.0*n1+.45*n2),0,1)*.86*a
    return im*(1-f)[...,None]+f[...,None]*np.array(nie,f32)*(.80+.35*n2)[...,None]
def enaire(im,d,c,M,cen,ancho,a,col=(.95,.80,.56),t=0.,fz=1.): # palabras de luz sobre la niebla, en un plano frente a la cámara a la altura de cen; el relieve las tapa
    h,w=M.shape; cen=np.array(cen,float); q=cen-c[:3]; e=np.array([-q[1],q[0],0.]); e/=np.linalg.norm(e); e=e if e@c[3:6]>0 else -e; up_=np.array([0,0,1.]); s=ancho/w; o=cen; P=np.array([o+e*s*(x-w/2)+up_*s*(h/2-y) for x,y in ((0,0),(w,0),(w,h),(0,h))])-c[:3]; z=P@c[9:12]
    if z.min()<20: return im
    S=np.column_stack([c[13]+c[12]*(P@c[3:6])/z,c[14]-c[12]*(P@c[6:9])/z]).astype(f32); H_=cv2.getPerspectiveTransform(np.float32([(0,0),(w,0),(w,h),(0,h)]),S); m=cv2.warpPerspective(M,H_,(W,H),flags=cv2.INTER_AREA); m=m*np.clip((d-np.linalg.norm(q)*.96)/80,0,1); n=up(nube(t*16+60,t*-7,1.9,31,4)); m=m*(.72+.42*n); g=cv2.GaussianBlur(m,(0,0),16); g2=up(cv2.GaussianBlur(cv2.resize(m,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),16)); im=im*(1-.45*np.clip(g*1.3,0,1)*a)[...,None]; return im+((m*1.02+g*.22+g2*.28)*a*fz)[...,None]*np.array(col,f32)
_co={}
def humo(im,x0,y0,x1,y1,an,t,op=.6,col=(.62,.62,.62),sem=3,abre=2.6,vel=60,ver=None): # columna de humo simulada (columna.py) de (x0,y0) a (x1,y1); an = anchura en la base
    if 'O' not in _co: _co['O']=np.load(D+'rel/columna.npy',mmap_mode='r')
    O=_co['O']; N=len(O)-41; L=math.hypot(x1-x0,y1-y0)
    if L<3 or op<=0: return im
    f=(t*30*min(1.3,max(.55,vel/60))+sem*53)%N; i=int(f); q=lambda j:O[int(j)].astype(f32)
    S=q(i)*(1-f+i)+q(i+1)*(f-i)
    if f<40: S=S*(f/40)+q(N+i)*(1-f/40) # empalme sin salto
    sy=L/1130.; sx=max(sy*.55,min(sy*2.2,an*(1+abre)/150.)); s=min(sx,sy)
    if s<.5: S=cv2.GaussianBlur(S,(0,0),.42/s)
    # el pie queda quieto y vertical; la columna se tumba con el viento según gana altura
    Y=(y0-YY[::2,::2])/max(1.,(y0-y1)); k=np.clip(Y,0,1.15); X=XX[::2,::2]-x0-(x1-x0)*k**1.35; U=(280+X/sx*(1 if sem%2 else -1)).astype(f32); V=(1226-Y*(y0-y1)/sy).astype(f32)
    R=cv2.remap(S,U,V,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)/255; a=np.clip(R[...,0]*1.15,0,1)*op*sm(1.12,.55,Y); a=up(a.astype(f32))[...,None]*(1 if ver is None else ver[...,None]); l=up(R[...,1])[...,None]; return im*(1-a)+np.array(col,f32)*(a*.80+np.minimum(l*op,a)*.42)
def humo_v1(im,x0,y0,x1,y1,an,t,op=.6,col=(.62,.62,.62),sem=3,abre=2.6,vel=60,ver=None): # columna de humo de (x0,y0) a (x1,y1) en pantalla
    L=max(8.,math.hypot(x1-x0,y1-y0)); ux,uy=(x1-x0)/L,(y1-y0)/L; X=hX-x0; Y=hY-y0; s=X*ux+Y*uy; p=-X*uy+Y*ux; k=np.clip(s/L,0,1.2); wi=an*(1+abre*k**.8); e=wi/max(an,1)
    n1=Ru(sem,p*1.1/e**.6+300,s*1.0-t*vel); n2=Ru(sem+1,p*2.6/e**.6,s*2.2-t*vel*1.9); q=p+(n1-.5)*wi*2.4; a=np.exp(-(q/wi)**2*1.6)*sm(.22,.74,n1*.55+n2*.45+.13*(1-k))*sm(0,.03,s/L)*sm(1.12,.70,s/L)
    a=up((a*op).astype(f32))[...,None]*(1 if ver is None else ver[...,None]); so=up((.72+.65*(n2-.3)).astype(f32))[...,None]; return im*(1-a)+np.array(col,f32)*so*a
def curvas(im,d,c,cada=50.,fz=.5,col=(.78,.86,.92),gros=1.): # curvas de nivel sobre el relieve
    P=mundo(d,c); z=P[2]/cada; gx=np.abs(cv2.Sobel(z.astype(f32),cv2.CV_32F,1,0,ksize=3))/8; gy=np.abs(cv2.Sobel(z.astype(f32),cv2.CV_32F,0,1,ksize=3))/8; w=np.hypot(gx,gy)+1e-5; fr=np.abs(z-np.round(z)); l=np.clip(1.1*gros-fr/w,0,1)*np.clip(.9/w-1.,0,1)*(P[2]>4); m5=(np.abs(np.round(z)%5)<.5); l=l*(.5+.5*m5); l=cv2.resize(l.astype(f32),(W,H))[...,None]*fz; return im*(1-l)+np.array(col,f32)*l
@functools.lru_cache(4)
def cuenca(x,y,alt=2.,paso=4): # qué se ve desde (x,y), con curvatura terrestre; rejilla de 40 m
    from isla import base10 as base
    h=base()[0]; q=cv2.resize(h,(h.shape[1]//paso,h.shape[0]//paso),interpolation=cv2.INTER_AREA); ce=10*paso; hh,ww=q.shape; z0=h[int(y/10),int(x/10)]+alt; V_=np.zeros((hh,ww),f32); na=5400; an=np.linspace(0,2*np.pi,na,endpoint=False); mx=np.full(na,-9.,f32); ca,sa=np.cos(an),np.sin(an)
    for r in np.arange(20,42000,ce*.7): 
        px,py=(x+ca*r)/ce,(y+sa*r)/ce; ok=(px>=0)&(px<ww-1)&(py>=0)&(py<hh-1); ix,iy=px[ok].astype(int),py[ok].astype(int); a=(q[iy,ix]-r*r*.87/12742000-z0)/r; v=a>=mx[ok]-1e-4; V_[iy[v],ix[v]]=1; mx[ok]=np.maximum(mx[ok],a)
    return cv2.GaussianBlur(cv2.morphologyEx(V_,cv2.MORPH_CLOSE,np.ones((3,3))),(0,0),.8),ce
POB=(30050.,12950.); FUE=(20900.,37300.)
