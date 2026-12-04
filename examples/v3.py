import sys; sys.path.insert(0, '/tmp/ftw/ed')
from core import *

beats = beat_words(20, merges=[(1, ['two', 'percent'], '2%'), (2, ['twenty', 'percent'], '20%')])
data = {
    'chunks': chunks(beats, maxw=3, maxc=15),
    'bands': {1: {'cy': 1400, 'cx': 470, 'maxw': 820}, 2: {'cy': 1470, 'cx': 470, 'maxw': 820},
              3: {'cy': 1460, 'cx': 470, 'maxw': 820}, 4: {'cy': 1460, 'cx': 470, 'maxw': 820},
              5: {'cy': 1482, 'cx': 470, 'maxw': 820}, 6: {'cy': 1470, 'cx': 470, 'maxw': 820}},
    'bfont': "700 44px CR",
    'bubbles': [
        {'t0': 7.14, 't1': 9.06, 'text': 'Wait, my brain?', 'w': 0, 'cx': 560, 'y': 500, 'h': 100, 'tx': 330, 'ty': 690},
        {'t0': 17.69, 't1': 19.03, 'text': 'Hungry little brain!', 'w': 0, 'cx': 630, 'y': 440, 'h': 100, 'tx': 720, 'ty': 610},
        {'t0': 27.2, 't1': 28.18, 'text': "I'm just chilling!", 'w': 0, 'cx': 290, 'y': 1080, 'h': 100, 'tx': 500, 'ty': 930},
        {'t0': 57.61, 't1': 58.35, 'text': 'Thanks, brain!', 'w': 0, 'cx': 230, 'y': 450, 'h': 100, 'tx': 395, 'ty': 600},
    ],
}
font_css = ("@font-face{font-family:'CR';src:url('file:///usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Bold.ttf');font-weight:700}")
css = """
#cap{font-family:'CR';font-weight:700;font-size:64px;line-height:1.15;color:#4b2a7a}
.capbox{display:inline-block;padding:10px 26px 16px;border-radius:38px 38px 38px 10px;background:#fff8fd;border:5px solid #c86bd8;box-shadow:8px 8px 0 rgba(120,60,160,0.45);transform:rotate(-1.5deg)}
#cap .w{padding:0 4px}
#cap .w.cur{color:#d63a8c;background:linear-gradient(180deg,transparent 58%,#ffd1ec 58%,#ffd1ec 92%,transparent 92%)}
.bbox,.btail{fill:#fff8fd;stroke:#c86bd8;stroke-width:6}
.btailfill,.bseam{fill:#fff8fd}
.btext{font-family:'CR';font-weight:700;font-size:44px;fill:#4b2a7a}
.lbl{font-family:'CR';font-weight:700;fill:#4b2a7a}
"""
defs = """<filter id="glow2" filterUnits="userSpaceOnUse" x="0" y="0" width="1080" height="1920"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>"""

