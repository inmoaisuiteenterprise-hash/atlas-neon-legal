"""barcos.py: veleros de palos cruzados y botes, para componer sobre el mar real. Salida PNG con transparencia."""
from bote import *; from kit import _nodo
def vela_mat(n='vela',c=(.62,.58,.49)):
    m=noisemat(n,(tuple(k*.55 for k in c),c,tuple(min(1,k*1.25) for k in c)),(.25,.5,.75),.6,(.9,1.),.3,.05); T=m.node_tree; b=T.nodes['Principled BSDF']; t=_nodo(m,'ShaderNodeBsdfTranslucent'); t.inputs[0].default_value=(*c,1); mi=_nodo(m,'ShaderNodeMixShader'); mi.inputs[0].default_value=.45; o=T.nodes['Material Output']; T.links.new(b.outputs[0],mi.inputs[1]); T.links.new(t.outputs[0],mi.inputs[2]); T.links.new(mi.outputs[0],o.inputs[0]); return m
def velero(palos=3,L=62.,velas=True,yard=22.,sem=1): # proa hacia +x, eje de giro en el centro
    e=bpy.data.objects.new('nave',None); bpy.context.collection.objects.link(e); O=[]; B=L*.075; NG=noisemat('casco',((.010,.010,.011),(.035,.034,.034),(.09,.075,.06)),(.3,.55,.8),.5,(.35,.7),.3,.05,esp=.5); BL=mat('franja',(.45,.43,.38),.7); MD=mat('palo',(.23,.15,.08),.6); V_=vela_mat(); CA=mat('cabo',(.045,.038,.030),.9)
    def cas(u,w): # u popa→proa, w 0 quilla → 1 regala
        b=B*max(.02,min(1,(1-u)*3.2)**.55)*min(1,(u+.10)*4.5)**.5; z=-2.2+w*(6.0+1.5*(2*u-1)**2+ (0.9 if u>.9 else 0)); return ((u-.5)*L*(1+.05*w*(u>.5)),b*min(1,w*2.2+.12)**.6,z)
    for s in (1,-1):
        o=tela(lambda u,w:(lambda p:(p[0],s*p[1],p[2]))(cas(u,w)),80,14,NG,'cas',0); O.append(o); o=tela(lambda u,w:(lambda p:(p[0],s*(p[1]+.05),p[2]))(cas(u,.80+.09*w)),80,2,BL,'fr',0); O.append(o)
    O.append(tela(lambda u,w:(lambda p:(p[0],(2*w-1)*p[1],p[2]-.8))(cas(u,1.)),40,4,MD,'cub',0))
    for x,l,h in ((-L*.36,9,2.2),(L*.10,8,2.0),(L*.36,6,1.8)): O.append(caja(l,B*.9,h,BL,(x,0,4.4+h/2),b=.1))
    X=[L*(.30-.68*i/(palos-1)) for i in range(palos)]; H=[L*.60*(.97 if i==0 else 1. if i<palos-1 else .80) for i in range(palos)]; r=random.Random(sem); br=math.radians(yard)
    for i,(x,h) in enumerate(zip(X,H)):
        O.append(pon(tubo([(x,0,2),(x-.4,0,h*.5),(x-1.0,0,h)],lambda u:.42*(1-.72*u),10,'p'),MD)); mes=(i==palos-1)
        n=6 if not mes or palos==3 else 0
        for k in range(n): # vergas y velas cuadras
            z=6.5+(h-8)*k/n*1.04; a=(L*.185)*(1-.55*k/n)*(1 if not mes else .78); cx,cy=math.sin(br),math.cos(br); xx=x+.7-.4*z/h; O.append(pon(tubo([(xx+cx*a*t,cy*a*t,z+(h-8)/n*.99) for t in np.linspace(-1,1,9)],lambda u:.17*(1-abs(2*u-1)*.6)*(1-.4*k/n),7,'v'),MD))
            if velas:
                a2=(L*.185)*(1-.55*(k-.75)/n)*(1 if not mes else .78); dz=(h-8)/n*.93; bo=1.5*(1-.4*k/n)
                def sq(u,w,z=z,a=a,a2=a2,dz=dz,xx=xx,bo=bo): t=2*u-1; an=(a2*(1-w)+a*w)*.96; pa=bo*(1-abs(t)**2.4)*math.sin(math.pi*(.15+.75*w)); y=an*t; return (xx+cx*y+cy*pa+.35,cy*y-cx*pa,z+dz*w+.28*math.cos(t*math.pi/2)*(1-w)**6*1.6)
                O.append(tela(sq,14,10,V_,'sq',0))
        for s in (-1,1): # obenques
            for k in range(5): O.append(pon(tubo([(x-1.8+.9*k,s*B*.96,3.8),(x-.4,s*.3,h*.62)],.045,4,'ob'),CA))
            for k in range(3): O.append(pon(tubo([(x-4-1.2*k,s*B*.96,3.8),(x-.9,0,h*(.98-.12*k))],.04,4,'bu'),CA))
        if i<palos-1 or True:
            xa=X[i-1]-.6 if i else L*.66; za=(H[i-1]*.30 if i else 6.4); 
            for q in (.60,.80,.96): O.append(pon(tubo([(xa,0,za*(1+.7*(q-.6)*(i>0))),(x-.5,0,h*q)],.045,4,'es'),CA))
            if velas and i:
                p0,p1,p2=Vector((xa,0,za*1.15)),Vector((x-.3,0,h*.70)),Vector((x+1.2,0,6.8)); O.append(tela(lambda u,w,p0=p0,p1=p1,p2=p2:tuple(p0*(1-u)+(p1*w+p2*(1-w))*u+Vector((0,-1.1*math.sin(math.pi*u)*math.sin(math.pi*w),0))),10,10,V_,'est',0))
        if mes: # cangreja
            O.append(pon(tubo([(x,0,6),(x-L*.18,0,6.8)],.18,7,'bot'),MD)); O.append(pon(tubo([(x,0,h*.55),(x-L*.12,0,h*.74)],.14,7,'pic'),MD))
            if velas: O.append(tela(lambda u,w:tuple((Vector((x,0,6.4))*(1-u)+Vector((x-L*.18,0,7.2))*u)*(1-w)+(Vector((x,0,h*.54))*(1-u)+Vector((x-L*.12,0,h*.73))*u)*w+Vector((0,-1.3*math.sin(math.pi*u)*math.sin(math.pi*w),0))),12,12,V_,'can',0))
    O.append(pon(tubo([(L*.47,0,4.6),(L*.66,0,7.0)],lambda u:.34*(1-.6*u),9,'baup'),MD))
    if velas:
        for q,b0 in ((.62,.655),(.80,.61),(.93,.57)): a0=Vector((L*b0,0,6.9-.6*(.66-b0)*20*.2)); a1=Vector((X[0]+.2,0,H[0]*q)); a2=Vector((X[0]+4.5+6*(b0-.57)*6,0,8.5+16*(q-.62))); O.append(tela(lambda u,w,a0=a0,a1=a1,a2=a2:tuple(a0*(1-w)+(a1*u+a2*(1-u))*w+Vector((0,-1.4*math.sin(math.pi*w)*math.sin(math.pi*u),0))),9,9,V_,'foq',0))
    for o in O: o.parent=e
    return e
