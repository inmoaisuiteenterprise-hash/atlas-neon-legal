from capa import *; import capa
from vuelos import V as VU,TO,tono,pinta,cam,sol,S
import h01b
from PIL import Image,ImageDraw,ImageFont
P={}
def plano(f): P[f.__name__]=f; return f
ft=lambda n,t:ImageFont.truetype('/tmp/out/f/'+n,t); ND='NewsreaderDisplay-Medium.ttf'; SA='ibmplexsans_IBMPlexSans.ttf'; MO='ibmplexmono_IBMPlexMono-Medium.ttf'
def aire(n,k,t,letras=None,prof=False,ss=2,gr={},**ex): # fotograma de vuelo ya etalonado
    c,s,p,to=VU[n](k,t); p={**p,**ex}; r=pinta(c,s,letras,W=1920,H=1080,ss=ss,prof=prof,**p); im,d=(r if prof else (r,None)); g=dict(sat=.76,con=1.18,exp=1.,som=(.0,.008,.018),tin=(1.03,1.,.95)); g.update(gr); im=tono(im,**{**TO,**to}); im=im*(1+.75*np.exp(-gris(im)/.13))[...,None]; im=halo(grada(im,**g),.7,30,.5); return (im,d,c) if prof else im
def letra_mask(txt,tam,W_=1920,H_=1080,xy=None,font=ND,sep=0):
    im=Image.new('L',(W_,H_)); d=ImageDraw.Draw(im); f=ft(font,tam); x,y=xy or (W_/2,H_/2)
    if sep: ws=[f.getlength(c)+sep for c in txt]; x0=x-(sum(ws)-sep)/2; [ (d.text((x0+sum(ws[:i]),y),c,255,f,'lm')) for i,c in enumerate(txt)]
    else: d.text((x,y),txt,255,f,'mm')
    return np.asarray(im,f32)/255
@plano
def H01(t,D):
    import toma; return toma.toma(t)
if __name__=='__main__': pass
