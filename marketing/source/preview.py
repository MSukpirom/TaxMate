import sys, subprocess
sys.argv=[sys.argv[0]]+sys.argv[1:]
import clips_batch as C
from PIL import Image
n=int(sys.argv[1]); name,spec=C.CLIPS[n]
ts=[]; t=0
for sc in spec: ts.append(t+sc['dur']-0.4); t+=sc['dur']
ts.append(t+4.4)
subprocess.run(['python3','clips_batch.py',str(n),f'cb/p{n}',','.join(f'{x:.1f}' for x in ts)],check=True)
ims=[Image.open(f'cb/p{n}_{x:.1f}.jpg').resize((300,533)) for x in ts]
m=Image.new('RGB',(310*len(ims),533),'white')
for i,im in enumerate(ims): m.paste(im,(i*310,0))
m.save(f'cb/m{n}.jpg',quality=85); print(f'cb/m{n}.jpg', t+4.8)
