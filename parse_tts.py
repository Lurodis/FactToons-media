import json,sys,glob
out={}
for f in sys.argv[1:]:
    d=json.load(open(f))
    j=json.loads(d[0]['text'])
    for job in j['jobs']:
        i=job['index']
        if job['status']!='completed':
            out[i]={'error':job.get('error')}; continue
        r=job['result']
        chars=[];starts=[];ends=[]
        for seg in r['timestamps']:
            chars+=seg['characters']; starts+=seg['character_start_times_seconds']; ends+=seg.get('character_end_times_seconds',seg['character_start_times_seconds'])
        words=[];cur='';ws=None;we=None
        for c,s,e in zip(chars,starts,ends):
            if c.isspace():
                if cur: words.append((cur,ws,we)); cur=''
            else:
                if not cur: ws=s
                cur+=c; we=e
        if cur: words.append((cur,ws,we))
        out[i]={'url':r['audio']['url'],'dur':max(ends),'words':words}
import os; os.makedirs('/tmp/ftw/ft', exist_ok=True); json.dump(out,open('/tmp/ftw/ft/tts.json','w'),indent=0)
for i in sorted(out,key=int):
    v=out[i]
    if 'error' in v: print(i,'ERROR',v['error']); continue
    print(i, round(v['dur'],2), v['url'], ' '.join(w for w,_,_ in v['words'])[:60])
