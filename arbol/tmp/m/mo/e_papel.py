# papeles sobre la mesa: VAR tele (certificado y telegrama), dia (diario del segundo oficial), lib (libreta de la familia)
from kit import *; import mesa3d; mesa3d.T='/tmp/m/dun/'; limpia(); q=os.environ['VAR']
ME=madera('mesa',(.016,.007,.004),(.075,.032,.015),.55,(.22,.5),(1.,9.,1.)); caja(16,11,.4,ME,(0,1.2,-.2),b=.05)
if q=='tele':
    for i,(x,y,g) in enumerate(((-1.35,.55,9),(1.1,.75,-7),(-.35,.35,2))): papel('certificado.png',1.55,(x,y,.012*i),g,.012,.05,i+2)
    if os.environ.get('SIN')!='1': papel('telegrama.png',1.75,(.15,-.35,.07),-5,.02,.10,9)
    camara((.10,-2.75,2.45),(.05,-.08,.05),46,f=11,foco=(.1,-.4,.1))
elif q=='aviso':
    papel('aviso.png',1.95,(.05,.0,.05),-4,.02,.10,9); camara((.12,-2.35,2.35),(.05,-.02,.05),46,f=11,foco=(.1,-.1,.1))
elif q=='cita':
    papel('cita.png',2.0,(-.02,.0,.05),3,.02,.08,5); camara((.10,-2.30,2.15),(.02,.03,.05),46,f=11,foco=(.0,.0,.1))
elif q=='reg':
    papel('registro.png',2.75,(.0,.0,.05),-3,.02,.06,7); camara((.10,-2.5,2.1),(.02,.02,.05),46,f=11,foco=(.0,.0,.1))
else:
    libro_abierto('dia_i.png' if q=='dia' else 'lib_i.png','dia_d.png' if q=='dia' else 'lib_d.png',1.5,(-.1,0,0),4 if q=='dia' else -5,.30,(.05,.02,.012) if q=='dia' else (.03,.045,.05),3); pluma((1.95,-.35,.05),24)
    camara((.55,-2.55,2.15),(.45,.02,.25),46,f=11,foco=(.6,-.1,.3))
lam=[foco((-2.1,2.2,2.9),(.2,0,0),120,(1.,.74,.44),.28)]; frio=[foco((3.4,-.6,3.8),(0,0,0),75,(.50,.68,1.),1.8)]
dispara('pap_'+q+('0' if os.environ.get('SIN')=='1' else ''),dict(lam=lam,frio=frio))
