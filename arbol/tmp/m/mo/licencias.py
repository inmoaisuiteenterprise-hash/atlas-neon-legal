# Registro de licencias a partir de lo que cada plano ha abierto de verdad (usos/*.txt)
import csv,glob,json,re
M='/tmp/m/'
reg=json.load(open(M+'clips/registro.json')); idx=json.load(open(M+'fo/idx.json'))
inv={}
for r in csv.DictReader(open('/mnt/project-files/naufragios_1864/inventario_imagenes.csv',encoding='utf-8-sig')):
    m=re.search(r'Tour du monde - 20\.djvu p\.(\d+)',r['archivo'])
    if m: inv[int(m[1])]=r
per={}
for l in open(M+'perros/origen.txt'):
    a=l.strip().split('|'); per[a[0]]=a
us=set()
for f in glob.glob(M+'usos/*.txt'): us|={l.strip() for l in open(f) if l.strip()}
cod=''.join(open(f).read() for f in glob.glob(M+'mo/cap*.py')+[M+'mo/dosplanos.py']) # manda lo que nombra el código final, no las pruebas
us={u for u in us if not u.startswith('clip')}|{'clip '+k for k in reg if "'"+k+"'" in cod}
filas=[];falta=[]
for u in sorted(us):
    t,k=u.split(' ',1)
    if t=='clip':
        r=reg.get(k)
        if not r: falta.append(u); continue
        filas.append(['Vídeo',r['titulo'].replace('File:',''),r['autor'],r['fecha'],r['licencia'],r['pagina'],'Recortado y con el color cambiado'])
    elif k.startswith('/'):
        a=per.get(k.split('/')[-1])
        if not a: falta.append(u); continue
        filas.append(['Grabado',a[1]+' · '+a[4],a[2],a[3],a[6],a[5],'Recortado'])
    elif k[0]=='c':
        n=int(k[1:]); r=inv.get(n)
        filas.append(['Grabado',(r['que_es'] if r else 'Lámina o página de Raynal')+f' · Le Tour du monde, tomo 20, pág. {n} del archivo','Alphonse de Neuville y otros (Raynal, 1869)','1869','Dominio público',f'https://commons.wikimedia.org/wiki/File:Le_Tour_du_monde_-_20.djvu?page={n}','Recortado'])
    else:
        r=idx.get(str(int(k[1:])))
        if not r: falta.append(u); continue
        filas.append(['Fotografía o documento',r['que_es'],r['autor_o_credito'],r['fecha'],r['licencia_segun_la_fuente'],r['enlace'],'Recortado y con el color cambiado; '+r['estado']])
filas+=[['Datos de la Tierra','Copernicus DEM GLO-30','DLR e.V. / Airbus Defence and Space / UE y ESA','2010–2018','Licencia Copernicus DEM (crédito obligatorio)','https://dataspace.copernicus.eu','Relieve de los vuelos'],
['Datos de la Tierra','Sentinel-2','Contains modified Copernicus Sentinel data 2018–2023','2018–2023','Libre con crédito obligatorio','https://dataspace.copernicus.eu','Color de los vuelos']]
S='/tmp/m/lic/registro_licencias.csv'
w=csv.writer(open(S,'w',newline='',encoding='utf-8-sig')); w.writerow(['tipo','titulo','autor','fecha','licencia','enlace','uso']); w.writerows(filas)
print(len(filas),'FALTAN',falta)
for f in filas:
    if 'blic' not in f[4]: print(f[0],'|',f[1][:50],'|',f[2][:40],'|',f[4],'|',f[6][-10:])
