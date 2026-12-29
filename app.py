from flask import Flask,render_template,request,abort,session,redirect,send_file,flash,g,Response
from flask_wtf.csrf import CSRFProtect,CSRFError
from pathlib import Path
from markupsafe import escape
import json,sqlite3,os,secrets,re,requests,time,threading,uuid
from content import pages,sectors,steps,waste,specs
from werkzeug.utils import secure_filename
from datetime import timedelta

base=Path(__file__).resolve().parent
data=Path(os.environ.get('GW_DATA',base/'instance')).resolve()
data.mkdir(exist_ok=True,parents=True)
live=os.getenv('GW_LIVE')=='1'
origin=os.getenv('GW_ORIGIN','https://globalwaste2energy.co.uk').rstrip('/')
if live and not (origin.startswith('https://') and os.getenv('GW_PASSWORD') and os.getenv('GW_KEY')):
    raise RuntimeError('Set HTTPS origin, GW_PASSWORD and GW_KEY before going live.')
def secret(k):
    if os.getenv(k):return os.getenv(k)
    file=data/(k+'.txt')
    if not file.exists():file.write_text(secrets.token_urlsafe(24))
    return file.read_text().strip()
password=secret('GW_PASSWORD')
app=Flask(__name__)
app.config['MAX_FORM_MEMORY_SIZE']=500000
app.config.update(SECRET_KEY=secret('GW_KEY'),SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SECURE=live,
    SESSION_COOKIE_SAMESITE='Lax',PERMANENT_SESSION_LIFETIME=timedelta(hours=4),
    MAX_CONTENT_LENGTH=12582912,WTF_CSRF_TIME_LIMIT=14400)
CSRFProtect(app)
app.jinja_env.globals["sizes"]={'building': (1024, 768), 'city': (1672, 941), 'clinic': (1672, 941), 'combustion': (1672, 941), 'container-side': (1920, 1080), 'feed-close': (480, 848), 'feed': (1200, 1600), 'fine-shreds': (1400, 787), 'flow': (1400, 787), 'front': (1400, 1050), 'full-section': (1400, 787), 'gauges': (1600, 900), 'generator': (1920, 1080), 'green-side': (848, 480), 'green': (848, 480), 'hall': (1672, 941), 'heat': (848, 480), 'inside': (1400, 787), 'island': (1672, 941), 'kenya': (662, 873), 'line': (480, 848), 'machine': (1400, 1050), 'plant': (1672, 941), 'power-overview': (1920, 1080), 'premiere': (1672, 941), 'side': (1400, 1050)}
def db():
    if 'db' not in g:
        g.db=sqlite3.connect(data/'website.sqlite3',timeout=12)
        g.db.row_factory=sqlite3.Row
    return g.db
@app.teardown_appcontext
def close(_):
    if 'db' in g:g.db.close()
with app.app_context():
    db().executescript("""
    CREATE TABLE IF NOT EXISTS pages(path TEXT PRIMARY KEY,fields TEXT);
    CREATE TABLE IF NOT EXISTS posts(id INTEGER PRIMARY KEY,heading TEXT,body TEXT,created TEXT DEFAULT CURRENT_DATE);
    CREATE TABLE IF NOT EXISTS leads(id TEXT PRIMARY KEY,created TEXT DEFAULT CURRENT_TIMESTAMP,
        kind TEXT,name TEXT,email TEXT,company TEXT,country TEXT,project TEXT,source TEXT,campaign TEXT,team TEXT,
        status TEXT DEFAULT 'New',delivery TEXT DEFAULT 'Local',attempts INTEGER DEFAULT 0,next_try INTEGER DEFAULT 0);
    CREATE TABLE IF NOT EXISTS limits(key TEXT,stamp INTEGER);
    """)
def limited(action,maximum):
    key=action+request.remote_addr
    ts=int(time.time())
    with db() as c:
        c.execute('DELETE FROM limits WHERE stamp<?',(ts-600,))
        if c.execute('SELECT COUNT(*) FROM limits WHERE key=?',(key,)).fetchone()[0]>=maximum:return True
        c.execute('INSERT INTO limits VALUES(?,?)',(key,ts))
    return False
def crm(kind):
    return os.getenv('GW_'+kind.upper()+'_WEBHOOK') or os.getenv('GW_WEBHOOK','')
def deliver():
    # Keep records in the local inbox even if the configured CRM is unavailable.
    with app.app_context():
        c=db()
        for row in c.execute("SELECT * FROM leads WHERE delivery='Queued' AND attempts<8 AND next_try<=?",(time.time(),)).fetchall():
            endpoint=crm(row['kind'])
            if not endpoint.startswith('https://'):continue
            headers={'Idempotency-Key':row['id']}
            if os.getenv('GW_BEARER'):headers['Authorization']='Bearer '+os.environ['GW_BEARER']
            try:
                reply=requests.post(endpoint,json={k:row[k] for k in row.keys() if k not in ('delivery','attempts','next_try')},
                    headers=headers,timeout=8,allow_redirects=False)
                ok=200<=reply.status_code<300
            except requests.RequestException:ok=False
            n=row['attempts']+1
            with c:c.execute('UPDATE leads SET delivery=?,attempts=?,next_try=? WHERE id=?',
                ('Delivered' if ok else 'Review' if n>=8 else 'Queued',n,int(time.time())+30*2**n,row['id']))
