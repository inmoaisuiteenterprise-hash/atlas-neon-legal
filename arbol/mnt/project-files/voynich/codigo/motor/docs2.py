"""docs2.py: más papeles de recreación, el latín cifrado y descifrado, las tres columnas y el mando a tinta"""
from docs import *; import docs,random,re,math
HA='homemade-apple'; ME='meddon'; SE='special-elite'; IF='im-fell-english'; NW='NewsreaderDisplay-Medium'
escribe=docs.escribe
def todo():
    w,h=2000,2700
    escribe('carta1639',w,h,[('Muy reverendo padre:',240,260,HA,92),('hace año y medio le envié',220,560,HA,96),('unas líneas copiadas de un',220,770,HA,96),('libro que nadie entiende.',220,980,HA,96),('Creo que trata de medicina.',220,1190,HA,96),('Le ruego que me dé',220,1400,HA,96),('una sola pista.',220,1610,HA,96),('Praga, 27 de abril de 1639',560,2100,HA,86)],4)
    escribe('kircher1639',w,h,[('Roma, 12 de marzo de 1639',560,280,'dawning-of-a-new-day',130),('De esos signos',300,900,'dawning-of-a-new-day',190),('todavía no he podido',300,1220,'dawning-of-a-new-day',190),('entender nada.',300,1540,'dawning-of-a-new-day',190)],5)
    escribe('marci1665',w,h,[('Reverendo padre:',240,300,HA,96),('le envío el libro entero.',220,640,HA,96),('Esfinges como esta',220,980,HA,124),('no obedecen a nadie más',220,1230,HA,104),('que a su maestro.',220,1460,HA,104),('Marci',1250,1950,HA,130),('Praga, 19 de agosto de 1665',420,2230,HA,84)],2)
    escribe('ethel',1900,1300,[('Abrir cuando',330,330,'dawning-of-a-new-day',230),('yo haya muerto.',330,680,'dawning-of-a-new-day',230)],7,tinta=(24,26,52))
    escribe('friedman',2000,1500,[('EL MANUSCRITO VOYNICH FUE UN INTENTO',170,420,SE,74),('TEMPRANO DE CONSTRUIR UNA LENGUA',170,600,SE,74),('ARTIFICIAL O UNIVERSAL.',170,780,SE,74),('W. F. FRIEDMAN',1130,1120,SE,70)],8,tinta=(30,27,30))
    r=random.Random(5); s='ELMANUSCRITOVOYNICHFUEUNINTENTOTEMPRANODECONSTRUIRUNALENGUAARTIFICIALOUNIVERSAL'; l=list(s); r.shuffle(l); l=''.join(l); G=[l[i:i+6] for i in range(0,len(l),6)]
    escribe('anagrama',2000,1500,[(' '.join(G[k:k+4]),200,360+190*(k//4),SE,92) for k in range(0,len(G),4)],8,tinta=(30,27,30))
    escribe('nsa',2000,2700,[('1978',860,420,SE,150),('EL MANUSCRITO',420,850,SE,150),('VOYNICH',650,1050,SE,150),('UN ENIGMA ELEGANTE',330,1420,SE,118),('Agencia de Seguridad Nacional',330,2180,SE,76),('Estados Unidos',700,2300,SE,76)],10,tinta=(32,30,34))
    for i,(a,b,c) in enumerate((('1921','EL LIBRO SECRETO','DE BACON, LEÍDO'),('2017','ERA UN MANUAL','PARA MUJERES'),('2018','UNA MÁQUINA','ENCUENTRA HEBREO'),('2019','LO ESCRIBIERON','UNAS MONJAS'),('2026','POR FIN','SE HA LEÍDO'))): titular('tit%d'%i,a,b,c,i)
    escribe('puerta',2000,1500,[('la puerta',560,170,HA,150),('la puerta',560,440,HA,150),('la huerta',560,710,HA,150),('la puerta',560,980,HA,150)],2)
    latin(); columnas(); mando(); escribe('hueco',2000,1400,[('Nadie ha p dido',230,330,HA,170),('leer este lib o',230,700,HA,170)],4)
def titular(nom,a,b,c,sem): # recreación tipográfica, sin nombre de periódico
    w,h=1700,1250; im=base(w,h,sem+3,(.96,.93,.86)); q=Image.fromarray(im); d=ImageDraw.Draw(q); t=(26,22,20); F=fu(NW,176); 
    def cen(s,y,f): d.text(((w-f.getlength(s))/2,y),s,t,f)
    f0=fu('ibmplexmono_IBMPlexMono-Medium',58); cen(a,70,f0); d.rectangle((90,165,w-90,171),t); d.rectangle((90,181,w-90,184),t)
    for s,y in((b,215),(c,400)):
        k=176
        while fu(NW,k).getlength(s)>w-200: k-=4
        cen(s,y,fu(NW,k))
    d.rectangle((90,640,w-90,643),t); r=random.Random(sem)
    for col in range(4):
        for l in range(21): x=95+col*385; y=680+l*24; L=355 if l%7!=6 else r.randint(120,300); k=x; 
        for l in range(21):
            x=95+col*385; y=680+l*25; L=355 if l%7!=6 else r.randint(120,300); k=x
            while k<x+L-20: z=min(r.randint(16,64),x+L-k); d.rectangle((k,y,k+z,y+10),(88,80,72)); k+=z+9
    cv2.imwrite(TX+nom+'.png',cv2.GaussianBlur(np.asarray(q),(0,0),.8)[...,::-1])
def latin(): # Kircher, Mundus subterraneus, 1665 (el libro de la prueba)
    T=['Ex dictis hucusque patet,','nihil esse in hoc universo','adeo immobile, quod non,','etsi nobis insensibilem,','motum producat. Videtur','autem natura hoc ipsum','homini invidisse.']; r=random.Random(9); A='abcdefghilmnopqrstuxy'; B=list(A); r.shuffle(B); M=dict(zip(A,B)); w,h=2200,1700; F=fu(IF,128); C={}; im=base(w,h,4,(.98,.95,.88)); cv2.imwrite(TX+'latin.png',im[...,::-1]); I=[np.zeros((h,w),np.uint8) for _ in(0,1)]; D=np.zeros((h,w),np.uint8)
    P=[Image.fromarray(i) for i in I]; d=[ImageDraw.Draw(p) for p in P]; n=0
    for j,l in enumerate(T):
        x=190
        for c in l:
            ww=F.getlength(c)+6; m=M.get(c.lower(),c); m=m.upper() if c.isupper() else m; d[0].text((x+(ww-F.getlength(m))/2,140+j*200),m,255,F); d[1].text((x,140+j*200),c,255,F); n+=1; D[120+j*200:320+j*200,int(x):int(x+ww)]=r.randint(1,250); x+=ww
    cv2.imwrite(TX+'latA_i.png',np.asarray(P[0])); cv2.imwrite(TX+'latB_i.png',np.asarray(P[1])); cv2.imwrite(TX+'lat_d.png',D)
def columnas(): # tres columnas de letras: alfabeto, signos del libro, alfabeto (ordenación nuestra)
    sys.path.insert(0,'/mnt/project-files/voynich/codigo/motor'); from voy import pag; p=pag('194'); C=[c for c in json.load(open(TX+'pal_194.json')) if .010<c[2]-c[0]<.050]; k=np.clip(p.ink.astype('f4')/255*2.6,0,1); w,h=900,2600; o=np.zeros((h,w),'f4'); r=np.random.default_rng(3); ab='abcdefghilmnopqrstvxyz'
    for i in range(19):
        y=60+i*132
        for x,c in((110,ab[i%22]),(660,ab[(i*7+4)%22])):
            q=Image.new('L',(w,h),0); ImageDraw.Draw(q).text((x+r.normal(0,8),y),c,255,fu(ME,92)); o=np.maximum(o,np.asarray(q)/255.)
        g=k[tuple(slice(int(a*p.w)-3,int(b*p.w)+3) for a,b in((C[i][1],C[i][3]),(C[i][0],C[i][2])))]; s=min(190/g.shape[1],104/g.shape[0]); g=cv2.resize(g,None,fx=s,fy=s,interpolation=1); Y,X=y+24,450-int(g.shape[1]*s/2) if 0 else 360; o[Y:Y+g.shape[0],X:X+g.shape[1]]=np.maximum(o[Y:Y+g.shape[0],X:X+g.shape[1]],g)
    cv2.imwrite(TX+'columnas_i.png',(np.clip(o,0,1)*255).astype(np.uint8))
def mando(): # un mando de la tele dibujado a pluma
    w,h=700,1500; r=np.random.default_rng(6); im=np.zeros((h*2,w*2),np.uint8)
    def tr(P,g=9,c=True):
        P=np.array(P,float); Q=[]; n=len(P)
        for i in range(n if c else n-1):
            a,b=P[i],P[(i+1)%n]; m=max(2,int(np.hypot(*(b-a))/12)); Q+=[a+(b-a)*k/m for k in range(m)]
        Q=np.array(Q+[P[0] if c else P[-1]]); e=np.cumsum(r.normal(0,.55,Q.shape),0); e-=np.linspace(0,1,len(e))[:,None]*e[-1]; Q=((Q+e)*2).astype(int)
        for i in range(len(Q)-1): cv2.line(im,Q[i],Q[i+1],255,int(g*(1.5+.7*math.sin(i*.13))),cv2.LINE_AA)
    def el(x,y,a,b,g=9): tr([(x+a*math.cos(t),y+b*math.sin(t)) for t in np.linspace(0,6.283,40)[:-1]],g)
    tr([(150,90),(190,55),(510,55),(550,90),(565,1330),(520,1400),(180,1400),(135,1330)],11); el(350,520,165,165); el(350,520,62,62,8); el(350,190,34,34,7)
    tr([(350,378),(312,432),(388,432)],8); tr([(350,662),(318,620),(382,620)],5); tr([(208,520),(250,488),(250,552)],5); tr([(492,520),(450,488),(450,552)],5)
    for y in (830,960,1090): [el(x,y,34,30,6) for x in (235,350,465)]
    for k in range(17): tr([(575+k*.1,200+k*66),(600+4*math.sin(k),235+k*66)],4,False)
    cv2.imwrite(TX+'mando_i.png',cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA))
if __name__=='__main__': todo()
