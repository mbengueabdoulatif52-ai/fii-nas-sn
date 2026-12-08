# Assistant : conversation gardée sur le téléphone, fiches en attente neutralisées, nouvelle conversation, expiration 2 jours
import os,sys,subprocess,time,json,datetime as dt;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stub import page
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8771'],cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
V='Dépenses variables'
st={'users/u1/data/settings':{'cats':{'Revenu':['Salaire'],V:['Alimentation']},'budget':{},'custom':{},'modules':{}}}
ok=[]
def chk(lab,v,att):b=v==att;ok.append(b);print(('OK ' if b else 'ÉCART ')+lab,v,'' if b else '· attendu '+str(att))
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg,errs=page(b,json.dumps(st),now=dt.datetime(2026,12,8,13))
    E=lambda js:pg.evaluate(js)
    E("window._fb.auth.currentUser={uid:'u1',email:'mbenguearchibuilding@gmail.com',getIdToken:async()=>'j'};renderCurrent()")
    acts=[{'type':'depense','poste':'Alimentation','montant':1000},{'type':'depense','poste':'Alimentation','montant':2000}]
    pg.route('**/api/assistant',lambda r:r.fulfill(status=200,content_type='application/json',body=json.dumps({'reponse':'Je prépare 2 opérations','actions':acts})))
    pg.click('#asst-btn');pg.fill('#asst-in','pain 1000 et riz 2000');pg.click('button[aria-label=Envoyer]');pg.wait_for_timeout(700)
    pg.locator('#asst-chat .af-ok').first.click();pg.wait_for_timeout(700)
    pg.click('button[aria-label=Fermer]');pg.wait_for_timeout(200)
    pg.click('#asst-btn');pg.wait_for_timeout(300)
    t=pg.inner_text('#asst-chat')
    chk('conversation retrouvée',('pain 1000 et riz 2000' in t,'✓ Enregistrée' in t,'Pas validée avant la fermeture' in t,'Reprise' in t,pg.locator('#asst-chat .af-ok').count()),(True,True,True,True,0))
    chk('mémoire de l\'assistant retrouvée',E("asstHist.some(h=>h.text==='pain 1000 et riz 2000')"),True)
    # rechargement complet de la page : toujours là
    E("localStorage.setItem('x','y')");pg.reload();pg.wait_for_timeout(1500)
    E("window._fb.auth.currentUser={uid:'u1',email:'mbenguearchibuilding@gmail.com',getIdToken:async()=>'j'};renderCurrent()")
    pg.click('#asst-btn');pg.wait_for_timeout(300)
    chk('après rechargement',( 'pain 1000 et riz 2000' in pg.inner_text('#asst-chat')),True)
    pg.click('text=+ Nouvelle conversation');pg.wait_for_timeout(300)
    chk('nouvelle conversation',('pain 1000' in pg.inner_text('#asst-chat'),E("asstHist.length"),E("localStorage.getItem(asstCle())")),(False,0,None))
    # expiration : une conversation de 3 jours n'est pas reprise
    E("localStorage.setItem(asstCle(),JSON.stringify({t:Date.now()-3*86400000,html:'<div>vieux</div>',hist:[{role:'user',text:'vieux'}]}))")
    pg.click('button[aria-label=Fermer]');pg.click('#asst-btn');pg.wait_for_timeout(300)
    chk('vieille conversation oubliée',('vieux' in pg.inner_text('#asst-chat'),E("asstHist.length")),(False,0))
    print('errors',errs)
    print('RÉSULTAT',sum(ok),'/',len(ok))
finally: srv.terminate()