def hombre(x,y,z,g=0,pos='remo',sem=0,fase=0.,gorro=0,ro=None): # figura lejana, a contraluz: abrigo, cabeza, gorro y brazos
    r=random.Random(sem); e=bpy.data.objects.new('h',None); bpy.context.collection.objects.link(e); c=ro or [(.020,.020,.024),(.050,.038,.028),(.034,.036,.040),(.060,.052,.040)][sem%4]; M=noisemat('ro%d'%sem,(tuple(k*.5 for k in c),c,tuple(k*1.7 for k in c)),(.3,.5,.72),9.,(.9,1.),.9,.02); PI=mat('piel',(.17,.105,.078),.75); O=[]; pie=pos=='pie'; h=.86 if pie else 0
    inc=.24*math.sin(fase) if pos=='remo' else .08
    ej=[(0,0,h+.02),(.02+inc*.3,0,h+.25),(.03+inc*.8,0,h+.48),(.02+inc*1.,0,h+.62)]; kk=np.linspace(0,1,22); P=[tuple(float(np.interp(t*3,(0,1,2,3),[p[q] for p in ej])) for q in range(3)) for t in kk]
    def rt(u): b=.165-.02*u+.03*math.sin(u*3); return b if u<.72 else b*(.30+.70*math.sqrt(max(0,1-((u-.72)/.28)**2.2))) # hombros redondos
    O.append(pon(tubo(P,rt,18,'tronco',.08,sem),M)); H=Vector(ej[-1])-Vector((0,0,.02)); O.append(pon(tubo([H+Vector((.0,0,-.08)),H+Vector((.012,0,.02)),H+Vector((.025,0,.13))],.062,14,'cuello'),PI)); O.append(pon(tubo([H+Vector((-.01,0,-.07)),H+Vector((.0,0,.0)),H+Vector((.008,0,.055))],lambda u:.105-.022*u,16,'solapa',.1,sem),M)) # cuello y solapa subida
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.098,location=H+Vector((.03,0,.15))); o=bpy.context.object; o.scale=(1,.85,1.18); O.append(pon(o,PI,H+Vector((.03,0,.15))))
    GO=mat('go',(.018,.017,.018),.85); O.append(pon(torno('gor',([(0,.088),(.035,.086),(.066,.074),(.090,.052),(.105,.024),(.109,.0),(.111,-.022),(.106,-.030)] if not gorro else [(0,.098),(.045,.094),(.078,.078),(.094,.045),(.101,.005),(.135,-.008),(.172,-.020)]),24),GO,H+Vector((.02,0,.19)),(0,8,0)))
    if pie:
        for s in (-1,1): O.append(pon(tubo([(0,s*.08,.88),(.02,s*.10,.45),(0,s*.11,.05),(.10,s*.11,.03)],lambda u:.085-.03*u,12,'pn',.1,sem),M)); O.append(pon(tubo([(H.x,s*.17,H.z-.06),(H.x+.02,s*.24,H.z-.33),(H.x+.12,s*.20,H.z-.52)],lambda u:.055-.015*u,10,'br',.1,sem+s),M))
    else:
        for s in (-1,1): O.append(pon(tubo([(0,s*.09,.04),(.30,s*.12,.13),(.42,s*.12,-.16)],lambda u:.085-.03*u,12,'pn',.1,sem),M)); O.append(pon(tubo([(H.x,s*.17,H.z-.07),(H.x+.16,s*.21,H.z-.28),(H.x+.36+inc*.4,s*.12,H.z-(.13 if pos=='remo' else .26)+.05*math.cos(fase))],lambda u:.055-.015*u,10,'br',.1,sem+s),M))
        for s in (-1,1): bpy.ops.mesh.primitive_uv_sphere_add(radius=.04); O.append(pon(bpy.context.object,PI,(H.x+.37+inc*.4,s*.12,H.z-(.13 if pos=='remo' else .26)+.05*math.cos(fase))))
    for o in O: o.parent=e
    e.location=(x,y,z); e.rotation_euler=(0,0,math.radians(g)); return e
