import sys,librosa,numpy as np
y,sr=librosa.load(sys.argv[1],sr=22050)
t,b=librosa.beat.beat_track(y=y,sr=sr,units='time');print("tempo",t,"beats",np.round(b,2).tolist())
r=librosa.feature.rms(y=y,hop_length=sr//2)[0];print("rms/0.5s",np.round(r,2).tolist())
