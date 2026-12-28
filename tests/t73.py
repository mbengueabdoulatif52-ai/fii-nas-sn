# Accueil : bloc assistant (barre, raccourcis, à répartir)
import os,sys,subprocess,time,json,datetime as dt;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stub import page
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8771'],cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
V='Dépenses variables'
env={'actif':True,'t0':1,'depart':'2026-11-26','ids0':[],'ar0':18427,'initial':{},'habit':{},'mv':[]}
st={'users/u1/data/settings':{'cats':{'Revenu':['Salaire'],V:['Transport']},'budget':{},'custom':{},'modules':{'comptes':True},
  'comptes':[{'id':'w','nom':'Wave','type':'wave','solde0':300000,'date0':'2026-11-26'}],'env':env,
  'recur':[{'id':'r1','cat':V,'poste':'Transport','amt':150,'freq':'jour','debut':'2026-12-26','dernier':'2026-12-27','compte':None,'auto':False,'pause':False}]}}
ok=[]
def chk(lab,v,att):b=v==att;ok.append(b);print(('OK ' if b else 'ÉCART ')+lab,v,'' if b else '· attendu '+str(att))
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg,errs=page(b,json.dumps(st),now=dt.datetime(2026,12,28,13))
    E=lambda js:pg.evaluate(js)
    chk('sans accès : pas de bloc',E("renderAsstHome(),document.getElementById('asst-home').innerHTML"),'')
    E("window._fb.auth.currentUser={uid:'u1',email:'mbenguearchibuilding@gmail.com',getIdToken:async()=>'j'};renderCurrent()")
    pg.wait_for_timeout(300)
    t=pg.inner_text('#asst-home').replace('\u202f',' ').replace('\xa0',' ')
    chk('bloc affiché',('Écris ou dis' in t,'Où j\'en suis' in t,'Répartir ma paie' in t,'Confirmer mes récurrentes' in t,'18 427 F' in t),(True,)*5)
    msgs=[]
    pg.route('**/api/assistant',lambda r:(msgs.append(json.loads(r.request.post_data)['message']),r.fulfill(status=200,content_type='application/json',body=json.dumps({'reponse':'ok','actions':[]})))[1])
    pg.locator('#asst-home button',has_text='Répartir').last.click();pg.wait_for_timeout(1200)
    chk('message envoyé',msgs,['Propose-moi une répartition de mes 18427 F à répartir'])
    chk('assistant ouvert',E("!!document.getElementById('asst')"),True)
    E("closeAssistant()")
    pg.locator('#asst-home [role=button]').click();pg.wait_for_timeout(400)
    chk('barre : ouvre sans envoyer',(E("!!document.getElementById('asst')"),len(msgs)),(True,1))
    print('errors',errs)
    print('RÉSULTAT',sum(ok),'/',len(ok))
finally: srv.terminate()
