import sys; sys.path.insert(0, '/tmp/ftw/ed')
from core import *

beats = beat_words(0)
data = {
    'chunks': chunks(beats, maxw=4, maxc=19),
    'bands': {1: {'cy': 255, 'cx': 360, 'maxw': 620}, 2: {'cy': 1462, 'cx': 480, 'maxw': 820},
              3: {'cy': 1462, 'cx': 480, 'maxw': 820}, 4: {'cy': 1478, 'cx': 480, 'maxw': 820},
              5: {'cy': 1462, 'cx': 480, 'maxw': 820}, 6: {'cy': 1462, 'cx': 480, 'maxw': 820}},
    'bfont': "800 42px MS",
    'bubbles': [
        {'t0': 47.89, 't1': 49.39, 'text': 'Mine looks different!', 'w': 0, 'cx': 640, 'y': 205, 'h': 100, 'tx': 650, 'ty': 415},
        {'t0': 58.10, 't1': 59.36, 'text': "Okay, I'm counting!", 'w': 0, 'cx': 660, 'y': 845, 'h': 100, 'tx': 425, 'ty': 640},
    ],
}

font_css = "@font-face{font-family:'MS';src:url('file:///usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat%5Bwght%5D.ttf');font-weight:100 900}"
css = """
#cap{font-family:'MS';font-weight:800;font-size:70px;line-height:1.14;color:#fff}
.capbox{display:inline-block;padding:12px 24px 16px;border-radius:30px;background:linear-gradient(180deg,rgba(18,52,104,0.66),rgba(8,30,70,0.66));box-shadow:0 0 0 3px rgba(200,238,255,0.8),0 0 28px rgba(120,210,255,0.55)}
#cap .w{text-shadow:0 0 14px rgba(140,220,255,0.95),0 3px 0 rgba(0,20,60,0.55);padding:0 6px;border-radius:16px}
#cap .w.cur{color:#0b2a55;background:linear-gradient(180deg,#f2fbff,#92dcff);text-shadow:none}
.bbox,.btail{fill:#ffffff;stroke:#7fd3ff;stroke-width:6}
.btailfill,.bseam{fill:#ffffff}
.btext{font-family:'MS';font-weight:800;font-size:42px;fill:#0b2a55}
.lbl{font-family:'MS';font-weight:800;fill:#ffffff}
"""
defs = """<filter id="glow2" filterUnits="userSpaceOnUse" x="0" y="0" width="1080" height="1920"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter><filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<linearGradient id="ice" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1d4f8f" stop-opacity="0.78"/><stop offset="1" stop-color="#0a2550" stop-opacity="0.78"/></linearGradient>"""

