"""palabras.py: recorta palabras y renglones reales de una página (cajas en 0..1 del ancho). Escribe /tmp/voy/tx/pal_<pag>.json"""
import sys,json,cv2,numpy as np; from voy import pag
def saca(n,x0=.0,x1=1.,y0=0.,y1=9.,u=150):
    p=pag(n,plano=True); I=(p.ink>u).astype(np.uint8); w=p.w; m=np.zeros_like(I); m[int(y0*w):int(min(y1,p.asp)*w),int(x0*w):int(x1*w)]=1; I*=m; g=int(w*.0036); d=cv2.dilate(I,np.ones((3,g*2+1),np.uint8)); k,l,s,c=cv2.connectedComponentsWithStats(d); R=[]
    for i in range(1,k):
        x,y,a,b,_=s[i]; x+=g; a-=2*g
        if a>w*.022 and w*.009<b<w*.05 and a<w*.16 and _>a*b*.12: R.append([x/w,y/w,(x+a)/w,(y+b)/w])
    return R
if __name__=='__main__':
    for n in sys.argv[1:]:
        R=saca(n); json.dump(R,open('/tmp/voy/tx/pal_%s.json'%n,'w')); p=pag(n,plano=True); a=p.rgb.copy()
        for k,r in enumerate(R): q=[int(v*p.w) for v in r]; cv2.rectangle(a,(q[0],q[1]),(q[2],q[3]),(220,0,0),3); cv2.putText(a,str(k),(q[0],q[1]+4),0,.9,(0,0,220),2)
        cv2.imwrite('/tmp/w/pal_%s.jpg'%n,a[...,::-1]); print(n,len(R),p.asp)
