# gente.py: siluetas de personas de pie, de espaldas y a contraluz. Cuerpo de volúmenes fundidos (sin juntas), ropa holgada y posturas distintas
import numpy as np,cv2,functools,math
f32=np.float32
def _cap(X,Y,a,b,ra,rb): # segmento con grosor que cambia
    ax,ay=a; bx,by=b; dx,dy=bx-ax,by-ay; k=np.clip(((X-ax)*dx+(Y-ay)*dy)/(dx*dx+dy*dy+1e-9),0,1); return np.hypot(X-ax-k*dx,Y-ay-k*dy)-(ra+(rb-ra)*k)
def _u(d,e,k): h=np.clip(.5+.5*(d-e)/k,0,1); return d*(1-h)+e*h-k*h*(1-h)
@functools.lru_cache(64)
def silueta(i): # alto 1,78 m = 600 px; devuelve máscara 0..1 de 760×420, pies en y=730
    r=np.random.default_rng(100+i); S=337.; h_,w_=760,700; Y,X=np.mgrid[0:h_*2,0:w_*2].astype(f32)/2; X=(X-w_/2)/S; Y=(730-Y)/S # metros, Y hacia arriba
    al=r.uniform(.94,1.04); X=X/al; Y=Y/al; g=r.uniform(.92,1.10); ca=r.uniform(-.035,.035); X=X-ca*np.clip(Y-.85,0,1); pe=r.choice([-1,1]); ab=r.uniform(-.03,.09)
    # piernas: una carga el peso, la otra descansa
    d=_cap(X,Y,(-.085*g,.86),(-.10-ab*.3,.47),.098*g,.068); d=_u(d,_cap(X,Y,(-.10-ab*.3,.47),(-.10-ab*.5,.09),.070,.056),.03); e=_cap(X,Y,(.085*g,.86),(.11+ab*.35,.47),.098*g,.068); e=_u(e,_cap(X,Y,(.11+ab*.35,.47),(.115+ab*.75,.09),.070,.056),.03); d=np.minimum(d,e)
    for x,s in ((-.10-ab*.5,-1),(.115+ab*.75,1)): d=_u(d,_cap(X,Y,(x,.06),(x+s*.055,.035),.055,.042),.03)
    # chaqueta: hombros caídos, cintura ancha y faldón
    t=_cap(X,Y,(0,1.33),(0,.86),.160*g,.175*g); t=_u(t,_cap(X,Y,(-.150*g,1.385),(.150*g,1.385),.062,.062),.10); t=_u(t,_cap(X,Y,(-.10*g,.76),(.10*g,.76),.095,.095),.09); d=_u(d,t,.035)
    # brazos
    po=r.integers(0,5) if i%11 not in (3,8) else 5+(i%11==8)
    for s in (-1,1):
        H=(s*.185*g,1.36); q=int(po)
        if q in (0,3): C=(s*.245*g,1.09); M=(s*.225*g,.84)
        elif q==1: C=(s*.270*g,1.10); M=(s*.175*g,.92) # manos en los bolsillos
        elif q==2: C=(s*.250*g,1.11); M=(s*.09,1.06) # brazos cruzados delante
        elif q==4: C=((s*.30*g,1.10) if s==pe else (s*.258*g,1.09)); M=((s*.17*g,.95) if s==pe else (s*.25*g,.84))
        elif q==5: C=((s*.36,1.45) if s==pe else (s*.26*g,1.09)); M=((s*.10,1.68) if s==pe else (s*.245*g,.84)) # se tapa el sol
        else: C=((s*.46,1.42) if s==pe else (s*.26*g,1.09)); M=((s*.72,1.52) if s==pe else (s*.245*g,.84)) # señala
        a=_u(_cap(X,Y,H,C,.074,.062),_cap(X,Y,C,M,.062,.048),.025); a=_u(a,_cap(X,Y,M,(M[0]*1.0,M[1]-.05) if q in (0,3) else (M[0]*.98,M[1]),.040,.034),.02); d=_u(d,a,.03)
    # cuello, cabeza y gorra
    hx=ca*.3+r.uniform(-.015,.015); d=_u(d,_cap(X,Y,(0,1.42),(hx,1.55),.066,.058),.05); c=np.hypot((X-hx)/.082,(Y-1.655)/.112)*.092-.092; d=_u(d,c,.022); o=i%4
    if o==0: k=np.maximum(np.hypot((X-hx)/.105,(Y-1.715)/.062)*.08-.08,1.690-Y); d=_u(d,k,.02); d=_u(d,_cap(X,Y,(hx,1.705),(hx+pe*.115,1.693),.016,.010),.01) # gorra
    elif o==1: k=np.maximum(np.hypot((X-hx)/.092,(Y-1.705)/.098)*.09-.09,1.700-Y); d=_u(d,k,.015); d=_u(d,_cap(X,Y,(hx-.145,1.700),(hx+.145,1.706),.012,.012),.012) # sombrero
    elif o==2: k=np.hypot((X-hx)/.092,(Y-1.700)/.085)*.09-.09; d=_u(d,k,.02) # gorro de lana
    d=d+.0035*cv2.resize(cv2.GaussianBlur(r.normal(0,1,(95,88)).astype(f32),(0,0),1.6),(w_*2,h_*2),interpolation=cv2.INTER_CUBIC)*2
    m=np.clip(.5-d*S*al,0,1); return cv2.resize(m.astype(f32),(w_,h_),interpolation=cv2.INTER_AREA)
if __name__=='__main__': cv2.imwrite('/tmp/w/g.png',255-255*np.hstack([silueta(i) for i in range(11)]))