def worker():
    while True:
        try:deliver()
        except sqlite3.Error:pass
        time.sleep(10)
@app.before_request
def guard():
    if not live and request.host.split(':')[0] not in ('127.0.0.1','localhost'):abort(403)
    g.nonce=secrets.token_urlsafe(20)
@app.after_request
def headers(r):
    r.headers['X-Content-Type-Options']='nosniff'
    r.headers['Referrer-Policy']='strict-origin-when-cross-origin'
    r.headers['Content-Security-Policy']=("default-src 'self'; script-src 'self' 'nonce-"+g.get('nonce','')+"'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'")
    if not live or request.path.startswith(('/admin','/documents','/thanks')) or r.status_code>=400:
        r.headers['X-Robots-Tag']='noindex, nofollow'
    if request.path.startswith('/static/') and r.status_code<400:r.headers['Cache-Control']='public, max-age=86400'
    else:r.headers['Cache-Control']='private, no-store'
    return r
def content():
    if 'content' not in g:
        g.content={k:v.copy() for k,v in pages.items()}
        for p,fields in db().execute('SELECT * FROM pages'):
            if p in g.content:g.content[p].update(json.loads(fields))
    return g.content
def schema(path,p):
    url=origin+'/'+path
    org={'@type':'Organization','@id':origin+'/#org','name':'Global Waste 2 Energy','url':origin+'/',
         'email':'andrew@globalwaste2energy.com','telephone':'+447983633990','alternateName':'GW2E'}
    website={'@type':'WebSite','url':origin+'/','@id':origin+'/#website','name':org['name'],'publisher':{'@id':org['@id']}}
    item={'@type':'ContactPage' if path in ('quote','demo') else 'WebPage','url':url,'name':p['title'],'description':p['description'],
        'isPartOf':{'@id':website['@id']},'inLanguage':'en-GB','image':origin+'/static/media/'+p['image']+'.webp'}
    items=[org,website,item]
    if path:
        parts=path.split('/')
        keys=['']+['/'.join(parts[:i+1]) for i in range(len(parts))]
        items.append({'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i+1,
            'name':content()[x]['heading'] if x else 'Home','item':origin+'/'+x} for i,x in enumerate(keys)]})
    if path.startswith('machines/'):
        item['mainEntity']={'@type':'Product','name':p['heading'],'brand':{'@type':'Brand','name':'Harris Multi-Jet'},'description':p['intro'],'image':item['image']}
    if path in ('','technology'):
        item['video']={'@type':'VideoObject','name':'How the Harris Multi-Jet works','description':content()['technology']['intro'],
            'thumbnailUrl':origin+'/static/media/share.jpg','contentUrl':origin+'/static/media/harris-multi-jet.mp4',
            'uploadDate':os.getenv('GW_VIDEO_DATE','2026-12-28'),'duration':'PT1M42S'}
    return {'@context':'https://schema.org','@graph':items}
@app.get('/favicon.ico')
def favicon():return redirect('/static/logo.svg')
@app.get('/robots.txt')
def robots():
    rules='Disallow: /admin\nDisallow: /thanks\nDisallow: /documents/\nSitemap: '+origin+'/sitemap.xml' if live else 'Disallow: /'
    return Response('User-agent: *\n'+rules+'\n',mimetype='text/plain')
