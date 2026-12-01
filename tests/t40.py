import os
import sys,subprocess,time,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import stub
from playwright.sync_api import sync_playwright
# Données de novembre 2026 : l'horloge est fixée au 29 nov. pour que le test ne dépende pas du jour où il tourne
import datetime as _dt,stub as _s
if not getattr(_s,'_epingle',False):
  _p=_s.page;_s.page=lambda b,*a,**k:_p(b,*a,**{**k,'now':k.get('now') or _dt.datetime(2026,11,29,12)});_s._epingle=True
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
srv=subprocess.Popen(['python3','-m','http.server','8790'],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
st={'users/u1/data/settings':{'cats':{'Revenu':['Salaire']},'budget':{},'custom':{},'modules':{}},
 'users/u1/data/foyers':{'liste':['F1'],'demandes':[]},
 'foyers/F1':{'nom':'Foyer Test','code':'ABC-DEF','roles':{'u9':'resp','u1':'membre'},'membres':{'u9':{'nom':'Abdou'},'u1':{'nom':'Awa'}}},
 'foyers/F1/data/settings':{'cats':{'Revenu':['Apports'],'Dépenses variables':['Transport']},'budget':{},'custom':{},'modules':{'comptes':True},'comptes':[{'id':'om','nom':'Orange Money','type':'om','solde0':0},{'id':'wv','nom':'Wave','type':'wave','solde0':0}]},'foyers/F1/mouvements/m1':{'type':'ajustement','compte':'om','amt':-50000,'date':'2026-11-18','ts':'x','createdById':'u9'},
 'foyers/F1/transactions/a1':{'amt':100000,'date':'2026-11-18','cat':'Revenu','poste':'Apports','ts':'2026-11-18T10:00:00Z','createdById':'u9','createdBy':'Abdou'},
 'foyers/F1/transactions/a2':{'amt':5000,'date':'2026-11-18','cat':'Dépenses variables','poste':'Transport','ts':'2026-11-18T11:00:00Z','createdById':'u1','createdBy':'Awa'}}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_context(viewport={'width':390,'height':844},service_workers='block').new_page();pg.clock.set_fixed_time(_dt.datetime(2026,11,29,12))
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("localStorage.setItem('fiinas-espace-u1','F1')")
    for k,v in [('**/firebase-app.js',stub.APP),('**/firebase-auth.js',stub.AUTH),('**/firebase-firestore.js',stub.FS(json.dumps(st)))]:pg.route(k,(lambda v: lambda r: r.fulfill(body=v,content_type='text/javascript'))(v))
    pg.route('https://fonts.**',lambda r:r.abort());pg.goto('http://localhost:8790/');pg.wait_for_timeout(1800)
    print('espace',pg.evaluate("JSON.stringify(espace)"),'txs',pg.evaluate("txs.map(t=>t.id+':'+t.createdById)"))
    pg.evaluate("goP('tx',document.querySelectorAll('.ni')[1])");pg.wait_for_timeout(300)
    pg.click(".txi >> text=Apports");pg.wait_for_timeout(300)
    print('modale apport Abdou:',pg.evaluate("document.getElementById('edit-modal').style.display"),'| toast:',pg.evaluate("document.getElementById('toast').textContent"))
    pg.evaluate("closeEditTx()");pg.click(".txi >> text=Transport");pg.wait_for_timeout(300)
    print('modale ouverte (sa dépense):',pg.evaluate("document.getElementById('edit-modal').style.display"))
    pg.evaluate("closeEditTx();goP('cpt',null)");pg.wait_for_timeout(300)
    print('membre : boutons gestion visibles:',pg.evaluate("[...document.querySelectorAll('#page-cpt button')].filter(b=>b.offsetParent&&/open(AddCompte|Pointage)/.test(b.getAttribute('onclick')||'')).length"),'| virement visible:',pg.evaluate("[...document.querySelectorAll('#page-cpt button')].some(b=>b.offsetParent&&/openVirement/.test(b.getAttribute('onclick')||''))"))
    pg.evaluate("openCompteDetail('om')");pg.wait_for_timeout(200)
    print('détail OM:',pg.evaluate("document.getElementById('cpt-sheet').innerText.replace(/\\n/g,' | ').slice(0,160)"))
    pg.evaluate("openCorrection('om')");print('correction bloquée:',pg.evaluate("document.getElementById('toast').textContent"))
    print(errs);b.close()
srv.kill()
