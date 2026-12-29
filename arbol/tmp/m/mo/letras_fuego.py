# letras_fuego.py: una palabra escrita con cientos de hogueras (hogueras.npy) sobre un plano que sigue la ladera. Nada la corta: cada hoguera es un punto.
from util import *
from fuego import Ru
from hogueras import color
from scipy.spatial import cKDTree
_m={}
def viento(t,x=0.): # un solo viento para llamas, humo y pavesas: rachas que cruzan la ladera de izquierda a derecha (x en alturas de letra)
    a=t-np.asarray(x)*.16; return .17+.085*np.sin(a*.83)+.055*np.sin(a*1.9+1.1)+.03*np.sin(a*3.7+.4)
def alumbra(im,d,c,t,sit,fz,alto=16.,W_=480,H_=270,pot=1700.): # luz de verdad: cada grupo de hogueras ilumina la ladera según distancia e inclinación del suelo (1/r² y coseno)
    P=[cv2.resize(p,(W_,H_),interpolation=cv2.INTER_AREA) for p in mundo(d,c)]; P=np.stack(P,-1).astype(f32); dx=cv2.Sobel(P,5,1,0,ksize=3); dy=cv2.Sobel(P,5,0,1,ksize=3); n=np.cross(dy,dx); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-6; n[n[...,2]<0]*=-1
    su=cv2.resize(((d<20000)).astype(f32),(W_,H_),interpolation=cv2.INTER_AREA)*(P[...,2]>1.5); E=np.zeros((H_,W_),f32); g=6
    for i in range(0,len(sit),g):
        f=float(np.sum(fz[i:i+g]))
        if f<=.02: continue
        L=sit[i:i+g].mean(0)+np.array([0,-alto*.5,alto]); v=L.astype(f32)-P; r2=(v*v).sum(-1); E+=f*np.clip((v*n).sum(-1)/np.sqrt(r2)+.12,0,1)*pot/(r2+900.)*(.9+.1*math.sin(t*(9+i%7)+i)+.06*math.sin(t*(21+i%5)+i*2))
    E=up(E*su); g_=gris(im); al=np.clip(g_/(cv2.GaussianBlur(cv2.resize(g_,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),6).max()*0+up(cv2.GaussianBlur(cv2.resize(g_,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),7))+.02),.25,2.); E=E/(1+1.5*E)
    return im+(E*al)[...,None]*np.array([.66,.255,.060],f32)
