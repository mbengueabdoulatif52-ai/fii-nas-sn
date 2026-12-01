# Poche « Frais » : frais d'un paiement Wave / OM (champ facultatif), frais de virement, détail, suppression + annulation
import os,sys,subprocess,time,json,datetime as dt;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stub import page
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8771'],cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
V='Dépenses variables'
env={'actif':True,'t0':1,'depart':'2026-11-26','ids0':[],'ar0':340000,'initial':{},'habit':{},'mv':[]}
st={'users/u1/data/settings':{'cats':{'Revenu':['Salaire'],V:['Alimentation','Transport'],'Epargne':['Tabaski']},'budget':{},'custom':{},'modules':{'comptes':True},
  'comptes':[{'id':'w','nom':'Wave','type':'wave','solde0':300000,'date0':'2026-11-26'},{'id':'o','nom':'Orange Money','type':'om','solde0':30000,'date0':'2026-11-26'},
             {'id':'e','nom':'Espèces','type':'especes','solde0':10000,'date0':'2026-11-26'}],'env':env}}
N=lambda s:s.replace(' ',' ').replace('\xa0',' ')
ok=[]
def chk(lab,v,att):b=v==att;ok.append(b);print(('OK ' if b else 'ÉCART ')+lab,v,'' if b else '· attendu '+str(att))
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg,errs=page(b,json.dumps(st),now=dt.datetime(2026,12,1,9));print("chargé",flush=True)
    sold=lambda:pg.evaluate("Object.fromEntries(comptes.map(c=>[c.nom,soldeCompte(c)]))")
    vis=lambda:pg.is_visible('#f-frais')
    pg.evaluate("goP('add',document.querySelectorAll('.ni')[2])");pg.wait_for_timeout(300)
    pg.click("button.chip.v");pg.wait_for_timeout(150)
    pg.evaluate("document.getElementById('f-poste').value='Alimentation';document.getElementById('f-poste').dispatchEvent(new Event('change'))")
    pg.fill('#f-amt','10 000');pg.evaluate("payOne('add','e')");chk('espèces : pas de champ frais',vis(),False)
    pg.evaluate("payOne('add','w')");chk('Wave : champ frais visible',vis(),True)
    chk('pas encore de « dernière fois »','dernière fois' in pg.inner_text('#f-frais-wrap'),False)
    pg.fill('#f-frais','100');print('  ',N(pg.inner_text('#f-frais-tot')))
    pg.fill('#f-cmt','Marché');pg.click('#bsave');pg.wait_for_timeout(800)
    chk('soldes après achat 10 000 + 100 de frais',sold(),{'Wave':289900,'Orange Money':30000,'Espèces':10000})
    C=pg.evaluate("(()=>{const c=envCalc();return{ali:c.sol['Alimentation'],frais:c.sol['Frais']||0,ar:c.ar,ecart:envEcart(),poche:c.P.vari.includes('Frais')}})()")
    chk('poches : Alimentation −10 100, Frais compteur (0, pas une poche), écart 0',C,{'ali':-10100,'frais':0,'ar':340000,'ecart':0,'poche':False})
    chk('accueil : ligne compteur Frais 100 F','Frais de transaction\ncompteur · rien à remplir\n100 F' in N(pg.evaluate("(goP('dash',document.querySelectorAll('.ni')[0]),document.getElementById('env-dash').innerText)")),True)
    pg.evaluate("goP('add',document.querySelectorAll('.ni')[2])");pg.wait_for_timeout(200)
    f=pg.evaluate("txs.find(t=>t.frais==='pay')");m=pg.evaluate("txs.find(t=>t.poste==='Alimentation')")
    chk('frais liés à l\'achat',(f['fraisDe']==m['id'],f['cmt'],f['compte']),(True,'Frais Wave · Marché','w'))
    # champ revenu / poste Frais
    pg.evaluate("payOne('add','w')");chk('champ vidé après enregistrement',pg.input_value('#f-frais'),'')
    chk('« Comme la dernière fois · 100 F »','dernière fois · 100 F' in N(pg.inner_text('#f-frais-wrap')),True)
    pg.click("button.chip.r") if pg.is_visible("button.chip.r") else pg.evaluate("selCat(document.querySelector('.chip'),'Revenu','r')")
    pg.wait_for_timeout(150);chk('revenu : pas de champ frais',vis(),False)
    # virement OM → Wave avec 50 F de frais : pris dans À répartir par défaut
    pg.evaluate("openVirement()");pg.wait_for_timeout(200);pg.select_option('#vi-de','o');pg.select_option('#vi-vers','w')
    pg.fill('#vi-amt','5 000');pg.fill('#vi-frais','50');pg.evaluate("virFraisTouche=true;virPreview()")
    chk('choix « Frais pris dans » = À répartir',pg.input_value('#vi-fp'),'_')
    pg.click('#vi-go');pg.wait_for_timeout(700)
    chk('soldes après virement + 50 F',sold(),{'Wave':294900,'Orange Money':24950,'Espèces':10000})
    chk('À répartir −50, écart 0',pg.evaluate("[envCalc().ar,envEcart()]"),[339950,0])
    # second virement : 30 F pris dans Transport
    pg.evaluate("openVirement()");pg.wait_for_timeout(200);pg.select_option('#vi-de','w');pg.select_option('#vi-vers','e')
    pg.fill('#vi-amt','1 000');pg.fill('#vi-frais','30');pg.evaluate("virFraisTouche=true;virPreview()");pg.select_option('#vi-fp','Transport');pg.click('#vi-go');pg.wait_for_timeout(700)
    chk('Transport −30, À répartir inchangé, écart 0',pg.evaluate("[envCalc().sol['Transport'],envCalc().ar,envEcart()]"),[-30,339950,0])
    chk('frais de virement marqués',pg.evaluate("txs.filter(t=>t.frais==='vir').length"),2)
    pg.evaluate("openEnv('Frais')");pg.wait_for_timeout(300);t=N(pg.inner_text('#cpt-sheet'));print('   fiche:',t.replace('\n',' | ')[:520])
    chk('détail : 180 F, Wave 130, OM 50, paiements 100 · 1, virements 80 · 2, sources',all(x in t for x in ['180 F','Wave\n130 F','Orange Money\n50 F','100 F · 1 fois','80 F · 2 fois','pris dans Alimentation','pris dans À répartir','pris dans Transport']),True)
    pg.evaluate("closeSheet()")
    # suppression de l'achat : ses frais partent avec ; annulation : les deux reviennent, liés
    pg.evaluate(f"setTimeout(()=>delTx('{m['id']}'))");pg.wait_for_timeout(300);print('   modale:',N(pg.inner_text('#dc-yes >> xpath=../..')).replace('\n',' | '))
    chk('la modale annonce les frais','Ses frais (100 F) seront aussi supprimés' in N(pg.inner_text('#dc-yes >> xpath=../..')),True)
    pg.click('#dc-yes');pg.wait_for_timeout(700)
    chk('après suppression (Alimentation revient à 0)',(sold()['Wave'],pg.evaluate("txs.filter(t=>t.frais==='pay').length"),pg.evaluate("envCalc().sol['Alimentation']")),(303970,0,0))
    pg.evaluate(f"undoDelete('{m['id']}')");pg.wait_for_timeout(800)
    r=pg.evaluate("(()=>{const a=txs.find(t=>t.poste==='Alimentation'),f=txs.find(t=>t.frais==='pay');return[!!a,!!f&&f.fraisDe===a.id,f&&f.fraisPoste]})()")
    chk('après annulation (achat + frais liés)',(sold()['Wave'],r,pg.evaluate("[envCalc().sol['Alimentation'],envEcart()]")),(293870,[True,True,'Alimentation'],[-10100,0]))
    # tout réparti : À répartir vide → il faut choisir la poche
    pg.evaluate("(async()=>{const c=envCalc();env.mv.push({id:'zz1aaaa',t:'rep',de:'_',vers:'Transport',amt:c.ar,d:'2026-12-01'});await envSave();})()");pg.wait_for_timeout(500)
    pg.evaluate("openVirement()");pg.wait_for_timeout(200);pg.select_option('#vi-de','w');pg.select_option('#vi-vers','o')
    pg.fill('#vi-amt','1 000');pg.fill('#vi-frais','20');pg.evaluate("virFraisTouche=true;virPreview()")
    chk('À répartir vide : rien de choisi + message',(pg.input_value('#vi-fp'),'pas assez' in pg.inner_text('#vi-fp-note')),('',True))
    pg.click('#vi-go');pg.wait_for_timeout(400);chk('refus sans poche',pg.inner_text('#vi-err'),'Choisis la poche qui paie les frais.')
    print('errors',errs)
    print('RÉSULTAT',sum(ok),'/',len(ok))
finally: srv.terminate()
