# dun3.py: los que llegan a tierra; dieciséis o diecisiete
from dunlib import *; from dun2 import palos,PAL,NOC
vuelo('v3b',[(0,11690,18560,34,11885,18652,33),(1,11702,18570,30,11888,18652,35)],30,(70,14),dict(luz=2.2,amb=2.2,nubes=.8,olas=1.8,bruma=1/5000,noche=.25,espuma=.4,sc=(64,16,.8)),dict(exp=2.1,sat=.36))
vuelo('v3f',[(0,11858,18668,34,11935,18655,96),(1,11862,18666,37,11935,18655,108)],58,(70,18),NOC,dict(exp=1.6,sat=.5))
vuelo('v3g',[(0,12075,18600,alt(12075,18600)+7,11760,18640,alt(12075,18600)-50),(1,12050,18604,alt(12050,18604)+5,11760,18640,alt(12050,18604)-62)],52,(70,18),dict(luz=1.7,amb=1.1,nubes=.9,olas=1.9,bruma=1/3500,noche=.5,espuma=0,sc=(64,16,.9)),dict(exp=1.4,sat=.55))
@plano
def D03a(t,D):
    k=suave(t/D,.1); o=fot('grupo',[(0,.68,.36,2.3,.11,-.02,.1),(.5,.50,.46,1.95,0,0,.1),(1,.40,.58,2.15,-.10,.02,.25)],k); return fin(grada(o.im,.30,1.15,.62)*luz(o,mz(.75,.30,ease(k)),.48,.62,.50,.95),.85)
@plano
def D03b(t,D): # el cabo entre el palo y la roca
    k=suave(t/D,.1); im,d,c=mar('v3b',k,t,ss=1); im=palos(im,d,c,t,1.4,.15); A=np.array([PAL[0]+1,PAL[1]-4,40.]); B=np.array([11932.,18640.,alt(11932,18640)+3]); s=np.linspace(0,1,60); fl=5.5+1.0*math.sin(t*1.6)+.5*math.sin(t*3.7); Q=A[None]*(1-s[:,None])+B[None]*s[:,None]; Q[:,2]-=fl*4*s*(1-s); Q[:,1]+=.35*np.sin(s*22-t*9)*np.sin(s*math.pi)
    U=np.array([donde_(c,*q)[:2] for q in Q]); m=np.zeros((H,W),np.uint8); cv2.polylines(m,[np.int32(U*8)],False,255,3,cv2.LINE_AA,3); im=im*(1-(m/255.*.95)[...,None].astype(f32))+np.array([.50,.47,.40],f32)*(m/255.*.95)[...,None].astype(f32)
    p=(t/D*2.2)%1.1; 
    if p<1: # un hombre cruza por el cabo: una sombra pequeña, enganchada
        i=int(p*59); u,v=U[i]; w=donde_(c,*Q[i])[2]; e=c[12]/w; o=np.zeros((H,W),np.uint8); [cv2.line(o,(int((u+a*e)*8),int((v+b*e)*8)),(int((u+g*e)*8),int((v+h*e)*8)),255,max(1,int(z*e)),cv2.LINE_AA,3) for a,b,g,h,z in ((-.18,0,-.05,.62,.12),(.18,0,.05,.62,.12),(0,.62,0,1.25,.36),(0,1.25,-.14+.1*math.sin(t*4),2.0,.17),(0,1.25,.16+.1*math.cos(t*4),1.95,.17))]; cv2.circle(o,(int(u*8),int((v+.42*e)*8)),int(.15*e*8),255,-1,cv2.LINE_AA,3); o=cv2.GaussianBlur(o,(0,0),.7)[...,None].astype(f32)/255; im=im*(1-o)+np.array([.055,.065,.08],f32)*o
    return fin(im*1.35,.7)
R0=dict(cx=.44,cy=.44,z=1.12,px=-.08,py=.02,pz=.0)
@plano
def D03c(t,D): k=suave(t/D,.1); a=ease(t/D); return M('roca_a',dict(luz=mz(1.7,3.4,a),frio=2.8),k,R0,dict(cx=.55,cy=.56,z=1.22,px=.08,py=-.01,pz=.2))
def hojas(t,D,k): # dos libros al trasluz: 16 y 17 a la vez
    import papelera; return papelera.dos_hojas(k,t)
@plano
def D03d(t,D): return fin(hojas(t,D,suave(t/D,.1)),.8)
@plano
def D03e(t,D): k=suave(t/D,.1); a=sm(.05,.55,t/D); A=dict(cx=.50,cy=.26,z=1.9,px=-.06,py=.0,pz=.1); B=dict(cx=.50,cy=.22,z=2.2,px=.05,py=0,pz=.25); x=mesa3('roca_a',dict(luz=1.9,frio=2.6),**{q:mz(A[q],B[q],k) for q in A}).im if a<1 else 0; y=mesa3('roca_b',dict(luz=2.9,frio=2.6),**{q:mz(A[q],B[q],k) for q in A}).im; return fin(x*(1-a)+y*a,.9)
@plano
def D03f(t,D): # mirando hacia arriba, desde el palo, a oscuras
    k=suave(t/D,.1); im,d,c=mar('v3f',k,t,ss=1); im,f=rayo(im*.95,t,[D*.20,D*.78],fz=.5); return fin(lluvia(im,t,.24,.28),.8)
@plano
def D03g(t,D): k=suave(t/D,.1); im,d,c=mar('v3g',k,t,ss=1); im,f=rayo(im,t,[D*.62],fz=.6); return fin(lluvia(im,t+3,.24,.34),.8)
@plano
def D03h(t,D):
    k=suave(t/D,.1); im=M('roca_b',dict(luz=mz(1.0,2.3,ease(t/D)),frio=2.0),k,dict(cx=.53,cy=.25,z=1.75,px=.07,py=0,pz=.2),dict(cx=.48,cy=.46,z=1.22,px=-.07,py=0,pz=0)); return lluvia(im,t+5,.16,.10)
