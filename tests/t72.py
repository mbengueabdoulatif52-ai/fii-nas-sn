# Assistant : plusieurs opérations dans une réponse -> barre « Tout valider » avec total calculé par l'appli
import os,sys,subprocess,time,json,datetime as dt;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stub import page
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8771'],cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
V='Dépenses variables'
env={'actif':True,'t0':1,'depart':'2026-11-26','ids0':[],'ar0':50000,'initial':{},'habit':{},'mv':[{'id':'m1','g':'g','d':'2026-11-26','de':'_','vers':'Transport','amt':1000,'t':'rep'}]}
st={'users/u1/data/settings':{'cats':{'Revenu':['Salaire'],V:['Transport','Alimentation','Famille et dons']},'budget':{},'custom':{},'modules':{'comptes':True},
  'comptes':[{'id':'w','nom':'Wave','type':'wave','solde0':300000,'date0':'2026-11-26'}],'env':env}}
ok=[]
def chk(lab,v,att):b=v==att;ok.append(b);print(('OK ' if b else 'ÉCART ')+lab,v,'' if b else '· attendu '+str(att))
def lancer(pg,acts):
    pg.route('**/api/assistant',lambda r:r.fulfill(status=200,content_type='application/json',body=json.dumps({'reponse':'ok','actions':acts})))
    pg.fill('#asst-in','x');pg.keyboard.press('Enter');pg.wait_for_timeout(900)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg,errs=page(b,json.dumps(st),now=dt.datetime(2026,12,28,13))
    E=lambda js:pg.evaluate(js)
    E("window._fb.auth.currentUser={uid:'u1',email:'mbenguearchibuilding@gmail.com',getIdToken:async()=>'j'};renderCurrent()")
    pg.click('#asst-btn')
    n0=E("txs.length")
    lancer(pg,[{'type':'depense','poste':'Transport','montant':150,'compte':'w','frais':0},
               {'type':'depense','poste':'Alimentation','montant':1000,'compte':'w','frais':10},
               {'type':'depense','poste':'Famille et dons','montant':2500,'compte':'w','frais':25},
               {'type':'depense','poste':'Transport','montant':0},
               {'type':'revenu','poste':'Salaire','montant':5000,'compte':'w'}])
    t=pg.inner_text('#asst-chat').replace('\u202f',' ').replace('\xa0',' ')
    chk('barre groupée (4 valides, une erreur écartée)',('4 opérations' in t,'3 685 F' in t,'+5 000 F' in t,'dont 35 F de frais' in t),(True,)*4)
    chk('une seule barre',E("document.querySelectorAll('.asst-groupe').length"),1)
    chk('rien écrit avant validation',E("txs.length")-n0,0)
    pg.locator('.ag-ok').click();pg.wait_for_timeout(2500)
    chk('4 opérations + 2 frais écrites',E("txs.length")-n0,6)
    chk('montants',E("txs.slice(%d).map(t=>[t.poste,t.amt]).sort()"%n0),[['Alimentation',1000],['Famille et dons',2500],['Frais',10],['Frais',25],['Salaire',5000],['Transport',150]])
    t=pg.inner_text('#asst-chat')
    chk('message de fin',('4 opérations enregistrées' in t),True)
    chk('chaque fiche enregistrée',t.count('Enregistrée'),4)
    # Tout ignorer ; une seule opération : pas de barre
    lancer(pg,[{'type':'depense','poste':'Transport','montant':100},{'type':'depense','poste':'Transport','montant':200}])
    pg.locator('.ag-no').last.click();pg.wait_for_timeout(300)
    chk('tout ignoré : rien écrit',E("txs.length")-n0,6)
    chk('2 fiches ignorées',pg.inner_text('#asst-chat').count('Ignorée'),2)
    n1=E("document.querySelectorAll('.asst-groupe').length")
    lancer(pg,[{'type':'depense','poste':'Transport','montant':100}])
    chk('une seule opération : pas de barre',E("document.querySelectorAll('.asst-groupe').length"),n1)
    print('errors',errs)
    print('RÉSULTAT',sum(ok),'/',len(ok))
finally: srv.terminate()
