"""Write news.js, the data the page shows. Usage: export.py db_export.txt   (stories in .work/out are added too)
Prints the files and remove lists for publish_files."""
import sys,json,time,pathlib
R=pathlib.Path(__file__).resolve().parent.parent;now=time.time()*1000;H=3600e3;S={}
for l in open(sys.argv[1]):
    try:d=json.loads(l)
    except ValueError:continue
    if isinstance(d,dict) and isinstance(d.get('data'),dict):S[d['id']]=d['data']
new=[json.loads(f.read_text()) for f in (R/'.work/out').glob('*.json')];have={d.get('url') for d in S.values()}
for n,d in enumerate(new):
    if d['url'] not in have:S[f'new{n}']=d
K='g p c b at en hi url src img top run'.split()
L=[{k:d[k] for k in K if k in d} for d in S.values() if now-d.get('at',0)<48*H and d.get('status')!='skip']
(R/'news.js').write_text(f'window.UPDATED={int(now)};\nwindow.NEWS='+json.dumps(sorted(L,key=lambda d:-d['at']),ensure_ascii=False,indent=0)+';\n')
print(len(L),'stories in news.js')
print('files:',json.dumps([{'as':'news.js','path':str(R/'news.js')}]+[{'as':d['img'],'path':str(R/d['img'])} for d in new if d.get('img')]))
print('remove:',json.dumps([d['img'] for d in S.values() if d.get('img') and 48*H<=now-d['at']<240*H]))
