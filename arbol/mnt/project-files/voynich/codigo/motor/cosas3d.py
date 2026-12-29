"""cosas3d.py: pluma de ave, tintero, sobre lacrado, lupa, dados, cartas y cartulina de tres huecos"""
from libro3d import *
def pluma_ave(punta,cola,L=1.25,sem=1,rol=0.): # punta: donde toca el papel; cola: hacia dónde se levanta
    r=random.Random(sem); a=Vector(punta); d=(Vector(cola)-a).normalized(); lat=d.cross(Vector((0,0,1))).normalized(); nor=lat.cross(d).normalized(); lat=(Matrix.Rotation(rol,4,d)@lat).normalized(); nor=lat.cross(d).normalized()
    P=lambda t:a+d*(L*t)+nor*(.13*L*t*t)+lat*(.05*L*t*t); pon(tubo([P(i/40) for i in range(41)],lambda u:.0125*(1-.86*u)+.0012 if u>.03 else .004+.0085*u/.03,10,'cana'),mat('cana',(.62,.52,.34),.32,esp=.5))
    v=[];f=[]
    for s in (-1,1):
        hueco=[r.uniform(.3,.97) for _ in range(4)]; n=330
        for i in range(n):
            t=.30+.69*i/n; an=.115*L*(min(1,(t-.30)/.10)**.6)*(1-((t-.30)/.70)**3.2)*(1.0 if s>0 else .72)
            if any(abs(t-h)<.0045 for h in hueco): continue
            p=P(t); tt=(P(t+.004)-p).normalized(); q=(lat*s*.80+tt*.62+nor*(-.10)).normalized(); k=len(v); m=5; w=.0021*L
            for j in range(m+1): u=j/m; c=p+q*an*u+tt*an*.30*u*u-nor*an*.20*u*u+Vector((r.gauss(0,.0008),)*3); ww=tt*w*(1-.75*u); v+= [tuple(c-ww),tuple(c+ww)]
            f+=[(k+2*j,k+2*j+1,k+2*j+3,k+2*j+2) for j in range(m)]
    m=mat('barba%d'%sem,(.55,.50,.42) if sem%2 else (.16,.135,.115),.7,esp=.3); o=pon(malla('barba',v,f),m); return o
def tintero(loc,r=.11):
    vi=mat('ceram',(.055,.05,.045),.28,esp=.6); rugoso(vi,20,.25,8,(.18,.5),.006); pon(torno('tin',[(0,0),(r,0),(r*1.08,.02),(r*1.05,.13),(r*.62,.185),(r*.55,.21),(r*.62,.235),(r*.55,.24),(r*.45,.21),(r*.45,.14),(0,.14)]),vi,loc); pon(torno('ti',[(0,.155),(r*.6,.155)]),mat('tinta',(.004,.004,.006),.04),loc)
def lacre(loc,r=.075,sem=1,giro=0,img=None): # sello de lacre rojo con marca hundida
    n=96; mr=26; v=[(0,0,.020)]; q=random.Random(sem); fa=[(q.uniform(0,6.28),q.randrange(2,7),q.uniform(.02,.07)) for _ in range(5)]
    for j in range(1,mr+1):
        u=j/mr
        for i in range(n):
            a=6.2832*i/n; k=1+sum(am*math.sin(a*w+p) for p,w,am in fa)*sm_((u-.5)/.5); h=.020+.012*sm_((u-.60)/.08)-.034*sm_((u-.82)/.18)**1.6
            if u<.6: h+=.0035*max(0,math.cos(a*4))**6*sm_((u-.08)/.1)*sm_((.55-u)/.08)-.003*(abs(u-.50)<.03)
            v.append((r*u*k*math.cos(a),r*u*k*math.sin(a),h+.0015*ru(math.cos(a)*u*3,math.sin(a)*u*3,sem)))
    f=[(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+(j-1)*n+i,1+j*n+i,1+j*n+(i+1)%n,1+(j-1)*n+(i+1)%n) for j in range(1,mr) for i in range(n)]
    m=mat('lacre',(.30,.012,.010),.24,esp=.6); rugoso(m,30,.25,8,(.16,.42),.004); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value=.15; b.inputs['Subsurface Radius'].default_value=(.02,.004,.002); return pon(malla('lacre',v,f),m,loc,(0,0,giro))
