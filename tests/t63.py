# Réparation des postes réécrits par la version 95, et cause corrigée (la migration garde les postes)
import os,sys,subprocess,time,json,datetime as dt;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stub import page
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8771'],cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
V='Dépenses variables';F='Dépenses fixes'
D={'Revenu':['Salaire','Autres revenus'],F:['Loyer','Electricité','Eau','Téléphone et internet'],V:['Alimentation','Transport','Santé','Famille et dons','Loisirs','Imprévus'],'Epargne':['Epargne']}
ok=[]
def chk(lab,v,att):b=v==att;ok.append(b);print(('OK ' if b else 'ÉCART ')+lab,v,'' if b else '· attendu '+str(att))
CATS="(async()=>{const s=await window._fb.getDoc('users/u1/data/settings');return s.data().cats})()"
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    # 1. compte touché : postes par défaut réécrits, mouvements déjà migrés
    env={'actif':True,'t0':1,'depart':'2026-11-26','ids0':[],'ar0':300000,'initial':{},'habit':{'Tour de famille':20000},'mv':[]}
    st={'users/u1/data/settings':{'cats':D,'budget':{},'custom':{},'modules':{},'env':env},
      'users/u1/transactions/a1':{'amt':1500,'date':'2026-11-28','cat':F,'poste':'Frais bancaires','ts':'2026-11-28T08:00:00Z'},
      'users/u1/poches_mv/m1':{'t':'rep','de':'_','vers':'Tour de famille','amt':20000,'d':'2026-11-27'}}
    pg,errs=page(b,json.dumps(st),now=dt.datetime(2026,12,2,9));pg.wait_for_timeout(900)
    c=pg.evaluate(CATS)
    chk('Frais bancaires rétabli dans les dépenses fixes','Frais bancaires' in c[F],True)
    chk('Tour de famille rétabli (poche)','Tour de famille' in c[V],True)
    chk('poche Tour de famille : 20 000',pg.evaluate("envCalc().sol['Tour de famille']"),20000)
    chk('une seule fois',pg.evaluate("(async()=>{const s=await window._fb.getDoc('users/u1/data/settings');return s.data().postesRep95})()"),True)
    pg.context.close()
    # 2. compte non touché (un poste par défaut supprimé) : rien n'est ajouté
    D2=json.loads(json.dumps(D));D2[V].remove('Imprévus')
    st2={'users/u1/data/settings':{'cats':D2,'budget':{},'custom':{},'modules':{}},
      'users/u1/transactions/a1':{'amt':1500,'date':'2026-11-28','cat':V,'poste':'Vieux poste','ts':'2026-11-28T08:00:00Z'}}
    pg,errs2=page(b,json.dumps(st2),now=dt.datetime(2026,12,2,9));pg.wait_for_timeout(900)
    chk('compte non touché : rien ajouté','Vieux poste' in pg.evaluate(CATS)[V],False)
    pg.context.close()
    # 3. la migration des mouvements garde maintenant les postes perso
    env3={'actif':True,'t0':1,'depart':'2026-11-26','ids0':[],'ar0':300000,'initial':{},'habit':{},'mv':[{'id':'mi0aaaa1','t':'rep','de':'_','vers':'Tour de famille','amt':5000,'d':'2026-11-27'}]}
    st3={'users/u1/data/settings':{'cats':{'Revenu':['Salaire'],V:['Alimentation','Tour de famille'],F:['Frais bancaires']},'budget':{},'custom':{},'modules':{},'env':env3}}
    pg,errs3=page(b,json.dumps(st3),now=dt.datetime(2026,12,2,9));pg.wait_for_timeout(900)
    chk('migration : postes perso intacts',pg.evaluate(CATS),{'Revenu':['Salaire'],V:['Alimentation','Tour de famille'],F:['Frais bancaires']})
    print('errors',errs+errs2+errs3)
    print('RÉSULTAT',sum(ok),'/',len(ok))
finally: srv.terminate()
