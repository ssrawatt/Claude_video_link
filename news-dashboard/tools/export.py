"""Write news.js, the copy of recent stories that ships with the page.
Usage: export.py db_export.txt   (stories in .work/out are added too)"""
import sys,json,time,pathlib
R=pathlib.Path(__file__).resolve().parent.parent;cut=(time.time()-72*3600)*1000;S={}
for l in open(sys.argv[1]):
    try:d=json.loads(l)
    except ValueError:continue
    if isinstance(d,dict) and isinstance(d.get('data'),dict):S[d['id']]=d['data']
for f in (R/'.work/out').glob('*.json'):
    d=json.loads(f.read_text())
    if not any(x.get('url')==d['url'] for x in S.values()):S['new-'+f.stem]=d
K='g p c k b at en hi url src status'.split()
L=sorted(({'id':i,**{k:d[k] for k in K if k in d}} for i,d in S.items() if d.get('at',0)>cut and d.get('status')!='skip'),key=lambda d:-d['at'])
(R/'news.js').write_text('window.NEWS='+json.dumps(L,ensure_ascii=False,indent=0)+';\n')
print(len(L),'stories in news.js')
