import numpy as np, wave, sys
SR=44100
def r(f):
    w=wave.open(f);return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float).reshape(-1,2)
def wr(f,a):
    w=wave.open(f,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR)
    w.writeframes(np.clip(a,-32767,32767).astype(np.int16).tobytes());w.close()
pop=r('c3/pops.wav')[int(0.05*SR):int(0.33*SR)]
d=sys.argv[1]; dur=float(sys.argv[2]); N=int(dur*SR)
times=[float(x) for x in open(sys.argv[3]).read().replace('\n',',').split(',') if x.strip()]
p=np.zeros((N,2))
for t in times:
    i=int(t*SR); n=min(len(pop),N-i)
    if n>0: p[i:i+n]+=pop[:n]
wr(d+'/pops.wav',p)
for k in '12':
    m=r(d+f'/music{k}.wav')[:N]
    wr(d+f'/m{k}.wav',0.85*m+p)