gfx = r"""
function svg(inner){return `<svg width="1080" height="1920" viewBox="0 0 1080 1920">${inner}</svg>`;}
function pop(t,t0,d){return back(clamp((t-t0)/(d||0.22),0,1));}
function card(x,y,w,h){return `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="26" fill="#fff8fd" stroke="#c86bd8" stroke-width="5"/><rect x="${x+7}" y="${y+7}" width="${w}" height="${h}" rx="26" fill="none" stroke="rgba(120,60,160,0.35)" stroke-width="3"/>`;}
// 50-block grid: 10 x 5, one lit
function grid50(x0,y0,cell,t,tl,tlit){let s='';const g=6;
 for(let i=0;i<50;i++){const c=i%10,r=Math.floor(i/10);const ti=tl+i*0.012;if(t<ti)continue;const p=clamp((t-ti)/0.12,0,1);
  const lit=(i==0&&t>=tlit);const x=x0+c*(cell+g),y=y0+r*(cell+g);
  s+=`<rect x="${x}" y="${y}" width="${cell}" height="${cell}" rx="6" fill="${lit?'#ff4fa3':'#d9c6ef'}" opacity="${p.toFixed(2)}" ${lit?'filter="url(#glow2)"':''}/>`;}
 return s;}
function cookie(cx,cy,r,lit,al){let s=`<g opacity="${al}"><circle cx="${cx}" cy="${cy}" r="${r}" fill="${lit?'#ffb347':'#e8c79a'}" stroke="${lit?'#ff4fa3':'#b98a52'}" stroke-width="${lit?6:3}" ${lit?'filter="url(#glow2)"':''}/>`;
 for(const [dx,dy] of [[-0.35,-0.2],[0.3,-0.3],[0.05,0.25],[-0.25,0.35],[0.38,0.2]]) s+=`<circle cx="${(cx+dx*r).toFixed(1)}" cy="${(cy+dy*r).toFixed(1)}" r="${(r*0.12).toFixed(1)}" fill="#6b3f1f"/>`;
 return s+'</g>';}
// beat 1: weight grid
function drawB1(t,a){const p=pop(t,4.42);let s=`<g opacity="${Math.min(1,p).toFixed(2)}">`+card(560,212,340,272);
 s+=`<text x="730" y="262" text-anchor="middle" class="lbl" font-size="30">body weight</text>`;
 s+=grid50(583,280,24,t,4.5,4.66)+`<text x="730" y="466" text-anchor="middle" class="lbl" font-size="30" style="fill:#d63a8c">brain ≈ 2%</text></g>`;
 return svg(s);}
// beat 2: 1 of 5 tag
function drawB2(t,a){let s=card(430,215,450,190);
 for(let k=0;k<5;k++){const ti=13.94+0.12*k;if(t<ti)continue;const q=pop(t,ti,0.18);const lit=k==0&&t>=14.74;s+=cookie(495+80*k,280,30*q,lit,1);}
 if(t>=14.74){const q=pop(t,14.74);s+=`<text x="655" y="378" text-anchor="middle" class="lbl" font-size="34" opacity="${Math.min(1,q).toFixed(2)}"><tspan style="fill:#d63a8c">1 of 5</tspan> = 20% of energy</text>`;}
 return svg(s);}
// beat 3: activity trace
function drawB3(t,a){let s=card(90,215,470,190)+`<text x="325" y="262" text-anchor="middle" class="lbl" font-size="30">brain at rest: still busy</text>`;
 let d='';for(let i=0;i<=200;i++){const x=115+i*2.1;const ph=(i*0.09-t*6);const y=335-24*Math.sin(ph)*Math.exp(-Math.pow((i%50)-25,2)/120)-6*Math.sin(ph*3.1);d+=(i?'L':'M')+x.toFixed(1)+','+y.toFixed(1);}
 s+=`<path d="${d}" fill="none" stroke="#ff4fa3" stroke-width="6" stroke-linejoin="round" filter="url(#glow2)"/>`;
 return svg(s);}
// beat 4: all-day clock
function drawB4(t,a){const cx=760,cy=345,R=95;let s=card(640,220,240,265);
 s+=`<circle cx="${cx}" cy="${cy}" r="${R}" fill="#ffffff" stroke="#4b2a7a" stroke-width="6"/>`;
 for(let h=0;h<12;h++){const an=h*Math.PI/6;s+=`<line x1="${(cx+R*0.82*Math.sin(an)).toFixed(1)}" y1="${(cy-R*0.82*Math.cos(an)).toFixed(1)}" x2="${(cx+R*0.95*Math.sin(an)).toFixed(1)}" y2="${(cy-R*0.95*Math.cos(an)).toFixed(1)}" stroke="#4b2a7a" stroke-width="5"/>`;}
 const ang=(t-36.4)*Math.PI*1.6;s+=`<line x1="${cx}" y1="${cy}" x2="${(cx+R*0.7*Math.sin(ang)).toFixed(1)}" y2="${(cy-R*0.7*Math.cos(ang)).toFixed(1)}" stroke="#ff4fa3" stroke-width="8" stroke-linecap="round"/><circle cx="${cx}" cy="${cy}" r="9" fill="#4b2a7a"/>`;
 s+=`<text x="${cx}" y="472" text-anchor="middle" class="lbl" font-size="30">all day</text>`;
 return svg(s);}
// beat 5: weight vs energy side by side
function drawB5(t,a){let s='';
 if(t>=42.4){const p=pop(t,42.4);s+=`<g opacity="${Math.min(1,p).toFixed(2)}">`+card(50,1090,410,300)+`<text x="255" y="1140" text-anchor="middle" class="lbl" font-size="32">WEIGHT</text>`+grid50(77,1165,30,t,42.45,42.98)+`<text x="255" y="1372" text-anchor="middle" class="lbl" font-size="32" style="fill:#d63a8c">1/50 ≈ 2%</text></g>`;}
 if(t>=44.8){const p=pop(t,44.8);s+=`<g opacity="${Math.min(1,p).toFixed(2)}">`+card(490,1090,410,300)+`<text x="695" y="1140" text-anchor="middle" class="lbl" font-size="32">ENERGY</text>`;
  for(let k=0;k<5;k++){const ti=44.85+0.08*k;if(t<ti)continue;const q=pop(t,ti,0.16);s+=cookie(535+80*k,1250,32*q,k==0&&t>=45.3,1);}
  s+=`<text x="695" y="1372" text-anchor="middle" class="lbl" font-size="32" style="fill:#d63a8c">1/5 ≈ 20%</text></g>`;}
 return svg(s);}
// beat 6: pie with true 20% slice
function drawB6(t,a){const cx=165,cy=1010,R=100;const p=ease(clamp((t-55.78)/0.6,0,1));
 let s=card(45,880,240,300)+`<circle cx="${cx}" cy="${cy}" r="${R}" fill="#e6dcf2" stroke="#4b2a7a" stroke-width="4"/>`;
 const a1=-Math.PI/2, a2=a1+2*Math.PI*0.2*p;const x1=cx+R*Math.cos(a1),y1=cy+R*Math.sin(a1),x2=cx+R*Math.cos(a2),y2=cy+R*Math.sin(a2);
 if(p>0.01) s+=`<path d="M${cx},${cy} L${x1.toFixed(1)},${y1.toFixed(1)} A${R},${R} 0 0 1 ${x2.toFixed(1)},${y2.toFixed(1)} Z" fill="#ff4fa3" stroke="#4b2a7a" stroke-width="4" filter="url(#glow2)"/>`;
 s+=`<text x="${cx}" y="1150" text-anchor="middle" class="lbl" font-size="30">brain ≈ 20%</text>`;
 return svg(s);}
const GFX=[
 {id:'g1',t0:4.4,t1:9.9,draw:drawB1},
 {id:'g2',t0:13.9,t1:17.5,draw:drawB2},
 {id:'g3',t0:21.2,t1:29.9,draw:drawB3},
 {id:'g4',t0:36.4,t1:39.9,draw:drawB4},
 {id:'g5',t0:42.4,t1:49.9,draw:drawB5},
 {id:'g6',t0:55.7,t1:60.0,draw:drawB6},
];
"""
build_html('/tmp/ftw/ed/v3.html', data, font_css, css, defs, gfx)
import json; json.dump(data, open('/tmp/ftw/ed/v3_data.json', 'w'))
for c in data['chunks']: print(c['beat'], c['t0'], c['t1'], ' '.join(w['w'] for w in c['words']))