@app.get('/sitemap.xml')
def sitemap():
    return Response('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+str(escape(origin+'/'+k))+'</loc></url>' for k in pages)+'</urlset>',mimetype='application/xml')
@app.get('/documents/<slug>.pdf')
def document(slug):
    if slug not in ('red','green'):abort(404)
    f=data/(slug+'.pdf')
    return send_file(f if f.exists() else base/'static/media'/(slug+'.pdf'),as_attachment=True,download_name='GW2E-'+slug+'-machine.pdf')
@app.route('/admin',methods=['GET','POST'])
def admin():
    if request.method=='POST':
        f=request.form;action=f.get('action2',f.get('action'))
        if action=='login':
            if limited('login',10):abort(429)
            if secrets.compare_digest(f.get('password','').encode(),password.encode()):
                session.clear();session.permanent=True;session['staff']=True
            else:flash('Check the access key and try again.')
            return redirect('/admin')
        if not session.get('staff'):abort(403)
        if action=='logout':session.clear();return redirect('/admin')
        path=f.get('page','')
        tab=f.get('tab','leads')
        with db() as c:
            if action=='edit' and path in pages:
                keys=['heading','title','description','intro','label','alt']
                fields={k:f[k].strip() for k in keys}
                if not all(fields[k] for k in keys[:4]):abort(400)
                fields['sections']=[[f['topic'+str(i)],f['text'+str(i)],*s[2:]] for i,s in enumerate(pages[path]['sections'])]
                c.execute('INSERT OR REPLACE INTO pages VALUES(?,?)',(path,json.dumps(fields)))
            elif action=='reset' and path in pages:c.execute('DELETE FROM pages WHERE path=?',(path,))
            elif action=='news':
                if f['id']:c.execute('UPDATE posts SET heading=?,body=? WHERE id=?',(f['heading'],f['body'],f['id']))
                else:c.execute('INSERT INTO posts(heading,body) VALUES(?,?)',(f['heading'],f['body']))
            elif action=='remove':c.execute('DELETE FROM posts WHERE id=?',(f['id'],))
            elif action=='document' and f['slug'] in ('red','green'):
                b=request.files['pdf'].read()
                if not b.startswith(b'%PDF-') or b'%%EOF' not in b[-2048:]:
                    flash('Choose a valid PDF.');return redirect('/admin?tab=documents')
                temp=data/(uuid.uuid4().hex+'.tmp');temp.write_bytes(b);temp.replace(data/(f['slug']+'.pdf'))
            elif action=='status' and f['status'] in ['New','Contacted','Closed']:
                c.execute('UPDATE leads SET status=? WHERE id=?',(f['status'],f['id']))
            elif action=='retry':
                lead=c.execute('SELECT kind FROM leads WHERE id=?',(f['id'],)).fetchone()
                if not lead or not crm(lead['kind']):flash('No CRM endpoint configured.');return redirect('/admin')
                c.execute("UPDATE leads SET attempts=0,next_try=0,delivery='Queued' WHERE id=? AND delivery IN ('Review','Local')",(f['id'],))
            else:abort(400)
        flash('Changes saved.')
        return redirect('/admin?tab='+secure_filename(tab)+'&page='+(path if path in pages else ''))
    if not session.get('staff'):return render_template('admin.html')
    return render_template('admin.html',staff=True,tab=request.args.get('tab','leads'),pages=content(),path=request.args.get('page',''),
        news=db().execute('SELECT * FROM posts ORDER BY id DESC').fetchall(),leads=db().execute('SELECT * FROM leads ORDER BY created DESC').fetchall(),crm=crm)
@app.get('/thanks')
def thanks():
    if not session.get('received'):return redirect('/demo')
    return show('demo',done=True)
@app.get('/')
def home():return show('')
@app.route('/<path:path>',methods=['GET','POST'])
def site(path):
    if path not in pages:abort(404)
    if request.method=='POST':
        if path not in ('demo','quote'):abort(405)
        f=request.form
        if limited('form',20):abort(429)
        if f.get('address'):abort(400)
        values=[f.get(k,'').strip() for k in ('name','email','company','country','project')]
        if not all(values[:2]) or not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+',values[1]) or any(len(x)>180 for x in values[:4]) or len(values[4])>2000 or (path=='quote' and not values[4]):
            return show(path,error='Check your name, email and project details.'),422
        team=os.getenv('GW_'+path.upper()+'_TEAM','Demonstrations' if path=='demo' else 'Project sales')
        with db() as c:
            c.execute('INSERT INTO leads(id,kind,name,email,company,country,project,source,campaign,team,delivery) VALUES(?,?,?,?,?,?,?,?,?,?,?)',
                (uuid.uuid4().hex,path,*values,session.get('source','Direct'),session.get('campaign',''),team,'Queued' if crm(path) else 'Local'))
        session['received']=path
        return redirect('/thanks',303)
    if path in ('demo','quote'):session.pop('received',None)
    return show(path)
def show(path,**state):
    if path not in ('demo','quote','privacy'):session['source']='/'+path
    if request.args.get('utm_source') or request.args.get('utm_campaign'):
        session['campaign']=' / '.join(request.args.get(k,'')[:90] for k in ('utm_source','utm_medium','utm_campaign'))
    p=content()[path]
    return render_template('page.html',p=p,path=path,allpages=content(),sectors=sectors,waste=waste,specs=specs,
        steps=content()['technology']['sections'],origin=origin,live=live,schema=schema(path,p),
        news=db().execute('SELECT * FROM posts ORDER BY id DESC').fetchall() if path=='field-notes' else [],
        **state)
def problem(e):
    return render_template('error.html',code=e.code),e.code
for num in (400,403,404,405,413,429):app.register_error_handler(num,problem)
if __name__=='__main__':
    from waitress import serve
    threading.Thread(target=worker,daemon=True).start()
    serve(app,host='127.0.0.1',port=int(os.getenv('GW_PORT','8742')),threads=6,url_scheme='https' if live else 'http')



