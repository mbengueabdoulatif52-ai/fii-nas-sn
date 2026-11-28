# Mes comptes : soldes attendus sur les cas courants (création, dépense, revenu, paiement réparti, virement + frais,
# correction, modification / suppression d'une transaction, dépense oubliée datée d'avant la création du compte)
import os,sys,subprocess,time,json,datetime as dt;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stub import page
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8771'],cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
V='Dépenses variables'
st={'users/u1/data/settings':{'cats':{'Revenu':['Salaire'],'Dépenses variables':['Alimentation','Transport']},'budget':{},'custom':{},'modules':{'comptes':True},'comptes':[]}}
N=lambda s:s.replace(' ',' ').replace('\xa0',' ')
ok=[]
def verif(lab,pg,att):
  r=pg.evaluate("Object.fromEntries(comptes.map(c=>[c.nom,soldeCompte(c)]))");b=r==att;ok.append(b)
  print(('OK ' if b else 'ÉCART ')+lab,r,'' if b else '· attendu '+str(att))
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg,errs=page(b,json.dumps(st),now=dt.datetime(2026,11,28,18))
    sv=lambda js:(pg.evaluate("(async()=>{const{db,collection,addDoc,doc,setDoc,deleteDoc}=window._fb;"+js+"})()"),pg.wait_for_timeout(500))
    # 1. création de deux comptes par l'écran
    for k,(nom,typ,s) in enumerate([('Wave','wave','50 000'),('Espèces','especes','10 000')]):
      pg.clock.set_fixed_time(dt.datetime(2026,11,28,18,0,k+1))
      pg.evaluate("goP('cpt',null);openAddCompte()");pg.wait_for_timeout(200)
      pg.evaluate(f"pickCptType('{typ}')");pg.fill('#ac-nom',nom);pg.fill('#ac-solde',s);pg.click('#ac-go');pg.wait_for_timeout(500)
    verif('création',pg,{'Wave':50000,'Espèces':10000})
    w,e=pg.evaluate("comptes.map(c=>c.id)")
    # 2. dépense Wave, revenu Wave, dépense réglée en deux parts
    sv(f"await addDoc(collection(db,dataPath()+'/transactions'),{{amt:3000,date:'2026-11-28',cat:'{V}',poste:'Transport',compte:'{w}',ts:new Date().toISOString()}});")
    sv(f"await addDoc(collection(db,dataPath()+'/transactions'),{{amt:20000,date:'2026-11-28',cat:'Revenu',poste:'Salaire',compte:'{w}',ts:new Date().toISOString()}});")
    sv(f"await addDoc(collection(db,dataPath()+'/transactions'),{{amt:9000,date:'2026-11-28',cat:'{V}',poste:'Alimentation',parts:[{{compte:'{w}',amt:5000}},{{compte:'{e}',amt:4000}}],ts:new Date().toISOString()}});")
    verif('dépense, revenu, paiement réparti 5 000 + 4 000',pg,{'Wave':62000,'Espèces':6000})
    # 3. virement par l'écran, avec 100 F de frais
    pg.evaluate("openVirement()");pg.wait_for_timeout(200);pg.select_option('#vi-de',w);pg.select_option('#vi-vers',e)
    pg.fill('#vi-amt','10 000');pg.fill('#vi-frais','100');pg.evaluate("virFraisTouche=true;virPreview()");pg.click('#vi-go');pg.wait_for_timeout(600)
    verif('virement 10 000 Wave → Espèces + 100 F de frais',pg,{'Wave':51900,'Espèces':16000})
    # 4. correction du solde par l'écran
    pg.evaluate(f"openCorrection('{e}')");pg.wait_for_timeout(200);pg.fill('#co-val','15 500');pg.click('#co-go');pg.wait_for_timeout(600)
    verif('correction Espèces à 15 500',pg,{'Wave':51900,'Espèces':15500})
    # 5. modifier le compte d'une dépense, puis la supprimer
    tid=pg.evaluate("txs.find(t=>t.poste==='Transport').id")
    sv(f"await setDoc(doc(db,dataPath()+'/transactions/{tid}'),{{amt:3000,date:'2026-11-28',cat:'{V}',poste:'Transport',compte:'{e}',ts:new Date().toISOString()}});")
    verif('dépense de 3 000 passée de Wave à Espèces',pg,{'Wave':54900,'Espèces':12500})
    sv(f"await deleteDoc(doc(db,dataPath()+'/transactions/{tid}'));")
    verif('dépense supprimée',pg,{'Wave':54900,'Espèces':15500})
    # 6. dépense oubliée d'hier (avant la création du compte) : le solde saisi la contenait déjà
    sv(f"await addDoc(collection(db,dataPath()+'/transactions'),{{amt:2000,date:'2026-11-27',cat:'{V}',poste:'Alimentation',compte:'{w}',cmt:'oubliée',ts:new Date().toISOString()}});")
    verif('dépense oubliée du 27 (compte créé le 28 avec son vrai solde)',pg,{'Wave':54900,'Espèces':15500})
    print('détail Wave :',N(pg.evaluate(f"(openCompteDetail('{w}'),document.getElementById('cpt-sheet').innerText)")).replace('\n',' | ')[:400])
    print('errors',errs)
    print('RÉSULTAT',sum(ok),'/',len(ok))
finally: srv.terminate()
