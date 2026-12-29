# pizarra, tabla y caja de cerillas con letra manuscrita de la época (tipografías libres) y materiales gastados
import numpy as np,cv2,sys; sys.path.insert(0,'/tmp/m/mo'); from capa import ruido,sm; from PIL import Image,ImageDraw,ImageFont
T='/tmp/m/tex/'; FN='/tmp/m/fn/%s-latin-400-normal.woff'; f32=np.float32
def rz(w,h,sx,sy,s): r=np.random.default_rng(s); a=cv2.resize(r.normal(0,1,(max(4,int(h/sy)),max(4,int(w/sx)))).astype(f32),(w,h),interpolation=cv2.INTER_CUBIC); return a/a.std()
def fr(w,h,e,s): a=sum(rz(w,h,e/2**i,e/2**i,s+i)*.55**i for i in range(6)); return a/a.std()
def mano(txt,w,h,tam,xy,fu,gros,sem,ang=0.): # la letra se escribe con pulso: tiembla, sube y baja y aprieta más o menos
    F=ImageFont.truetype(FN%fu,tam); im=Image.new('L',(w,h)); ImageDraw.Draw(im).text(xy,txt,255,F,'ls'); g=np.asarray(im); 
    if gros>0: k=2*int(gros)+1; g=cv2.dilate(g,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))
    yy,xx=np.mgrid[0:h,0:w].astype(f32); q=lambda s,e,a:rz(w,h,e,e,sem+s)*a; g=cv2.warpAffine(g,cv2.getRotationMatrix2D(xy,ang,1),(w,h)); return cv2.remap(g,xx+q(1,150,tam*.012)+q(2,22,1.1),yy+q(3,170,tam*.016)+q(4,22,1.1),cv2.INTER_LINEAR).astype(f32)/255
def pizarra():
    w,h=2200,1500; a=fr(w,h,500,3); b=fr(w,h,60,9); c=rz(w,h,3,3,14); base=np.array([.070,.078,.086],f32)*(1+.10*a+.06*b+.035*c)[...,None]
    r=np.random.default_rng(5); ra=np.zeros((h,w),np.uint8) # arañazos finos y rectos de años de uso
    for _ in range(150): x,y=r.uniform(0,w),r.uniform(0,h); t=r.normal(.25,.5); l=r.exponential(170); cv2.line(ra,(int(x),int(y)),(int(x+l*np.cos(t)),int(y+l*np.sin(t))),int(r.uniform(30,120)),1,cv2.LINE_AA)
    bor=cv2.GaussianBlur(np.clip(fr(w,h,420,21)*.5+.35,0,1),(0,0),30)*np.clip(.6+.4*rz(w,h,190,14,23),0,1.4) # tiza corrida con la mano
    dis=np.clip(np.minimum(np.minimum(np.mgrid[0:h,0:w][1],w-np.mgrid[0:h,0:w][1]),np.minimum(np.mgrid[0:h,0:w][0],h-np.mgrid[0:h,0:w][0]))/160.,0,1).astype(f32); base=base+(.030*bor+.030*(1-dis)**2)[...,None]+(ra/255.*.10)[...,None]
    tz=np.clip(.62+.42*rz(w,h,2.6,2.6,31)+.28*fr(w,h,40,33),0,1); lin=np.zeros((h,w),f32)
    f_=np.zeros((h,w),f32) # renglones borrados: trazos de escritura que no llegan a leerse
    for i in range(6):
        y=265+i*190
        if i in (2,3): continue
        s=''.join(r.choice(list('mnuwreavils   ')) for _ in range(34)); f_=np.maximum(f_,mano(s,w,h,120,(190+int(r.uniform(-30,30)),y),'dawning-of-a-new-day',1,50+i*7,r.uniform(-.8,.8)))
    f_*=np.clip(sm(.15,1.5,fr(w,h,120,61)),0,1)*np.clip(.35+.6*rz(w,h,2.6,2.6,41),0,1); f_=cv2.GaussianBlur(f_,(0,0),.9)*.42
    j=mano('James',w,h,560,(520,860),'dawning-of-a-new-day',7,7,2.); j=cv2.GaussianBlur(j,(0,0),1.1)*tz*np.clip(.86+.20*fr(w,h,160,71),.35,1)
    j=np.clip(j+.10*cv2.GaussianBlur(j,(0,0),16),0,1)
    for n,k in (('pizarra0',0),('pizarra',1)): x=base+(f_+k*j*.86)[...,None]*np.array([.80,.81,.78],f32); cv2.imwrite(T+n+'.jpg',(np.clip(x,0,1)[...,::-1]*255).astype('u1'),[1,95])
    cv2.imwrite(T+'pizarra_j.png',(j*255).astype('u1')); cv2.imwrite(T+'pizarra_f.png',(np.clip(f_*2,0,1)*255).astype('u1'))
