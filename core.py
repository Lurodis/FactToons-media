import json, re

TTS = json.load(open('/tmp/ftw/ft/tts.json'))
FPS = 24

def beat_words(base, merges=()):
    """Narration words with absolute times. merges: list of (beat, [words...], 'display')"""
    out = []
    for k in range(6):
        t = TTS[str(base + k)]
        off = k * 10 + 0.5
        ws = [[w, s + off, e + off] for w, s, e in t['words']]
        for (mb, seq, disp) in merges:
            if mb != k + 1:
                continue
            n = len(seq)
            i = 0
            while i <= len(ws) - n:
                cand = [re.sub(r'[^\w-]', '', x[0]).lower() for x in ws[i:i + n]]
                if cand == [s.lower() for s in seq]:
                    trail = re.sub(r'[\w-]', '', ws[i + n - 1][0])
                    ws[i:i + n] = [[disp + trail, ws[i][1], ws[i + n - 1][2]]]
                i += 1
        out.append(ws)
    return out

def clean(w):
    w = w.replace('’', "'")
    return re.sub(r'[,.:;]+$', '', w)

def chunks(beats, maxw=4, maxc=20, upper=False):
    res = []
    for k, ws in enumerate(beats):
        cur = []
        groups = []
        for w in ws:
            cw = clean(w[0])
            if cur and (len(cur) >= maxw or len(' '.join(c[0] for c in cur + [[cw]])) > maxc):
                groups.append(cur); cur = []
            cur.append([cw, w[1], w[2]])
            if re.search(r'[.!?:]$', w[0]) or (re.search(r',$', w[0]) and len(cur) >= 2):
                groups.append(cur); cur = []
        if cur:
            groups.append(cur)
        # merge single trailing word groups into previous if short
        for gi, g in enumerate(groups):
            t0 = g[0][1]
            if gi + 1 < len(groups):
                nxt = groups[gi + 1][0][1]
                t1 = nxt if nxt - g[-1][2] < 0.7 else g[-1][2] + 0.35
            else:
                t1 = min(g[-1][2] + 0.45, k * 10 + 9.97)
            res.append({'beat': k + 1, 't0': round(t0, 3), 't1': round(t1, 3),
                        'words': [{'w': (x[0].upper() if upper else x[0]), 't0': round(x[1], 3), 't1': round(x[2], 3)} for x in g]})
    return res

