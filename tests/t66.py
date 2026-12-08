# Assistant : total sur des dates calculé par l'appli
import os,sys,subprocess,time,json,datetime as dt;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stub import page
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8771'],cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
V='Dépenses variables'
st={'users/u1/data/settings':{'cats':{'Revenu':['Salaire'],V:['Alimentation','Transport','Frais']},'budget':{},'custom':{},'modules':{}}}
for i,(d,p,a) in enumerate([('2026-11-29',V,5000),('2026-11-30',V,2000),('2026-12-03',V,1500),('2026-12-06',V,700),('2026-12-07',V,9999)]):
  st[f'users/u1/transactions/t{i}']={'amt':a,'date':d,'cat':p,'poste':['Alimentation','Transport','Alimentation','Frais','Transport'][i],'ts':d+'T08:00:00Z'}
st['users/u1/transactions/r1']={'amt':80000,'date':'2026-12-01','cat':'Revenu','poste':'Salaire','ts':'2026-12-01T08:00:00Z'}
ok=[]
def chk(lab,v,att):b=v==att;ok.append(b);print(('OK ' if b else 'ÉCART ')+lab,v,'' if b else '· attendu '+str(att))
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg,errs=page(b,json.dumps(st),now=dt.datetime(2026,12,8,9))
    E=lambda js:pg.evaluate(js)
    E("window._fb.auth.currentUser={uid:'u1',email:'mbenguearchibuilding@gmail.com',getIdToken:async()=>'j'};renderCurrent()")
    acts=[{'type':'total','du':'2026-11-29','au':'2026-12-08','sens':'depenses','categorie':'Dépenses variables','postes':[]},{'type':'total','du':'2026-11-30','au':'2026-12-06','sens':'depenses','postes':[]},{'type':'total','du':'2026-11-30','au':'2026-12-08','sens':'entrees'}]
    pg.route('**/api/assistant',lambda r:r.fulfill(status=200,content_type='application/json',body=json.dumps({'reponse':'Voici :','actions':acts})))
    pg.click('#asst-btn');pg.fill('#asst-in','x');pg.keyboard.press('Enter');pg.wait_for_timeout(700)
    t=pg.inner_text('#asst-chat').replace(' ',' ')
    chk('dépenses 30 nov.–6 déc. = 4 200 F, 3 opérations, frais nommés',('Dépenses\n4 200 F' in t,'3 opérations' in t,'Frais de transaction' in t),(True,True,True))
    chk('entrées = 80 000 F',('Entrées\n80 000 F' in t),True)
    chk('total par catégorie : titre « Dépenses courantes »','Dépenses courantes\n19 199 F' in t,True)
    sy=E("asstContexte().syntheses")
    chk('synthèses : mois complet de novembre',(sy['moisComplets'][0]['du'],sy['moisComplets'][0]['totalDepenses'],sy['moyenneMensuelle']['surNbMois']),('2026-11-01',7000,1))
    chk('synthèse du mois en cours',(sy['moisCourant']['entrees'],sy['moisCourant']['totalDepenses'],sy['moisCourant']['resteApresDepensesEtEpargne']),(80000,12199,80000-12199))
    chk('détail complet transmis à l\'assistant pour la suite','Détail par poste : Transport 11999 F ; Alimentation 6500 F ; Frais de transaction 700 F' in E("JSON.stringify(asstHist)"),True)
    chk('pas de bouton Valider',pg.locator('#asst-chat .af-ok').count(),0)
    print('errors',errs)
    print('RÉSULTAT',sum(ok),'/',len(ok))
finally: srv.terminate()
