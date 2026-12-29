import sys; sys.path.insert(0,'/tmp/m/mo'); from dunlib import *; import dun1,dun5,dun8,dun10,dun11
u8=lambda a:(np.clip(a,0,1)*255+.5).astype(np.uint8)
def sal(n,im): cv2.imwrite(f'/tmp/m/mini/{n}.png',u8(im)[...,::-1])
def grad(im,c=1.15,s=1.1,e=1.1): g=gris(im)[...,None]; im=g+(im-g)*s; return np.clip((im*e-.5)*c+.5,0,1)
def D(): # once de espaldas y el bote que llega
    im,d,c=mar('v1b',.2,13); x,y=dun1.b1(3); im=bote_en(im,d,c,x+1.0,y+5,13,'proa',exp=1.5,bru=.0); im=dun11.orilla(im,.0,5,235,150,880); return grad(im,1.2,1.2,1.35)
def A(): o=dun5.corte(0,[(0,.50,.535,1.38),(1,.5,.535,1.38)],2.,1.35,2.6,1.6,1.7); im=dun5.tormenta(o.im,o,2.,.40,.45); return grad(im,1.05,1.12,1.25)
def B(): return grad(M('armazon',dict(sol=4.2,cielo=3.0),0,dict(cx=.50,cy=.50,z=1.18,px=0,py=0,pz=0),dict(cx=.5,cy=.5,z=1.18,px=0,py=0,pz=0)),1.15,1.1,1.05)
def C(): im,o=F_('bote',[(0,.60,.64,1.75,0,0,0),(1,.60,.64,1.75,0,0,0)],0,con=1.2,exp=1.05); return grad(im,1.1,1,1.05)
def E(): return grad(dun8.P['D08c'](5.6,6.6),1.15,1.15,1.05)
def F(): return grad(dun10.P['D09d'](8,9.1),1.1,1.1,1.05)
def G(): return grad(dun10.P['D09e'](2.,10.5),1.2,1.2,1.5)

def tit(im,L,x,y,tam,col=(.97,.95,.90),font=ND_,anc='l',so=.8): # letras grandes con sombra suave
    m=Image.new('L',(W,H),0); d=ImageDraw.Draw(m)
    for k,(s,c) in enumerate(L): d.text((x,y+k*tam*.98),s,255,ft(font,tam),anchor=anc+'m',stroke_width=max(2,int(tam*.012)))
    m=np.asarray(m,f32)/255; sh=np.clip(cv2.GaussianBlur(m,(0,0),22)*2.2,0,1); im=im*(1-so*sh)[...,None]; C=np.ones((H,W,3),f32)*np.array(col,f32)
    for k,(s,c) in enumerate(L): C[int(max(0,y+(k-.42)*tam)):int(y+(k+.6)*tam)]=c or col
    return im*(1-m[...,None])+C*m[...,None]
RO=(.886,.282,.227)
def A2(): # tormenta arriba, lumbre abajo
    o=dun5.corte(0,[(0,.50,.475,1.24),(1,.5,.475,1.24)],2.,1.7,1.5,1.5,1.7); im=o.im; y=(o.v-.40); m=up(sm(.05,-.10,y).astype(f32))[...,None]; g=gris(im)[...,None]; fr=(g*.9+im*.1)*np.array([.62,.80,1.0],f32); im=im*(1-m)+fr*m; im=dun5.tormenta(im,o,2.,.40,.55); r=np.hypot((XX-W*.5)/W,(YY-H*.74)/H); im=im*(1+.55*np.exp(-(r/.30)**2))[...,None]; return grad(im,1.08,1.2,1.32)
def A3(): return tit(A2(),(('VIVÍAN',None),('AQUÍ DEBAJO',None)),90,150,170)
def D2():
    im,d,c=mar('v1b',.2,13); x,y=dun1.b1(3); im=bote_en(im,d,c,x+18.6,y-13,13,'proa',exp=1.8,bru=.0); im=dun11.orilla(im,.0,5,200,40,915); im=grad(im,1.2,1.15,1.45); s=np.clip((YY-40)/520,0,1)[...,None]; im=im*(np.array([.62,.72,.86],f32)*(1-s)+s); return cv2.warpAffine(im.astype(f32),np.float32([[1.22,0,-70],[0,1.22,-215]]),(W,H),flags=cv2.INTER_CUBIC)
def D3(): return tit(D2(),(('¿QUIÉNES SON?',None),),W-90,165,190,anc='r')
def B2():
    im=M('armazon2',dict(sol=4.2,cielo=3.0),0,dict(cx=.50,cy=.53,z=1.10,px=0,py=0,pz=0),dict(cx=.5,cy=.53,z=1.1,px=0,py=0,pz=0)); return grad(im,1.1,1.15,1.15)
def B3(): return tit(B2(),(('ESTO CRUZÓ EL MAR',None),),90,880,158,anc='l')
def C3(): return tit(C()*np.array([1.04,1.0,.92],f32),(('SU ÚNICA',None),('SALIDA',RO)),80,150,190)
for n in sys.argv[1:]: sal(n,globals()[n]())
