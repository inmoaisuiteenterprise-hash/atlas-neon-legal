"""hojas.py: láminas compuestas con recortes reales (los diez meses escritos en el zodiaco)"""
import sys; sys.path.insert(0,'.'); from pl import *; from docs import base
M=[(126,.482,.452,.045),(127,.567,.602,.062),(129,.3520,.1712,.0100),(129,.5762,.1668,.0145),(129,.7885,.1772,.0140),(130,.3725,.3280,.030),(130,.7440,.3120,.034),(131,.5650,.6225,.074),(132,.4400,.6820,.080),(133,.5800,.6285,.066)]
im=base(3200,2400,3).astype('f4'); K=np.zeros(im.shape[:2],'f4'); C=[]
for i,(n,x,y,w) in enumerate(M):
    p=pag(Y(n),plano=True); a=p.rgb.astype('f4').mean(2); x0,y0,x1,y1=[int(v*p.w) for v in (x-w/2,y-w*.23,x+w/2,y+w*.23)]; q=a[y0:y1,x0:x1]; q=cv2.resize(q,(620,int(620*(y1-y0)/(x1-x0))),interpolation=cv2.INTER_CUBIC); f=B(q,70); q=np.clip((f*.90-q)/(f*.36),0,1); hh,ww=q.shape; yy,xx=np.mgrid[0:hh,0:ww]; q*=sm(0,60,np.minimum(np.minimum(xx,ww-xx),np.minimum(yy,hh-yy)).astype('f4')); j=i+2; cx,cy=430+780*(j%4),430+770*(j//4); K[cy-hh//2:cy-hh//2+hh,cx-ww//2:cx-ww//2+ww]=q; C.append((cx/3200,cy/3200))
im=im*(1-K[...,None]*.88)+np.array((40,26,18))*K[...,None]*.88; cv2.imwrite(TX+'meses.png',im[...,::-1].astype('u1')); print(C)
cv2.imwrite('/tmp/w/a.jpg',cv2.resize(im[...,::-1].astype('u1'),(1200,900)))
