import sys; sys.path.insert(0, '/tmp/ftw/ed')
from core import *

beats = beat_words(10, merges=[(2, ['three', 'hundred', 'forty'], '340'), (3, ['fifteen', 'hundred'], '1,500'),
                               (4, ['fifteen', 'hundred'], '1,500'), (4, ['three', 'hundred', 'forty'], '340')])
data = {
    'chunks': chunks(beats, maxw=3, maxc=17, upper=True),
    'bands': {1: {'cy': 330, 'cx': 450, 'maxw': 800}, 2: {'cy': 1440, 'cx': 450, 'maxw': 800},
              3: {'cy': 1450, 'cx': 450, 'maxw': 800}, 4: {'cy': 1440, 'cx': 420, 'maxw': 700},
              5: {'cy': 1050, 'cx': 400, 'maxw': 700}, 6: {'cy': 300, 'cx': 450, 'maxw': 800}},
    'bfont': "900 44px AB",
    'bubbles': [
        {'t0': 7.42, 't1': 8.46, 'text': 'Wait, seriously?', 'w': 0, 'cx': 330, 'y': 480, 'h': 100, 'tx': 410, 'ty': 680},
        {'t0': 27.78, 't1': 29.18, 'text': 'Whoa, so fast!', 'w': 0, 'cx': 260, 'y': 590, 'h': 100, 'tx': 520, 'ty': 790},
        {'t0': 57.57, 't1': 58.85, 'text': 'Best race ever!', 'w': 0, 'cx': 330, 'y': 640, 'h': 100, 'tx': 430, 'ty': 860},
    ],
}
font_css = ("@font-face{font-family:'AB';src:url('file:///usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf')}"
            "@font-face{font-family:'AN';src:url('file:///usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf')}")
css = """
#cap{font-family:'AB';font-size:66px;line-height:1.12;color:#ffffff;letter-spacing:1px}
.capbox{display:inline-block;padding:6px 10px}
#cap .w{padding:4px 14px 8px;margin:4px 2px;border-radius:12px;background:#0a3a5c;box-shadow:0 6px 0 #04202f,0 0 0 4px #29e0e6;transform-origin:50% 100%}
#cap .w.cur{background:#ffd23f;color:#0a2a40;box-shadow:0 6px 0 #b08600,0 0 0 4px #ffffff}
.bbox,.btail{fill:#ffffff;stroke:#0a3a5c;stroke-width:6}
.btailfill,.bseam{fill:#ffffff}
.btext{font-family:'AB';font-size:44px;fill:#0a3a5c}
.lbl{font-family:'AB';fill:#ffffff}
.big{font-family:'AN';fill:#ffd23f}
"""
defs = """<filter id="glow2" filterUnits="userSpaceOnUse" x="0" y="0" width="1080" height="1920"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter><filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<linearGradient id="lane" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#0a3a5c" stop-opacity="0.85"/><stop offset="1" stop-color="#0d5a80" stop-opacity="0.85"/></linearGradient>"""