def bote_madera(vela=True,gente=4): # el bote del depósito: tingladillo claro y una vela al tercio
    e=bpy.data.objects.new('bm',None); bpy.context.collection.objects.link(e); O=[]; L=5.4; W1=noisemat('tin',((.09,.07,.05),(.26,.22,.17),(.46,.42,.34)),(.3,.5,.72),2.,(.5,.85),.4,.01,estira=(.6,6,6)); W2=madera_mar('int',(.12,.085,.055),(.30,.23,.15)); r=random.Random(2)
    def c(u,a): b=.92*max(.015,1-abs(2*u-1)**2.8)**.7; h=.62+.26*abs(2*u-1)**2; w=abs(a)**.8; return Vector(((u-.5)*L*(1+.03*(1-math.cos(w*math.pi/2))),math.copysign(b*math.sin(w*math.pi/2)**.85,a) if a else 0,h*(1-math.cos(w*math.pi/2))**.95))
    for s in (-1,1):
        for k in range(8): O.append(tela(lambda u,w,k=k:c(u,s*min(1,(k+w*1.12)/8))+Vector((0,s*(.014*(1-w)+.004),0)),60,3,W1,'tr',.012))
        O.append(pon(tubo([c(u,s)+Vector((0,s*.02,.0)) for u in np.linspace(0,1,50)],.028,8,'reg'),W2))
    for u0 in (0,1): O.append(pon(tubo([Vector((c(u0,1).x,0,c(u0,1).z+.05))]+[Vector((c(u0,q).x+(.004 if u0 else -.004),0,c(u0,q).z)) for q in np.linspace(1,0,24)],.055,10,'roda'),W2)) # roda y codaste cierran el casco
    O.append(tela(lambda u,w:c(.02+.96*u,(2*w-1)*.97)+Vector((0,0,.03)),50,20,W2,'dentro',0))
    for x in (-1.5,-.35,.8,1.75): b=c(x/L+.5,.93).y; O.append(caja(.22,2*b,.035,W2,(x,0,.44),b=.006))
    if vela:
        MX=.95; O.append(pon(tubo([(MX,0,.1),(MX-.05,0,3.3)],lambda u:.045*(1-.4*u),10,'pa'),W2)); V=vela_mat('v2',(.55,.49,.39)); a0,a1,b0,b1=Vector((MX+.42,.10,1.0)),Vector((MX-1.75,-.62,.92)),Vector((MX+.62,.06,2.75)),Vector((MX-1.35,-.42,3.55)); O.append(tela(lambda u,w:(a0*(1-u)+a1*u)*(1-w)+(b0*(1-u)+b1*u)*w+Vector((0,-.42*math.sin(math.pi*u)*math.sin(math.pi*min(1,w*.9+.05)),0)),40,40,V,'ve',.004)); O.append(pon(tubo([b0+Vector((.1,0,-.04)),b1+Vector((-.1,0,.04))],.028,8,'ver'),W2)); CA=mat('cab',(.16,.13,.09),.9); O.append(pon(tubo([a1,Vector((-2.2,-.2,.7))],.009,5,'esc'),CA)); O.append(pon(tubo([(MX-.05,0,3.2),(-2.3,.5,.75)],.008,5,'es2'),CA)); O.append(pon(tubo([(MX-.05,0,3.2),(2.65,0,.85)],.008,5,'es3'),CA))
    for i,(x,y,g) in enumerate(((-1.55,.25,0),(-.4,-.28,10),(-.35,.36,-10),(1.65,.0,170))[:gente]): h=hombre(x,y,.47,g,'sent',i,0,i%2); O.append(h)
    for o in O: o.parent=e
    return e
