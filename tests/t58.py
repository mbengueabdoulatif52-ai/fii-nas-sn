# Poches + Mes comptes : carte d'écart (au-delà de 1 000 F), liste des transactions sans compte, aligner sur les comptes
import os,sys,subprocess,time,json,datetime as dt;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stub import page
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8771'],cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
V='Dépenses variables'
env={'actif':True,'t0':1,'depart':'2026-11-26','ids0':[],'ar0':300000,'initial':{'Tabaski':20000},'habit':{},'mv':[]}
st={'users/u1/data/settings':{'cats':{'Revenu':['Salaire'],'Dépenses variables':['Alimentation','Transport'],'Epargne':['Tabaski']},'budget':{},'custom':{},'modules':{'comptes':True},
  'comptes':[{'id':'w','nom':'Wave','type':'wave','solde0':320000,'date0':'2026-11-26'}],'env':env},
  'users/u1/transactions/t1':{'amt':8000,'date':'2026-11-27','cat':V,'poste':'Alimentation','cmt':'Marché','compte':'w','ts':'2026-11-27T10:00:00Z'}}
N=lambda s:s.replace(' ',' ').replace('\xa0',' ')
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg,errs=page(b,json.dumps(st),now=dt.datetime(2026,11,28,18))
    E=lambda:pg.evaluate('envEcart()')
    t=N(pg.inner_text('#env-dash'));print('d\'accord au départ (épargne de départ comprise): écart',E(),'· carte:','ne disent pas pareil' in t)
    sv=lambda js:(pg.evaluate("(async()=>{const{db,collection,addDoc}=window._fb;"+js+"})()"),pg.wait_for_timeout(500))
    sv(f"await addDoc(collection(db,dataPath()+'/transactions'),{{amt:6500,date:'2026-11-28',cat:'{V}',poste:'Transport',cmt:'Taxi',ts:'2026-11-28T10:00:00Z'}});")
    t=N(pg.inner_text('#env-dash'));print('taxi noté sans compte: écart',E(),'· carte:','ne disent pas pareil' in t)
    if 'ne disent pas pareil' in t: print('  carte:',t.split('ne disent pas pareil')[1].split('Regarder')[0].replace('\n',' | '))
    pg.screenshot(path='/tmp/ecart.png')
    pg.click('#env-dash >> text=Regarder et corriger');pg.wait_for_timeout(300)
    print('fiche:',N(pg.inner_text('#cpt-sheet')).replace('\n',' | ')[:330])
    pg.click('#cpt-sheet >> text=Aligner sur mes comptes');pg.wait_for_timeout(600)
    t=N(pg.inner_text('#env-dash'));print('après alignement: écart',E(),'· carte:','ne disent pas pareil' in t,'· à répartir',pg.evaluate('envCalc().ar'))
    sv(f"await addDoc(collection(db,dataPath()+'/transactions'),{{amt:500,date:'2026-11-28',cat:'{V}',poste:'Alimentation',cmt:'Pain',ts:'2026-11-28T11:00:00Z'}});")
    t=N(pg.inner_text('#env-dash'));print('petit écart de 500 F: écart',E(),'· carte:','ne disent pas pareil' in t)
    pg.click('#env-dash >> text=Mes comptes');pg.wait_for_timeout(400)
    pg.evaluate("openAddCompte()");pg.wait_for_timeout(200)
    print('page comptes atteinte depuis l\'accueil:',pg.is_visible('#cpt-page'),'· types proposés:',N(pg.inner_text('#ac-types')).replace('\n',' | '))
    pg.evaluate("pickCptType('om')");pg.fill('#ac-solde','15 000');pg.click('#ac-go');pg.wait_for_timeout(500)
    print('compte ajouté:',pg.evaluate("comptes.map(c=>c.nom)"))
    print('errors',errs)
finally: srv.terminate()
