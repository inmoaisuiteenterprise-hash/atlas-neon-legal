# dun2.py: la travesía y el naufragio
from dunlib import *
GRIS=dict(luz=1.0,nubes=.9,olas=1.9,bruma=1/7000,sc=(200,28,.9)); NOC=dict(luz=2.2,amb=2.3,nubes=.9,olas=2.0,bruma=1/3500,noche=.62,espuma=.30,sc=(64,16,.9))
vuelo('v2a',[(0,8000,30000,16,8000,29700,14),(1,8060,30000,11,8010,29700,16)],26,(300,24),dict(luz=1.9,nubes=.7,olas=1.7,sc=(304,24,.7)))
vuelo('v2c',[(0,8000,30000,46,8000,29500,34),(1,8040,30000,40,7990,29500,46)],34,(200,28),GRIS,dict(sat=.4))
vuelo('v2d',[(0,11300,18700,14,11950,18640,78),(1,11360,18690,12,11950,18650,84)],52,(70,18),NOC,dict(exp=2.0,sat=.36))
vuelo('v2e',[(0,11520,19150,240,11905,18650,30),(1,11600,19080,190,11915,18660,34)],38,(70,18),NOC,dict(exp=2.0,sat=.36))
vuelo('v2f',[(0,11650,18760,15,11870,18655,20),(1,11668,18750,11,11870,18655,22)],36,(70,18),NOC,dict(exp=2.0,sat=.36))
vuelo('v2h',[(0,11745,18712,44,11885,18655,28),(1,11755,18706,48,11885,18655,22)],34,(70,18),NOC,dict(exp=2.0,sat=.36))
vuelo('v2i',[(0,11640,18540,26,11880,18655,22),(1,11655,18550,20,11880,18655,24)],34,(70,14),dict(luz=1.9,amb=2.0,nubes=.8,olas=1.8,bruma=1/5000,noche=.25,espuma=.4,sc=(64,16,.8)),dict(exp=2.0,sat=.36))
PAL=(11852,18655)
def palos(im,d,c,t,e=1.,bru=.12): return pega(im,d,c,'palos',(*PAL,-6),84.,27+4,.012*math.sin(t*.9),agua=.935,t=t,exp=e,bru=bru,col=(.10,.13,.17),refl=.25,tin=(1.15,1.2,1.25))
RUTA=[PC(151.4,-34.0),PC(153.6,-36.4),PC(155.5,-39.4),PC(157.2,-41.6),PC(158.2,-44.2),PC(160.4,-46.0),PC(162.2,-48.2),PC(164.2,-49.4),PC(165.75,-50.55)]
def _r(): from scipy.interpolate import splprep,splev; tck,_=splprep(np.array(RUTA).T,s=0); return np.stack(splev(np.linspace(0,1,300),tck),1)
RU_=_r(); ROSA=PC(152.5,-49.3)
def aguja(b,an): # aguja de la brújula sobre la rosa de la carta
    x,y=ROSA; b=b.copy(); s,c_=math.sin(an),math.cos(an); R=215; m=lambda P:np.int32(np.array([(x+p*s+q*c_,y-p*c_+q*s) for p,q in P])*8)
    so=b.copy(); cv2.fillPoly(so,[m([(R,8),(0,34),(-R,8),(0,-18)])+80],(120,108,84),cv2.LINE_AA,3); b=cv2.addWeighted(b,.55,so,.45,0); cv2.fillPoly(b,[m([(R,0),(0,24),(0,-24)])],(176,44,34),cv2.LINE_AA,3); cv2.fillPoly(b,[m([(-R,0),(0,24),(0,-24)])],(40,46,58),cv2.LINE_AA,3); cv2.circle(b,(int(x*8),int(y*8)),18*8,(196,160,92),-1,cv2.LINE_AA,3); cv2.circle(b,(int(x*8),int(y*8)),6*8,(60,48,30),-1,cv2.LINE_AA,3); return b
import dun9
@plano
def D02a(t,D):
    def A(t,T): return dun9.abre(t,T)
    def B(t,T): k=suave(t/T,.1); im,d,c=mar('v2a',k,t); r,z=balanceo(t*.6,0,1); return fin(pega(im,d,c,'dundo',(8000+3*t,29640,z*2),100.,20,r*.5,agua=.5+20/72.2-.012,t=t,exp=1.05,bru=.10),.7)
    return dos(t,D,.47,A,B,.6)
