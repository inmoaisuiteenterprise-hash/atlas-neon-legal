# pizarra, tabla con carbón, cartas y noticias en papel (sin inventar citas: solo documentos reales o rótulos de reconstrucción)
import numpy as np,cv2,random
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import sys; sys.path.insert(0,'/tmp/m/mo'); from capa import ruido,sm
F='/tmp/out/f/'; T='/tmp/m/tex/'; R=np.random.default_rng(2)
def tiza(txt,w,h,tam,xy,ang=0,sem=0,gros=1.,font=cv2.FONT_HERSHEY_SCRIPT_SIMPLEX): # trazo único a mano: pulso irregular y presión variable
    txt=txt.replace('0','O'); r=random.Random(sem); e=tam/22.; g=np.zeros((h,w),np.uint8); x,y=xy; y+=tam
    for c in txt:
        (tw,th),_=cv2.getTextSize(c,font,e,1); cv2.putText(g,c,(int(x),int(y+r.uniform(-.06,.06)*tam)),font,e*r.uniform(.94,1.05),255,max(1,int(tam*.050*gros*r.uniform(.8,1.2))),cv2.LINE_AA); x+=tw*.93+(tam*.25 if c==' ' else 0)
    rg=np.random.default_rng(sem); q=[cv2.resize(cv2.GaussianBlur(rg.normal(0,1,(h//50,w//50)).astype(np.float32),(0,0),1.1),(w,h),interpolation=cv2.INTER_CUBIC)*tam*.09 for _ in(0,1)]; q2=[cv2.resize(rg.normal(0,1,(h//5,w//5)).astype(np.float32),(w,h))*tam*.006 for _ in(0,1)]
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32); return cv2.remap(g,xx+q[0]+q2[0],yy+q[1]+q2[1],cv2.INTER_LINEAR).astype(np.float32)/255
def mano(txt,w,h,tam,xy,fuente,sem=0,gros=0.,inc=0.): # letra de una mano real (fuentes OFL) con pulso y presión desiguales
    r=random.Random(sem); f=ImageFont.truetype(F+fuente,int(tam)); q=Image.new('L',(w,h)); d=ImageDraw.Draw(q); x,y=xy
    for p in txt.split(' '): d.text((x,y+r.uniform(-.05,.05)*tam),p,255,f,stroke_width=max(0,int(tam*gros))); x+=d.textlength(p,f)+tam*.34
    g=np.asarray(q); rg=np.random.default_rng(sem); q=[cv2.resize(cv2.GaussianBlur(rg.normal(0,1,(h//60,w//60)).astype(np.float32),(0,0),1.1),(w,h),interpolation=cv2.INTER_CUBIC)*tam*.05 for _ in(0,1)]; q2=[cv2.resize(rg.normal(0,1,(h//5,w//5)).astype(np.float32),(w,h))*tam*.0035 for _ in(0,1)]
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32); yy=yy+(xx-xy[0])*inc; return cv2.remap(g,xx+q[0]+q2[0],yy+q[1]+q2[1],cv2.INTER_LINEAR).astype(np.float32)/255
def grano(w,h,e,s): n=ruido(1024,int(e),s); return cv2.resize(np.tile(n,(h//1024+1,w//1024+1))[:h,:w],(w,h))
if __name__=='__main__':
    w,h=2200,1500; g=grano(w,h,40,3)*.6+grano(w,h,8,4)*.4; base=np.array([.085,.095,.105],np.float32)*(.93+.16*cv2.GaussianBlur(g,(0,0),9))[...,None]
    fin_=np.zeros((h,w),np.float32); r=random.Random(4) # renglones ilegibles
    for i in range(6):
        y=250+i*165; x=210; 
        while x<1900:
            l=r.uniform(20,75); p=[(int(x+l*k/6),int(y+r.uniform(-26,26))) for k in range(7)]; cv2.polylines(fin_,[np.array(p,np.int32)],False,r.uniform(.25,.8),3,cv2.LINE_AA); x+=l+r.uniform(8,60)
    ras=R.normal(0,1,(h,w)).astype(np.float32); ras=cv2.GaussianBlur(ras,(0,0),1.2); m=sm(.42,.66,grano(w,h,12,9))*sm(-.3,.4,ras*4)
    james=mano('James',w,h,600,(470,330),'LaBelleAurore.ttf',5,.002,.03); james=james*np.clip(.55+.9*sm(-.8,.2,ras*4),0,1)
    fin_=cv2.GaussianBlur(fin_,(0,0),1.)*m*.35*(1-cv2.GaussianBlur((james>.05).astype(np.float32),(0,0),20))
    polvo=cv2.GaussianBlur(sm(.35,.8,grano(w,h,5,12)),(0,0),25)[...,None]*.06
    for n,j in (('pizarra0',0),('pizarra',1)): x=base+polvo+(fin_+j*james*.80)[...,None]*np.array([.80,.82,.80]); cv2.imwrite(T+n+'.jpg',(np.clip(x,0,1)[...,::-1]*255).astype('u1'))
    cv2.imwrite(T+'pizarra_j.png',(james*255).astype('u1')); cv2.imwrite(T+'pizarra_f.png',(np.clip(fin_*2,0,1)*255).astype('u1'))
    # tabla de barril: veta a lo largo + carbón
    w,h=3600,1100; r2=np.random.default_rng(8); v=cv2.resize(cv2.GaussianBlur(r2.normal(0,1,(h,60)).astype(np.float32),(3,1),1),(w,h),interpolation=cv2.INTER_CUBIC); v2=cv2.resize(cv2.GaussianBlur(r2.normal(0,1,(h//3,40)).astype(np.float32),(0,0),1.5),(w,h),interpolation=cv2.INTER_CUBIC)
    yy=np.arange(h,dtype=np.float32)[:,None]+42*cv2.GaussianBlur(grano(w,h,2,21)-.5,(0,0),45)*2; xx=np.tile(np.arange(w,dtype=np.float32),(h,1)); ve=cv2.remap(v,xx,np.repeat(yy,w,1) if yy.shape[1]==1 else yy.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    ve=ve/ve.std(); v2=v2/v2.std(); k=np.clip(.5+.16*ve+.14*v2+.25*(grano(w,h,4,6)-.5),0,1); wood=np.array([.13,.10,.075],np.float32)*(1-k[...,None])+np.array([.52,.45,.36],np.float32)*k[...,None]; gri=sm(-1.9,-1.2,ve); wood*=(.35+.65*gri)[...,None]
    cv2.imwrite(T+'tabla.jpg',(np.clip(wood,0,1)[...,::-1]*255).astype('u1')); np.save(T+'tabla_h.npy',(ve*.5+v2*.4).astype(np.float32))
    L=[('Minerva',250,(200,70)),('4 men 1 officer',150,(1720,150)),('Leith',190,(200,480)),('May 10th 1864',170,(1250,470)),('March 25th 1865',170,(1350,790))]
    for i,(t,s,xy) in enumerate(L): q=mano(t,w,h,int(s*1.62),(xy[0],xy[1]-int(s*.12)),'Cedarville-Cursive.ttf',20+i,.010,(.02,-.015,.03,.01,-.01)[i]); q=cv2.GaussianBlur(q,(0,0),1.5)*np.clip(sm(-1.6,.3,ve)*.6+.45,0,1)*(.7+.5*grano(w,h,60,30+i)); cv2.imwrite(T+f'carbon{i}.png',(np.clip(q,0,1)*255).astype('u1'))
