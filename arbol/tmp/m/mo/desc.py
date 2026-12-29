import json
TL={r['id']:r for r in json.load(open('/tmp/m/tl.json'))}
CH=[('D01a','Llega un bote y nadie reconoce a los que vienen'),('D02a','El Dundonald: de Sídney a un acantilado sin nombre'),('D03a','Dieciséis en la roca. ¿O fueron diecisiete?'),('D04a','La comida existe, pero en la isla de enfrente'),('D05a','Un fuego que no puede apagarse y casas bajo tierra'),('D06a','Un bote de ramas, lona y agujas de hueso'),('D07a','Seis cerillas para cruzar el mar'),('D08a','Un barco viene directo hacia la isla'),('D09a','Una brasa viaja en una cesta de lona'),('D10a','El poste con letras en medio del monte'),('D11a','Por qué no los reconocieron'),('D12a','254 días después'),('D13a','Lo que encontraron junto al mar')]
f=lambda s:f'{int(s//60):02d}:{int(s%60):02d}'
c='\n'.join(f"{f(TL[i]['a']/30)} {t}" for i,t in CH)
t=f'''En 1907, quince náufragos vivieron más de siete meses en una isla sin un solo árbol del que sacar una tabla. Tenían comida, ropa y un bote esperándolos, pero en la isla de enfrente, a más de seis kilómetros de mar.

El velero Dundonald se había estrellado de noche contra los acantilados de Disappointment, la isla Decepción, al sur de Nueva Zelanda. Para no morir de frío cavaron sus casas en la tierra. Para salir de allí hicieron un bote con ramas torcidas, lona y agujas de hueso.

Lo contamos con el libro de 1911 basado en el relato de Charles Eyre, la prensa de 1907 y 1908, las fotografías tomadas aquel noviembre y el relieve real de las islas medido por satélite. Cuando las fuentes no coinciden, lo decimos.

¿Crees que el barco de agosto vio el humo?

CAPÍTULOS
{c}

FUENTES PRINCIPALES
- Herbert Escott-Inman, The Castaways of Disappointment Island, Londres, 1911 (relato de Charles Eyre).
- Prensa de Nueva Zelanda, 1907 y 1908 (Papers Past).
- Museum of New Zealand Te Papa Tongarewa: fotografías de Samuel Page, noviembre de 1907.
- Departamento de Conservación de Nueva Zelanda (isla Disappointment).
- Relieve: Copernicus DEM. Costas de la carta: Natural Earth. Contains modified Copernicus Sentinel data 2018–2023.

CRÉDITOS DE IMAGEN
Fotografías históricas: Samuel Page, colección de Te Papa, números 227906, 227907, 234104, 354819, 354847, 354850 y 354901. Sin restricciones de derechos conocidas.

Vídeo, a través de Wikimedia Commons. Todos los fragmentos se han recortado y se ha cambiado su color:
- MadeiraNews, tormenta «Irene» en Madeira, CC BY 3.0
- Reza Rafizadeh, «Foggy day of hyrcanian forest of iran», CC BY 3.0
- Jeffrey Beach, «Vertical Match Strike in Super Slow Motion», CC BY 3.0
- Gregory Purifoy, National Park Service, «Valley Forge Yule Log», dominio público
- Digitura, «Misty river», CC0
@150@
Licencias: creativecommons.org/licenses/by/3.0 y by/4.0

Sonido de archivo: USC Cinema / Sunset Editorial Collection (CC0). Música original de OSCURNA.
Los vuelos sobre las islas están hechos por ordenador a partir de su relieve real. También son reconstrucciones por ordenador los barcos, los botes, los refugios, el fuego, el humo, la caseta, el poste, la cruz y los papeles. El aspecto de los objetos es nuestro; las figuras de la orilla son siluetas dibujadas.
'''
d=json.load(open('/tmp/m/clips/reg_humo-cortes1.json')); d2=json.load(open('/tmp/m/clips/reg_humo-cortes2.json')); v=(d.get('v150_0') or d2.get('v150_0')); print(v and {k:v[k] for k in('titulo','autor','licencia','pagina')})
t=t.replace('@150@\n',f"- {v['autor']}, «{v['titulo'][5:].rsplit('.',1)[0]}», {v['licencia']}\n" if v else ''); open('/tmp/w/desc.txt','w').write(t); print(t[1100:2200])
