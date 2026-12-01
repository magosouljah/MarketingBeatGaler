#!/usr/bin/env python3
"""Diseno sonoro propio de B-C1 (sintesis, sin librerias de terceros):  python3 tools/make_sfx.py  -> project/assets/sfx/*.wav"""
import numpy as np, wave
from pathlib import Path
from scipy.signal import butter, sosfilt
SR=48000; OUT=Path(__file__).resolve().parent.parent/"project/assets/sfx"; OUT.mkdir(parents=True,exist_ok=True); rng=np.random.default_rng(7)
tt=lambda d:np.arange(int(d*SR))/SR
def bp(x,lo,hi): return sosfilt(butter(2,[lo,hi],btype="band",fs=SR,output="sos"),x)
def lp(x,f): return sosfilt(butter(2,f,btype="low",fs=SR,output="sos"),x)
def hp(x,f): return sosfilt(butter(2,f,btype="high",fs=SR,output="sos"),x)
def sweep(f0,f1,d,curve=1.0):
    t=tt(d); f=f0*(f1/f0)**((t/d)**curve); return np.sin(2*np.pi*np.cumsum(f)/SR)
def save(name,x,peak=.9):
    x=np.asarray(x,float); x=x/max(1e-9,np.abs(x).max())*peak; n=int(.004*SR); x[:n]*=np.linspace(0,1,n); x[-n:]*=np.linspace(1,0,n)
    with wave.open(str(OUT/name),"wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype("<i2").tobytes())
# congelado: crujido digital corto
t=tt(.22); n=rng.standard_normal(len(t)); n=np.repeat(n[::14],14)[:len(t)]; save("glitch.wav",np.sign(n)*np.abs(n)**.5*np.exp(-t*16)*(1+.8*np.sign(np.sin(2*np.pi*55*t))))
# disco duro: dos chasquidos y el motor apagandose
t=tt(1.1); x=np.zeros(len(t))
for a in (.0,.11,.24): i=int(a*SR); k=tt(.03); x[i:i+len(k)]+=bp(rng.standard_normal(len(k)),1800,5200)*np.exp(-k*160)*1.6
m=sweep(760,90,1.1,.7)*(.5+.5*np.sin(2*np.pi*38*t))*np.exp(-t*2.6)*.5; save("hdd.wav",x+m+.3*lp(rng.standard_normal(len(t)),700)*np.exp(-t*3))
# error del sistema: dos notas que bajan, timbre de campana suave
def bell(f,d,dec=7):
    t=tt(d); return (np.sin(2*np.pi*f*t+1.6*np.sin(2*np.pi*f*2.01*t)*np.exp(-t*9))+.4*np.sin(2*np.pi*f*3*t)*np.exp(-t*14))*np.exp(-t*dec)
x=np.zeros(int(.75*SR)); a=bell(622,.5); b=bell(415,.6); x[:len(a)]+=a; i=int(.13*SR); x[i:i+len(b)]+=b*1.1; save("error.wav",x)
x=bell(415,.28,12); save("error2.wav",x)
# golpes graves
def thud(f0,f1,d,noise=.25):
    t=tt(d); k=tt(.02); x=sweep(f0,f1,d,.5)*np.exp(-t*(5/d)); x[:len(k)]+=noise*hp(rng.standard_normal(len(k)),1500)*np.exp(-k*220); return x
save("thud.wav",thud(120,42,.32)); save("pop.wav",thud(210,70,.16,.5)); save("whomp.wav",thud(78,30,.9,.05)+.5*lp(rng.standard_normal(int(.9*SR)),160)*np.sin(np.pi*tt(.9)/.9)**2)
# tambor: parche + bordon, y un segundo toque mas suave
t=tt(.42); d=sweep(230,120,.42,.4)*np.exp(-t*11)+.55*bp(rng.standard_normal(len(t)),900,6500)*np.exp(-t*24); d2=np.zeros(len(t)+int(.15*SR)); d2[:len(t)]+=d; d2[int(.15*SR):]+=.45*d; save("drum.wav",d2)
# brillo de "nuevo"
x=np.zeros(int(.7*SR))
for k,f in enumerate((1568,2093,2637,3136)): b=bell(f,.45,9); i=int(k*.045*SR); x[i:i+len(b)]+=b*(.8**k)
save("sparkle.wav",x)
# toques suaves (aparicion de archivos / tarjetas que aterrizan)
for k,f in enumerate((520,660,780,880)): t=tt(.07); save(f"tick{k}.wav",np.sin(2*np.pi*f*t)*np.exp(-t*70)+.2*hp(rng.standard_normal(len(t)),3000)*np.exp(-t*300))
# caida: silbido que baja
t=tt(.5); save("drop.wav",sweep(880,150,.5,.8)*np.sin(np.pi*t/.5)**1.5*.6+.4*bp(rng.standard_normal(len(t)),300,1800)*np.sin(np.pi*t/.5)**2)
# tension: zumbido grave con aire que crece (se recorta en la mezcla)
t=tt(9.5); dr=(np.sin(2*np.pi*46.25*t)+.6*np.sin(2*np.pi*69.3*t+np.sin(2*np.pi*.3*t))+.35*np.sin(2*np.pi*92.6*t))*(.75+.25*np.sin(2*np.pi*.9*t)); air=bp(rng.standard_normal(len(t)),350,2400)*.12*(t/9.5)**2
save("drone.wav",dr+air,.8)
# subida hacia el regreso del beat y barrido de aire para la camara
t=tt(.9); save("riser.wav",bp(rng.standard_normal(len(t)),500,9000)*(t/.9)**3+.5*sweep(180,1400,.9,2)*(t/.9)**3)
def whoosh(d,lo,hi,pk=.55):
    t=tt(d); env=np.where(t<pk*d,(t/(pk*d))**2.2,((d-t)/((1-pk)*d))**1.6); n=rng.standard_normal(len(t)); f=lo*(hi/lo)**np.sin(np.pi*t/d); out=np.zeros(len(t)); B=512
    for i in range(0,len(t)-B,B//2):   # filtro paso banda que se desplaza (ventanas solapadas)
        c=f[i]; seg=bp(n[max(0,i-B):i+B],c*.6,min(c*1.7,SR/2-200))[-B:]; out[i:i+B]+=seg*np.hanning(B)
    return out*env
save("whoosh_soft.wav",whoosh(.55,500,2600)); save("whoosh_long.wav",whoosh(.85,300,4200,.6)); save("whoosh_low.wav",whoosh(.5,200,1100))
# candado: deslizamiento corto, golpe metalico con cuerpo y cola brillante
t=tt(.9); k=tt(.03); x=np.zeros(len(t)); x[:len(k)]+=bp(rng.standard_normal(len(k)),2200,7000)*np.exp(-k*130)*1.3
for f,a,dc in ((1180,1,26),(1765,.7,30),(2890,.5,34),(4310,.3,42),(640,.6,20)): x+=a*np.sin(2*np.pi*f*t)*np.exp(-t*dc)
x+=1.3*sweep(110,48,.9,.4)*np.exp(-t*13)
sh=np.zeros(len(t))
for f in (2093,3136,4186): sh+=np.sin(2*np.pi*f*t)*np.exp(-t*5)*.07
save("lock.wav",x+sh*np.clip((t-.05)/.1,0,1))
t=tt(.09); save("slide.wav",bp(rng.standard_normal(len(t)),1500,6000)*(t/.09)**2)
print("sfx:",len(list(OUT.glob('*.wav'))))
