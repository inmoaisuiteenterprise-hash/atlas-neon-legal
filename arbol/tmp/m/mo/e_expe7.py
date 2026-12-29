# expediente sobre el escritorio común: VAR ini (se abre), fin (cerrado y sellado), sig (el siguiente, entreabierto)
from kit import *; from kit import _nodo; import mesa3d; mesa3d.T='/tmp/m/dun/'; limpia(); q=os.environ['VAR']; r=random.Random(4)
ME=madera('mesa',(.016,.007,.004),(.075,.032,.015),.55,(.22,.5),(1.,9.,1.)); caja(16,11,.4,ME,(0,1.2,-.2),b=.05)
def textu(n,img,rug=.82): m=mat(n,rug=rug,img='/tmp/m/dun/'+img,esp=.25); return rugoso(m,40,.20,8,dist=.006)
KR=noisemat('kr',((.24,.145,.07),(.40,.26,.13),(.52,.36,.20)),(.3,.5,.72),3.,(.75,.95),.3,.006); PG=noisemat('pg',((.38,.33,.24),(.62,.55,.42),(.78,.71,.57)),(.3,.5,.72),2.,(.85,1.),.2,.003)
def carpeta(x,y,g,tex,ang,paginas=9,fotos=(),W_=3.0,H_=2.12,z0=0.,luzd=None):
    e=bpy.data.objects.new('c',None); bpy.context.collection.objects.link(e); O=[]; O.append(caja(W_,H_,.022,KR,(0,0,.012),b=.008)); O.append(caja(.02,H_,.14,KR,(-W_/2,0,.07),b=.008)); rr=random.Random(int(x*10)+3)
    for i in range(paginas): O.append(caja(W_-.16-rr.uniform(0,.06),H_-.12-rr.uniform(0,.06),.006,PG if i%3 else KR,(.02+rr.uniform(-.03,.03),rr.uniform(-.02,.02),.030+.0085*i),(0,0,rr.uniform(-.7,.7)),b=.002))
    zt=.030+.0085*paginas
    for i,(im,fx,fy,fg,an) in enumerate(fotos): o=papel(im,an,(fx,fy,zt+.004+.009*i),fg,.003,.008,i+3,50); O.append(o)
    a=math.radians(ang); n=36; v=[];uv=[];f=[] # tapa: gira por el lomo y se comba un poco
    for j in range(2):
        for i in range(n+1): u=i/n; b=a*(.72+.28*u) if ang>3 else a; 
    X=[0.];Z=[0.]
    for i in range(n): u=(i+.5)/n; b=a*(1.10-.20*u) if ang>1 else a; X.append(X[-1]+W_/n*math.cos(b)); Z.append(Z[-1]+W_/n*math.sin(b))
    for j in range(2):
        for i in range(n+1): v.append((-W_/2+X[i],(j-.5)*H_,.150+Z[i])); uv.append((i/n,j))
    for i in range(n): f.append((i,i+1,n+2+i,n+1+i))
    t=pon(malla('tapa',v,f,uv),textu('t'+tex,tex)); O.append(t); s=t.modifiers.new('s','SOLIDIFY'); s.thickness=.02; s.offset=-1; s.material_offset=1; t.data.materials.append(KR); 
    for o in O: o.parent=e
    if luzd: l=punto((.3,0,.13),luzd,(1.,.62,.30),.25); l.parent=e; LU.append(l)
    e.location=(x,y,z0); e.rotation_euler=(0,0,math.radians(g)); return e
LU=[]
lam=[foco((1.9,2.0,3.8),(0,-.1,0),205,(1.,.74,.44),.30)]; frio=[foco((3.6,3.2,4.2),(0,0,0),95,(.50,.68,1.),1.8)]
if q=='ini':
    K=int(os.environ.get('K','0')); A=[0]+[178*(lambda u:u*u*(3-2*u))(i/22) for i in range(1,23)]; carpeta(0,0,-3,'tapa07v.png',A[K],9,() if K==0 else (('ph_v1.png',-.72,.36,7,1.30),('ph_v2.png',.78,.44,-8,1.20),('ph_v3.png',.05,-.10,-2,2.35)))
    carpeta(-3.9,1.6,14,'tapa04.png',0); br=brujula((2.35,-.55,0),.36,20,True)
    camara((.10,-3.05,2.75),(.0,.02,.10),44,f=11,foco=(0,-.2,.1)); s=bpy.context.scene
    if K==0: dispara('exp00',dict(lam=lam,frio=frio))
    else: dispara('exp%02d'%K,dict(lam=lam+frio),2560,1440,60)
