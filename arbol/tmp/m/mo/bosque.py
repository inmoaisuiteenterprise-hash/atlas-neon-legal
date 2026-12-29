# bosque.py: incendio de la ladera con llamas simuladas (hogueras.npy). El fuego se propaga por el terreno real: más deprisa cuesta arriba, a saltos según la maleza; delante llama, detrás brasa y suelo negro
from util import *
from fuego import Ru
from hogueras import color
from letras_fuego import viento,alumbra
import isla
_b={}; ORI=(20430.,37980.)
def cuando(X,Y,Z): # segundos en que prende cada punto
    q=np.hypot((X-ORI[0])*.72,Y-ORI[1]); n=Ru(3,X*.05,Y*.05)-.5; m=Ru(6,X*.19,Y*.19)-.5; return (q+330*n+120*m-.55*(Z-120))/74.-3.4
def alts(x,y): h=isla.base()[0]; from quema import EX; return cv2.remap(np.asarray(h[int((37300-2600-isla.Y5)/5):int((37300+2600-isla.Y5)/5),int((20900-2600-isla.X5)/5):int((20900+2600-isla.X5)/5)],f32),((x-isla.X5)/5-.5-int((20900-2600-isla.X5)/5)).astype(f32)[None],((y-isla.Y5)/5-.5-int((37300-2600-isla.Y5)/5)).astype(f32)[None],1)[0]*EX
def focos():
    if 'P' not in _b:
        r=np.random.default_rng(11); n=30000; a=r.uniform(-1700,1700,(n,2)); x,y=20900+a[:,0],37300+a[:,1]; z=alts(x,y); T=cuando(x[None].astype(f32),y[None].astype(f32),z[None].astype(f32))[0]; de=Ru(9,(x[None]*.11).astype(f32),(y[None]*.11).astype(f32))[0]; ok=(z>7)&(T<16)&(de>.43); o=np.argsort(y[ok]); _b['P']=(np.stack([x,y,z],1)[ok],T[ok],r.random((int(ok.sum()),5)),de[ok])
    return _b['P']
def arde_bosque(im,d,c,t,alto=33.,luz=1.):
    if 'O' not in _b: _b['O']=np.load(D+'rel/hogueras.npy',mmap_mode='r')
    O=_b['O']; N=O.shape[1]; Q,T,al,de=focos(); e=t-T; P=Q-c[:3]; z=P@c[9:12]; di=np.linalg.norm(P,axis=1); X=c[13]+c[12]*(P@c[3:6])/np.maximum(z,1); Y=c[14]-c[12]*(P@c[6:9])/np.maximum(z,1)
    vida=1.5+2.2*al[:,3]; k=sm(0,.6,e)*(1-sm(vida*.55,vida,e))*(.55+.9*al[:,4]**2)*(.7+.6*(de-.4)); v=(z>60)&(k>.03)&(X>-60)&(X<W+60)&(Y>-60)&(Y<H+120); xi=np.clip(X,0,W-1).astype(int); yi=np.clip(Y-2,0,H-1).astype(int); v&=d[yi,xi]>di-.012*di-14
    P_=mundo(d,c); Tp=cuando(P_[0],P_[1],P_[2]); ti=((P_[2]>2)&(d[::2,::2]<9000)&(np.hypot(P_[0]-20900,P_[1]-37300)<2300)).astype(f32); n3=Ru(9,P_[0]*.42,P_[1]*.42); n4=Ru(5,P_[0]*.9,P_[1]*.9)
    q=t-Tp; neg=sm(-.1,.7,q)*ti*sm(15.5,13.5,Tp); bra=sm(.0,.5,q)*np.exp(-np.clip(q-.6,0,None)*.42)*sm(.50,.80,n3*.55+n4*.45)*ti*(.72+.28*Ru(7,P_[0]*.3+t*9,P_[1]*.3))
    ix=np.nonzero(v)[0]; lay=np.zeros((H,W,3),f32); s=alto
    for i in ix[np.argsort(-z[ix])]:
        px=c[12]/z[i]*s; g=px*k[i]**.7/115.; f=(t*30*(.95+.35*al[i,1])+al[i,2]*N)%N; a=int(f); S=O[i%12,a].astype(f32)
        if a>N-16: S+=(O[i%12,a-(N-16)].astype(f32)-S)*((f-(N-16))/16)
        q_=max(1,int(1/max(g,.05)/1.2)); q_=min(q_,16)
        if q_>1: S=cv2.resize(S,(128//q_,200//q_),interpolation=cv2.INTER_AREA)
        vv=float(viento(t,X[i]/220.))*1.5; gg=g*q_; fx=-1 if al[i,0]<.5 else 1; bx,by=64/q_,178/q_; rw=int(64*g)+4; x0,y0=int(X[i])-rw-4,int(Y[i])-int(180*g)-5; w_,h_=2*rw+8+int(vv*200*g),int(200*g)+12; M=np.float32([[gg*fx,-vv*gg,X[i]-x0-gg*fx*bx+vv*gg*by],[0,gg,Y[i]-y0-gg*by]]); R_=cv2.warpAffine(S,M,(w_,h_),flags=cv2.INTER_LINEAR); xa,ya,xb,yb=max(0,x0),max(0,y0),min(W,x0+w_),min(H,y0+h_)
        if xa>=xb or ya>=yb: continue
        c_=color(R_[ya-y0:yb-y0,xa-x0:xb-x0]/255.)*(.86+.14*math.sin(t*(5+4*al[i,1])+al[i,2]*9))*min(1,k[i]*2.2); lay[ya:yb,xa:xb]=1-(1-np.minimum(lay[ya:yb,xa:xb],.995))*(1-np.minimum(c_,.97))
    if len(ix)>6: # la luz: cuarenta y ocho focos que representan a todos
        j=ix[np.linspace(0,len(ix)-1,min(len(ix),144)).astype(int)]; j=j[np.lexsort((Q[j,1],np.round(Q[j,0]/200)))]; im=alumbra(im,d,c,t,Q[j],k[j]*len(ix)/len(j)*.55*luz,alto=30.,pot=2600.)
    im=im*(1-.86*up(neg*(.74+.26*n3)))[...,None]+up(bra)[...,None]*np.array([.62,.155,.030],f32); Lg=lay@np.array([.5,.4,.1],f32); lo=cv2.resize(Lg,(W//4,H//4),interpolation=cv2.INTER_AREA); G=up(cv2.GaussianBlur(lo,(0,0),5))*.8+up(cv2.GaussianBlur(lo,(0,0),18))*1.2+up(cv2.GaussianBlur(lo,(0,0),60))*1.5; im=im+(G*(.75+.5*up(nube(t*120,t*70,3.,21,4)))*.34)[...,None]*np.array([1.,.42,.12],f32); return 1-(1-np.clip(im,0,1))*(1-lay)