def tabla():
    w,h=3600,1100; yy,xx=np.mgrid[0:h,0:w].astype(f32); r=np.random.default_rng(8); dy=22*rz(w,h,1500,500,3)+5*rz(w,h,420,160,4) # veta casi recta, que rodea dos nudos
    nu=[(2920,260,95),(980,905,60)]; K=np.zeros((h,w),f32); y2=yy+dy
    for x,y,s in nu: e=np.exp(-(((xx-x)/(s*3.0))**2+((yy-y)/(s*1.25))**2)); y2=y2+(yy-y)*-.62*e; K=np.maximum(K,np.exp(-(((xx-x)/(s*.72))**2+((yy-y)/(s*.50))**2)**1.6))
    l=lambda a,n,s,b=0: cv2.remap(cv2.resize(cv2.GaussianBlur(np.random.default_rng(s).normal(0,1,(n,24)).astype(f32),(0,0),a),(w,h+200),interpolation=cv2.INTER_CUBIC),xx,y2+100,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    n_=lambda a:a/a.std(); an=n_(l(1.2,60,11)); me=n_(l(.8,220,12)); fi=n_(l(.6,900,13)); po=rz(w,h,34,2.2,15); v=.42*an+.34*me+.30*fi+.16*po
    k=np.clip(.52+.19*v,0,1)[...,None]; co=np.array([.115,.095,.078],f32)*(1-k)+np.array([.50,.455,.395],f32)*k; man=fr(w,h,900,41)[...,None]; co*=1+.10*man; co=co*(1-.10*sm(.4,1.6,fr(w,h,600,43)))[...,None]*(np.array([1,.97,.92],f32)*.5+.5)
    gr=np.zeros((h,w),f32) # grietas a lo largo de la fibra
    for i in range(17): x0=r.uniform(-200,w); L=r.uniform(260,1500); y0=r.uniform(30,h-30); xs=np.linspace(x0,x0+L,60); ys=y0+np.cumsum(r.normal(0,.7,60)); g=np.zeros((h,w),np.uint8); an_=r.uniform(1,4.5); [cv2.line(g,(int(xs[q]),int(ys[q])),(int(xs[q+1]),int(ys[q+1])),255,max(1,int(an_*np.sin(np.pi*(q+.5)/59))),cv2.LINE_AA) for q in range(59)]; gr=np.maximum(gr,g/255.)
    gr=gr.astype(f32); co*=(1-.86*gr)[...,None]; co=co*(1-.62*K)[...,None]+K[...,None]*np.array([.060,.036,.022],f32)*(1+.2*rz(w,h,8,8,51))[...,None]
    co*=1.45; cv2.imwrite(T+'tabla.jpg',(np.clip(co,0,1)[...,::-1]*255).astype('u1'),[1,95]); np.save(T+'tabla_h.npy',(v*.8-3*gr).astype(f32))
    L=[('Minerva',262,(210,330),4),('4 men 1 officer',158,(1720,300),3),('Leith',205,(230,660),4),('May 10th 1864',172,(1500,650),3),('March 25th 1865',172,(1500,960),3)]
    for i,(t,s,xy,g) in enumerate(L): q=mano(t,w,h,s,xy,'homemade-apple',g,20+i*9,r.uniform(-1.2,1.2)); q=cv2.GaussianBlur(q,(0,0),1.6); pr=np.clip(.88+.18*fr(w,h,170,81+i),.62,1.05); q=q*np.clip(.62+.30*v+.22*rz(w,h,5,2.5,91+i),0,1)*pr; q=np.clip(q+.13*cv2.GaussianBlur(q,(0,0),13),0,1); cv2.imwrite(T+f'carbon{i}.png',(q*255).astype('u1')) # el carbón solo agarra en las crestas de la madera
def cerillas(): # etiqueta de caja de cerillas corriente, sin marca: orla, letra de imprenta y roces
    w,h=1500,920; b=np.full((h,w,3),(.42,.345,.215),f32)*(1+.05*fr(w,h,300,3)+.03*rz(w,h,3,3,5))[...,None]; im=Image.new('L',(w,h)); d=ImageDraw.Draw(im); F=lambda n,s:ImageFont.truetype('/tmp/out/f/'+n+'.ttf',s)
    d.rectangle((60,60,w-60,h-60),outline=255,width=12); d.rectangle((86,86,w-86,h-86),outline=255,width=4)
    for i in range(30): x=130+i*(w-260)/29; [d.ellipse((x-9,y-9,x+9,y+9),outline=255,width=4) for y in (122,h-122)]
    for i in range(1,16): y=122+i*(h-244)/16; [d.ellipse((x-9,y-9,x+9,y+9),outline=255,width=4) for x in (130,w-130)]
    d.text((w/2,265),'PATENT',255,F('NewsreaderDisplay-Medium',86),'mm'); d.text((w/2,430),'LUCIFER',255,F('NewsreaderDisplay-Medium',210),'mm'); d.text((w/2,625),'MATCHES',255,F('NewsreaderDisplay-Medium',150),'mm'); d.line((470,735,w-470,735),255,5); d.ellipse((w/2-14,721,w/2+14,749),fill=255)
    q=np.asarray(im,f32)/255; q=cv2.GaussianBlur(q,(0,0),1.2)*np.clip(.80+.22*rz(w,h,4,4,8)+.12*fr(w,h,150,9),0,1); x=b*(1-q[...,None]*.86)+q[...,None]*.86*np.array([.085,.035,.030],f32)
    yy,xx=np.mgrid[0:h,0:w].astype(f32); e=np.minimum(np.minimum(xx,w-xx),np.minimum(yy,h-yy)); g=sm(75,0,e+38*fr(w,h,120,31)); g=np.maximum(g,sm(1.5,2.3,fr(w,h,260,33))*.85); car=np.array([.29,.225,.155],f32)*(1+.10*fr(w,h,30,35))[...,None]; x=x*(1-g[...,None])+car*g[...,None]; x*=(1-.22*sm(.2,1.8,fr(w,h,500,37)))[...,None]
    cv2.imwrite(T+'cerillas.jpg',(np.clip(x,0,1)[...,::-1]*255).astype('u1'),[1,95])
if __name__=='__main__': pizarra(); tabla(); cerillas()
