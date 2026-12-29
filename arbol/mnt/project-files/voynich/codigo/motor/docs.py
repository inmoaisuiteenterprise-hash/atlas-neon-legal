"""docs.py: papeles escritos para las recreaciones, con cada palabra por separado (se pueden borrar de una en una)"""
import cv2,numpy as np,json,os,sys; from PIL import Image,ImageDraw,ImageFont
FU='/tmp/voy/fu/'; TX='/tmp/voy/tx/'
def fu(n,s): return ImageFont.truetype(FU+n+'.ttf',s)
def base(w,h,sem=1,tono=(1,1,1),osc=1.): # papel hecho con la piel en blanco del folio 116v
    a=cv2.imread('/tmp/voy/yale/205.jpg')[1500:3000,800:1900,::-1]; r=np.random.default_rng(sem); a=cv2.GaussianBlur(a,(0,0),1.); m=a.reshape(-1,3).mean(0); b=cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC).astype('f4'); 
    if sem%2: b=b[:,::-1]
    if sem%3: b=b[::-1]
    lo=cv2.GaussianBlur(b,(0,0),w/9); b=(b-lo)*.8+lo*.5+m*.5+18; n=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype('f4'),(0,0),1.3)*7; y,x=np.mgrid[0:h,0:w]; bo=np.minimum(np.minimum(x,w-x),np.minimum(y,h-y))/w; b=b*(1-.28*np.exp(-bo/.03))[...,None]+n[...,None]; return np.clip(b*np.array(tono)*osc,0,255).astype(np.uint8)
def escribe(nom,w,h,L,sem=1,tinta=(46,28,18),tono=(1,1,1),osc=1.): # L: [(texto,x,y,fuente,tam[,giro])]; guarda color, palabras y cajas
    im=base(w,h,sem,tono,osc); I=np.zeros((h,w),np.uint8); D=np.zeros((h,w),np.uint8); caj=[]; k=0; r=np.random.default_rng(sem)
    for l in L:
        t,x,y,f,s=l[:5]; F=fu(f,s); X=x; esp=F.getlength(' ')
        for p in t.split(' '):
            k+=1; q=Image.new('L',(w,h),0); dy=r.normal(0,s*.02); ImageDraw.Draw(q).text((X,y+dy),p,255,F); q=np.asarray(q); I=np.maximum(I,q); D[q>20]=k; caj.append((p,X/w,y/w,F.getlength(p)/w,s/w)); X+=F.getlength(p)+esp
    n=cv2.GaussianBlur(r.normal(0,1,(h//8+1,w//8+1)).astype('f4'),(0,0),2); n=cv2.resize(n/n.std(),(w,h)); a=(I/255.*np.clip(.86+.13*n,.45,1))[...,None]; o=im*(1-a)+np.array(tinta)*a; cv2.imwrite(TX+nom+'.png',o.astype(np.uint8)[...,::-1]); cv2.imwrite(TX+nom+'_i.png',I); cv2.imwrite(TX+nom+'_d.png',cv2.dilate(D,np.ones((9,9),np.uint8))); cv2.imwrite(TX+nom+'_l.png',im[...,::-1]); json.dump(caj,open(TX+nom+'.json','w'),ensure_ascii=False)
if __name__=='__main__':
    HA='homemade-apple'; w,h=2000,2700
    escribe('carta1665',w,h,[('Reverendo y muy estimado padre:',220,260,HA,84),('el señor Marci ha perdido',220,560,HA,96),('la memoria de casi todo,',220,770,HA,96),('pero todavía se acuerda',220,980,HA,96),('de usted. Me pide que le',220,1190,HA,96),('pregunte otra vez si ha',220,1400,HA,96),('conseguido leer el libro',220,1610,HA,96),('que él mismo le envió.',220,1820,HA,96),('Praga, 1667',1150,2200,HA,90)],2)
