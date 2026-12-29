import cv2,numpy as np,os
from PIL import Image,ImageDraw,ImageFont
O='/tmp/m/tex/'; os.makedirs(O,exist_ok=True); r=np.random.default_rng(2)
def nub(h,w,s,a,sem=0): q=np.random.default_rng(sem).normal(0,1,(int(h/s)+3,int(w/s)+3)).astype(np.float32); q=cv2.resize(cv2.GaussianBlur(q,(0,0),1),(w,h),interpolation=cv2.INTER_CUBIC); return q/q.std()*a
def vejez(g,col=(.80,.70,.52),sem=1,man=.10,borde=.35): # g: 0 tinta..1 papel
    h,w=g.shape; y,x=np.mgrid[0:h,0:w].astype(np.float32); e=np.minimum(np.minimum(x,w-x),np.minimum(y,h-y))/w; b=1-borde*np.exp(-e/.018)-borde*.45*np.exp(-e/.09); f=np.clip(1+nub(h,w,w/6,man,sem)+nub(h,w,w/40,man*.5,sem+1)+nub(h,w,3,.018,sem+2),.4,1.12)*b
    p=np.array(col)[None,None]*f[...,None]; p[...,2]*=np.clip(1-.25*(1-f),0,1); return np.clip(p*(.06+.94*g[...,None]),0,1).astype(np.float32)
def graba(n,a,lin=True): cv2.imwrite(O+n,(np.clip(a,0,1)[...,::-1]*255).astype(np.uint8),[1,95])
t=cv2.resize(np.load('/tmp/m/mapa_tinta.npy'),(4320,3398),interpolation=cv2.INTER_AREA).astype(np.float32)/255; graba('mapa.jpg',vejez(1-t*.93,(.78,.69,.52)))
def pag(f,n,sem,w=1700):
    a=cv2.imread(f,0); a=cv2.resize(a,(w,int(a.shape[0]*w/a.shape[1])),interpolation=cv2.INTER_AREA).astype(np.float32); fo=cv2.GaussianBlur(cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((31,31))),(0,0),20); g=np.clip((a/np.maximum(fo,60)-.45)/.5,0,1); graba(n,vejez(g,(.76,.67,.50),sem))
for k in (7,43,73,89,110,130,133,144,145,187,190): pag('/tmp/m/lib/%03d.jpg'%k,'pag%03d.jpg'%k,k)
for k in (4,5,13,17,20,25,29,38,41,42,44,45): pag('/tmp/m/gr/%03d.jpg'%k,'gra%03d.jpg'%k,k)
a=cv2.cvtColor(cv2.imread('/tmp/m/lib/006.jpg'),cv2.COLOR_BGR2GRAY).astype(np.float32)/255; graba('musgrave.jpg',vejez(np.clip((a-.1)/.75,0,1),(.80,.70,.55),9))
# rosa de los vientos
S=1200; im=Image.new('L',(S,S),255); d=ImageDraw.Draw(im); c=S/2
import math
F=lambda n,t:ImageFont.truetype('/tmp/out/f/'+n,t)
for i in range(360):
    a_=math.radians(i); r1=.965*c; r0=(.90 if i%10==0 else .925 if i%5==0 else .94)*c; d.line([(c+r0*math.sin(a_),c-r0*math.cos(a_)),(c+r1*math.sin(a_),c-r1*math.cos(a_))],0,5 if i%10==0 else 2)
for q in (.97,.88,.70): d.ellipse([c-q*c,c-q*c,c+q*c,c+q*c],outline=0,width=4)
for k,(L,an,s) in enumerate(((.62,.10,45),(.66,.085,22.5),(.84,.13,0))):
    for i in range(4 if k!=1 else 8):
        a_=math.radians(i*90+s if k!=1 else i*45+22.5); p=lambda R,A:(c+R*c*math.sin(A),c-R*c*math.cos(A)); w=math.radians(45 if k!=1 else 22.5); d.polygon([p(L*(1 if k!=1 else .7),a_),p(an,a_+w),p(0,0)],fill=20); d.polygon([p(L*(1 if k!=1 else .7),a_),p(an,a_-w),p(0,0)],fill=235,outline=0)
for i,q in enumerate(('N','E','S','O')): a_=math.radians(i*90); t_=Image.new('L',(160,160),255); ImageDraw.Draw(t_).text((80,80),q,0,F('NewsreaderDisplay-Medium.ttf',110),'mm'); x,y=c+.79*c*math.sin(a_),c-.79*c*math.cos(a_); im.paste(t_,(int(x-80),int(y-80)),Image.fromarray(255-np.asarray(t_)))
g=np.asarray(im,np.float32)/255; graba('rosa.png',vejez(cv2.GaussianBlur(g,(0,0),1),(.80,.72,.56),5,.08,0))
# carta náutica propia de fondo no: se usa el pliego real del mapa. Hoja manuscrita en blanco para notas
graba('hoja.jpg',vejez(np.ones((1500,1100),np.float32),(.77,.68,.51),21))