gfx = r"""
function svg(inner){return `<svg width="1080" height="1920" viewBox="0 0 1080 1920">${inner}</svg>`;}
function pop(t,t0,d){return back(clamp((t-t0)/(d||0.22),0,1));}
// speed board: two lanes, same 1 s, lengths to scale (340 vs 1500 m)
const L0=150, L1=830, M=1500; // 680 px = 1500 m
function lane(y,len,label,num,col,t,ts,te){
 const p=ease(clamp((t-ts)/(te-ts),0,1)); const x=L0+(L1-L0)*len/M*p;
 let s=`<rect x="${L0-20}" y="${y-46}" width="${L1-L0+40}" height="92" rx="20" fill="url(#lane)" stroke="#29e0e6" stroke-width="3"/>`;
 s+=`<text x="${L0}" y="${y-12}" class="lbl" font-size="28">${label}</text>`;
 s+=`<rect x="${L0-8}" y="${y+14}" width="${(x-L0+16).toFixed(1)}" height="16" rx="8" fill="${col}" filter="url(#glow2)"/>`;
 s+=`<circle cx="${x.toFixed(1)}" cy="${y+22}" r="15" fill="#ffffff"/>`;
 if(p>0.98) s+=`<text x="${L1+10}" y="${y-12}" text-anchor="end" class="lbl" font-size="28">${num}</text>`;
 return s;}
function scaleBar(y){let s=`<line x1="${L0}" y1="${y}" x2="${L1}" y2="${y}" stroke="#ffffff" stroke-width="3" opacity="0.8"/>`;
 for(let m=0;m<=1500;m+=500){const x=L0+(L1-L0)*m/M;s+=`<line x1="${x}" y1="${y-8}" x2="${x}" y2="${y+8}" stroke="#ffffff" stroke-width="3"/><text x="${x}" y="${y+32}" text-anchor="middle" class="lbl" font-size="22">${m} m</text>`;}
 return s;}
function drawBoard(t,a){
 const two=t>=21.0;let s=`<rect x="100" y="205" width="790" height="${two?345:245}" rx="28" fill="rgba(4,32,47,0.6)"/>`;
 s+=`<text x="490" y="246" text-anchor="middle" class="lbl" font-size="26">DISTANCE SOUND TRAVELS IN 1 SECOND</text>`;
 s+=lane(318,340,'AIR','≈340 m','#ffffff',t,12.3,14.5);
 if(two){s+=lane(420,1500,'SEAWATER','≈1,500 m','#29e0e6',t,23.0,25.6);}
 s+=scaleBar(two?495:395);
 return svg(s);}
// math stamp
function drawMath(t,a){let s='';
 const p=pop(t,31.66,0.25);
 s+=`<g opacity="${Math.min(1,p).toFixed(2)}" transform="translate(540,330) scale(${(0.6+0.4*p).toFixed(3)}) translate(-540,-330)"><rect x="200" y="230" width="680" height="200" rx="34" fill="rgba(4,32,47,0.72)" stroke="#29e0e6" stroke-width="4"/>`;
 s+=`<text x="540" y="330" text-anchor="middle" class="lbl" font-size="64">1,500 ÷ 340</text>`;
 if(t>=34.7){const q=pop(t,34.7,0.25);s+=`<text x="540" y="410" text-anchor="middle" class="big" font-size="${(70*Math.min(1.2,q)).toFixed(1)}">≈ 4.4X</text>`;}
 s+=`</g>`;
 if(t>=35.22){const q=pop(t,35.22,0.3);const r=-6;s+=`<g opacity="${Math.min(1,q).toFixed(2)}" transform="translate(560,500) rotate(${r}) scale(${(1.6-0.6*q).toFixed(3)}) translate(-560,-500)"><rect x="395" y="458" width="330" height="84" rx="14" fill="rgba(4,32,47,0.6)" stroke="#ffd23f" stroke-width="7"/><text x="560" y="518" text-anchor="middle" class="big" font-size="54">MORE THAN 4X</text></g>`;}
 return svg(s);}
// whale song range rings
function drawRings(t,a){let s='';
 const p=pop(t,44.74,0.25);
 s+=`<g opacity="${Math.min(1,p).toFixed(2)}" transform="translate(200,1230) scale(${(0.7+0.3*p).toFixed(3)}) translate(-200,-1230)"><rect x="50" y="1185" width="300" height="90" rx="24" fill="rgba(4,32,47,0.78)" stroke="#29e0e6" stroke-width="3"/>
 <circle cx="98" cy="1222" r="17" fill="none" stroke="#ffffff" stroke-width="5"/><line x1="98" y1="1239" x2="98" y2="1255" stroke="#ffffff" stroke-width="5"/>
 <text x="128" y="1242" class="lbl" font-size="29">hydrophone</text></g>`;
 return svg(s);}
// closer: x4 badge
function drawClose(t,a){const p=pop(t,56.58,0.3);
 return svg(`<g opacity="${Math.min(1,p).toFixed(2)}" transform="translate(760,1300) rotate(-6) scale(${(0.5+0.5*p).toFixed(3)}) translate(-760,-1300)"><circle cx="760" cy="1300" r="92" fill="#ffd23f" stroke="#ffffff" stroke-width="6"/><text x="760" y="1262" text-anchor="middle" font-family="AB" font-size="22" fill="#0a2a40">MORE THAN</text><text x="760" y="1330" text-anchor="middle" font-family="AN" font-size="74" fill="#0a2a40">4X</text><text x="760" y="1362" text-anchor="middle" font-family="AB" font-size="22" fill="#0a2a40">FASTER</text></g>`);}
const GFX=[
 {id:'g_board',t0:11.9,t1:29.95,draw:drawBoard},
 {id:'g_math',t0:31.6,t1:39.95,draw:drawMath},
 {id:'g_rings',t0:44.6,t1:49.95,draw:drawRings},
 {id:'g_close',t0:56.5,t1:60.33,draw:drawClose},
];
"""
build_html('/tmp/ftw/ed/v2.html', data, font_css, css, defs, gfx)
import json; json.dump(data, open('/tmp/ftw/ed/v2_data.json', 'w'))
for c in data['chunks']: print(c['beat'], c['t0'], c['t1'], ' '.join(w['w'] for w in c['words']))
