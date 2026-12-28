# Navigation : menu + barre assistant à la place des cinq boutons (si l'assistant est autorisé)
import os,sys,subprocess,time,json,datetime as dt;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stub import page
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8771'],cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
V='Dépenses variables'
env={'actif':True,'t0':1,'depart':'2026-11-26','ids0':[],'ar0':18427,'initial':{},'habit':{},'mv':[]}
st={'users/u1/data/settings':{'cats':{'Revenu':['Salaire'],V:['Transport']},'budget':{},'custom':{},'modules':{'comptes':True},
  'comptes':[{'id':'w','nom':'Wave','type':'wave','solde0':300000,'date0':'2026-11-26'}],'env':env}}
ok=[]
def chk(lab,v,att):b=v==att;ok.append(b);print(('OK ' if b else 'ÉCART ')+lab,v,'' if b else '· attendu '+str(att))
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg,errs=page(b,json.dumps(st),now=dt.datetime(2026,12,28,13))
    E=lambda js:pg.evaluate(js)
    vis=lambda sel:E("(()=>{const e=document.querySelector(%s);return !!e&&e.offsetParent!==null})()"%json.dumps(sel))
    chk('sans accès : ancienne navbar',(vis('#nav .ni'),vis('#nav-asst')),(True,False))
    E("window._fb.auth.currentUser={uid:'u1',email:'mbenguearchibuilding@gmail.com',getIdToken:async()=>'j'};renderCurrent()")
    pg.wait_for_timeout(400)
    chk('avec accès : barre unique',(vis('#nav .ni'),vis('#nav-asst'),vis('.na-menu'),vis('.na-in')),(False,True,True,True))
    chk('--navh à jour',E("parseInt(getComputedStyle(document.documentElement).getPropertyValue('--navh'))")>0,True)
    for lab,page_ in (('Historique','tx'),('Ajouter à la main','add'),('Poches','bud'),('Profil et réglages','pro'),('Accueil','dash')):
        pg.click('.na-menu');pg.wait_for_timeout(250)
        pg.locator('#cpt-sheet button',has_text=lab).first.click();pg.wait_for_timeout(450)
        chk('menu → '+lab,E("document.querySelector('.page.active').id"),'page-'+page_)
    pg.click('.na-menu');pg.wait_for_timeout(200)
    chk('menu : 5 entrées',E("document.querySelectorAll('#cpt-sheet button[onclick^=\"closeSheet();goP\"]').length"),5)
    E("closeSheet()")
    msgs=[]
    pg.route('**/api/assistant',lambda r:(msgs.append(json.loads(r.request.post_data)['message']),r.fulfill(status=200,content_type='application/json',body=json.dumps({'reponse':'ok','actions':[]})))[1])
    E("goP('tx',null)");pg.wait_for_timeout(300)
    chk('chips seulement sur l\'accueil',vis('#asst-dock'),False)
    pg.click('#nav-asst .na-in');pg.wait_for_timeout(400)
    chk('assistant ouvert depuis Historique',E("!!document.getElementById('asst')"),True)
    chk('bouton ✨ du bandeau toujours là',vis('#asst-btn'),True)
    print('errors',errs)
    print('RÉSULTAT',sum(ok),'/',len(ok))
finally: srv.terminate()