def giro(t): return .5*math.sin(t*1.1)+1.9*math.sin(t*.63+.5)+.9*math.sin(t*1.9)+t*.9
@plano
def D02b(t,D):
    def A(t,T): k=t/T; b,p=traza(RU_,.03+.42*ease(k)); return fin(carta([(0,1650,1250,3400,.45,-.06),(1,1750,1550,2500,.62,.02)],suave(k,.1),b,.42,.42),.8)
    def B(t,T): b=aguja(traza(RU_,.45+.12*t/T)[0],giro(t+1)); return fin(carta([(0,1250,2350,1700,.62,.03),(1,1130,2420,1250,.70,-.05)],suave(t/T,.1),b,.45,.5),.8)
    return dos(t,D,.52,A,B,.5)
@plano
def D02c(t,D):
    k=suave(t/D,.1); im,d,c=mar('v2c',k,t); r,z=balanceo(t*.7,1,1); return fin(bruma_mar(pega(im,d,c,'dundo',(7985+2.5*t,29520,z*3),100.,20,r*.8,agua=.5+20/72.2-.012,t=t,exp=.42,bru=mz(.10,.40,sm(.1,1,k)),col=(.29,.325,.36),),d,t,mz(.20,.55,k),(.31,.345,.375)),.75)
def bruma_mar(im,d,t,f,col=(.40,.44,.47)): n=niebla2(t,3.4,7,60,6); a=np.clip(sm(60,900,d)*f*(.55+.9*n),0,.96)[...,None]; return im*(1-a)+np.array(col,f32)*a
@plano
def D02d(t,D): # el relámpago descubre la pared
    k=suave(t/D,.1); im=aire('v2d',k,t,ss=1); im=im*mz(.55,.8,k); im,f=rayo(im,t,[D*.48,D*.86],fz=.55); return fin(lluvia(im,t,.22,.30),.8)
@plano
def D02e(t,D): # el barco retrocede hasta la grieta
    k=suave(t/D,.1); im,d,c=mar('v2e',k,t,ss=1); q=ease(t/D*1.05); x,y=mz(11795,PAL[0]-4,q),mz(18800,18660,q); r,z=balanceo(t*.8,2,1.6); im=pega(im*.9,d,c,'dundo',(x,y,-2-3*q+z),100.,20,r+.05*q,agua=.5+20/72.2-.012,t=t,exp=.42,bru=.12,col=(.16,.20,.25),tin=(.8,.95,1.15)); im,f=rayo(im,t,[D*.18,D*.72],fz=.8); return fin(lluvia(im,t,.20,.30),.8)
@plano
def D02f(t,D): k=suave(t/D,.1); im,d,c=mar('v2f',k,t,ss=1); return fin(lluvia(palos(im,d,c,t,1.3),t,.18,.30),.8)
@plano
def D02g(t,D): # el palo, el vacío y la pared
    k=suave(t/D,.1); im,d,c=mar('v2h',k,t,ss=1); im=palos(im,d,c,t,1.4,.06); im,f=rayo(im,t,[D*.40],fz=.6); return fin(lluvia(im,t,.18,.30),.8)
@plano
def D02h(t,D): # el cuchillo
    k=suave(t/D,.1); im,d,c=mar('v2h',1-.25*k,t+9,ss=1); im=palos(im*.9,d,c,t+9,1.2,.06); T=D*.72
    if t>T:
        s=t-T; y=330+.5*1500*s*s; x=1010+60*s
        if y<1100: g=(.35+.65*abs(math.sin(s*17)))*1.2; m=np.zeros((H,W),np.uint8); a=s*9; cv2.line(m,(int((x-11*math.cos(a))*8),int((y-11*math.sin(a))*8)),(int((x+11*math.cos(a))*8),int((y+11*math.sin(a))*8)),255,3,cv2.LINE_AA,3); m=m.astype(f32)/255; im=im+((m+cv2.GaussianBlur(m,(0,0),5)*3)*g)[...,None]*np.array([.85,.95,1.05],f32)
    return fin(lluvia(im,t+9,.16,.30),.8)
@plano
def D02i(t,D): k=suave(t/D,.1); im,d,c=mar('v2i',k,t,ss=1); im=palos(im*mz(.85,1.05,k),d,c,t,1.4,.15); return fin(im,.8)
