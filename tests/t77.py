# L'assistant en première place : ouverture au lancement, bandeau, menu, ouverture d'un écran sur demande
import os,sys,subprocess,time,json,datetime as dt;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stub import page
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8771'],cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
V='Dépenses variables'
env={'actif':True,'t0':1,'depart':'2026-11-26','ids0':[],'ar0':360000,'initial':{},'habit':{},'mv':[{'id':'m1','g':'g','d':'2026-11-26','de':'_','vers':'Transport','amt':20000,'t':'rep'}]}
rec=[{'id':'r1','cat':V,'poste':'Transport','amt':1000,'freq':'jour','debut':'2026-12-06','dernier':'2026-12-07','compte':'w','auto':False,'pause':False}]
st={'users/u1/data/settings':{'cats':{'Revenu':['Salaire'],V:['Transport']},'budget':{},'custom':{},'modules':{'comptes':True},
  'comptes':[{'id':'w','nom':'Wave','type':'wave','solde0':300000,'date0':'2026-11-26'}],'env':env,'recur':rec}}
ok=[]
def chk(lab,v,att):b=v==att;ok.append(b);print(('OK ' if b else 'ÉCART ')+lab,v,'' if b else '· attendu '+str(att))
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg,errs=page(b,json.dumps(st),now=dt.datetime(2026,12,8,13),auto=True)
    E=lambda js:pg.evaluate(js)
    E("window._fb.auth.currentUser={uid:'u1',email:'mbenguearchibuilding@gmail.com',getIdToken:async()=>'j'};renderCurrent()")
    pg.wait_for_timeout(500)
    chk('assistant ouvert au lancement',E("!!document.getElementById('asst')"),True)
    chk('clavier non ouvert',E("document.activeElement&&document.activeElement.id==='asst-in'"),False)
    t=pg.inner_text('#asst-resume').replace('\u202f',' ').replace('\xa0',' ')
    chk('bandeau : solde, dépensé, récurrente',('Solde' in t,('Depuis la paie' in t or 'Ce mois' in t),'1 récurrente à confirmer' in t),(True,True,True))
    E("closeAssistant();renderCurrent()");pg.wait_for_timeout(200)
    chk('pas de réouverture automatique',E("!!document.getElementById('asst')"),False)
    E("openAssistant()");pg.wait_for_timeout(200)
    pg.click('#asst button[aria-label="Menu"]',timeout=4000);pg.wait_for_timeout(200)
    chk('menu proposé dans l\'assistant',E("!!document.getElementById('cpt-sheet')"),True)
    pg.get_by_text('Profil et réglages').click();pg.wait_for_timeout(300)
    chk('menu : assistant fermé, profil ouvert',E("[!!document.getElementById('asst'),document.getElementById('page-pro').classList.contains('active')]"),[False,True])
    acts=[{'type':'ecran','page':'historique','poste':'Transport','categorie':'Dépenses variables','periode':'paie'}]
    pg.route('**/api/assistant',lambda r:r.fulfill(status=200,content_type='application/json',body=json.dumps({'reponse':"Je t'ouvre l'historique.",'actions':acts})))
    pg.click('#nav-asst .na-in');pg.wait_for_timeout(300)
    pg.fill('#asst-in','montre-moi mes dépenses de transport');pg.click('button[aria-label="Envoyer"]');pg.wait_for_timeout(1200)
    chk('écran ouvert : historique filtré',E("[!!document.getElementById('asst'),document.getElementById('page-tx').classList.contains('active'),txPosteFilter,txFilt,txPeriode]"),[False,True,'Transport','var',True])
    acts[0]={'type':'ecran','page':'poches','poste':'Transport'}
    pg.click('#nav-asst .na-in');pg.wait_for_timeout(300)
    pg.fill('#asst-in','ouvre ma poche transport');pg.click('button[aria-label="Envoyer"]');pg.wait_for_timeout(1200)
    chk('poche ouverte',E("[!!document.getElementById('asst'),document.getElementById('page-bud').classList.contains('active')]"),[False,True])
    E("closeSheet()");acts[0]={'type':'ecran','page':'nimporte'}
    pg.click('#nav-asst .na-in');pg.wait_for_timeout(300)
    pg.fill('#asst-in','x');pg.click('button[aria-label="Envoyer"]');pg.wait_for_timeout(1200)
    chk('écran inconnu : on reste dans l\'assistant',E("!!document.getElementById('asst')"),True)
    print('errors',errs)
    print('RÉSULTAT',sum(ok),'/',len(ok))
finally: srv.terminate()
