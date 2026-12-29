# papeles y etiquetas que se ven en las escenas (todos dibujados aquí; el aviso, el telegrama y el certificado son recreaciones con texto documentado)
from PIL import Image,ImageDraw,ImageFont,ImageFilter; import numpy as np,cv2,os,sys, math
F='/tmp/out/f/'; L=os.listdir(F); fu=lambda n,s:ImageFont.truetype(F+[x for x in L if n in x][0],s)
def hoja(w,h,sem=1,base=(214,200,170)):
    r=np.random.default_rng(sem); a=np.zeros((h,w),'f4')
    for s,g in ((400,9),(120,5),(30,3),(3,3)): n=r.normal(0,1,(h//max(1,s//3)+2,w//max(1,s//3)+2)).astype('f4'); a+=g*cv2.resize(cv2.GaussianBlur(n,(0,0),1),(w,h),interpolation=cv2.INTER_CUBIC)
    y,x=np.mgrid[0:h,0:w]; b=np.minimum(np.minimum(x,w-x),np.minimum(y,h-y)); a-=26*np.exp(-b/60.); im=np.clip(np.array(base,'f4')+a[...,None]*np.array([1,1.05,1.25]),0,255).astype('u1'); return Image.fromarray(im)
def tinta(im,capa,col=(28,24,22),op=.9,sem=3): # la tinta entra desigual en el papel
    m=np.asarray(capa,'f4')/255; r=np.random.default_rng(sem); n=cv2.resize(r.normal(0,1,(m.shape[0]//4+1,m.shape[1]//4+1)).astype('f4'),(m.shape[1],m.shape[0])); m=cv2.GaussianBlur(m,(0,0),.8)*np.clip(op+.10*n,0,1); a=np.asarray(im,'f4'); return Image.fromarray((a*(1-m[...,None])+np.array(col,'f4')*m[...,None]).astype('u1'))
def texto(w,h,ls): # ls: (x,y,txt,fuente,tam,ancla)
    c=Image.new('L',(w,h),0); d=ImageDraw.Draw(c)
    for x,y,t,f,s,an in ls: d.text((x,y),t,255,fu(f,s),anchor=an)
    return c,d
if __name__=='__main__':
    print(L)
    w,h=1200,1500; im=hoja(w,h,5); c,d=texto(w,h,[(600,230,'1 DE FEBRERO','Newsreader',118,'mm'),(600,330,'DE 1907','Newsreader',74,'mm'),(120,560,'Todo en orden.','Italic',112,'lm'),(120,800,'Ninguna señal','Italic',112,'lm'),(120,930,'de vida humana,','Italic',112,'lm'),(120,1060,'ni de naufragio.','Italic',112,'lm')]); d.line((420,400,780,400),200,4); tinta(im,c,(34,28,40)).save('/tmp/m/dun/aviso.png')
    w,h=1050,620; im=Image.fromarray(np.full((h,w,3),(118,34,22),'u1')); c,d=texto(w,h,[(525,150,'CERILLAS','Newsreader',150,'mm'),(525,500,'DE SEGURIDAD','Newsreader',84,'mm')]); d.rectangle((26,26,w-26,h-26),outline=220,width=8); d.rectangle((44,44,w-44,h-44),outline=200,width=3); d.ellipse((425,235,625,435),outline=230,width=9); d.polygon([(525,262),(575,355),(560,405),(525,420),(490,405),(475,355)],230); im=tinta(im,c,(226,196,128),.92); im.save('/tmp/m/dun/tapa_cerillas.png')
    w,h=1700,1060; im=hoja(w,h,8,(219,197,150)); c,d=texto(w,h,[(850,120,'TELEGRAMA','Newsreader',104,'mm'),(150,560,'RESCATADO','Kode',150,'lm'),(150,790,'CHARLIE','Kode',150,'lm'),(150,330,'NUEVA ZELANDA · LONDRES','Kode',50,'lm')]); [d.line((110,y,w-110,y),170,3) for y in (210,410,940)]; tinta(im,c).save('/tmp/m/dun/telegrama.png')
    w,h=1500,2000; im=hoja(w,h,9,(222,212,190)); c,d=texto(w,h,[(750,190,'CERTIFICADO','Newsreader',120,'mm'),(750,310,'DE DEFUNCIÓN','Newsreader',120,'mm')]+[(150,560+190*i,t,'IBMPlexSans',50,'lm') for i,t in enumerate(('Nombre','Edad','Oficio','Barco','Fecha','Lugar'))]+[(470,1130,'Dundonald','Italic',110,'lm')]); [d.line((440,590+190*i,1350,590+190*i),190,3) for i in range(6)]; d.rectangle((70,70,w-70,h-70),outline=190,width=5); tinta(im,c,(40,34,34)).save('/tmp/m/dun/certificado.png')
    def mano(n,sem,ls,titulo): # cuaderno escrito a mano: renglones que no se leen, salvo lo que se dice
        w,h=1400,1900; im=hoja(w,h,sem,(224,212,184)); c=Image.new('L',(w,h),0); d=ImageDraw.Draw(c); r=np.random.default_rng(sem)
        for i in range(17): d.line((60,250+96*i,w-60,250+96*i),46,2)
        for x,y,t,s in titulo: d.text((x,y),t,255,fu('NewsreaderDisplay-Italic',s),anchor='lm')
        for y in ls:
            x=130+r.uniform(-8,8)
            while x<w-190:
                L_=int(r.integers(3,9)); P=[]; X=x; k=0
                for j in range(L_*9): X+=2.9+r.uniform(-.3,.3); k+=1; al=(1.9 if (j//9)%4==1 and r.random()<.9 else 1); P.append((X,y-15-15*al*math.sin(k*.71)*r.uniform(.75,1.1)-.05*(X-130)*0))
                d.line(P,225,5,joint='curve'); x=X+34
        tinta(im,c,(44,40,58),.88,sem).save(f'/tmp/m/dun/{n}.png')
    import math
    mano('dia_i',31,[],[]); mano('dia_d',33,[],[(150,480,'Si el invierno',178),(150,768,'es duro, creemos',178),(150,1056,'que vamos',178),(150,1344,'a morir.',178)]); mano('lib_i',35,[],[]); mano('lib_d',36,[],[(150,620,'Hinemoa',250),(150,1100,'Dundonald',250)])
    # frase de Knudsen, página impresa; y libro de avistamientos con el hueco en blanco
    w,h=1500,1900; im=hoja(w,h,41,(222,212,188)); c,d=texto(w,h,[(150,y,t,'NewsreaderDisplay-Regular',z,'lm') for y,t,z in ((420,'«Tuvieron que ver',150),(620,'el humo de día',150),(820,'y las llamas',150),(1020,'de noche».',150))]+[(150,1290,'Knudsen',  'IBMPlexSans',74,'lm'),(150,1390,'tercer oficial','IBMPlexSans',60,'lm')]); d.line((150,1190,520,1190),210,6); tinta(im,c,(30,27,26),.9,6).save('/tmp/m/dun/cita.png')
    w,h=1900,1400; im=hoja(w,h,43,(216,204,176)); c,d=texto(w,h,[(130,150,'Barcos a la vista','Newsreader',120,'lm'),(1770,150,'1907','Kode',90,'rm')]+[(130,390+170*i,t,'NewsreaderDisplay-Italic',104,'lm') for i,t in enumerate(('Junio','Julio','Agosto','Septiembre','Octubre'))]); [d.line((100,300+170*i,w-100,300+170*i),190,4) for i in range(6)]; d.line((760,300,760,1150),190,4)
    tinta(im,c,(40,34,40),.88,7).save('/tmp/m/dun/registro.png')
