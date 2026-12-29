import sys; sys.path.insert(0,'/tmp/m/mo'); from vuelos import *
def f(a):
    n,o,m,fov,so,p,to=a; c=cam(o,m,fov,W=2560,H=1280); im=tono(pinta(c,sol(*so),W=2560,H=1280,ss=1,**{**B,'sc':(so[0]%360,so[1],p.get('nubes',.6)),'t':3.,**p}),**{**TO,**to}); cv2.imwrite(f'/tmp/m/dun/f_{n}.png',(np.clip(im,0,1)[...,::-1]*255).astype('u1')); return n
L=[('manana',(15300,17900,22),(23000,17900,230),62,(75,5),dict(luz=2.1,nubes=.62,olas=1.5,bruma=1/30000),dict(sat=.7)),
   ('gris',(15300,18000,16),(23000,17700,150),62,(200,30),dict(luz=.9,nubes=.95,olas=1.9,bruma=1/9000),dict(sat=.35)),
   ('puerto',(33000,8600,20),(30000,14000,60),62,(300,24),dict(luz=1.7,nubes=.6,olas=.7),dict(sat=.55)),
   ('playa_nw',(20200,15800,14),(12800,18300,140),44,(255,9),dict(luz=1.8,nubes=.7,olas=1.5),dict(sat=.5))]
for a in L: 
    if len(sys.argv)<2 or a[0] in sys.argv[1:]: print(f(a))
v=[cv2.resize(cv2.imread(f'/tmp/m/dun/f_{a[0]}.png'),(950,475),interpolation=3) for a in L]; cv2.imwrite('/tmp/w/v.jpg',np.vstack([np.hstack(v[:2]),np.hstack(v[2:])]))
