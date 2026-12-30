"""Join .work/drafts.json (AI drafts, each with item number i) to the fetched originals, and save a photo
where BBC or Al Jazeera provides one. Writes .work/out/*.json and prints the db_write_files list."""
import json,pathlib,shutil,re,time,io,urllib.request
from concurrent.futures import ThreadPoolExecutor
R=pathlib.Path(__file__).resolve().parent.parent;W=R/'.work';I=json.loads((W/'items.json').read_text());D=json.loads((W/'drafts.json').read_text())
C=['Politics','National','Business','Sports','Tech','Health','Education','Weather','Transport','City life','World']
P={'metro':'Delhi Mumbai Bengaluru Chennai Kolkata Hyderabad'.split(),'other':'Jaipur Lucknow Chandigarh Patna Indore Kochi'.split(),
 'local':['Uttam Nagar','Hauz Khas','Lajpat Nagar','Najafgarh','ITO','Azadpur','Dwarka','Rohini'],'world':['Asia','Middle East','Europe','Americas','Africa'],'':['India']}
bad=0
for d in D:
    e=[]
    if d['c'] not in C:e.append('category')
    if d['p'] not in P.get(d['g'],[]):e.append('place')
    for l in('en','hi'):
        if len(d[l])!=2 or len(d[l][0])>90 or len(d[l][1])>260:e.append(f'{l} length {[len(x) for x in d[l]]}')
    if e:print('FIX',d['i'],e);bad=1
if bad or len({d['i'] for d in D})!=len(D):raise SystemExit('FIX THE ABOVE (or a repeated i) AND RUN AGAIN')
O=W/'out';shutil.rmtree(O,ignore_errors=True);O.mkdir();(R/'img').mkdir(exist_ok=True);stamp=time.strftime('%m%d%H%M');run=int(time.time()*1000)
def get(u):return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=12).read()
def photo(o,name):
    try:
        u=o.get('pic')
        if o['url'].startswith('https://www.aljazeera.com/'):
            m=re.search(r'og:image"[^>]*content="(https://www\.aljazeera\.com/[^"?]+)',get(o['url']).decode('utf8','ignore'));u=m and m[1]+'?resize=770%2C513'
        if not u:return ''
        b=get(u)
        try:
            from PIL import Image
            im=Image.open(io.BytesIO(b)).convert('RGB');im.thumbnail((640,640));f=io.BytesIO();im.save(f,'JPEG',quality=74);b=f.getvalue()
        except ImportError:
            if b[:2]!=b'\xff\xd8' or len(b)>200000:return ''
        (R/'img'/name).write_bytes(b);return 'img/'+name
    except Exception as e:print('no photo:',o['raw'][0][:50],e);return ''
def one(a):
    n,d=a;o=dict(I[d.pop('i')]);pic=photo(o,f'{stamp}-{n}.jpg');o.pop('pic',None);d.update(o,status='pub',b=bool(d.get('b')),run=run)
    if pic:d['img']=pic
    f=O/f'{n}.json';f.write_text(json.dumps(d,ensure_ascii=False));return dict(op='set',path=f'stories/{stamp}-{n}',file_path=str(f))
with ThreadPoolExecutor(4) as x:print(json.dumps(list(x.map(one,enumerate(D)))))
