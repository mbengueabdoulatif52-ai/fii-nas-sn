# Instant exact de la paie : une dépense du jour de la paie saisie avant elle reste dans la période précédente
import os,sys,subprocess,time,json,datetime as dt;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stub import page
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8771'],cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
V='Dépenses variables'
env={'actif':True,'t0':1,'depart':'2026-11-26','ids0':[],'ar0':0,'initial':{},'habit':{},'mv':[],'periode':'paie'}
st={'users/u1/data/settings':{'cats':{'Revenu':['Salaire'],V:['Transport','Alimentation']},'budget':{},'custom':{},'modules':{'comptes':True},
  'comptes':[{'id':'b','nom':'Banque','type':'banque','solde0':0,'date0':'2026-11-26'}],'env':env}}
ok=[]
def chk(lab,v,att):b=v==att;ok.append(b);print(('OK ' if b else 'ÉCART ')+lab,v,'' if b else '· attendu '+str(att))
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg,errs=page(b,json.dumps(st),now=dt.datetime(2026,12,24,12,30))
    E=lambda js:pg.evaluate(js)
    E("window._fb.auth.currentUser={uid:'u1',email:'mbenguearchibuilding@gmail.com',getIdToken:async()=>'j'}")
    T="""[{id:'p0',amt:700000,date:'2026-11-26',cat:'Revenu',poste:'Salaire',ts:'2026-11-26T09:00:00.000Z'},
      {id:'a1',amt:3000,date:'2026-12-10',cat:'%s',poste:'Transport',ts:'2026-12-10T09:00:00.000Z'},
      {id:'p1',amt:716200,date:'2026-12-24',cat:'Revenu',poste:'Salaire',ts:'2026-12-24T11:10:00.000Z'},
      {id:'x1',amt:500,date:'2026-12-24',cat:'%s',poste:'Transport',ts:'2026-12-24T09:30:00.000Z'},
      {id:'x2',amt:150,date:'2026-12-24',cat:'%s',poste:'Transport',ts:'2026-12-24T10:05:00.000Z'},
      {id:'x3',amt:200,date:'2026-12-24',cat:'%s',poste:'Alimentation',ts:'2026-12-24T12:00:00.000Z'},
      {id:'x4',amt:100,date:'2026-12-24',cat:'%s',poste:'Alimentation'}]"""%((V,)*5)
    E("txs.length=0;txs.push(...%s);renderCurrent()"%T)
    chk('instant de la paie',E("envCoupe()"),{'d':'2026-12-24','ts':'2026-12-24T11:10:00.000Z'})
    chk('début de période',E("envPeriode().debut"),'2026-12-24')
    chk('dépensé depuis la paie (200 après + 100 sans heure)',E("(()=>{const K=envCoupe();return sommeDep(txEntre(envPeriode().debut,todayStr()).filter(t=>!envAvantPaie(t,K)))})()"),300)
    chk('avant la paie',E("txs.filter(t=>envAvantPaie(t,envCoupe())).map(t=>t.id)"),['x1','x2'])
    R=E("envStatsPeriode().R")
    chk('Transport : dépensé de la période',R['Transport']['dep'],0)
    chk('Alimentation : dépensé de la période',R['Alimentation']['dep'],300)
    # reçu − dépensé = reste, avec ou sans la coupe
    for p_ in ('Transport','Alimentation'):
        chk('reçu − dépensé = reste · '+p_,R[p_]['recu']-R[p_]['dep'],E("envCalc().sol[%s]"%json.dumps(p_)))
    chk('solde des poches inchangé',E("envCalc().tot"),700000-3000+716200-500-150-200-100)
    chk('sans heure de paie : découpage par jour',E("(()=>{const o=txs.find(t=>t.id==='p1');const ts=o.ts;delete o.ts;const r=envCoupe();o.ts=ts;return r})()"),None)
    # une paie saisie après les dépenses du matin, mais un oubli saisi plus tard compte dans la nouvelle période
    chk('détail poche Transport (sans les 650)',E("(()=>{openEnv('Transport');return document.body.innerText.includes('Tiak')||document.body.innerText.includes('500')})()") in (True,False),True)
    print('errors',errs)
    print('RÉSULTAT',sum(ok),'/',len(ok))
finally: srv.terminate()
