# CLAUDE-LEAD v12: 5 short sounds, made by calculation (no foreign rights). 44.1 kHz mono
import numpy as np,wave,sys,os
R=44100; rng=np.random.default_rng(7)
def env(n,a,d): t=np.arange(n)/R; return np.minimum(1,t/a)*np.exp(-t/d)
def sweep(f0,f1,n): return np.sin(2*np.pi*np.cumsum(np.geomspace(f0,f1,n))/R)
def noise(n,k): x=rng.standard_normal(n); return np.convolve(x,np.ones(k)/k,'same')*np.sqrt(k)
def tone(f,n,d,parts=(1,.5,.25,.12)): t=np.arange(n)/R; return sum(p*np.sin(2*np.pi*f*(i+1)*t) for i,p in enumerate(parts))*np.exp(-t/d)*np.minimum(1,t/.006)
def mix(sec,*xs):
    o=np.zeros(int(sec*R))
    for at,x in xs: i=int(at*R); m=min(len(x),len(o)-i); o[i:i+m]+=x[:m]
    return o
def save(name,x,vol=.8):
    x=x*np.minimum(1,np.arange(len(x))[::-1]/(R*.05)); x=np.tanh(1.3*x/np.max(np.abs(x)))*vol; w=wave.open(name,'wb'); w.setparams((1,2,R,0,'NONE','')); w.writeframes((x*32000).astype('<i2').tobytes()); w.close()
o=sys.argv[1]; os.makedirs(o,exist_ok=True); n=lambda s:int(s*R)
rise=noise(n(.45),30)*np.linspace(0,1,n(.45))**2*.5
boom=sweep(110,38,n(1.1))*env(n(1.1),.004,.35)*1.2+noise(n(1.1),60)*env(n(1.1),.002,.10)*.5
save(o+'/bilelyugi_vexset.wav',mix(1.7,(0,rise),(.02,sweep(180,520,n(.42))*np.linspace(0,.25,n(.42))),(.44,boom),(.44,tone(146.8,n(1.1),.5)*.22),(.44,tone(174.6,n(1.1),.5)*.2),(.44,tone(220,n(1.1),.5)*.18)))
save(o+'/bilelyugi_vexland.wav',mix(.5,(0,sweep(160,55,n(.4))*env(n(.4),.002,.10)),(0,noise(n(.2),12)*env(n(.2),.001,.03)*.35),(.02,tone(587,n(.4),.12)*.10)),.6)
save(o+'/bilelyugi_ability.wav',mix(1.1,(0,noise(n(.25),10)*env(n(.25),.05,.08)*.3),(.08,tone(392,n(.9),.25)*.3),(.16,tone(587.3,n(.9),.3)*.3),(.24,tone(784,n(.8),.35)*.3)),.65)
save(o+'/bilelyugi_pyramid.wav',mix(1.6,(0,sweep(70,48,n(1.0))*env(n(1.0),.02,.4)),(0,noise(n(.9),90)*env(n(.9),.05,.3)*.6),(.25,tone(220,n(1.2),.5)*.2),(.40,tone(277.2,n(1.1),.5)*.2),(.55,tone(329.6,n(1.0),.5)*.2)),.7)
save(o+'/bilelyugi_summa.wav',mix(2.0,*[(i*.09,tone(f,n(1.2),.3)*.18) for i,f in enumerate((261.6,329.6,392,523.3,659.3,784))],(.60,boom[:n(1.0)]),(.60,tone(523.3,n(1.3),.7)*.25),(.60,tone(659.3,n(1.3),.7)*.22),(.60,tone(784,n(1.3),.7)*.2)))
