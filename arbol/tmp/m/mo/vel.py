# vel.py video.mp4 : velocidad de la imagen fotograma a fotograma (flujo óptico, mediana en px de 1920) y paradas
import sys,subprocess,numpy as np,cv2
f=sys.argv[1]; p=subprocess.run(['ffmpeg','-v','error','-i',f,'-vf','scale=480:270','-pix_fmt','gray','-f','rawvideo','-'],capture_output=True).stdout; a=np.frombuffer(p,np.uint8).reshape(-1,270,480); V=[]
for i in range(len(a)-1):
    fl=cv2.calcOpticalFlowFarneback(a[i],a[i+1],None,.5,4,25,2,7,1.5,0); m=np.hypot(fl[...,0],fl[...,1])*4; g=cv2.GaussianBlur(np.abs(cv2.Laplacian(a[i],cv2.CV_32F)),(0,0),6); w=g>np.percentile(g,40); V.append((np.median(m[w]),np.percentile(m[w],85)))
V=np.array(V); s=np.convolve(V[:,1],np.ones(5)/5,'same'); print('p85 px/fot cada 0,33 s:'); print(' '.join(f'{x:.1f}' for x in s[::10])); 
ac=np.abs(np.diff(s)); print('tirones',[(round(i/30,2),round(float(ac[i]),1)) for i in np.argsort(-ac)[:8]])
b=s<1.0; i=0
while i<len(b):
    if b[i]:
        j=i
        while j<len(b) and b[j]: j+=1
        if j-i>=6: print(f'PARADA {i/30:.2f}-{j/30:.2f}')
        i=j
    i+=1
