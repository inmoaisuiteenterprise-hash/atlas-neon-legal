# nombres tallados en la roca mojada (VAR a: dieciséis; b: con Walter Low encima) y rayas en la madera del muelle (VAR m)
from kit import *; import cv2; from PIL import Image,ImageDraw,ImageFont; limpia(); q=os.environ.get('VAR','a')
F='/tmp/out/f/NewsreaderDisplay-Medium.ttf'
def rejilla(H_,an,al,m,nom='talla'): # mapa de alturas (metros) → malla en el plano x-z mirando a -y
    h,w=H_.shape; X,Z=np.meshgrid(np.linspace(-an/2,an/2,w),np.linspace(al/2,-al/2,h)); V_=np.stack([X,-H_,Z],-1).reshape(-1,3).astype('f4'); i=np.arange((h-1)*(w-1)).reshape(h-1,w-1); a=(np.arange(h-1)[:,None]*w+np.arange(w-1)); Q=np.stack([a,a+w,a+w+1,a+1],-1).reshape(-1,4); me=bpy.data.meshes.new(nom); me.vertices.add(len(V_)); me.vertices.foreach_set('co',V_.ravel()); me.loops.add(Q.size); me.loops.foreach_set('vertex_index',Q.ravel()); me.polygons.add(len(Q)); me.polygons.foreach_set('loop_start',np.arange(0,Q.size,4)); me.polygons.foreach_set('loop_total',np.full(len(Q),4)); me.polygons.foreach_set('use_smooth',np.ones(len(Q),bool)); me.update(calc_edges=True); o=bpy.data.objects.new(nom,me); bpy.context.collection.objects.link(o); o.data.materials.append(m); return o
def frac(h,w,s0,sem,oc=6,g=.55):
    r=np.random.default_rng(sem); a=np.zeros((h,w),'f4'); k=1.; s=s0
    for _ in range(oc): n=r.normal(0,1,(int(h/s)+3,int(w/s)+3)).astype('f4'); a+=k*cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC); k*=g; s=max(1.2,s/2)
    return a
if q in 'ab':
    h,w=1000,1600; an,al=3.2,2.0; N1=['JABEZ PETERS','D. McLAUGHLIN','KARL KNUDSEN','JOHN JUDGE','JACK STEWART','MICHAEL PUL','CHARLES EYRE','SANTIAGO MARINO']; N2=['ROBERT ELLIS','ALF FINDLOW','HARRY WALTERS','JOHN GRATTAN','H. QUEERFELT','JOHN PUHZE','GEORGE IVIMEY','ALBERT ROBERTS']
    c=Image.new('L',(w*2,h*2),0); d=ImageDraw.Draw(c); f=ImageFont.truetype(F,112)
    for k,L in enumerate((N1,N2)):
        for i,n in enumerate(L): d.text(((790 if k==0 else 2400)+14*math.sin(i*2.7+k),640+162*i+6*math.sin(i*5+k)),n,255,f,anchor='mm')
    if q=='b': d.text((1600,330),'WALTER LOW',255,ImageFont.truetype(F,210),anchor='mm')
    m=cv2.GaussianBlur(cv2.resize(np.asarray(c),(w,h),interpolation=3).astype('f4')/255,(0,0),1.1); al_=np.clip(cv2.GaussianBlur(m,(0,0),16)*2.6,0,1); base=.045*frac(h,w,520,4,3)+.012*frac(h,w,90,5,6,.62)*(1-.82*al_); esc=np.abs(frac(h,w,300,9,4)); base-=.012*np.exp(-(esc/.05)**2)*(1-.8*al_) # grietas
    m*=np.clip(1.0+.12*frac(h,w,60,8,4),.4,1.3); rejilla(base-.034*m,an,al,roca('rm',True))
    luz=[foco((-2.5,-1.55,1.7),(.1,0,-.05),120,(1.,.82,.60),.22)]; frio=[foco((1.9,-2.6,1.9),(0,0,0),75,(.55,.74,1.),1.3)]
    camara((0,-4.02,.02),(0,0,0),42); dispara('roca_'+q,dict(luz=luz,frio=frio),2880,1620,96,(.004,.007,.012))
else: # 254 rayas en grupos de cinco, a lo largo de un tablón
    h,w=420,3200; an,al=6.4,.84; c=Image.new('L',(w*2,h*2),0); d=ImageDraw.Draw(c); r=random.Random(3); n=0; G=[]
    for fi in range(3):
        for k in range(17):
            x=190+k*352+r.uniform(-10,10)+30*(fi%2); y=165+fi*248+r.uniform(-8,8)
            for j in range(4):
                if n<254: a=r.uniform(-6,6); d.line((x+j*46+a,y-72+r.uniform(-9,9),x+j*46-a*.5,y+72+r.uniform(-9,9)),255,9); n+=1
            if n<254: d.line((x-34,y+38+r.uniform(-8,8),x+172,y-34+r.uniform(-8,8)),255,9); n+=1
    print('RAYAS',n); m=cv2.GaussianBlur(cv2.resize(np.asarray(c),(w,h),interpolation=3).astype('f4')/255,(0,0),.9)
    g=cv2.resize(np.random.default_rng(5).normal(0,1,(210,60)).astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC); g2=cv2.resize(np.random.default_rng(6).normal(0,1,(420,200)).astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC); y=np.arange(h)[:,None]; ju=np.exp(-((y-140)/3.)**2)+np.exp(-((y-281)/3.)**2)
    rejilla(.0022*g+.0010*g2+.012*frac(h,w,400,3,3)-.030*ju-.012*m,an,al,madera_mar('mm'))
    fondo('puerto',6,16,.35,.8)
    luz=[foco((4.4,-1.2,1.3),(0,0,0),130,(1.,.80,.56),.25)]; frio=[foco((-1.5,-3.0,2.2),(0,0,0),70,(.58,.76,1.),1.6)]
    camara((0,-4.1,.10),(0,0,0),32); dispara('muelle',dict(luz=luz,frio=frio),4320,1080,80,(.008,.012,.018))