def humea(im,t,c,sit,cuando,s,cada=6,dura=5.): # hilos de humo que salen de lo recién apagado y se inclinan con el mismo viento
    if 'H' not in _m: _m['H']=np.load(D+'rel/humillos.npy',mmap_mode='r')
    O=_m['H']; N=O.shape[1]; r=np.random.default_rng(12); idx=np.arange(0,len(sit),cada); al=r.random((len(sit),4)); P=sit-c[:3]; z=P@c[9:12]; A=np.zeros((H//2,W//2),f32); L=A.copy()
    for i in idx[np.argsort(-z[idx])]:
        e=t-cuando[i]-.5*al[i,3]
        if e<=0 or e>dura or z[i]<25: continue
        X=(c[13]+c[12]*(P[i]@c[3:6])/z[i])/2; Y=(c[14]-c[12]*(P[i]@c[6:9])/z[i])/2; px=c[12]/z[i]*s/2; g=px*(1.25+.9*al[i,0])/420
        if X<-400 or X>W/2+400 or g>3.2: continue
        fu=min(1,e/.5)*(1-sm(dura*.45,dura,e))*(.55+.45*al[i,1])*sm(3.2,1.6,g) if g>1.6 else min(1,e/.5)*(1-sm(dura*.45,dura,e))*(.55+.45*al[i,1])
        f=(t*30*.9+al[i,2]*(N-40))%(N-1.001); a=int(f); S=O[i%8,a].astype(f32)*(1-f+a)+O[i%8,a+1].astype(f32)*(f-a); su=min(1,.25+e/1.3); vi=float(viento(t,0))*1.9
        if g<.45: S=cv2.GaussianBlur(S,(0,0),.35/g)
        x0=int(X-80*g)-4; w_=int(160*g+vi*420*g)+8; h_=int(420*g)+8; y0=int(Y-406*g)-4; M=np.float32([[g*(1-2*(i%2)),-vi*g,X-x0+(80*g if i%2 else -80*g)+vi*g*406],[0,g*su,Y-y0-g*su*406]]); R=cv2.warpAffine(S,M,(w_,h_),flags=cv2.INTER_LINEAR)
        xa,ya,xb,yb=max(0,x0),max(0,y0),min(W//2,x0+w_),min(H//2,y0+h_)
        if xa>=xb or ya>=yb: continue
        R=R[ya-y0:yb-y0,xa-x0:xb-x0]/255; k=R[...,0]*fu*.36; A[ya:yb,xa:xb]=1-(1-A[ya:yb,xa:xb])*(1-k); L[ya:yb,xa:xb]=L[ya:yb,xa:xb]*(1-k)+R[...,1]*k
    a=up(A)[...,None]; l=up(L)[...,None]; return im*(1-a)+a*np.array([.17,.20,.25],f32)+l*np.array([.40,.44,.50],f32)
def skeletonize(a): # adelgazamiento de Zhang y Suen
    a=np.pad(a.astype(np.uint8),1)
    while True:
        ca=0
        for f in (0,1):
            p=[np.roll(a,sh,(0,1)) for sh in ((1,0),(1,-1),(0,-1),(-1,-1),(-1,0),(-1,1),(0,1),(1,1))]; B=sum(x.astype(int) for x in p); A=sum(((p[i]==0)&(p[(i+1)%8]==1)).astype(int) for i in range(8)); m=(a==1)&(B>=2)&(B<=6)&(A==1)
            m&=((p[0]*p[2]*p[4]==0)&(p[2]*p[4]*p[6]==0)) if f==0 else ((p[0]*p[2]*p[6]==0)&(p[0]*p[4]*p[6]==0)); ca+=m.sum(); a[m]=0
        if not ca: return a[1:-1,1:-1]>0
def puntos(txt,alto=300,paso=15,sep=.30): # ejes de las letras → puntos equidistantes; altura de mayúscula = 1
    f=ft('ibmplexsans_IBMPlexSans.ttf',int(alto/.698)); x=0; o=[]; r=np.random.default_rng(3)
    for ch in txt:
        if ch==' ': x+=.42*alto; continue
        w=int(f.getlength(ch))+80; im=Image.new('L',(w,alto*2)); ImageDraw.Draw(im).text((40,alto*1.5),ch,255,f,'ls'); a=np.asarray(im)>120; s=skeletonize(a); y,xx=np.nonzero(s); P=np.stack([xx,y],1).astype(float)
        # orden a lo largo del trazo: elección voraz con distancia mínima, empezando por extremos y cruces
        n=cv2.filter2D(s.astype(np.uint8),-1,np.ones((3,3),np.uint8))[y,xx]; idx=np.argsort(np.where(n==2,0,np.where(n>3,1,2))+r.random(len(P))*.1); el=[]
        t=cKDTree(P); viv=np.ones(len(P),bool)
        cola=list(idx[:1])
        while viv.any():
            i=cola.pop(0) if cola else np.flatnonzero(viv)[0]
            if not viv[i]: continue
            el.append(P[i]); viv[t.query_ball_point(P[i],paso)]=False; q=t.query(P[i],k=min(len(P),400))[1]; c=[j for j in q if viv[j]][:2]; cola=c+cola
        el=np.array(el); x0=np.nonzero(a.any(0))[0]; o.append((np.stack([(el[:,0]-x0[0]+x)/alto,(alto*1.5-el[:,1])/alto],1))); x+=x0[-1]-x0[0]+sep*alto
    an=(x-sep*alto)/alto; return [q-np.array([an/2,.5]) for q in o],an
def puntos_(t):
    if t not in _m: _m[t]=puntos(t)
    return _m[t]
def escribe(im,d,c,t,txt,cen,ancho,incl,t0,dur,esc=1.,vida=1.,orilla=None,ojo=(17480,44700,140),muere=None,sit=None): # cen centro (m); incl: metros hacia dentro por metro de subida
    if 'O' not in _m: _m['O']=np.load(D+'rel/hogueras.npy',mmap_mode='r')
    if txt not in _m: _m[txt]=puntos(txt)
    O=_m['O']; N=O.shape[1]; L_,an=_m[txt]; s=ancho/an; Q=np.concatenate(L_); r=np.random.default_rng(8); n=len(Q); al=r.random((n,4)); ojo=np.array(ojo,float); V0=np.array(cen)+np.stack([-Q[:,0]*s,Q[:,1]*0,Q[:,1]*s],1)-ojo; l_=(cen[1]-ojo[1]-incl*(cen[2]-ojo[2]))/(V0[:,1]-incl*V0[:,2]); P=(ojo+V0*l_[:,None] if sit is None else sit)-c[:3]; z=P@c[9:12]; X=c[13]+c[12]*(P@c[3:6])/z; Y=c[14]-c[12]*(P@c[6:9])/z; px=c[12]/z*s # píxeles por altura de letra
    en=t0+dur*(Q[:,0]/an+.5)+.10*al[:,0]; lay=np.zeros((H,W,3),f32); base=np.zeros((H//2,W//2),f32); FZ=np.zeros(n); vv=viento(t,Q[:,0])
    for i in np.argsort(-Q[:,1]):
        e=(t-en[i])/.7
        if e<=0: continue
        e=min(1,e); fu=1. if muere is None else 1-sm(0,1.5,t-(muere(Q[i,0])+.5*al[i,1]))
        if fu<=.02: continue
        e*=fu**.7; pul=.86+.14*math.sin(t*(5+4*al[i,1])+al[i,2]*9); k=(e*(1.25-.25*e)+.35*math.exp(-((t-en[i]-.5)/.25)**2))*vida; FZ[i]=k*fu*(.75+.5*al[i,3]); h=px[i]*.125*esc*(.80+.5*al[i,3])*k # ancho del dibujo
        f=(t*30*(1.05+.3*al[i,1])+al[i,2]*N)%N; a=int(f); S=O[i%12,a].astype(f32)
        if a>N-16: S+=(O[i%12,a-(N-16)].astype(f32)-S)*((f-(N-16))/16)
        g=h/64.; rw,rh=int(64*2*g/2)+6,int(100*2*g/2)+8 # reducido
        q=max(1,int(1/max(g,.05)/1.2)); 
        if q>1: S=cv2.resize(S,(128//q,200//q),interpolation=cv2.INTER_AREA)
        gg=g*q*(1 if al[i,0]<.5 else 1); fx=-1 if al[i,0]<.5 else 1; bx,by=64/q,178/q; x0,y0=int(X[i])-rw-10,int(Y[i])-int(180*g)-6; w_,h_=2*rw+20+int(vv[i]*.95*200*g),int(200*g)+14
        M=np.float32([[gg*fx,-vv[i]*.95*gg,X[i]-x0-gg*fx*bx+vv[i]*.95*gg*by],[0,gg,Y[i]-y0-gg*by]]); R_=cv2.warpAffine(S,M,(w_,h_),flags=cv2.INTER_LINEAR)
        xa,ya,xb,yb=max(0,x0),max(0,y0),min(W,x0+w_),min(H,y0+h_)
        if xa>=xb or ya>=yb: continue
        c_=color(R_[ya-y0:yb-y0,xa-x0:xb-x0]/255.)*pul*min(1,vida*1.3)*min(1,fu*1.6); lay[ya:yb,xa:xb]=1-(1-np.minimum(lay[ya:yb,xa:xb],.995))*(1-np.minimum(c_,.97))
        cv2.circle(base,(int(X[i]*4),int(Y[i]*4)),int(max(1.2,px[i]*.022)*8),float(k),-1,cv2.LINE_AA,3)
    ba=up(cv2.GaussianBlur(base,(0,0),1.6)); lay=1-(1-lay)*(1-np.clip(ba,0,1)[...,None]*(.55+.75*up(nube(t*60,t*140,1.2,33,4)))[...,None]*np.array([.92,.36,.06],f32)*vida)
    Lg=lay@np.array([.5,.4,.1],f32); lo=cv2.resize(Lg,(W//4,H//4),interpolation=cv2.INTER_AREA); G=up(cv2.GaussianBlur(lo,(0,0),4))*.9+up(cv2.GaussianBlur(lo,(0,0),14))*1.7+up(cv2.GaussianBlur(lo,(0,0),42))*2.3; g=gris(im); su=(d<20000)
    if sit is not None: im=alumbra(im*(1-.30*min(1,float(FZ.mean())*1.3)),d,c,t,sit,FZ) # la cámara cierra el diafragma cuando arde
    im=im*(1-.62*np.clip(up(cv2.GaussianBlur(base,(0,0),9)),0,1))[...,None]+((G*(.75+.5*up(nube(t*140,t*90,3.,21,4)))*(.93+.07*math.sin(t*13)+.05*math.sin(t*29.3)))*(np.minimum(.03+2.1*g,.62)*su*(1 if sit is None else .30)+.05))[...,None]*np.array([1.,.44,.13],f32) # el suelo se ilumina; el aire brilla poco
    im=1-(1-np.minimum(im,1))*(1-lay)
    if orilla is not None:
        P_=mundo(d,c); wa=(P_[2]<=1.5).astype(f32); h2,w2=H//2,W//2; Y_,X_=np.mgrid[0:h2,0:w2].astype(f32); yo=orilla/2; k=np.clip((Y_-yo)/160,0,1.6); rr=(Ru(9,X_*1.6+t*16,Y_*(11-3*np.minimum(k,1))+t*26)-.5); r2=(Ru(12,X_*4+t*30,Y_*19+t*40)-.5); lh=cv2.resize(lay,(w2,h2),interpolation=cv2.INTER_AREA); lh=cv2.GaussianBlur(lh,(0,0),1.2,sigmaY=5); re=cv2.remap(lh,(X_+(rr*26+r2*10)*(.25+k)).astype(f32),(yo-(Y_-yo)*1.25+(rr*34+r2*16)*(.3+k)).astype(f32),1); re=cv2.GaussianBlur(re,(0,0),.8,sigmaY=3.5); br=np.clip(.35+1.5*(Ru(15,X_*2.2+t*20,Y_*15+t*30)-.25),0,1.4); im=im+cv2.resize(re*(wa*br)[...,None],(W,H))*np.array([.80,.62,.5],f32)
    return im
