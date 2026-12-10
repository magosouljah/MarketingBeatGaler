import sys, wave, numpy as np
base=sys.argv[1]
for name in sys.argv[2:]:
    d=f"{base}/analisis/{name}"
    w=wave.open(f"{d}/audio.wav"); sr=w.getframerate(); ch=w.getnchannels(); sw=w.getsampwidth()
    x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16 if sw==2 else np.int32).astype(float)
    x=x.reshape(-1,ch).mean(1); x/=np.abs(x).max()+1e-9
    hop=512; n=2048
    frames=np.lib.stride_tricks.sliding_window_view(x,n)[::hop]*np.hanning(n)
    S=np.abs(np.fft.rfft(frames,axis=1))
    S=np.log1p(10*S)
    flux=np.maximum(0,np.diff(S,axis=0)).sum(1); flux=np.r_[0,flux]
    # low band (kick) flux
    freqs=np.fft.rfftfreq(n,1/sr); lb=freqs<150
    lflux=np.r_[0,np.maximum(0,np.diff(S[:,lb],axis=0)).sum(1)]
    t=np.arange(len(flux))*hop/sr
    def peaks(f,k=1.5,win=7):
        thr=np.convolve(f,np.ones(31)/31,'same')*k
        p=[i for i in range(win,len(f)-win) if f[i]==f[i-win:i+win+1].max() and f[i]>thr[i]]
        # min distance 0.1s
        out=[]
        for i in p:
            if not out or t[i]-t[out[-1]]>0.1: out.append(i)
        return np.array(out)
    on=t[peaks(flux)]; kick=t[peaks(lflux,1.8)]
    # tempo via autocorr of flux
    f=flux-flux.mean(); ac=np.correlate(f,f,'full')[len(f)-1:]
    lags=np.arange(len(ac))*hop/sr
    m=(lags>60/200)&(lags<60/60)
    bp=lags[m][ac[m].argmax()]; bpm=60/bp
    cuts=np.loadtxt(f"{d}/cortes.txt",ndmin=1)
    # cluster cuts within 0.25s
    cl=[]
    for c in cuts:
        if not cl or c-cl[-1][-1]>0.25: cl.append([c])
        else: cl[-1].append(c)
    starts=np.array([c[0] for c in cl])
    def near(ts,ref): return np.array([np.abs(ref-v).min() for v in ts])
    dk=near(starts,kick); do=near(starts,on)
    rng=np.random.default_rng(0); rnd=rng.uniform(0.3,59.5,2000)
    rk=near(rnd,kick); ro=near(rnd,on)
    dur=len(x)/sr
    print(f"== {name} dur={dur:.1f}s bpm~{bpm:.1f} (beat {bp:.3f}s) onsets={len(on)} kicks={len(kick)}")
    print(f" cortes={len(cuts)} grupos={len(cl)} inicios={np.round(starts,2).tolist()}")
    print(f" grupo->kick: mediana {np.median(dk)*1000:.0f}ms, <=70ms {np.mean(dk<=0.07)*100:.0f}% (azar {np.mean(rk<=0.07)*100:.0f}%)")
    print(f" grupo->onset: mediana {np.median(do)*1000:.0f}ms, <=50ms {np.mean(do<=0.05)*100:.0f}% (azar {np.mean(ro<=0.05)*100:.0f}%)")
    # cuts per segment of 5s
    seg=[int(((cuts>=a)&(cuts<a+5)).sum()) for a in range(0,60,5)]
    print(" cortes/5s:",seg)
    # loudness per 2s (RMS dB)
    r=[20*np.log10(np.sqrt(np.mean(x[int(a*sr):int((a+2)*sr)]**2))+1e-9) for a in range(0,60,2)]
    print(" rms dB/2s:",[round(v) for v in r])
    print(" kicks first 10s:",np.round(kick[kick<10],2).tolist())