def sprite(f,w,h,spp=48,amb=(.10,.13,.18)): # con fondo transparente
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=spp; s.cycles.use_denoising=True; s.render.film_transparent=True; s.render.resolution_x=w; s.render.resolution_y=h; s.view_settings.view_transform='Raw'; s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_depth='16'; s.render.image_settings.color_mode='RGBA'; wo=s.world or bpy.data.worlds.new('w'); s.world=wo; wo.use_nodes=True; bg=wo.node_tree.nodes.get('Background') or wo.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=(*amb,1); bg.inputs[1].default_value=1
    s.render.filepath='/tmp/m/dun/s_.exr'; bpy.ops.render.render(write_still=True); q=bpy.data.images.load(s.render.filepath); q.colorspace_settings.name='Non-Color'; q.alpha_mode='CHANNEL_PACKED'; x=np.empty(w*h*4,np.float32); q.pixels.foreach_get(x); bpy.data.images.remove(q); x=x.reshape(h,w,4)[::-1]; os.makedirs('/tmp/m/dun/sp',exist_ok=True); np.save('/tmp/m/dun/sp/%s.npy'%f,x.astype(np.float16)); print('SPRITE',f,x[...,3].mean(),flush=True)
def orto(pos,mira,esc): c=camara(pos,mira,50); c.data.type='ORTHO'; c.data.ortho_scale=esc; c.data.clip_end=4000; return c
