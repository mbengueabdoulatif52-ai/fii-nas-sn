# Opérations datées dans le futur : comptées seulement à leur date (poches, comptes, dettes), marquées « à venir »
import os,sys,subprocess,time,json,datetime as dt;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stub import page
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8771'],cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
V='Dépenses variables'
env={'actif':True,'t0':1,'depart':'2026-11-26','ids0':[],'ar0':300000,'initial':{},'habit':{},'mv':[{'id':'aaaa0001','t':'rep','de':'_','vers':'Alimentation','amt':50000,'d':'2026-11-27'}]}
st={'users/u1/data/settings':{'cats':{'Revenu':['Salaire'],V:['Alimentation','Transport']},'budget':{},'custom':{},'modules':{'comptes':True,'dettes':True},
  'comptes':[{'id':'w','nom':'Wave','type':'wave','solde0':300000,'date0':'2026-11-26'}],'env':env,
  'dettes':[{'id':'d'+format(int(dt.datetime(2026,11,30).timestamp()*1000),'x'),'sens':'pret','personne':'Moussa','montant':5000,'date':'2026-12-04','compte':'w'}]},
  'users/u1/transactions/a1':{'amt':10000,'date':'2026-12-05','cat':V,'poste':'Alimentation','cmt':'Marché prévu','compte':'w','ts':'2026-11-30T08:00:00Z'},
  'users/u1/transactions/r1':{'amt':20000,'date':'2026-12-03','cat':'Revenu','poste':'Salaire','compte':'w','ts':'2026-11-30T08:00:00Z'}}
N=lambda s:s.replace(' ',' ').replace('\xa0',' ')
ok=[]
def chk(lab,v,att):b=v==att;ok.append(b);print(('OK ' if b else 'ÉCART ')+lab,v,'' if b else '· attendu '+str(att))
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg,errs=page(b,json.dumps(st),now=dt.datetime(2026,12,1,9))
    E=lambda js:pg.evaluate(js)
    S="[comptes.map(c=>soldeCompte(c))[0],envCalc().ar,envCalc().sol.Alimentation,envEcart()]"
    chk('le 1er déc. : rien de futur compté',E(S),[300000,250000,50000,0])
    t=N(E("(document.querySelectorAll('.ni')[1].click(),document.getElementById('tx-list')?.innerText||document.body.innerText)"))
    chk('historique : « à venir »','à venir' in t,True)
    pg.clock.set_fixed_time(dt.datetime(2026,12,3,9));E("renderCurrent()")
    chk('le 3 : le revenu compte',E(S),[320000,270000,50000,0])
    pg.clock.set_fixed_time(dt.datetime(2026,12,5,9));E("renderCurrent()")
    chk('le 5 : revenu, prêt et achat comptent',E(S),[305000,265000,40000,0])
    # Répéter : les frais notés avec la répétition sont repris
    E("recurEcrire({id:'rx',amt:1000,cat:'Dépenses variables',poste:'Transport',cmt:'Bus',frais:50},['2026-12-05'],1000,'w')");pg.wait_for_timeout(500)
    f=E("txs.find(t=>t.id==='recf_rx_2026-12-05')")
    chk('frais repris et liés',(f and f['fraisDe'],f and f['fraisPoste'],f and f['amt']),('rec_rx_2026-12-05','Transport',50))
    chk('Transport −1 050, Wave −1 050, écart 0',E("[envCalc().sol.Transport,comptes.map(c=>soldeCompte(c))[0],envEcart()]"),[-1050,303950,0])
    E("recurEcrire({id:'rx',amt:1000,cat:'Dépenses variables',poste:'Transport',cmt:'Bus',frais:50},['2026-12-05'],1000,'w')");pg.wait_for_timeout(300)
    chk('pas de doublon',E("txs.filter(t=>t.id.startsWith('recf_rx')).length"),1)
    print('errors',errs)
    print('RÉSULTAT',sum(ok),'/',len(ok))
finally: srv.terminate()