if q in('fin','fins'):
    carpeta(-.75,-.1,-3,'tapa07s.png' if q=='fins' else 'tapa07v.png',0); carpeta(2.75,.75,9,'tapa04.png',0); brujula((-2.9,1.25,0),.36,20,True); camara((-.55,-3.35,2.9),(-.35,.10,.05),44,f=11,foco=(-.6,-.2,.1)); dispara(q,dict(lam=lam,frio=frio))
if q=='sig':
    carpeta(0,.0,5,'tapa07.png',float(os.environ.get('ANG','13')),luzd=9.); brujula((-2.5,1.0,0),.36,20,True); camara((.9,-4.3,1.75),(.15,.0,.22),44,f=11,foco=(.2,-.4,.2)); dispara('sig'+os.environ.get('SUF',''),dict(lam=lam,frio=frio,dentro=LU))
if q=='cajon': # el cajón del archivo: 01 a 05 de canto y el hueco del 06
    N2=madera('nog',(.020,.009,.005),(.09,.04,.02),.6,(.3,.6),(1.,9.,1.)); LA=laton(); dz=float(os.environ.get('DZ','0'))
    caja(4.6,.12,1.7,N2,(0,-2.3,.0),b=.03); caja(.12,4.6,1.5,N2,(-1.95,0,0),b=.02); caja(.12,4.6,1.5,N2,(1.95,0,0),b=.02); caja(4.,4.6,.08,N2,(0,0,-.75),b=.01); caja(6,.3,2.4,N2,(0,2.6,.5),b=.03)
    from PIL import Image,ImageDraw,ImageFont
    for i in range(7):
        im=Image.new('RGB',(1500,240),(222,208,176)); d=ImageDraw.Draw(im); t=('01  ANDRÉE','02  ZODÍACO','03  DIÁTLOV','04  SIN RESPUESTA','05  HUMO VISTO','06  DUNDONALD','07  VOYNICH')[i]; d.text((750,120),t,(34,28,25),ImageFont.truetype('/tmp/out/f/KodeMono-SemiBold.ttf',130),anchor='mm'); d.rectangle((10,10,1490,230),outline=(150,42,34),width=6); im.save('/tmp/m/dun/lom%d.png'%i)
        y=1.75-.46*i; z=dz if i==6 else 0; ro=(8+r.uniform(-2,2),0,r.uniform(-.8,.8)); e=bpy.data.objects.new('f',None); bpy.context.collection.objects.link(e); O=[caja(3.3,.018,1.42,KR,(0,-.045,0),b=.006),caja(3.3,.018,1.36,KR,(0,.055,-.02),b=.006)]+[caja(3.2,.006,1.30,PG,(r.uniform(-.02,.02),-.03+.011*k,-.03+r.uniform(-.02,.02)),b=.002) for k in range(7)]
        o=malla('lom',[(-.95,-.0555,.36),(.95,-.0555,.36),(.95,-.0555,.66),(-.95,-.0555,.66)],[(0,1,2,3)],[(0,0),(1,0),(1,1),(0,1)]); pon(o,textu('lo%d'%i,'lom%d.png'%i),suave=False); O.append(o)
        for o in O: o.parent=e
        e.location=(0,y,z); e.rotation_euler=[math.radians(k) for k in ro]
    camara((.35,-4.6,2.75),(.05,.1,.25),44); lam=[foco((-2.6,-2.6,3.6),(0,0,.3),190,(1.,.74,.44),.3)]; dispara('caj'+os.environ.get('SUF',''),dict(lam=lam,frio=frio))
