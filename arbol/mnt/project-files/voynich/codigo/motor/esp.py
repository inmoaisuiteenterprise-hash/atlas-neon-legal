"""esp.py: hojas y signos sueltos en el espacio, con cámara, vela, niebla y desenfoque; rótulos y humo de fondo"""
from pl import *
@functools.lru_cache(200)
def _pir(f,mx=1500): # pirámide de una imagen, con borde transparente
    a=cv2.imread(f if '/' in f else TX+f); 
    if a.shape[1]>mx: a=cv2.resize(a,(mx,int(mx*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA)
    h,w=a.shape[:2]; m=np.zeros((h,w),np.uint8); m[2:-2,2:-2]=255
    if '/yale/' in f or '/mini/' in f: # el fondo negro de la foto se quita
        n=(a.max(2)<46).astype(np.uint8); n=cv2.morphologyEx(cv2.copyMakeBorder(n,3,3,3,3,cv2.BORDER_CONSTANT,value=1),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); _,l=cv2.connectedComponents(n); m[cv2.dilate((l==l[0,0]).astype(np.uint8),np.ones((5,5),np.uint8))[3:-3,3:-3]>0]=0; m=cv2.GaussianBlur(m,(0,0),1.)
    q=[np.dstack([a[...,::-1],m])]
    while min(q[-1].shape[:2])>40: q.append(cv2.resize(q[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    return q
def _rot(rx,ry,rz):
    cx,sx,cy,sy,cz,sz=math.cos(rx),math.sin(rx),math.cos(ry),math.sin(ry),math.cos(rz),math.sin(rz)
    return np.array([[cz,-sz,0],[sz,cz,0],[0,0,1.]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
def mira(ojo,a,rol=0.): # base de cámara: x derecha, y abajo, z adelante
    f=np.subtract(a,ojo).astype(float); f/=np.linalg.norm(f); r=np.cross((0,1.,0),f); r/=np.linalg.norm(r); d=np.cross(f,r); c,s=math.cos(rol),math.sin(rol); return np.array([r*c+d*s,-r*s+d*c,f]),np.array(ojo,float)
def humo_f(t,col=(.10,.15,.24),f=.5,s=0): # fondo: niebla lenta y oscura
    n=ruido(1024,2,11+s,3); y,x=hY[::4,::4],hX[::4,::4]; L=lambda q,e,u,v:cv2.remap(n,np.mod(x*e+u,1024).astype(f32),np.mod(y*e*1.5+v,1024).astype(f32),1,borderMode=cv2.BORDER_WRAP); g=np.exp(-(((x/W-.5)/.75)**2+((y/H-.55)/.7)**2)); d=(.35+.9*L(0,.10,t*4,0)*L(0,.17,-t*5+300,t*2)*2)*g; return up(B(d.astype(f32),3))[...,None]*np.array(col,f32)*f*.10
def vuelo(t,hojas,ojo,mir,vela_=(0,0,-2.),fz=1.,fo=1.6,rol=0.,foc=None,ap=1.,niebla=.12,fondo=.5,col=(1.,.66,.36),frio=.05,alc=1.6,exp=1.,pol=.3,s=0,crudo=False):
    """hojas: dict(f,p=(x,y,z),h,r=(rx,ry,rz),a=alfa,b=brillo,t=(r,g,b) tinte,pinta=fn(img)). y hacia abajo"""
    M,O=mira(np.add(ojo,(.02*math.sin(t*.5+s),.015*math.sin(t*.43+s),0)),mir,rol+.004*math.sin(t*.37)); im=humo_f(t,f=fondo,s=s); F=fo*W/2; L=[]
    ve=np.array(vela_,float)+np.array([.03*math.sin(t*1.3),.02*math.sin(t*2.1),0]); foc=foc if foc else np.linalg.norm(np.subtract(mir,ojo))
    for q in hojas:
        if q.get('a',1)<.004: continue
        py=_pir(q['f']); asp=py[0].shape[1]/py[0].shape[0]; h=q['h']; R=_rot(*q.get('r',(0,0,0))); C=np.array([[-asp/2,-.5,0],[asp/2,-.5,0],[asp/2,.5,0],[-asp/2,.5,0]])*h@R.T+np.array(q['p'],float); V=(C-O)@M.T
        if V[:,2].min()<.12: continue
        P2=np.c_[V[:,0]/V[:,2]*F+W/2,V[:,1]/V[:,2]*F+H/2]
        if P2[:,0].max()<-60 or P2[:,0].min()>W+60 or P2[:,1].max()<-60 or P2[:,1].min()>H+60: continue
        L.append((V[:,2].mean(),q,py,P2,C,R,asp))
    for z,q,py,P2,C,R,asp in sorted(L,key=lambda x:-x[0]):
        alto=max(np.linalg.norm(P2[3]-P2[0]),np.linalg.norm(P2[2]-P2[1]),1); i=int(np.clip(math.floor(math.log2(max(py[0].shape[0]/alto,1))),0,len(py)-1)); a=py[i]
        if 'pinta' in q: a=q['pinta'](a)
        h_,w_=a.shape[:2]; co=min(ap*9.*abs(1-foc/z)*(1 if z>foc else 1.6),26); m=int(co*2.5)+2; x0,y0=np.floor(P2.min(0)).astype(int)-m; x1,y1=np.ceil(P2.max(0)).astype(int)+m; x0,y0,x1,y1=max(x0,-m),max(y0,-m),min(x1,W+m),min(y1,H+m)
        if x1-x0<2 or y1-y0<2: continue
        d=(P2-[x0,y0]).astype(f32); T=cv2.getPerspectiveTransform(np.array([[0,0],[w_,0],[w_,h_],[0,h_]],f32),d); g=cv2.warpPerspective(a,T,(x1-x0,y1-y0),flags=1).astype(f32)/255
        n=12; u,v=np.meshgrid((np.arange(n)+.5)/n-.5,(np.arange(n)+.5)/n-.5); Q=np.stack([u*asp,v,u*0],-1)*q['h']@R.T+np.array(q['p'],float); D=ve-Q; r2=(D**2).sum(-1); nn=R[:,2]; l=np.abs((D*nn).sum(-1))/np.sqrt(r2); l=(.25+.75*l)/(1+r2/(alc*alc))*1.6; T2=cv2.getPerspectiveTransform(np.array([[0,0],[n,0],[n,n],[0,n]],f32),d); l=cv2.warpPerspective(l.astype(f32),T2,(x1-x0,y1-y0),flags=1,borderMode=cv2.BORDER_REPLICATE)
        c=g[...,:3]**LIN*(l[...,None]*np.array(col,f32)*fz*q.get('b',1.)*np.array(q.get('t',(1,1,1)),f32)+np.array((.35,.55,1.),f32)*frio); al=g[...,3]*q.get('a',1.); f=math.exp(-niebla*max(z-1,0)); c=c*f; c=c*al[...,None]
        if co>.8: c=B(c,co*.5); al=B(al,co*.5)
        sx0,sy0,sx1,sy1=max(x0,0),max(y0,0),min(x1,W),min(y1,H)
        if sx1<=sx0 or sy1<=sy0: continue
        c=c[sy0-y0:sy1-y0,sx0-x0:sx1-x0]; al=al[sy0-y0:sy1-y0,sx0-x0:sx1-x0,None]; im[sy0:sy1,sx0:sx1]=im[sy0:sy1,sx0:sx1]*(1-al)+c
    if pol: im=im+motas(t+s*5,46,6+s,(.5,.45),.7,.10*pol)
    return im if crudo else revela(im,exp,1.,.10)
# ---------- signos sueltos
@functools.lru_cache(1)
def signos_(n=90): # letras y palabras recortadas del folio 111r
    p=pag('194'); C=json.load(open(TX+'pal_194.json')); k=np.clip((p.ink.astype(f32)/255-.16)*3.2,0,1); _,l,st,_c=cv2.connectedComponentsWithStats((k>.25).astype(np.uint8)); k=k*cv2.dilate((st[:,4]>70)[l].astype(np.uint8)*(l>0).astype(np.uint8),np.ones((3,3),np.uint8)); o=[]
    for c in C:
        x0,y0,x1,y1=(np.array(c[-4:] if len(c)>4 else c)*p.w).astype(int); q=k[max(y0-6,0):y1+6,max(x0-6,0):x1+6]
        if 14<q.shape[0]<140 and 20<q.shape[1]<420:
            h=q.shape[0]; n_,l_,s_,c_=cv2.connectedComponentsWithStats((q>.2).astype(np.uint8)); ok=np.array([i>0 and .26<c_[i][1]/h<.76 and not((s_[i][1]<2 or s_[i][1]+s_[i][3]>h-2) and s_[i][3]<.55*h) for i in range(n_)]); q=q*cv2.dilate(ok[l_].astype(np.uint8),np.ones((3,3),np.uint8)); o.append(q)
    return o
def nube(t,n,ojo,mir,pos,sem=3,col=(1.,.52,.20),h=.13,fo=1.6,foc=None,ap=1.,rol=0.): # palabras flotando: pos(i,r)->(x,y,z,alfa); suma de luz
    M,O=mira(ojo,mir,rol); im=np.zeros((H,W),f32); G=signos_(); F=fo*W/2; foc=foc or np.linalg.norm(np.subtract(mir,ojo)); r=np.random.default_rng(sem); U=r.uniform(-1,1,(n,6)); 
    for i in range(n):
        x,y,z,a=pos(i,U[i])
        if a<.01: continue
        v=M@(np.array((x,y,z))-O)
        if v[2]<.2: continue
        g=G[int(abs(U[i,5])*9999)%len(G)]; e=h*F/v[2]/60.; w_,h_=int(g.shape[1]*e),int(g.shape[0]*e)
        if w_<3 or h_<2 or w_>1500: continue
        X=int(v[0]/v[2]*F+W/2-w_/2); Y_=int(v[1]/v[2]*F+H/2-h_/2)
        if X>=W or Y_>=H or X+w_<=0 or Y_+h_<=0: continue
        s=cv2.resize(g,(w_,h_),interpolation=cv2.INTER_AREA if e<1 else 1); co=min(ap*7*abs(1-foc/v[2]),16)
        if co>.8: m=int(co*2); s=B(cv2.copyMakeBorder(s,m,m,m,m,cv2.BORDER_CONSTANT),co*.6); X-=m; Y_-=m; h_,w_=s.shape
        a0,b0,a1,b1=max(X,0),max(Y_,0),min(X+w_,W),min(Y_+h_,H)
        if a1>a0 and b1>b0: im[b0:b1,a0:a1]+=s[b0-Y_:b1-Y_,a0-X:a1-X]*a*math.exp(-.10*v[2])
    hz=cv2.resize(B(cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA),6),(W,H)); return (im*.9+hz*.6)[...,None]*np.array(col,f32)
# ---------- rótulos: solo datos comprobables, grandes
@functools.lru_cache(64)
def _rt(txt,fu,tam,esp):
    from PIL import Image,ImageDraw,ImageFont; import glob; f=[g for g in glob.glob('/tmp/voy/fu/*.ttf')+glob.glob('/tmp/m/fu/*.ttf') if os.path.basename(g).startswith(fu)][0]; F=ImageFont.truetype(f,tam); w=sum(F.getlength(c)+esp for c in txt); im=Image.new('L',(int(w)+40,int(tam*1.7)),0); d=ImageDraw.Draw(im); x=20
    for c in txt: d.text((x,tam*.2),c,255,F); x+=F.getlength(c)+esp
    return np.asarray(im).astype(f32)/255
def rotulo(im,txt,x,y,tam=90,a=1.,fu='Newsreader',col=(.93,.89,.80),esp=4,cen=True,des=0.): # aparece como luz que enfoca
    if a<.004: return im
    m=_rt(txt,fu,tam,esp); m=B(m,.01+(1-a)*9) if a<.99 else m; h,w=m.shape; X=int(x*W-(w/2 if cen else 20)+des); Y_=int(y*H-h*.5); a0,b0,a1,b1=max(X,0),max(Y_,0),min(X+w,W),min(Y_+h,H)
    if a1<=a0 or b1<=b0: return im
    k=np.zeros((H,W),f32); k[b0:b1,a0:a1]=m[b0-Y_:b1-Y_,a0-X:a1-X]; so=up(B(k[::4,::4],7)); im=im*(1-np.clip(so*1.5,0,.75)*a)[...,None]; return im*(1-k[...,None]*a)+k[...,None]*a*np.array(col,f32)
def tecla(n,T,t,v,o,col=(.09,.05,.03)): # palabras de un papel que aparecen sobre la hoja en blanco (n_l.png)
    return (escrito(n,T,t,v)(o)*(lee(n+'_i.png',o.x,o.y).astype(f32)/255)*.93,col)
