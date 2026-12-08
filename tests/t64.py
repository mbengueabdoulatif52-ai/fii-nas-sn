# Assistant : réservé au bon compte, fiches contrôlées puis enregistrées avec la logique de l'appli
import os,sys,subprocess,time,json,datetime as dt;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stub import page
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8771'],cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
V='Dépenses variables'
env={'actif':True,'t0':1,'depart':'2026-11-26','ids0':[],'ar0':360000,'initial':{},'habit':{'Alimentation':1500},'mv':[]}
st={'users/u1/data/settings':{'cats':{'Revenu':['Salaire'],V:['Alimentation','Transport'],'Dépenses fixes':['Loyer'],'Epargne':['Tabaski']},'budget':{},'custom':{},'modules':{'comptes':True,'dettes':True},
  'comptes':[{'id':'w','nom':'Wave','type':'wave','solde0':300000,'date0':'2026-11-26'},{'id':'o','nom':'Orange Money','type':'om','solde0':50000,'date0':'2026-11-26'},{'id':'e','nom':'Espèces','type':'especes','solde0':10000,'date0':'2026-11-26'}],
  'dettes':[{'id':'dmoussa1','sens':'pret','personne':'Moussa','montant':15000,'date':'2026-11-12','compte':None}],'env':env},
  'users/u1/transactions/x1':{'amt':2000,'date':'2026-12-07','cat':V,'poste':'Alimentation','cmt':'pain','compte':'e','ts':'2026-12-07T08:00:00Z'},
  'users/u1/transactions/x2':{'amt':500,'date':'2026-12-07','cat':V,'poste':'Transport','cmt':'doublon','compte':'e','ts':'2026-12-07T09:00:00Z'}}
ACTIONS=[
 {'type':'repartir','lignes':[{'poste':'Alimentation','montant':50000},{'poste':'transport','montant':20000}]},
 {'type':'depense','categorie':V,'poste':'Transport','montant':3500,'date':'2026-12-07','compte':'w','frais':35,'note':'taxi'},
 {'type':'depense','categorie':V,'poste':'coiffeur','montant':2000,'compte':'e'},
 {'type':'deplacer','de':'Alimentation','vers':'Transport','montant':5000},
 {'type':'virement','de':'w','vers':'e','montant':10000,'frais':100},
 {'type':'dette','sens':'pret','personne':'Fatou','montant':7000,'compte':'o'},
 {'type':'remboursement','detteId':'dmoussa1','montant':5000,'compte':'w'},
 {'type':'modif_tx','txId':'x1','montant':2500},
 {'type':'suppr_tx','txId':'x2'},
 {'type':'depense','poste':'Alimentation','montant':0},
 {'type':'remboursement','detteId':'inventé','montant':100}]