def papel_mat(n='pap',c=(.56,.47,.32)): return noisemat(n,(tuple(x*.62 for x in c),c,tuple(min(1,x*1.18) for x in c)),(.28,.5,.76),2.2,(.8,.96),.30,.004,esc2=26.)
def sobre(loc,giro=0,w=1.0,h=.62,sem=1,sello=True,m=None): # sobre cerrado visto por detrás, con cuatro solapas
    e=padre(loc,giro); m=m or papel_mat('sob%d'%sem); nu,nv=420,270; v=[]
    for j in range(nv+1):
        for i in range(nu+1):
            x,y=(i/nu-.5)*w,(j/nv-.5)*h; bo=min(w/2-abs(x),h/2-abs(y)); z=.022*(1-math.exp(-bo/.05))+.005*ru(x*3,y*3,sem)
            t=h/2-y-(.40*h+.02)*(1-abs(x)/(w/2))*1.35; z+=.0085*sm_(.5-t/.012) # solapa de arriba
            l=-(h/2)+(.46*h)*(1-abs(x)/(w/2))*1.05; z+=.0045*sm_(.5-(y-l)/.012) ; v.append((x,y,z))
    f=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]; o=pon(malla('sobre',v,f),m); o.parent=e; s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.006
    if sello: q=lacre((0,-.012,.030),.085,sem,20*sem); q.parent=e
    return e
def lupa(c,r=.34,giro=-35,alto=.30,incl=8): # lupa de latón con lente de verdad
    e=bpy.data.objects.new('lu',None); bpy.context.collection.objects.link(e); la=laton(); an=[(r+.030*math.cos(a),.034*math.sin(a)) for a in np.linspace(0,2*math.pi,24)]; o=pon(torno('aro',an,128),la); o.parent=e
    vi=mat('lente',(1,1,1),.0); b=vi.node_tree.nodes['Principled BSDF']; b.inputs['Transmission Weight'].default_value=1; b.inputs['IOR'].default_value=1.5; k=.026; P=[(0,k)]+[(r*u,k*(1-u*u)) for u in np.linspace(.04,1,30)]+[(r*u,-k*(1-u*u)) for u in np.linspace(1,.04,30)]+[(0,-k)]; o=pon(torno('len',P[::-1],128),vi); o.parent=e; bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False); o.visible_shadow=False
    mg=madera('mango',(.03,.012,.006),(.11,.045,.02),3,(.2,.4)); o=pon(torno('mg',[(0,0),(.030,0),(.034,.06),(.028,.10),(.040,.28),(.046,.50),(.038,.66),(.020,.70),(0,.70)],48),mg,(r+.14,0,0),(0,90,0)); o.parent=e; o=pon(torno('vi',[(0,0),(.024,0),(.024,.05),(.033,.06),(.033,.10),(.022,.11),(.022,.16),(0,.16)],48),la,(r+.015,0,0),(0,90,0)); o.parent=e
    e.location=(c[0],c[1],alto); e.rotation_euler=(math.radians(incl),math.radians(-incl*.6),math.radians(giro)); return e
def dado(loc,s=.12,giro=0,cara=(1,2,3),rot=(0,0,0)): # dado de hueso con puntos hundidos: cara=(arriba,frente,derecha)
    hu=hueso('hueso%d'%int(loc[0]*100)); o=caja(s,s,s,hu,(0,0,0),b=s*.10); ne=mat('pt',(.02,.012,.01),.7); e=bpy.data.objects.new('da',None); bpy.context.collection.objects.link(e); o.parent=e; D=s*.26
    pts={1:[(0,0)],2:[(-1,-1),(1,1)],3:[(-1,-1),(0,0),(1,1)],4:[(-1,-1),(1,1),(-1,1),(1,-1)],5:[(-1,-1),(1,1),(-1,1),(1,-1),(0,0)],6:[(-1,-1),(-1,0),(-1,1),(1,-1),(1,0),(1,1)]}
    for c,(ax,u,w_) in zip(cara,((Vector((0,0,1)),Vector((1,0,0)),Vector((0,1,0))),(Vector((0,-1,0)),Vector((1,0,0)),Vector((0,0,1))),(Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1))))):
        for a,b_ in pts[c]: q=pon(torno('p',[(0,-.001),(s*.085,.0006)],24),ne); q.location=ax*(s/2+.0004)+u*a*D+w_*b_*D; q.rotation_mode='QUATERNION'; q.rotation_quaternion=Vector((0,0,1)).rotation_difference(ax); q.parent=e
    e.location=(loc[0],loc[1],loc[2]+s/2); e.rotation_euler=[math.radians(x) for x in (rot[0],rot[1],giro)]; return e
def lamina(img,ancho,loc,giro=0,onda=.006,rizo=.02,sem=1,rug=.85): # papel con una imagen: carta, retrato, naipe
    T0=mesa3d.T; mesa3d.T=''; o=papel(img,ancho,loc,giro,onda,rizo,sem,70,rug=rug); mesa3d.T=T0; UVO.append(o); return o
