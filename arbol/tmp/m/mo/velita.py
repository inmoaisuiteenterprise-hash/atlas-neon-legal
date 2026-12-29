# velita.py: llama de la lámpara de lata, dibujada en cada fotograma sobre la imagen de la mesa (luz lineal). Sustituye a la llama maciza de Cycles.
import numpy as np,cv2,math
f32=np.float32; T=[0.]; BASE=dict(h08a=(881.,309.,132.),fin=(3053.,1133.,185.),fin2=(3053.,1133.,185.)); VIDA=[1.] # x, y de la mecha y altura en píxeles
def quita(nom,L): # borra la llama maciza rellenando con lo de alrededor
    if nom not in BASE or nom[:3]=='fin': return L
    x,y,h=BASE[nom]; x0,x1,y0,y1=int(x-70),int(x+70),int(y-h-35),int(y+13)
    for k in L:
        q=L[k][y0:y1,x0:x1].copy(); m=(q.max(2)>4).astype('u1'); n,lb,st,_=cv2.connectedComponentsWithStats(m); j=1+int(np.argmax(st[1:,4])); m=cv2.dilate((lb==j).astype('u1'),np.ones((5,5),'u1'))
        r=q.copy() # fila a fila, de un lado al otro de la llama
        for yy in range(len(q)):
            xx=np.nonzero(m[yy])[0]
            if len(xx): u,v=max(0,xx[0]-1),min(q.shape[1]-1,xx[-1]+1); k_=((np.arange(u,v+1)-u)/(v-u))[:,None]; k_=k_*k_*(3-2*k_); A,B=q[yy,max(0,u-3):u+1].mean(0),q[yy,v:v+4].mean(0); r[yy,u:v+1]=A*(1-k_)+B*k_
        a=cv2.GaussianBlur(r,(0,0),1.6,sigmaY=2.5); r=np.where(m[...,None]>0,a,r); L[k][y0:y1,x0:x1]=r
    return L
def ond(t,s): return sum(math.sin(t*w+s*p)*g for w,p,g in ((1.7,1.3,.45),(3.9,2.1,.28),(7.3,.7,.17),(12.1,3.1,.10)))
def pon(nom,im,q,mg,P,w,h_,tono): # dibuja la llama en la imagen ya movida, a la profundidad de la mecha
    t=T[0]; x,y,h=BASE[nom]; H,W=im.shape[:2]; d=float(q[int(y+30)+mg,int(x)+mg]); e=P[2]*(1+P[3]*(d-P[6])); X=(x-P[0])*e+P[4]*(d-P[6]); Y=(y-P[1])*e+P[5]*(d-P[6]); x,y=X*P[7]+Y*P[8]+W/2,-X*P[8]+Y*P[7]+H/2; h=float(h*e*(1+.07*ond(t,1.))*VIDA[0])
    if h<3: return im
    x0,x1,y0,y1=max(0,int(x-h*1.7)),min(W,int(x+h*1.7)),max(0,int(y-h*2.2)),min(H,int(y+h*1.3))
    if x1-x0<4 or y1-y0<4: return im
    X,Y=np.meshgrid(np.arange(x0,x1,dtype=f32),np.arange(y0,y1,dtype=f32))
    s=(y+.05*h-Y)/h; c=np.clip(s,0,1.1); cx=x+h*(.055*ond(t*.8,2.)*c**1.6+.018*c**2*np.sin(c*5-t*9)); wi=h*.152*(1+.05*ond(t*1.3,3.)); per=np.clip(c/.30,0,1)**.55*np.clip(1-((c-.30)/.74).clip(0,1)**1.45,0,1)**.95 # panza baja y punta larga
    r=np.abs(X-cx)/(wi*per+1e-3); de=(1-np.clip(r,0,1)**2)**.5*(per>.01); bo=np.clip((wi*per-np.abs(X-cx))/max(1.2,h*.018)+.4,0,1)*np.clip(s*h/4,0,1)*np.clip((1.04-s)*14,0,1)
    lum=de**1.25*(.30+.95*np.clip((c-.10)/.28,0,1))*(1-.55*np.clip((c-.62)/.42,0,1)); lum=lum*(1-.62*np.exp(-((X-cx)/(wi*.36))**2-((s-.13)/.12)**2))
    col=np.stack([3.6*lum**1.1,1.75*lum**1.5,.50*lum**2.3],-1); az=np.exp(-((s-.05)/.06)**2)*bo*(.35+.65*np.clip(r,0,1)); col=col*bo[...,None]+az[...,None]*np.array([.04,.12,.42],f32)
    op=(bo*(.25+.75*np.clip(lum*1.6,0,1)))[...,None]; dd=np.hypot(X-x,(Y-(y-h*.45))/1.25)/h; hz=np.exp(-(dd/.42)**2)*.12+np.exp(-(dd/.80)**2)*.035; hz=(hz*np.clip((1.65-dd)/.5,0,1))[...,None]*np.array([1.,.52,.18],f32)
    z=im[y0:y1,x0:x1]*(1-op*.9); im[y0:y1,x0:x1]=1-(1-z)*(1-tono(((col+hz)*min(1.,VIDA[0]*1.6)).astype(f32))); return im