ok=[]
def chk(lab,v,att):b=v==att;ok.append(b);print(('OK ' if b else 'ÉCART ')+lab,v,'' if b else '· attendu '+str(att))
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg,errs=page(b,json.dumps(st),now=dt.datetime(2026,12,8,9))
    E=lambda js:pg.evaluate(js)
    chk('autre compte : pas de bouton',pg.is_visible('#asst-btn'),False)
    E("window._fb.auth.currentUser={uid:'u1',email:'mbenguearchibuilding@gmail.com',getIdToken:async()=>'jeton'};renderCurrent()")
    chk('bon compte : bouton visible',pg.is_visible('#asst-btn'),True)
    recu={}
    def route(r):
      recu['body']=json.loads(r.request.post_data);recu['auth']=r.request.headers.get('authorization')
      r.fulfill(status=200,content_type='application/json',body=json.dumps({'reponse':'Je prépare tout, valide :','actions':ACTIONS}))
    pg.route('**/api/assistant',route)
    pg.click('#asst-btn');pg.fill('#asst-in','plein de choses');pg.keyboard.press('Enter');pg.wait_for_timeout(800)
    ctx=recu['body']['context']
    chk('envoyé : jeton, message, données',(recu['auth'],recu['body']['message'],ctx['poches']['aRepartir'],len(ctx['comptes']),ctx['transactions'][0][0]),('Bearer jeton','plein de choses',360000,3,'x2'))
    chk('totaux calculés par l\'appli',(ctx['totaux']['totalComptes'],ctx['totaux']['aRepartir'],ctx['poches']['colonnes'][6]),(357500,360000,'depassementDuPrevu'))
    chk('dépassements calculés (prévu 1 500, dépensé 2 000)',(ctx['totaux']['depassements'],ctx['totaux']['totalDepassements'],'Transport' in ctx['totaux']['pochesSansPrevu']),([['Alimentation',1500,2000,500]],500,True))
    fiches=pg.locator('#asst-chat .af-ok');chk('9 fiches valides, 2 refusées',(fiches.count(),pg.locator('#asst-chat >> text=précise-le').count()),(9,2))
    t=pg.inner_text('#asst-chat')
    chk('fiche frais + nouveau poste',('+ 35 F de frais' in t,'Nouveau poste, il sera créé' in t),(True,True))
    for i in range(9):
      pg.locator('#asst-chat .af-ok').first.click();pg.wait_for_timeout(450)
    chk('9 enregistrées',pg.locator('#asst-chat >> text=✓ Enregistrée').count(),9)
    R=E("(()=>{const c=envCalc();return{ali:c.sol.Alimentation,tra:c.sol.Transport,coif:c.sol.Coiffeur,ar:c.ar,ecart:envEcart(),cpt:comptes.map(x=>soldeCompte(x)),moussa:resteDette(dettes.find(d=>d.id==='dmoussa1')),fatou:dettes.filter(d=>d.personne==='Fatou').length,x1:txs.find(t=>t.id==='x1').amt,x2:!!txs.find(t=>t.id==='x2'),coifPoste:CATS['Dépenses variables'].includes('Coiffeur')}})()")
    print('  ',R)
    # x1 2000 → 2500 (Alimentation −500 de plus) ; x2 supprimée (Transport +500)
    chk('poches',(R['ali'],R['tra'],R['coif']),(50000-5000-2500,20000+5000-3535,-2000))
    chk('À répartir : −70 000 répartis, −100 frais, −7 000 prêtés, +5 000 remboursés',R['ar'],360000-70000-100-7000+5000)
    chk('comptes : Wave, OM, Espèces',R['cpt'],[300000-3535-10100+5000,50000-7000,10000-2500+10000-2000])
    chk('écart 0',R['ecart'],0)
    chk('dettes, modif, suppression, poste créé',(R['moussa'],R['fatou'],R['x1'],R['x2'],R['coifPoste']),(10000,1,2500,False,True))
    # erreur serveur affichée
    pg.unroute('**/api/assistant');pg.route('**/api/assistant',lambda r:r.fulfill(status=429,content_type='application/json',body=json.dumps({'error':'Limite gratuite de Gemini atteinte pour le moment. Réessaie dans une minute.'})))
    pg.fill('#asst-in','encore');pg.keyboard.press('Enter');pg.wait_for_timeout(500)
    chk('erreur affichée','Limite gratuite' in pg.inner_text('#asst-chat'),True)
    # 503 puis réussite : relance automatique
    n={'k':0}
    def r503(r):
      n['k']+=1
      if n['k']==1:r.fulfill(status=503,content_type='application/json',body=json.dumps({'error':'surchargé'}))
      else:r.fulfill(status=200,content_type='application/json',body=json.dumps({'reponse':'Me revoilà','actions':[]}))
    pg.unroute('**/api/assistant');pg.route('**/api/assistant',r503)
    pg.fill('#asst-in','encore');pg.keyboard.press('Enter');pg.wait_for_timeout(1500)
    chk('message d\'attente pendant la relance','je réessaie (2/3)' in pg.inner_text('#asst-chat'),True)
    pg.wait_for_timeout(5000)
    chk('réponse après relance',(n['k'],'Me revoilà' in pg.inner_text('#asst-chat')),(2,True))
    print('errors',errs)
    print('RÉSULTAT',sum(ok),'/',len(ok))
finally: srv.terminate()
