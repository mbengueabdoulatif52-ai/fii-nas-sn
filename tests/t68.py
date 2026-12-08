# Assistant : corriger le solde des comptes ; Entrée = retour à la ligne sur téléphone
import os,sys,subprocess,time,json,datetime as dt;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stub import page
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8771'],cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
V='Dépenses variables'
env={'actif':True,'t0':1,'depart':'2026-11-26','ids0':[],'ar0':360000,'initial':{},'habit':{},'mv':[]}
st={'users/u1/data/settings':{'cats':{'Revenu':['Salaire'],V:['Alimentation']},'budget':{},'custom':{},'modules':{'comptes':True},
  'comptes':[{'id':'w','nom':'Wave','type':'wave','solde0':300000,'date0':'2026-11-26'},{'id':'e','nom':'Espèces','type':'especes','solde0':60000,'date0':'2026-11-26'}],'env':env}}
ok=[]
def chk(lab,v,att):b=v==att;ok.append(b);print(('OK ' if b else 'ÉCART ')+lab,v,'' if b else '· attendu '+str(att))
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg,errs=page(b,json.dumps(st),now=dt.datetime(2026,12,8,13))
    E=lambda js:pg.evaluate(js)
    E("window._fb.auth.currentUser={uid:'u1',email:'mbenguearchibuilding@gmail.com',getIdToken:async()=>'j'};renderCurrent()")
    acts=[{'type':'solde_compte','compte':'w','solde':4829},{'type':'solde_compte','compte':'Espèces','solde':60000},{'type':'solde_compte','compte':'xx','solde':1}]
    pg.route('**/api/assistant',lambda r:r.fulfill(status=200,content_type='application/json',body=json.dumps({'reponse':'ok','actions':acts})))
    pg.click('#asst-btn')
    chk('Entrée n\'envoie pas sur téléphone','pointer:coarse' in pg.get_attribute('#asst-in','onkeydown'),True)
    pg.fill('#asst-in','x');pg.keyboard.press('Enter');pg.wait_for_timeout(700)
    t=pg.inner_text('#asst-chat').replace(' ',' ')
    chk('fiches',('Corriger le solde · Wave' in t,'300 000 F → réel : 4 829 F' in t,'Le solde est déjà juste' in t,'Compte non reconnu' in t),(True,True,True,True))
    pg.locator('#asst-chat .af-ok').first.click();pg.wait_for_timeout(600)
    chk('écart transmis à l\'assistant (avant)',E('asstContexte().totaux.ecartComptesPoches'),0)
    chk('Wave corrigé, Espèces intact',E("comptes.map(c=>soldeCompte(c))"),[4829,60000])
    chk('écart après correction',E('asstContexte().totaux.ecartComptesPoches'),4829-300000)
    print('errors',errs)
    print('RÉSULTAT',sum(ok),'/',len(ok))
finally: srv.terminate()
