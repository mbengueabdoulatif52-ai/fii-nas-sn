# Assistant : poche qui passe dans le rouge → avertissement, puis « combler »
import os,sys,subprocess,time,json,datetime as dt;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stub import page
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8771'],cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
V='Dépenses variables'
env={'actif':True,'t0':1,'depart':'2026-11-26','ids0':[],'ar0':17500,'initial':{},'habit':{},'mv':[{'id':'aaaa0001','t':'rep','de':'_','vers':'Alimentation','amt':3500,'d':'2026-11-27'},{'id':'aaaa0002','t':'rep','de':'_','vers':'Transport','amt':10000,'d':'2026-11-27'}]}
st={'users/u1/data/settings':{'cats':{'Revenu':['Salaire'],V:['Alimentation','Transport']},'budget':{},'custom':{},'modules':{},'env':env}}
ok=[]
def chk(lab,v,att):b=v==att;ok.append(b);print(('OK ' if b else 'ÉCART ')+lab,v,'' if b else '· attendu '+str(att))
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg,errs=page(b,json.dumps(st),now=dt.datetime(2026,12,8,9))
    E=lambda js:pg.evaluate(js)
    E("window._fb.auth.currentUser={uid:'u1',email:'mbenguearchibuilding@gmail.com',getIdToken:async()=>'j'};renderCurrent()")
    acts=[{'type':'depense','categorie':V,'poste':'Alimentation','montant':6000},{'type':'depense','categorie':V,'poste':'Alimentation','montant':2000}]
    pg.route('**/api/assistant',lambda r:r.fulfill(status=200,content_type='application/json',body=json.dumps({'reponse':'ok','actions':acts})))
    pg.click('#asst-btn');pg.fill('#asst-in','x');pg.keyboard.press('Enter');pg.wait_for_timeout(700)
    t=pg.inner_text('#asst-chat').replace(' ',' ')
    chk('avertissement sur la fiche','Alimentation passera à −2 500 F (il reste 3 500 F)' in t,True)
    pg.locator('#asst-chat .af-ok').first.click();pg.wait_for_timeout(600)
    t=pg.inner_text('#asst-chat').replace(' ',' ')
    chk('proposition de combler',('Alimentation est à −2 500 F' in t,'Prendre 2 500 dans À répartir' in t),(True,True))
    pg.locator('#asst-chat .ac-ar').first.click();pg.wait_for_timeout(600)
    chk('comblée depuis À répartir',(E("envCalc().sol.Alimentation"),E("envCalc().ar")),(0,1500))
    # 2e dépense : À répartir est à −500… donc pas de bouton À répartir, on passe par une autre poche
    pg.locator('#asst-chat .af-ok').first.click();pg.wait_for_timeout(600)
    chk('pas de bouton À répartir quand il manque',pg.locator('#asst-chat .ac-ar').count(),0)
    pg.locator('#asst-chat .ac-dp').last.click();pg.wait_for_timeout(400)
    chk('écran Déplacer au-dessus de l\'assistant',(pg.is_visible('#cpt-sheet'),E("document.getElementById('cpt-sheet').style.zIndex")),(True,'3100'))
    print('errors',errs)
    print('RÉSULTAT',sum(ok),'/',len(ok))
finally: srv.terminate()
