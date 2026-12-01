# Audit : frais qui suivent l'achat modifié, poche non vide qu'on ne peut pas supprimer, ancienne poche supprimée visible
import os,sys,subprocess,time,json,datetime as dt;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stub import page
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8771'],cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
V='Dépenses variables'
env={'actif':True,'t0':1,'depart':'2026-11-26','ids0':[],'ar0':350000,'initial':{},'habit':{},'mv':[{'id':'aaaa0001','t':'rep','de':'_','vers':'Ancienne','amt':5000,'d':'2026-11-27'},{'id':'aaaa0002','t':'rep','de':'_','vers':'Transport','amt':8000,'d':'2026-11-27'}]}
st={'users/u1/data/settings':{'cats':{'Revenu':['Salaire'],V:['Alimentation','Transport','Frais']},'budget':{},'custom':{},'modules':{'comptes':True},
  'comptes':[{'id':'w','nom':'Wave','type':'wave','solde0':300000,'date0':'2026-11-26'},{'id':'o','nom':'Orange Money','type':'om','solde0':50000,'date0':'2026-11-26'}],'env':env},
  'users/u1/transactions/a1':{'amt':10000,'date':'2026-11-30','cat':V,'poste':'Alimentation','cmt':'Marché','compte':'w','ts':'2026-11-30T08:00:00Z'},
  'users/u1/transactions/f1':{'amt':100,'date':'2026-11-30','cat':V,'poste':'Frais','cmt':'Frais Wave · Marché','compte':'w','frais':'pay','fraisDe':'a1','fraisPoste':'Alimentation','ts':'2026-11-30T08:00:00Z'}}
N=lambda s:s.replace(' ',' ').replace('\xa0',' ')
ok=[]
def chk(lab,v,att):b=v==att;ok.append(b);print(('OK ' if b else 'ÉCART ')+lab,v,'' if b else '· attendu '+str(att))
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg,errs=page(b,json.dumps(st),now=dt.datetime(2026,12,1,9))
    E=lambda js:pg.evaluate(js)
    chk('départ : Alimentation −10 100, Transport 8 000, écart 0',E("[envCalc().sol.Alimentation,envCalc().sol.Transport,envEcart()]"),[-10100,8000,0])
    # modifier l'achat : Transport, payé avec Orange Money, daté du 29
    E("openEditTx('a1')");pg.wait_for_timeout(300)
    E("document.getElementById('e-poste').value='Transport';document.getElementById('e-date').value='2026-11-29';payOne('edit','o')")
    E("saveEditTx()");pg.wait_for_timeout(700)
    f=E("txs.find(t=>t.id==='f1')");chk('frais suivent : poche, date, compte',(f['fraisPoste'],f['date'],f['compte']),('Transport','2026-11-29','o'))
    chk('poches : Alimentation 0, Transport 8 000 − 10 100, écart 0',E("[envCalc().sol.Alimentation||0,envCalc().sol.Transport,envEcart()]"),[0,-2100,0])
    chk('comptes : Wave 300 000, OM 39 900',E("comptes.map(c=>soldeCompte(c))"),[300000,39900])
    # ancienne poche supprimée avec 5 000 F : visible et déplaçable
    t=N(E("(_envTout=false,renderEnvDash(),document.getElementById('env-dash').innerText)"))
    chk('ancienne poche visible sur l\'accueil','Ancienne · poche supprimée' in t and '5 000' in t,True)
    pg.click('#env-dash >> text=Ancienne');pg.wait_for_timeout(300)
    chk('écran Déplacer depuis l\'ancienne poche','Déplacer depuis Ancienne' in N(pg.inner_text('#cpt-sheet')),True)
    E("closeSheet()")
    # supprimer une poche non vide : refusé avec explication
    E("setTimeout(()=>removePoste('Dépenses variables','Transport'))");pg.wait_for_timeout(300)
    msg=N(pg.inner_text('#cfm')) if pg.is_visible('#cfm') else ''
    chk('suppression refusée (poche dans le rouge)','est dans le rouge de 2 100 F' in msg,True)
    if pg.is_visible('#cfm [data-r="1"]'):pg.click('#cfm [data-r="1"]')
    pg.wait_for_timeout(300);chk('Transport toujours là',E("CATS['Dépenses variables'].includes('Transport')"),True)
    print('errors',errs)
    print('RÉSULTAT',sum(ok),'/',len(ok))
finally: srv.terminate()
