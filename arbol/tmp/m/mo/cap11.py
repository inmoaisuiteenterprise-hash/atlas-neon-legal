from cap08 import *
from cap08 import _c
P={}
def plano(f): P[f.__name__]=f; return f
def pren(): # la carta impresa como pliego largo
    if 'pr' not in _c:
        a=[cv2.resize(cv2.imread(D_+f'tex/pag{n}.jpg'),(1500,2300)) for n in ('187','190','187')]; s=np.full((2700,4900,3),(120,160,185),np.uint8)
        for i,x in enumerate(a): s[200:2500,120+i*1600:1620+i*1600]=x
        _c['pr']=ME.foto(s,4900,mar=60,relieve=.7)
    return _c['pr']
def golpes(t,per): i=int(t/per); return i+ease((t/per-i)/.55)
@plano
def H11a(t,D): # imprenta: el pliego avanza a golpes bajo el rodillo
    m,cj=pren(); av=golpes(t,1.05); k=t/D; u=900+av*265; c=(u,1150+120*k,math.log(mz(1500,1250,k)),52,mz(-24,-10,k)); av2=golpes(t+1/30,1.05); cb=(900+av2*265,1150+120*k,math.log(mz(1500,1250,k)),52,mz(-24,-10,k)); ro=u-1500+((t%1.05)/1.05)*3000
    im=ME.pinta(m,c,cb,[(u+300,500,460,1200,2.0)],ambiente=.35,coc_=20,paso=lambda I,U,V:I*(1-.85*np.exp(-((U-ro)/230)**2)+.55*np.exp(-((U-ro-330)/60)**2)))
    return fin(im,.9)
@plano
def H11b(t,D): # el caso queda enterrado bajo páginas
    k=suave(t/D,.1); return M3('h11b',dict(cal=1.05*fuerza(t*.4),frio=.9),k,dict(cx=.48,cy=.42,z=1.75,px=.12,py=0,pz=.35,rol=.03),dict(cx=.50,cy=.50,z=1.08,px=-.10,py=0,pz=0,rol=-.02))
@plano
def H11c(t,D): # todo se para: una fecha
    s=ease((t-.15)/.5); return lee('190',[(0,.44,.20,1240,26,4),(1,.38,.185,1040,20,1)],suave(t/D,.1),t,[(.37,.11,260,mz(1000,400,s),2.1)],am=mz(.45,.15,s),vi=1.)
