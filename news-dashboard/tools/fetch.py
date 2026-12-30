"""Fetch free RSS headlines. Usage: fetch.py HOURS [db_export.txt]
Prints one numbered line per new item and saves them to .work/items.json."""
import sys,re,html,json,time,pathlib,urllib.request,urllib.parse,xml.etree.ElementTree as E
from email.utils import parsedate_to_datetime as P
from concurrent.futures import ThreadPoolExecutor
W=pathlib.Path(__file__).resolve().parent.parent/'.work';W.mkdir(exist_ok=True)
HRS=float(sys.argv[1]);now=time.time()
norm=lambda t:re.sub(r'\W+','',t.lower())[:60]
seen=set()
if len(sys.argv)>2:
    for l in open(sys.argv[2]):
        try:d=json.loads(l)
        except ValueError:continue
        raw=(d.get('data') or {}).get('raw') if isinstance(d,dict) else None
        if raw:seen.add(norm(raw[0]))
LOCAL=['Uttam Nagar','Hauz Khas','Lajpat Nagar','Najafgarh','ITO traffic','Azadpur','Dwarka','Rohini']
CITY=['Delhi','Mumbai','Bengaluru','Chennai','Kolkata','Hyderabad','Jaipur','Lucknow','Chandigarh','Patna','Indore','Kochi']
def g(q,h):return 'https://news.google.com/rss/search?q='+urllib.parse.quote(f'{q} when:{h:.0f}h')+'&hl=en-IN&gl=IN&ceid=IN:en'
F='https://feeds.feedburner.com/';B='https://feeds.bbci.co.uk/news/'
SRC=[('NDTV '+n,F+u,HRS,k) for n,u,k in[('India','ndtvnews-india-news',16),('Top','ndtvnews-top-stories',12),('Cities','ndtvnews-cities-news',10),('South','ndtvnews-south',5),('World','ndtvnews-world-news',6),('Profit','ndtvprofit-latest',8),('Sports','ndtvsports-latest',8)]]
SRC+=[('BBC '+n,B+u,max(HRS,14),k) for n,u,k in[('India','world/asia/india/rss.xml',4),('World','world/rss.xml',10),('Business','business/rss.xml',4),('Tech','technology/rss.xml',4),('Middle East','world/middle_east/rss.xml',3),('Africa','world/africa/rss.xml',3)]]
SRC+=[('Al Jazeera','https://www.aljazeera.com/xml/rss/all.xml',HRS,10)]
SRC+=[(n,g(q,HRS),HRS,k) for n,q,k in[('PTI','site:ptinews.com',10),('UNI','site:uniindia.com',4),('DD News','site:ddnews.gov.in',6),('Reuters India','site:reuters.com India',6),('Reuters World','site:reuters.com world',6),('CNN','site:cnn.com world',4),('Politics','India politics BJP Congress',8),('Parliament and government','Parliament OR "Union Cabinet" OR "Supreme Court" India',8),('Health','India health ministry',3),('Education','India exam NTA CBSE',3)]]
SRC+=[('LOCAL '+a,g(a+' Delhi',max(HRS,24)),max(HRS,24),3) for a in LOCAL]+[('CITY '+c,g(c,HRS),HRS,3) for c in CITY]
def get(s):
    n,u,h,k=s
    for a in range(3):
        try:
            x=E.fromstring(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=15).read());break
        except Exception as e:
            err=e;time.sleep(3*(a+1))
    else:return n,str(err),[]
    out=[]
    for i in x.findall('.//item'):
        try:t=P(i.findtext('pubDate')).timestamp()
        except Exception:continue
        if now-t>h*3600:continue
        goog='news.google' in u;src=i.findtext('source') or n.split()[0] if goog else n.split()[0] if n[:3] in('BBC','NDT') else n
        m=i.find('{http://search.yahoo.com/mrss/}thumbnail');pic=m.get('url','').replace('/standard/240/','/standard/480/') if m is not None and src=='BBC' else ''
        title=(i.findtext('title') or '').strip()
        if goog:title=re.sub(r'\s+[-|]\s+[^-|]+$','',title)
        d='' if goog else re.sub('<[^>]+>',' ',html.unescape(i.findtext('description') or '')).strip()[:400]
        out.append(dict(at=int(t*1000),src=src,url=(i.findtext('link') or '').strip(),raw=[title,d],pic=pic))
    return n,'',sorted(out,key=lambda o:-o['at'])
items=[]
with ThreadPoolExecutor(3) as ex:
    for (n,err,out),s in zip(ex.map(get,SRC),SRC):
        print('##',n,'FAILED '+err if err else '');k=0
        for o in out:
            if norm(o['raw'][0]) in seen:continue
            seen.add(norm(o['raw'][0]));items.append(o);k+=1
            print(len(items)-1,'|',o['raw'][0],'|',o['src'],'|',o['raw'][1][:260])
            if k>=s[3]:break
(W/'items.json').write_text(json.dumps(items,ensure_ascii=False))