gfx = r"""
function flake(cx,cy,R,lit,dim){let s='';for(let k=0;k<6;k++){const a=-Math.PI/2+k*Math.PI/3;const on=k<lit;
 const col=on?'#ffffff':(dim||'rgba(200,235,255,0.25)');const sw=on?R*0.12:R*0.09;
 const ex=cx+R*Math.cos(a),ey=cy+R*Math.sin(a);
 s+=`<line x1="${cx}" y1="${cy}" x2="${ex.toFixed(1)}" y2="${ey.toFixed(1)}" stroke="${col}" stroke-width="${sw.toFixed(1)}" stroke-linecap="round"/>`;
 for(const f of [0.5,0.76]){const bx=cx+R*f*Math.cos(a),by=cy+R*f*Math.sin(a);const L=R*(f==0.5?0.34:0.24);
  for(const d of [-1,1]){const b=a+d*Math.PI/3;s+=`<line x1="${bx.toFixed(1)}" y1="${by.toFixed(1)}" x2="${(bx+L*Math.cos(b)).toFixed(1)}" y2="${(by+L*Math.sin(b)).toFixed(1)}" stroke="${col}" stroke-width="${(sw*0.8).toFixed(1)}" stroke-linecap="round"/>`;}}}
 return s;}
function hexagon(cx,cy,R,sw,stroke,fill){let pts=[];for(let k=0;k<6;k++){const a=-Math.PI/2+k*Math.PI/3;pts.push(`${(cx+R*Math.cos(a)).toFixed(1)},${(cy+R*Math.sin(a)).toFixed(1)}`);}
 return `<polygon points="${pts.join(' ')}" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" stroke-linejoin="round"/>`;}
function speck(cx,cy,r){let s=`<circle cx="${cx}" cy="${cy}" r="${r}" fill="#8a5a2e"/>`;for(let i=0;i<9;i++){const a=i*0.7,d=r*0.85;s+=`<circle cx="${(cx+d*Math.cos(a)).toFixed(1)}" cy="${(cy+d*Math.sin(a)).toFixed(1)}" r="${(r*0.42).toFixed(1)}" fill="#a06d3c"/>`;}return s;}
function svg(inner){return `<svg width="1080" height="1920" viewBox="0 0 1080 1920">${inner}</svg>`;}
function pop(t,t0,d){return back(clamp((t-t0)/(d||0.22),0,1));}
// arm counter
const TK=[3.32,4.02,4.72,5.42,6.12,6.82];
function drawCount(t,a){const lit=TK.filter(x=>t>=x).length;const done=t>=6.82;const pul=done?1+0.18*Math.max(0,1-(t-6.82)/0.5):1;
 let s=`<g transform="translate(800,300) scale(${pul.toFixed(3)}) translate(-800,-300)"><circle cx="800" cy="300" r="98" fill="url(#ice)" stroke="#cfefff" stroke-width="4"/>`;
 s+=`<g filter="url(#glow)">${flake(800,284,56,lit)}</g>`;
 s+=`<text x="800" y="378" text-anchor="middle" class="lbl" font-size="40">${lit}</text></g>`;
 return svg(s);}
// step strip
const CARDS=[{cx:190,lab:['speck of','dust'],ic:'speck'},{cx:455,lab:['6-sided','crystal'],ic:'hex'},{cx:720,lab:['6-armed','snowflake'],ic:'flake'}];
function card(c,al,hl,sc){const x=c.cx-115,y=210;let ic='';
 if(c.ic=='speck')ic=speck(c.cx,262,13);else if(c.ic=='hex')ic=hexagon(c.cx,262,34,5,'#e6f8ff','rgba(180,230,255,0.25)')+speck(c.cx,262,6);else ic=flake(c.cx,262,36,6);
 return `<g opacity="${al.toFixed(3)}" transform="translate(${c.cx},294) scale(${sc.toFixed(3)}) translate(${-c.cx},-294)"><rect x="${x}" y="${y}" width="230" height="170" rx="24" fill="url(#ice)" stroke="${hl?'#ffffff':'#bfe9ff'}" stroke-width="${hl?6:3}" ${hl?'filter="url(#glow)"':''}/>${ic}
 <text x="${c.cx}" y="333" text-anchor="middle" class="lbl" font-size="33">${c.lab[0]}</text><text x="${c.cx}" y="368" text-anchor="middle" class="lbl" font-size="33">${c.lab[1]}</text></g>`;}
function arrow(x,al){return `<g opacity="${al.toFixed(3)}"><path d="M${x-9},277 L${x+7},294 L${x-9},311" fill="none" stroke="#ffffff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></g>`;}
function drawStrip(t,times,hls){let s='';
 CARDS.forEach((c,i)=>{const ti=times[i];if(ti==null||t<ti)return;const p=pop(t,ti);const dim=(i==1&&times===S2)?0.6:1;
  const hl=hls[i]&&t>=hls[i][0]&&t<hls[i][1];s+=card(c,Math.min(1,p)*dim,hl,0.7+0.3*p);
  if(i>0)s+=arrow(c.cx-133,Math.min(1,p)*dim);});
 return svg(s);}
const S2=[15.86,17.9,null];const S4=[30.45,30.45,35.7];
// hexagon sticker
function water(x,y,a,on){const r=15;let s='';for(const d of [-0.45,0.45]){const b=a+d;s+=`<circle cx="${(x+21*Math.cos(b)).toFixed(1)}" cy="${(y+21*Math.sin(b)).toFixed(1)}" r="7" fill="#ffffff"/>`;}
 return s+`<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r}" fill="#e2384f" stroke="#ffffff" stroke-width="2"/>`;}
function drawHex(t,a){const cx=190,cy=378,R=92;let s=`<rect x="30" y="205" width="320" height="340" rx="26" fill="url(#ice)" stroke="#cfefff" stroke-width="3"/>`;
 s+=`<text x="${cx}" y="250" text-anchor="middle" class="lbl" font-size="30">6-sided rings</text>`;
 const V=[];for(let k=0;k<6;k++){const ang=-Math.PI/2+k*Math.PI/3;V.push([cx+R*Math.cos(ang),cy+R*Math.sin(ang),ang]);}
 let n=0;for(let k=0;k<6;k++){const ts=24.9+0.2*k;if(t<ts)continue;n++;const p=clamp((t-ts)/0.2,0,1);const A=V[k],B=V[(k+1)%6];
  const ex=A[0]+(B[0]-A[0])*p,ey=A[1]+(B[1]-A[1])*p;
  s+=`<line x1="${A[0].toFixed(1)}" y1="${A[1].toFixed(1)}" x2="${ex.toFixed(1)}" y2="${ey.toFixed(1)}" stroke="#8fe3ff" stroke-width="7" stroke-linecap="round" filter="url(#glow2)"/>`;
  const mx=(A[0]+B[0])/2,my=(A[1]+B[1])/2;const ix=cx+(mx-cx)*0.62,iy=cy+(my-cy)*0.62;
  s+=`<text x="${ix.toFixed(1)}" y="${(iy+9).toFixed(1)}" text-anchor="middle" class="lbl" font-size="26" opacity="${p.toFixed(2)}">${k+1}</text>`;}
 for(let k=0;k<6;k++){const ts=24.9+0.2*k;if(t>=ts)s+=water(V[k][0],V[k][1],V[k][2],1);}
 if(t>=26.15){const p=pop(t,26.15);s+=`<text x="${cx}" y="528" text-anchor="middle" class="lbl" font-size="30" opacity="${Math.min(1,p).toFixed(2)}">6 sides &#10003;</text>`;}
 return svg(s);}
// comparison pills
function pill(cx,txt,ic,t,t0){const p=pop(t,t0);const w=384;const x=cx-w/2;
 return `<g opacity="${Math.min(1,p).toFixed(3)}" transform="translate(${cx},1322) scale(${(0.7+0.3*p).toFixed(3)}) translate(${-cx},-1322)"><rect x="${x}" y="1282" width="${w}" height="80" rx="40" fill="url(#ice)" stroke="#cfefff" stroke-width="3"/>
 <g>${ic}</g><text x="${x+82}" y="1333" class="lbl" font-size="29">${txt}</text></g>`;}
function drawCmp(t,a){return svg(pill(300,'6 arms · feathery',flake(300-150,1322,24,6),t,43.46)+pill(720,'6 arms · broad tips',flake(720-150,1322,24,6),t,44.1));}
// closer counter row
function drawClose(t,a){let s=`<rect x="110" y="1208" width="700" height="170" rx="30" fill="url(#ice)" stroke="#cfefff" stroke-width="3"/>`;
 for(let k=0;k<6;k++){const ts=56.9+0.2*k;if(t<ts)continue;const p=pop(t,ts,0.2);const x=185+110*k;const big=t>=57.95?1+0.15*Math.max(0,1-(t-57.95)/0.4):1;
  s+=`<g transform="translate(${x},1272) scale(${(p*big).toFixed(3)}) translate(${-x},-1272)" filter="url(#glow)">${flake(x,1272,38,6)}</g><text x="${x}" y="1356" text-anchor="middle" class="lbl" font-size="30" opacity="${Math.min(1,p).toFixed(2)}">${k+1}</text>`;}
 return svg(s);}
const GFX=[
 {id:'g_count',t0:2.9,t1:9.75,draw:drawCount},
 {id:'g_strip2',t0:15.8,t1:19.95,draw:(t,a)=>drawStrip(t,S2,[null,null,null])},
 {id:'g_hex',t0:24.8,t1:29.95,draw:drawHex},
 {id:'g_strip4',t0:30.4,t1:39.95,draw:(t,a)=>drawStrip(t,S4,[null,[30.82,35.6],[35.7,39.95]])},
 {id:'g_cmp',t0:43.4,t1:49.95,draw:drawCmp},
 {id:'g_close',t0:56.85,t1:60.33,draw:drawClose},
];
"""
build_html('/tmp/ftw/ed/v1.html', data, font_css, css, defs, gfx)
import json; json.dump(data, open('/tmp/ftw/ed/v1_data.json', 'w'))
for c in data['chunks']: print(c['beat'], c['t0'], c['t1'], ' '.join(w['w'] for w in c['words']))
