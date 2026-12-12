"""Trade Winds — original score in D major. Stereo 48 kHz."""
import wave
import numpy as np
from src.shots import frames

sr=48000
rng=np.random.default_rng(574)
track=np.zeros((sr*frames//60,2))
tau=2*np.pi

def place(sec,x,pan=0):
    i=int(sec*sr)
    n=min(len(x),len(track)-i)
    if n>0:
        track[i:i+n]+=x[:n,None]*np.sqrt([1-pan,1+pan])

def note(beat,key,level,style,pan=0):
    length={'pad':4.1,'pick':2.5,'bass':2.3,'bell':3.8}[style]
    t=np.arange(int(sr*length))/sr
    a=t*tau*440*2**((key-69)/12)
    if style=='pad':
        amp=(1-np.exp(-3*t))*np.minimum(1,(length-t)/1.65)
        x=sum(np.sin(a*f+.19*np.sin(24*t+pan)) for f in [.997,1.002,2.001])/4
    elif style=='pick':
        amp=(1-np.exp(-680*t))*np.exp(-2.5*t)
        x=sum(np.sin(a*k*(1+.00007*k*k))*np.exp(-k*t*.7)*np.sin(.87*k)/k for k in range(1,9))
        x+=rng.normal(size=t.size)*.1*np.exp(-90*t)
    elif style=='bell':
        amp=(1-np.exp(-42*t))*np.exp(-1.75*t)
        x=np.sin(a)+.32*np.sin(2.008*a)+.13*np.sin(4.02*a)*np.exp(-5*t)
    else:
        amp=(1-np.exp(-28*t))*np.minimum(1,(length-t)/.85)
        x=np.sin(a)+.24*np.sin(2*a)
    place(.6*beat,level*x*amp,pan)

chords=[(38,57,62,66,76),(33,57,61,64,71),(35,54,59,62,69),(31,55,59,62,69)]
order=[0,1,2,3,0,1,3,3,2,1,3,0,3,1,2,0,3,0,2,1,3,1,0,0]
melody=[74,76,78,81,78,76,74,71,69,74,76,78,81,83,81,78]
for bar,ch in enumerate(order):
    b=bar*4
    root,*tones=chords[ch]
    for j,k in enumerate(tones):
        note(b+.03*j,k-12,.064,'pad',-.72+j*.45)
    note(b,root,.124,'bass')
    for j,i in enumerate([0,1,2,1,3,1,2,1]):
        if b>=92 or (bar in [0,13,14] and j%2): continue
        note(b+j*.5+rng.random()*.014,tones[i],(.094 if j%2 else .155),'pick',(-1)**j*.43)
    if bar%4 in [0,1,3]:
        for j,d in enumerate([0,1.5,2.5]):
            if b+d<91: note(b+d,melody[(bar*3+j)%16],.061,'bell',.22)
    if 2<=bar<=21 and bar not in [13,14]:
        t=np.arange(sr//2)/sr
        for d in [0,2.5]:
            place(.6*(b+d),.21*np.sin(tau*(51*t+2.7*(1-np.exp(-37*t))))*np.exp(-11*t))
        for j in range(8):
            noise=np.diff(rng.normal(size=len(t)+1))
            place(.6*(b+.5*j),noise*(.014 if j%2 else .006)*np.exp(-35*t),.52)
        for d in [1,3]:
            place(.6*(b+d),.057*(np.sin(1180*t)+.48*rng.normal(size=len(t)))*np.exp(-26*t),-.3)
note(90,74,.08,'bell')
for ms,vol in [(296,.17),(454,.115),(751,.09),(1103,.05)]:
    delay=ms*48
    track[delay:]+=vol*track[:-delay,::-1]
for sec in [7.9,11,15,20,30,37,44,51]:
    t=np.arange(3*sr)/sr
    noise=np.convolve(rng.normal(size=len(t)),np.ones(26)/5,'same')
    place(sec-1.45,.034*noise*np.sin(t*np.pi/3)**4,-.45)
track[:12000]*=np.linspace(0,1,12000)[:,None]
track[-sr*3:]*=np.linspace(1,0,sr*3)[:,None]**1.5
track=np.tanh(track*1.95)
with wave.open('cache/score.wav','wb') as w:
    w.setparams((2,2,sr,0,'NONE','NONE'))
    w.writeframes((track*30000).astype('<i2').tobytes())
