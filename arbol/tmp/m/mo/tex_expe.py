from papeles import *
import os
def kraft(w,h,sem): return hoja(w,h,sem,(176,136,88))
def tapa(n,l1,l2,l3,sem,sello=None):
    w,h=2400,1700; im=kraft(w,h,sem); et=hoja(1300,640,sem+20,(226,214,186)); c,d=texto(1300,640,[(650,120,l1,'KodeMono-SemiBold',78,'mm'),(650,330 if l2!='?' else 380,l2,'NewsreaderDisplay-Medium',330 if l2=='?' else 168 if len(l2)<12 else 130,'mm'),(650,525,l3,'KodeMono-Medium',92,'mm')]); et=tinta(et,c,(32,27,25)); e=np.asarray(et).copy(); e=Image.fromarray(e); dd=ImageDraw.Draw(e); dd.rectangle((24,24,1276,616),outline=(150,42,34),width=7); dd.rectangle((40,40,1260,600),outline=(150,42,34),width=2)
    a=np.asarray(im,'f4').copy(); s=np.zeros(a.shape[:2],'f4'); s[330:990,560:1880]=1; a*=1-.35*cv2.GaussianBlur(s,(0,0),14)[...,None]; im=Image.fromarray(a.astype('u1')); im.paste(e,(550,310))
    if sello:
        c=Image.new('L',(1100,330),0); d=ImageDraw.Draw(c); d.rounded_rectangle((14,14,1086,316),26,outline=255,width=16); d.text((550,165),sello,255,fu('KodeMono-Bold',150),anchor='mm'); c=c.rotate(7,expand=True,resample=3); q=Image.new('L',(w,h),0); q.paste(c,(1010,1120)); r=np.random.default_rng(4); nn=cv2.resize(r.normal(0,1,(h//5,w//5)).astype('f4'),(w,h)); m=np.asarray(q,'f4')*np.clip(.80+.30*nn,.1,1); im=tinta(im,Image.fromarray(m.astype('u1')),(150,32,26),.86)
    im.save(f'/tmp/m/dun/{n}.png')
def foto(src,n,w=1500,h=1080,box=None):
    a=Image.open(src).convert('RGB')
    if box: W,H=a.size; a=a.crop((int(box[0]*W),int(box[1]*H),int(box[2]*W),int(box[3]*H)))
    k=max((w-100)/a.size[0],(h-100)/a.size[1]); a=a.resize((int(a.size[0]*k),int(a.size[1]*k)),3); x,y=(a.size[0]-w+100)//2,(a.size[1]-h+100)//2; a=a.crop((x,y,x+w-100,y+h-100)); g=np.asarray(a.convert('L'),'f4')/255; b=np.stack([g*1.0,g*.93,g*.80],-1)*245; f=np.full((h,w,3),(232,226,212),'f4'); f[50:h-50,50:w-50]=b; Image.fromarray(np.clip(f,0,255).astype('u1')).save(f'/tmp/m/dun/{n}.png')
tapa('tapa06','EXPEDIENTE Nº 06','DUNDONALD','1907',41); tapa('tapa06s','EXPEDIENTE Nº 06','DUNDONALD','1907',41,'CERRADO'); tapa('tapa07','EXPEDIENTE Nº 07','?','',43)
O='/tmp/m/dun/fo/'; foto(O+'bote.jpg','ph_bote',box=(.12,.32,1,1)); foto(O+'super.jpg','ph_grupo',box=(.10,.18,.90,1)); foto(O+'chozas.jpg','ph_chozas',box=(0,.25,1,1)); kraft(1200,850,77).save('/tmp/m/dun/kraft.png')
if os.path.exists('/tmp/m/dun/sp/dundo.npy'):
    x=np.load('/tmp/m/dun/sp/dundo.npy').astype('f4')
