# carta náutica propia: costas de Natural Earth (dominio público) grabadas con rayado, meridianos y rosa. Capas: papel, tinta y ruta
import sys; sys.path.insert(0,'/tmp/m/dun'); from papeles import *; import json,math
W,H=4800,3300; LO0,LO1=143.,188.; my=lambda la:math.degrees(math.log(math.tan(math.pi/4+math.radians(la)/2))); K=W/(LO1-LO0); Y0=my(-29.5)
def P(lo,la): return ((lo-LO0)*K,(Y0-my(la))*K)
if __name__=='__main__':
    print('lat sur',[la for la in range(-40,-70,-1) if P(150,la)[1]<H][-1]); g=json.load(open('/tmp/w/land.json')); im=hoja(W,H,15,(222,208,176)); m=Image.new('L',(W,H),0); d=ImageDraw.Draw(m)
    for f in g['features']:
        G=f['geometry']; Q=G['coordinates'] if G['type']=='MultiPolygon' else [G['coordinates']]
        for p in Q:
            q=[P(lo+(360 if lo<0 else 0),max(-80,min(84,la))) for lo,la in p[0]]
            if len(q)>2 and max(x for x,y in q)>0 and min(x for x,y in q)<W and max(x for x,y in q)-min(x for x,y in q)<W*3: d.polygon(q,fill=255)
    t=np.asarray(m,'f4')/255; dist=cv2.distanceTransform((t<.5).astype('u1'),cv2.DIST_L2,5); e=cv2.morphologyEx((t*255).astype('u1'),cv2.MORPH_GRADIENT,np.ones((5,5),'u1')).astype('f4')/255; y,x=np.mgrid[0:H,0:W]; ti=np.maximum(e*.95,0)
    for k,r in enumerate((16,30,46,64,86,112)): ti=np.maximum(ti,(np.abs(dist-r)<1.3)*(.62-.085*k))
    ti=np.maximum(ti,t*((x+y)%15<2.2)*.34*np.clip(1-cv2.distanceTransform((t>.5).astype('u1'),cv2.DIST_L2,5)/120.,.25,1)); c=Image.new('L',(W,H),0); d=ImageDraw.Draw(c)
    for lo in range(145,188,5): X=P(lo,-40)[0]; d.line((X,0,X,H),90,2); [d.text((X+12,yy),(f'{lo}° E' if lo<=180 else f'{360-lo}° O'),170,fu('KodeMono-Medium',44)) for yy in (26,H-80)]
    for la in range(-35,-56,-5): Y=P(150,la)[1]; d.line((0,Y,W,Y),90,2); d.text((26,Y+8),f'{-la}° S',170,fu('KodeMono-Medium',44))
    cx,cy=P(152.5,-49.3); [d.ellipse((cx-R,cy-R,cx+R,cy+R),outline=200,width=w) for R,w in ((330,5),(300,2),(225,2))]
    for k in range(72): a=math.radians(k*5); R=300 if k%2 else 270; d.line((cx+330*math.sin(a),cy-330*math.cos(a),cx+R*math.sin(a),cy-R*math.cos(a)),190,3 if k%6 else 7)
    for k in range(16):
        a=math.radians(k*22.5); R=(220 if k%4==0 else 150 if k%2==0 else 95); b=.13 if k%4==0 else .11; p=lambda a,R:(cx+R*math.sin(a),cy-R*math.cos(a)); d.polygon([p(a,R),p(a+b*2.4,34),(cx,cy)],fill=220); d.line([p(a,R),p(a-b*2.4,34),(cx,cy)],220,3)
    for s,lo,la,z,f in (('AUSTRALIA',147.2,-32.6,120,'NewsreaderDisplay-Medium'),('NUEVA ZELANDA',176.6,-46.9,104,'NewsreaderDisplay-Medium'),('Mar de Tasmania',160.5,-38.4,150,'NewsreaderDisplay-Italic'),('Océano Pacífico',181.8,-50.8,150,'NewsreaderDisplay-Italic'),('Sídney',148.6,-33.98,84,'NewsreaderDisplay-Medium'),('Islas Auckland',160.6,-51.6,90,'NewsreaderDisplay-Medium')): d.text(P(lo,la),s,235,fu(f,z),anchor='mm')
    X,Y=P(151.21,-33.86); d.ellipse((X-13,Y-13,X+13,Y+13),fill=255); d.rectangle((14,14,W-14,H-14),outline=220,width=6); d.rectangle((44,44,W-44,H-44),outline=200,width=2)
    d.polygon([P(166.0,-50.55),P(166.25,-50.62),P(166.22,-50.95),P(165.95,-50.9)],fill=230); q=P(165.97,-50.60); 
    s=np.asarray(c,'f4')/255; M=np.maximum(ti,s); o=tinta(im,Image.fromarray((np.clip(M,0,1)*255).astype('u1')),(38,44,56),.86); a=np.asarray(o,'f4')*(1-t[...,None]*np.array([.10,.13,.22],'f4')); Image.fromarray(a.astype('u1')).save('/tmp/m/dun/carta.png'); o=Image.open('/tmp/m/dun/carta.png'); o.resize((2000,1375),3).save('/tmp/m/dun/ph_carta.png'); o.resize((1200,825),3).save('/tmp/w/v.jpg')
