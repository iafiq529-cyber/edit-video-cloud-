import soundfile as sf, numpy as np, sys
from scipy.signal import stft, find_peaks
for f in sys.argv[1:]:
    x,sr=sf.read(f); x=x if x.ndim==1 else x.mean(1)
    fr,t,Z=stft(x,sr,nperseg=2048,noverlap=1536); P=np.abs(Z)**2
    tot=P.sum(0)+1e-12
    low=P[fr<150].sum(0)/tot; mid=P[(fr>=150)&(fr<4000)].sum(0)/tot; hi=P[fr>=4000].sum(0)/tot
    rms=np.sqrt(np.convolve(x**2,np.ones(sr//2)/(sr//2),'same'))
    seg=[20*np.log10(rms[int(i*sr):int((i+1)*sr)].mean()+1e-9) for i in range(int(len(x)/sr))]
    # onset envelope & tempo regularity
    flux=np.maximum(np.diff(np.log(P+1e-10),axis=1),0).sum(0); flux=(flux-flux.mean())/flux.std()
    hop=(2048-1536)/sr; ac=np.correlate(flux,flux,'full')[len(flux)-1:]; ac/=ac[0]
    lags=np.arange(len(ac))*hop; m=(lags>0.3)&(lags<1.2)
    k=np.argmax(ac[m]); bpm=60/lags[m][k]
    print(f"{f.split('/')[-1]:14s} peak={20*np.log10(np.abs(x).max()):.1f}dB  low<150={low.mean():.2f} mid={mid.mean():.2f} hi={hi.mean():.2f}  tempo≈{bpm:.0f}bpm  pulse-strength={ac[m][k]:.2f}")
    print('   rms dB/s:',' '.join(f'{v:.0f}' for v in seg))
