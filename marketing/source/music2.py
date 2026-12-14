"""Second original track: bright marimba/bell pop, 124 bpm, with claps."""
import numpy as np, wave, sys
SR=44100; DUR=float(sys.argv[2]); BPM=124; beat=60/BPM; N=int(SR*DUR)
out=np.zeros(N)
hz=lambda n:440*2**((n-69)/12)
def add(s,at):
    i=int(at*SR)
    if i>=N: return
    j=min(N,i+len(s)); out[i:j]+=s[:j-i]
def marimba(f,d,a):
    t=np.arange(int(SR*d))/SR
    return a*np.minimum(1,t*800)*(np.sin(2*np.pi*f*t)*np.exp(-t*9)+0.5*np.sin(2*np.pi*4*f*t)*np.exp(-t*30))
def bell(f,d,a):
    t=np.arange(int(SR*d))/SR
    return a*np.exp(-t*4)*np.minimum(1,t*600)*(np.sin(2*np.pi*f*t)+0.3*np.sin(2*np.pi*2.76*f*t)*np.exp(-t*6))
def bass(f,d,a=0.3):
    t=np.arange(int(SR*d))/SR
    return a*np.exp(-t*5)*np.minimum(1,t*300)*np.tanh(1.5*np.sin(2*np.pi*f*t))
rng=np.random.default_rng(3)
def clap(a=0.12):
    t=np.arange(int(SR*0.12))/SR; n=rng.standard_normal(len(t)); n=np.diff(n,prepend=0)
    env=np.exp(-t*40)+0.6*np.exp(-np.maximum(0,t-0.012)*40)*(t>0.012)
    return a*n*env
def kick(a=0.5):
    t=np.arange(int(SR*0.22))/SR; f=45+110*np.exp(-t*35)
    return a*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*12)
def shaker(a=0.03):
    t=np.arange(int(SR*0.04))/SR; n=np.diff(rng.standard_normal(len(t)),prepend=0); return a*n*np.exp(-t*80)
# F major: F - Dm - Bb - C
chords=[(41,[65,69,72]),(38,[62,65,69]),(46,[65,70,74]),(48,[64,67,72])]
mel=[[77,81,84,81,79,77,79,81],[74,77,81,77,76,74,72,74],[74,77,82,81,79,77,74,77],[76,79,84,82,81,79,76,79]]
t0=0.0;bar=0
while t0<DUR:
    root,tri=chords[bar%4]
    for b in range(4):
        tb=t0+b*beat
        add(kick(),tb)
        if b in (1,3): add(clap(),tb)
        for k in range(4): add(shaker(0.035 if k%2 else 0.02),tb+k*beat/4)
        add(bass(hz(root),beat*0.45),tb); add(bass(hz(root+12),beat*0.4,0.18),tb+beat/2)
    for n in tri: add(bell(hz(n),beat*3.5,0.045),t0)
    for k,n in enumerate(mel[bar%4]):
        if bar%8>=4 and k%2: n+=0  # keep
        add(marimba(hz(n),beat*0.8,0.16),t0+k*beat/2)
    t0+=4*beat;bar+=1
fi=int(0.2*SR);fo=int(1.5*SR)
out[:fi]*=np.linspace(0,1,fi);out[-fo:]*=np.linspace(1,0,fo)
out=out/np.max(np.abs(out))*0.5
w=wave.open(sys.argv[1],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR)
w.writeframes((np.stack([out,out],1)*32767).astype(np.int16).tobytes());w.close()