CORE_JS = r"""
const W=1080,H=1920;
function clamp(x,a,b){return Math.max(a,Math.min(b,x));}
function ease(x){x=clamp(x,0,1);return 1-Math.pow(1-x,3);}
function back(x){x=clamp(x,0,1);const c1=1.9,c3=c1+1;return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2);}
function win(t,t0,t1,fi,fo){fi=fi||0.18;fo=fo||0.18;if(t<t0||t>t1)return 0;return Math.min(clamp((t-t0)/fi,0,1),clamp((t1-t)/fo,0,1));}
function esc(s){return s.replace(/&/g,'&amp;').replace(/</g,'&lt;');}
function renderCaptions(t){
  const el=document.getElementById('cap');
  let c=null; for(const ch of DATA.chunks){ if(t>=ch.t0-0.03 && t<ch.t1){c=ch;break;} }
  if(!c){el.style.display='none';return;}
  const band=DATA.bands[c.beat];
  el.style.display='block';
  const a=clamp((c.t1-t)/0.12,0,1);
  el.style.opacity=a;
  el.style.left=(band.cx-band.maxw/2)+'px'; el.style.width=band.maxw+'px';
  let html='';
  c.words.forEach((w,i)=>{
    const nt=(i+1<c.words.length)?c.words[i+1].t0:c.t1;
    if(t<w.t0-0.03) return;
    const cur=(t<nt-0.03)||(i==c.words.length-1);
    const p=clamp((t-(w.t0-0.03))/0.14,0,1);
    const s=0.55+0.45*back(p);
    html+=`<span class="w${cur?' cur':''}" style="transform:scale(${s.toFixed(3)});opacity:${Math.min(1,p*2.5).toFixed(3)}">${esc(w.w)}</span> `;
  });
  el.innerHTML=`<div class="capbox">${html}</div>`;
  const box=el.firstChild; const h=box.offsetHeight;
  el.style.top=(band.cy-h/2)+'px';
  const pin=back(clamp((t-c.t0+0.03)/0.18,0,1));
  box.style.transform=`translateY(${((1-pin)*22).toFixed(1)}px)`;
}
function bubbleSVG(b,t){
  const p=clamp((t-b.t0)/0.18,0,1), s=0.45+0.55*back(p);
  const a=Math.min(clamp((t-b.t0)/0.08,0,1),clamp((b.t1-t)/0.15,0,1));
  let w=b.w,h=b.h,y=b.y,x=b.x;
  if(!w){ const c=document.createElement('canvas').getContext('2d'); c.font=DATA.bfont; w=Math.ceil(c.measureText(b.text).width)+64; x=clamp(b.cx-w/2,30,905-w); }
  const r=Math.min(34,h/2);
  const bx=clamp(b.tx,x+r+30,x+w-r-30);
  const by=(b.ty>y+h/2)?y+h:y;
  const half=Math.min(30,w/8);
  const tail=`${bx-half},${by} ${bx+half},${by} ${b.tx},${b.ty}`;
  const ox=bx, oy=by;
  return `<g opacity="${a.toFixed(3)}" transform="translate(${ox},${oy}) scale(${s.toFixed(3)}) translate(${-ox},${-oy})">
   <polygon points="${tail}" class="btail"/>
   <rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" class="bbox"/>
   <polygon points="${bx-half+6},${by} ${bx+half-6},${by} ${b.tx},${b.ty}" class="btailfill"/>
   <rect x="${bx-half+7}" y="${by-5}" width="${2*half-14}" height="10" class="bseam"/>
   <text x="${x+w/2}" y="${y+h/2}" class="btext" dominant-baseline="central" text-anchor="middle">${esc(b.text)}</text></g>`;
}
function renderBubbles(t){
  const el=document.getElementById('bub'); let s='';
  for(const b of DATA.bubbles){ if(t>=b.t0 && t<=b.t1) s+=bubbleSVG(b,t); }
  el.innerHTML=s;
}
function render(t){
  renderCaptions(t); renderBubbles(t);
  for(const g of GFX){
    const el=document.getElementById(g.id);
    const a=win(t,g.t0,g.t1,g.fi,g.fo);
    if(a<=0){el.style.display='none';continue;}
    el.style.display='block'; el.style.opacity=a.toFixed(3);
    el.innerHTML=g.draw(t,a);
  }
  return true;
}
"""

def build_html(path, data, font_css, css, defs, gfx_js):
    ids = re.findall(r"id:'([a-z0-9_]+)'", gfx_js)
    divs = ''.join(f'<div id="{i}" class="g" style="display:none"></div>' for i in ids)
    html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
{font_css}
html,body{{margin:0;padding:0;width:1080px;height:1920px;background:transparent;overflow:hidden}}
.g{{position:absolute;left:0;top:0;width:1080px;height:1920px}}
#cap{{position:absolute;text-align:center}}
#cap .w{{display:inline-block;transform-origin:50% 70%}}
#bub{{position:absolute;left:0;top:0}}
{css}
</style></head><body>
<svg width="0" height="0" style="position:absolute"><defs>{defs}</defs></svg>
{divs}
<svg id="bub" width="1080" height="1920" viewBox="0 0 1080 1920"></svg>
<div id="cap"></div>
<script>
const DATA={json.dumps(data)};
{CORE_JS}
{gfx_js}
</script></body></html>"""
    open(path, 'w').write(html)
