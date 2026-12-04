import sys; sys.path.insert(0,'/tmp/ftw/ed')
from stem import build_stem
from mix import *
CL=[(47.89,49.39),(58.10,59.36)]
TK=[3.32,4.02,4.72,5.42,6.12,6.82]
ev=[(0.02,whoosh(0.8,200,2500),17),(2.9,pop(900,350),14)]
for k,t in enumerate(TK): ev.append((t,plink(1400*2**(2*k/12)),15))
ev+= [(6.82,sparkle(8,2400,1.2,0.35),12),(6.82,bell(1760,1.6,0.5),14)]
for c in [10.125,20.167,30.208,40.25,50.29]: ev.append((c-0.45,whoosh(0.75,250,3200),15))
ev+= [(12.3,riser(2.2,500,2200),18),(14.5,bell(2640,1.4,0.35),13),(15.86,pop(1000,400),14),(17.9,pop(800,350),16)]
for k in range(6): ev.append((24.9+0.2*k,plink(1300*2**(2*k/12)),15))
ev+= [(26.15,bell(1320,1.8,0.6),12),(26.15,sparkle(6,2600,1.0,0.3),15)]
ev+= [(30.45,pop(950,380),14),(34.3,riser(1.4,400,1800),16),(35.7,sparkle(8,2400,1.2,0.35),12),(35.7,bell(1568,1.6,0.5),14)]
ev+= [(43.46,pop(1000,400),14),(44.1,pop(1100,450),14),(49.45,boing(0.5),15)]
for k in range(6): ev.append((56.9+0.2*k,plink(1500*2**(2*k/12),0.25),16))
ev+= [(57.95,bell(1976,0.5,0.12),15),(59.45,sparkle(7,2600,1.0,0.3),14)]
amb={1:(wind,0),2:(wind,-2),3:(fire,-1),4:(wind,-2),5:(lambda d: tinkles(d,1.0),-3),6:(lambda d: tinkles(d,1.0),-3)}
D=('D',5);Fs=('F#',5);A=('A',5);B=('B',4);G=('G',4);Cs=('C#',5);E=('E',5);D5=('D',5);A4=('A',4)
mus=musicbox(61,[[D,Fs,A],[B,D5,Fs],[G,B,D5],[A4,Cs,E]],bpm=96,octave=5)
# narr_lufs / narr_peak: from fal loudnorm print_summary on a narration MP3 (input_integrated, input_true_peak)
build_stem(0, CL, ev, amb, mus, '/tmp/ftw/ed/v1_stem.wav', narr_lufs=float(sys.argv[1]), narr_peak=float(sys.argv[2]))
