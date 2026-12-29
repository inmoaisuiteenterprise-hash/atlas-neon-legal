import sys,subprocess,cv2,numpy as np
L=[]
for a in sys.argv[2:]: subprocess.run(['python3','/tmp/m/dun/ver.py',*a.split(',')],check=True,stdout=subprocess.DEVNULL); L.append(cv2.resize(cv2.imread('/tmp/w/v.jpg'),(790,444)))
n=int(sys.argv[1])
while len(L)%n: L.append(L[-1]*0)
cv2.imwrite('/tmp/w/v.jpg',np.vstack([np.hstack(L[i:i+n]) for i in range(0,len(L),n)]))
