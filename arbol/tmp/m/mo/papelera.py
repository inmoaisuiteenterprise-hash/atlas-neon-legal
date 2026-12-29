# papelera.py: hojas al trasluz, banderas y otras telas dibujadas
import sys; sys.path.insert(0,'/tmp/m/dun'); from dunlib import *
import papeles as PP_
@functools.lru_cache(4)
def _hoja(n,sem,x):
    w,h=1500,2000; im=PP_.hoja(w,h,sem,(226,214,186)); c=Image.new('L',(w,h),0); d=ImageDraw.Draw(c); d.text((w*x,h*.50),n,255,ft(ND_,920),anchor='mm'); r=np.random.default_rng(sem)
    d.text((w/2,230),'Hombres en tierra',255,ft(NI_,118),anchor='mm'); d.line((420,330,w-420,330),220,5)
    return np.asarray(PP_.tinta(im,c,(34,28,26),.9,sem),f32)/255
def _planta(a,cx,cy,e,g): 
    M=np.float32([[e*math.cos(g),-e*math.sin(g),0],[e*math.sin(g),e*math.cos(g),0]]); M[:,2]=np.array([cx,cy])-M[:,:2]@np.array([a.shape[1]/2,a.shape[0]/2]); p=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_AREA if e<.8 else 1,borderValue=(0,0,0)); m=cv2.warpAffine(np.ones(a.shape[:2],f32),M,(W,H)); return p,m
def dos_hojas(k,t):
    e=mz(.49,.53,k); a,ma=_planta(_hoja('16',51,.44),mz(585,655,k),560,e,-.045); b,mb=_planta(_hoja('17',52,.56),mz(1330,1250,k),550,e,.035); ma,mb=ma[...,None],mb[...,None]; dx=(XX/W-.5)*1.78; dy=YY/H-.48; L=(.30+1.05*np.exp(-(dx*dx+dy*dy)/.42))[...,None]*np.array([1.05,.90,.68],f32)
    f=np.array([.035,.030,.028],f32); so=cv2.GaussianBlur(cv2.warpAffine(ma[...,0],np.float32([[1,0,14],[0,1,22]]),(W,H)),(0,0),16)[...,None]; o=np.ones((H,W,3),f32)*f*(1-.7*so); o=o*(1-ma)+a*.92*L*ma; so=cv2.GaussianBlur(cv2.warpAffine(mb[...,0],np.float32([[1,0,-10],[0,1,20]]),(W,H)),(0,0),12)[...,None]
    tr=b*.92*L*(ma*(.42+.58*np.clip(a*1.08,0,1))+(1-ma)); return o*(1-.35*so)*(1-mb)+tr*mb # donde se pisan, la tinta de abajo se trasluce
