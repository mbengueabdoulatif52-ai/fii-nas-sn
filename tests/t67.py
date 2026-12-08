# Assistant : simulation d'épargne calculée par l'appli, ajuster, fixer les montants prévus
import os,sys,subprocess,time,json,datetime as dt;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stub import page
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8771'],cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
V='Dépenses variables';F='Dépenses fixes'
env={'actif':True,'t0':1,'depart':'2026-11-26','ids0':[],'ar0':0,'initial':{},'habit':{},'mv':[]}
st={'users/u1/data/settings':{'cats':{'Revenu':['Salaire'],V:['Alimentation','Famille et dons'],F:['Loyer']},'budget':{},'custom':{},'modules':{},'env':env}}
i=0
for m in ['2026-10','2026-11']:   # 2 mois complets : salaire 500 000, loyer 150 000, alimentation 60 000, famille 90 000
  for p,c,a in [('Salaire','Revenu',500000),('Loyer',F,150000),('Alimentation',V,60000),('Famille et dons',V,90000)]:
    i+=1;st[f'users/u1/transactions/s{i}']={'amt':a,'date':m+'-10','cat':c,'poste':p,'ts':m+'-10T08:00:00Z'}
ok=[]
def chk(lab,v,att):b=v==att;ok.append(b);print(('OK ' if b else 'ÉCART ')+lab,v,'' if b else '· attendu '+str(att))
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg,errs=page(b,json.dumps(st),now=dt.datetime(2026,12,8,9))
    E=lambda js:pg.evaluate(js)
    E("window._fb.auth.currentUser={uid:'u1',email:'mbenguearchibuilding@gmail.com',getIdToken:async()=>'j'};renderCurrent()")
    acts=[{'type':'simulation','objectif':250000,'limites':[{'poste':'famille et dons','montant':50000},{'poste':'Alimentation','montant':50000},{'poste':'Inconnu','montant':1}]}]
    pg.route('**/api/assistant',lambda r:r.fulfill(status=200,content_type='application/json',body=json.dumps({'reponse':'Voici une proposition :','actions':acts})))
    pg.click('#asst-btn');pg.fill('#asst-in','x');pg.keyboard.press('Enter');pg.wait_for_timeout(700)
    t=pg.inner_text('#asst-chat').replace(' ',' ')
    # moyenne : entrées 500 000, dépenses 300 000 ; gains 40 000 + 10 000 → dépenses 250 000 → épargne 250 000 = objectif
    chk('simulation',( 'Moyenne sur 1 période de paie à paie' in t,'+40 000' in t,'+10 000' in t,'− 250 000 F' in t,'Épargne possible\n250 000 F' in t,'Objectif atteint.' in t,'Inconnu' in t),(True,)*6+(False,))
    pg.click('.sim-adj');pg.fill('.sim-l[data-i="0"]','80 000');pg.click('.sim-ok');pg.wait_for_timeout(200)
    t=pg.inner_text('#asst-chat').replace(' ',' ')
    chk('ajusté : il manque 30 000','Il manque 30 000 F pour atteindre 250 000 F.' in t,True)
    pg.click('.sim-fix');pg.wait_for_timeout(500)
    chk('montants prévus fixés',E("[env.habit['Famille et dons'],env.habit['Alimentation']]"),[80000,50000])
    # historique trop court : la paie du 10 déc. n'a pas encore eu lieu… on recule la date de suivi
    E("txs.forEach(t=>{t.date='2026-11-12'});")
    pg.fill('#asst-in','encore');pg.keyboard.press('Enter');pg.wait_for_timeout(700)
    t2=pg.inner_text('#asst-chat');chk('sans période complète : message honnête, sans l\'annonce de l\'IA',('il me faut au moins une période complète' in t2,t2.count('Voici une proposition')),(True,1))
    print('errors',errs)
    print('RÉSULTAT',sum(ok),'/',len(ok))
finally: srv.terminate()
