"""Join .work/drafts.json (AI drafts, each with item number i) to the fetched originals.
Writes one file per story to .work/out and prints the db_write_files list."""
import json,pathlib,shutil,re,time
W=pathlib.Path(__file__).resolve().parent.parent/'.work';I=json.loads((W/'items.json').read_text());D=json.loads((W/'drafts.json').read_text())
C=['Weather','Transport','Business','Sports','Tech','Health','Education','City life']
P={'metro':'Delhi Mumbai Bengaluru Chennai Kolkata Hyderabad'.split(),'other':'Jaipur Lucknow Chandigarh Patna Indore Kochi'.split(),
 'local':['Uttam Nagar','Hauz Khas','Lajpat Nagar','Najafgarh','ITO','Azadpur','Dwarka','Rohini'],'world':['Asia','Middle East','Europe','Americas','Africa'],'':['India']}
O=W/'out';shutil.rmtree(O,ignore_errors=True);O.mkdir();out=[];stamp=time.strftime('%m%d%H%M');bad=0
for n,d in enumerate(D):
    e=[]
    if d['c'] not in C:e.append('category')
    if d['p'] not in P.get(d['g'],[]):e.append('place')
    if len(d['k'])>10:e.append('key too long')
    for l in('en','hi'):
        if len(d[l])!=2 or len(d[l][0])>70 or len(d[l][1])>140:e.append(l+' length')
    if e:print('FIX',d['i'],e);bad=1;continue
    o=I[d.pop('i')];d.update(o,status='pending',b=bool(d.get('b')))
    f=O/f'{n}.json';f.write_text(json.dumps(d,ensure_ascii=False));out.append(dict(op='set',path=f'stories/{stamp}-{n}',file_path=str(f)))
print('FIX THE ABOVE AND RUN AGAIN' if bad else json.dumps(out))