def arena(): # playa cenital de 9000x1500: arena, piedras, letras hundidas
    if 'ar' not in _c:
        w,h=8600,1500; r=np.random.default_rng(12); g=np.tile(ruido(1024,3,41),(2,9))[:h,:w]; g2=np.tile(ruido(1024,40,42),(2,9))[:h,:w]; fi=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(f32),(0,0),1.); fi/=fi.std(); yy=np.arange(h,dtype=f32)[:,None]; on=np.sin((yy+np.interp(np.arange(w),np.arange(0,w,40),cv2.GaussianBlur(r.normal(0,1,(1,w//40)).astype(f32),(0,0),4)[0]*900)[None])/17.)*.5
        gb=np.tile(ruido(1024,2,47,3),(2,9))[:h,:w]; gr_=r.normal(0,1,(h,w)).astype(f32); gr_=cv2.GaussianBlur(gr_,(0,0),.7); gr_/=gr_.std(); al=np.array([.47,.42,.345],f32)*(.86+.20*gb+.10*g2+.050*fi+.045*gr_)[...,None]+gr_[...,None]*np.array([.010,.0,-.010],f32); on=np.sin((yy+(gb-.5)*150+(g-.5)*20)/13.); hh=gb*16+g*3.2+fi*.30+gr_*.10+(on+.25*np.sin(2*(yy+(gb-.5)*150+(g-.5)*20)/13.))*.30*sm(.46,.62,g*.35+gb*.65)
        r2=np.random.default_rng(5)
        for _ in range(420): # cantos
            x,y=r2.uniform(0,w),r2.uniform(0,h)
            if 420<y<860 and (x<1950 or 2900<x<5500 or x>6200): continue
            s=r2.uniform(4,15)*(1+.9*(r2.random()<.06)); yy0,yy1,xx0,xx1=[int(v) for v in (max(0,y-s*2),min(h,y+s*2),max(0,x-s*2),min(w,x+s*2))]; Y,X=np.mgrid[yy0:yy1,xx0:xx1].astype(f32); an=r2.uniform(0,3); dx=(X-x)*math.cos(an)+(Y-y)*math.sin(an); dy=-(X-x)*math.sin(an)+(Y-y)*math.cos(an); q=1-(dx/s)**2-(dy/(s*r2.uniform(.6,.9)))**2; m=np.clip(q*4,0,1); al[yy0:yy1,xx0:xx1]=al[yy0:yy1,xx0:xx1]*(1-m[...,None])+np.array([.22,.21,.20],f32)*r2.uniform(.6,1.5)*m[...,None]; hh[yy0:yy1,xx0:xx1]+=np.sqrt(np.clip(q,0,1))*s*.9
        def surco(txt,cx,cy,tam): M=letra_mask(txt,tam,2600,560); M2=cv2.warpAffine(M,np.float32([[1,0,cx-1300],[0,1,cy-280]]),(w,h)); return M2
        L=np.maximum(surco('MAYO',1050,640,400),np.maximum(surco('AGOSTO',7300,640,400),surco('TRES MESES',4175,640,310))); _c['ar']=(al.astype(f32),hh.astype(f32),L.astype(f32))
    return _c['ar']
def _encaje(cel,sem): # espuma de encaje: distancia a la pared entre burbujas, en baldosa de 1024
    k=('en',cel,sem)
    if k not in _c:
        from scipy.spatial import cKDTree
        r=np.random.default_rng(sem); n=1024//cel; g=(np.stack(np.meshgrid(np.arange(n),np.arange(n)),-1).reshape(-1,2)+.5+r.uniform(-.48,.48,(n*n,2)))*(1024/n); g=g[r.random(len(g))<.86]; P=np.concatenate([g+np.array([i,j])*1024 for i in (-1,0,1) for j in (-1,0,1)]); yy,xx=np.mgrid[0:1024,0:1024]; d,_=cKDTree(P).query(np.stack([xx.ravel(),yy.ravel()],1),k=2,workers=1); _c[k]=((d[:,1]-d[:,0])/cel).reshape(1024,1024).astype(f32)
    return _c[k]
def playa(t,cx,cy,z,rol,letras,agua,inun=0.,lz=(.2,-.5),moj=None): # agua: altura (px de arena) de la línea de espuma
    al,hh,L=arena(); M=cv2.getRotationMatrix2D((cx,cy),math.degrees(rol),z); M[:,2]+=(W/2-cx,H/2-cy); w=lambda x:cv2.warpAffine(x,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    A,h_,l=w(al),w(hh),(w(L)*letras).astype(f32); co,si=math.cos(rol),math.sin(rol); U_=((XX-W/2)*co-(YY-H/2)*si)/z+cx; V_=((XX-W/2)*si+(YY-H/2)*co)/z+cy
    N=lambda n,u,v:cv2.resize(cv2.remap(n,np.mod(u[::4,::4],1024).astype(f32),np.mod(v[::4,::4],1024).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP),(W,H),interpolation=cv2.INTER_CUBIC); T=lambda n,u,v:cv2.remap(n,np.mod(u,1024).astype(f32),np.mod(v,1024).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    r1,r2,r3=ruido(1024,4,44,3),ruido(1024,9,45,3),ruido(1024,30,46,3); n1=N(r1,U_*.55+t*5,V_*.55+t*3); n2=N(r2,U_*.9-t*9,V_*.9+t*14); w1=N(r2,U_*.8+311,V_*.8+t*10)-.5; w2=N(r2,U_*.8+77+t*4,V_*.8+640)-.5; n3=N(r3,U_*1.1+t*26,V_*1.1-t*18)
    lin=agua+58*np.sin(U_/410.+.12*t)+30*np.sin(U_/163.+1.3-.2*t)+150*(n1-.5)+16*(n2-.5); s=V_-lin # >0 bajo el agua; lóbulos suaves de la lengua de agua
    hum=sm(-430,-60,s)*(1-.25*n1); hum=np.maximum(hum,moj[1]*sm(-150,25,V_-moj[0]-(lin-agua))*(1-.2*n1)).astype(f32) if moj else hum; b=cv2.GaussianBlur(l,(0,0),4*z); h2=h_*z*(1-.55*hum)-b*26*z+cv2.GaussianBlur(np.clip(cv2.dilate(l,np.ones((9,9)))-l,0,1),(0,0),4)*9*z
    A=A*(1-.50*hum[...,None]*np.array([.92,1.,1.06],f32))*(1-.50*l[...,None]); im=textura(A.astype(f32),h2.astype(f32),W*(.5+lz[0]),H*lz[1],620,(1.05,.97,.86),.34,r=1.5,f=2.1)
    cielo=np.array([.40,.47,.53],f32); br=hum*sm(0,-8,s)*sm(1.1,.2,YY/H+.25*(n1-.5)); im=im+cielo*(br*.13*(.7+.6*n2))[...,None] # arena mojada: brillo de cielo
    d=np.clip(s,0,None); ag=sm(0,7,s); tr=np.exp(-d[...,None]*np.array([.0058,.0031,.0024],f32)); ca=T(_encaje(64,3),U_*.9+w1*90+t*11,V_*.9+w2*90); ca=np.exp(-(ca/.16)**2)*np.exp(-d/260)*sm(10,70,s); ag_=im*(.80+.55*ca[...,None])*tr+np.array([.050,.105,.118],f32)*(1-tr)*(.75+.5*n3[...,None]) # se aclara o tiñe según la profundidad
    gx=cv2.Sobel(n3,5,1,0,ksize=3)+cv2.Sobel(n2,5,1,0,ksize=3)*1.5; gl=1/(1+np.exp(np.clip(-(gx*z-.030)*85,-30,30))); ag_=ag_+cielo*(.04+.12*gl*sm(30,240,s))[...,None]
    im=im*(1-.26*(np.exp(-((s+7)/9)**2)*(s<0))[...,None]); im=im*(1-ag[...,None])+ag_*ag[...,None]
    du=w1*70; dv=w2*70; e1=T(_encaje(38,5),U_+du+t*7,V_*.80+dv+t*20); e2=T(_encaje(17,6),U_+du*.7-t*4,V_*.9+dv*.7+t*24); pa=sm(.34,.66,n2*.55+n1*.45+.30*np.exp(-d/90)); g=.05+.42*np.exp(-d/70)+.10*np.exp(-d/320)
    en=np.maximum(sm(g+.10,g*.35,e1),.75*sm(g*.9+.10,g*.3,e2)*np.exp(-d/200))*pa*np.exp(-d/430); fr=sm(-1,5,s)*sm(30+26*n3,8,s); es=np.clip(np.maximum(en*ag,fr*(.80+.35*n3)),0,1)
    so=np.roll(es,(int(5*z)+1,int(3*z)+1),(0,1)); im=im*(1-.30*np.clip(so-es,0,1)[...,None]*ag[...,None]); luzf=np.clip(im.mean(2)*0+.62+.30*n1-.16*(YY/H-.5),0,1); im=im*(1-es[...,None]*.93)+np.array([.86,.89,.88],f32)*(es*luzf*.93)[...,None]
    if inun>0: # el agua entra en las letras
        f=np.clip(l*sm(0,.35,inun*1.3-(1-n1)*.4),0,1)[...,None]; im=im*(1-.86*f*(1-.55*(es*ag)[...,None]))+cielo*(.80+.55*n2[...,None])*.92*f*(1-.55*(es*ag)[...,None]); bo=np.clip(cv2.dilate(l,np.ones((5,5)))-l,0,1)[...,None]*sm(0,.4,inun); im=im*(1-.55*bo)
    return im
@plano
def H11d(t,D): # de MAYO a AGOSTO por una playa larga y vacía
    k=ease((t-1.6)/(D-3.4)); cx=mz(1050,7300,k)+12*t; z=mz(.93,.86,math.sin(math.pi*k)); o=.02*math.sin(t*.5); im=playa(t,cx,690+30*math.sin(k*6),z,o,1-.999*sm(2900,3200,cx)*sm(5500,5200,cx),mz(1150,1080,.5+.5*math.sin(t*.9))); return rec(fin(grada(im,.8,1.18,1.02),.95),t)
@plano
def H11e(t,D): # TRES MESES, hundido en la arena, se llena de agua
    k=suave(t/D,.1); return fin(grada(playa(t+9.7,4175,mz(700,650,k),mz(.76,.84,k),mz(.03,-.01,k),1.,mz(1120,560,ease(t/1.5))+mz(0,560,ease((t-1.5)/1.2)),sm(.9,1.7,t),moj=(560,1-.12*sm(2.7,5,t)) if t>=1.5 else None),.8,1.18,1.02),.95)
@plano
def H11f(t,D): # el instrumental del médico y la pizarra
    if t<5.6: k=suave(t/5.6,.1); return M3('h11f',dict(cal=1.5,frio=1.7),k,dict(cx=.34,cy=.55,z=1.45,px=-.12,py=0,pz=.3,rol=-.02),dict(cx=.56,cy=.50,z=1.12,px=.10,py=0,pz=0,rol=.01))
    k=suave((t-5.6)/(D-5.6),.1); return M3('h11f',dict(cal=2.1*fuerza(t*.5),frio=2.4),k,dict(cx=.76,cy=.46,z=2.0,px=.08,py=0,pz=.2),dict(cx=.72,cy=.44,z=1.65,px=-.08,py=0,pz=.0))
@plano
def H11g(t,D): # la pizarra se retira; debajo sigue la cruz
    k=suave(t/D,.12); A=dict(cx=.555,cy=.42,z=1.22,px=.08,py=0,pz=.1,rol=-.01); B=dict(cx=.42,cy=.34,z=1.95,px=-.08,py=0,pz=.35,rol=.01); f=fuerza(t*.4); b=M3('h11g',dict(cal=1.1*f,frio=.8),k,A,B)
    if t>2.7: return b
    a=M3('h10g',dict(cal=1.1*f,frio=.8),k,A,B); x=mz(-.25,1.35,ease((t-.9)/1.7))*W+(YY-H/2)*.25; q=sm(x+60,x-60,XX)[...,None]; so=np.exp(-((XX-x)/250)**2)[...,None]*.72; return (a*(1-q)+b*q)*(1-so)
