import numpy as np, scipy.signal as ss, scipy.io.wavfile as wf, json, sys
rng=np.random.default_rng(7)
FS=44100
def res(x,f,bw):
    r=np.exp(-np.pi*bw/FS);th=2*np.pi*f/FS;b=[1-r];a=[1,-2*r*np.cos(th),r*r];return ss.lfilter(b,a,x)
def voice(T,onsets,durs,f0s,vow,rate=1.0):
    y=np.zeros(int(T*FS));F={'a':(700,1200,2600),'i':(300,2300,3000),'u':(350,800,2500),'e':(500,1800,2500),'o':(450,900,2400)}
    for t0,d,f0,v in zip(onsets,durs,f0s,vow):
        n=int(d*FS);t=np.arange(n)/FS;ph=np.cumsum(2*np.pi*(f0*(1+.08*np.sin(2*np.pi*5*t)))/FS)
        src=sum(np.sin(k*ph)/k for k in range(1,25));seg=sum(res(src,f,bw) for f,bw in zip(F[v],(90,110,160)))
        env=np.minimum(1,t/.015)*np.minimum(1,(d-t)/.05);seg=seg*env
        noise=ss.lfilter(*ss.butter(2,3000/(FS/2),'high'),rng.standard_normal(n))*np.exp(-t/.02)*.5;seg=seg/np.max(np.abs(seg))+noise*.6
        i=int(t0*FS);y[i:i+n]+=seg[:max(0,len(y)-i)] if i+n>len(y) else seg
    return y/np.max(np.abs(y))*.7
def music(T,bpm=100,wide=1.0,center_snare=True):
    n=int(T*FS);t=np.arange(n)/FS;L=np.zeros(n);R=np.zeros(n)
    chords=[(220,277,330),(196,247,294),(175,220,262),(196,247,294)]
    for k in range(int(T/2)+1):
        i0=int(k*2*FS);i1=min(n,i0+2*FS)
        for f in chords[k%4]:
            for ch,det in ((L,1.004),(R,.996)):
                tt=np.arange(i1-i0)/FS;ch[i0:i1]+=ss.sawtooth(2*np.pi*f*det*tt+rng.uniform(0,6))*.07*wide
    # wide hi-hats / noise
    beat=60/bpm
    for k in range(int(T/beat)):
        i=int(k*beat*FS);m=int(.05*FS)
        if i+m<n:
            h1=ss.lfilter(*ss.butter(2,6000/(FS/2),'high'),rng.standard_normal(m))*np.exp(-np.arange(m)/FS/.012)*.25;h2=ss.lfilter(*ss.butter(2,6000/(FS/2),'high'),rng.standard_normal(m))*np.exp(-np.arange(m)/FS/.012)*.25
            L[i:i+m]+=h1;R[i:i+m]+=h2
        if k%4==0 and i+int(.2*FS)<n:  # centre kick
            m2=int(.2*FS);kick=np.sin(2*np.pi*(60+80*np.exp(-np.arange(m2)/FS/.03))*np.arange(m2)/FS)*np.exp(-np.arange(m2)/FS/.08)*.5;L[i:i+m2]+=kick;R[i:i+m2]+=kick
        if center_snare and k%4==2 and i+int(.15*FS)<n:
            m3=int(.15*FS);sn=ss.lfilter(*ss.butter(2,[1500/(FS/2),7000/(FS/2)],'band'),rng.standard_normal(m3))*np.exp(-np.arange(m3)/FS/.05)*.35;L[i:i+m3]+=sn;R[i:i+m3]+=sn
    return L,R
def make(name,T=20,n_words=24,rate=1.0,vgain=1.0,mgain=1.0,music_on=True,center_snare=True,wide=1.0):
    gap=(T-2)/n_words;on=np.array([1+k*gap+rng.uniform(0,.08) for k in range(n_words)]);du=np.full(n_words,min(.38,gap*.7/rate));f0=rng.uniform(110,230,n_words);vw=rng.choice(list('aieou'),n_words)
    V=voice(T,on,du,f0,vw)*vgain
    if music_on:
        mL,mR=music(T,wide=wide,center_snare=center_snare);mL*=mgain;mR*=mgain
        sc=np.sqrt(np.mean(V**2))/np.sqrt(np.mean((mL**2+mR**2)/2))
        mL*=sc;mR*=sc
    else: mL=mR=np.zeros_like(V)
    L=V+mL;R=V+mR;pk=max(np.max(np.abs(L)),np.max(np.abs(R)));L/=pk*1.05;R/=pk*1.05;V/=pk*1.05
    wf.write(f'{name}.wav',FS,(np.stack([L,R],1)*32767).astype(np.int16))
    # clean vocal at 16k mono for metrics
    v16=ss.resample_poly(V,160,441);wf.write(f'{name}_clean16.wav',16000,(v16*32767).astype(np.int16))
    json.dump({'onsets':on.tolist(),'durs':du.tolist()},open(f'{name}.json','w'))
if __name__=='__main__':
    make('m_wide',music_on=True,center_snare=True)           # music wide + centre snare/kick, 0 dB SNR
    make('m_nosnare',music_on=True,center_snare=False)       # wide music only
    make('m_quiet',music_on=False,vgain=.012)                # low-volume vocal, -38 dB
    make('m_rap',music_on=False,n_words=70,rate=2.0)         # fast words (~0.25 s spacing)
    make('m_speech',music_on=False)                          # clean voice
    print('ok')
