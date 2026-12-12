# Assistant : confirmer les récurrentes (dues, doublon, frais Wave, pause, déjà confirmée)
import os,sys,subprocess,time,json,datetime as dt;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stub import page
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8771'],cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
V='Dépenses variables';F='Dépenses fixes'
env={'actif':True,'t0':1,'depart':'2026-11-26','ids0':[],'ar0':360000,'initial':{},'habit':{},'mv':[{'id':'m1','g':'g','d':'2026-11-26','de':'_','vers':'Transport','amt':20000,'t':'rep'},{'id':'m2','g':'g','d':'2026-11-26','de':'_','vers':'Loyer','amt':100000,'t':'rep'}]}
rec=[{'id':'r1','cat':V,'poste':'Transport','amt':1000,'freq':'jour','jour':None,'debut':'2026-12-06','dernier':'2026-12-07','cmt':'Bus','compte':'w','frais':50,'auto':False,'pause':False},
     {'id':'r2','cat':F,'poste':'Loyer','amt':100000,'freq':'mois','jour':8,'debut':'2026-11-08','dernier':'2026-11-08','cmt':'','compte':'e','auto':False,'pause':False},
     {'id':'r3','cat':V,'poste':'Alimentation','amt':500,'freq':'jour','debut':'2026-12-01','dernier':'2026-12-07','compte':None,'auto':False,'pause':True},
     {'id':'r4','cat':V,'poste':'Internet','amt':300,'freq':'semaine','jour':5,'debut':'2026-12-01','dernier':'2026-12-07','compte':None,'auto':False,'pause':False}]
st={'users/u1/data/settings':{'cats':{'Revenu':['Salaire'],V:['Transport','Alimentation','Internet'],F:['Loyer']},'budget':{},'custom':{},'modules':{'comptes':True},
  'comptes':[{'id':'w','nom':'Wave','type':'wave','solde0':300000,'date0':'2026-11-26'},{'id':'e','nom':'Espèces','type':'especes','solde0':60000,'date0':'2026-11-26'}],'env':env,'recur':rec}}
ok=[]
def chk(lab,v,att):b=v==att;ok.append(b);print(('OK ' if b else 'ÉCART ')+lab,v,'' if b else '· attendu '+str(att))
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg,errs=page(b,json.dumps(st),now=dt.datetime(2026,12,8,13))
    E=lambda js:pg.evaluate(js)
    E("window._fb.auth.currentUser={uid:'u1',email:'mbenguearchibuilding@gmail.com',getIdToken:async()=>'j'};renderCurrent()")
    pg.wait_for_timeout(300)
    c=E("asstContexte()")
    chk('colonnes',c['colonnesRecurrentes'][:3],['id','categorie','poste'])
    L={r[0]:r for r in c['recurrentes']}
    chk('r1 dues 8 déc',L['r1'][6],['2026-12-08']);chk('r2 due le 8',L['r2'][6],['2026-12-08'])
    chk('r3 en pause : pas due',L['r3'][6],[]);chk('r4 vendredi non due',L['r4'][6],[])
    chk('compte à confirmer',c['totaux']['recurrentesAConfirmer'],2)
    acts=[{'type':'recurrente','recurrenteId':'r1'},{'type':'recurrente','recurrenteId':'r2','montant':95000},{'type':'recurrente','recurrenteId':'r3'},
          {'type':'recurrente','recurrenteId':'r4'},{'type':'recurrente','recurrenteId':'zz'},{'type':'depense','poste':'Transport','montant':1000,'compte':'w'}]
    pg.route('**/api/assistant',lambda r:r.fulfill(status=200,content_type='application/json',body=json.dumps({'reponse':'ok','actions':acts})))
    pg.click('#asst-btn');pg.fill('#asst-in','x');pg.click('button[aria-label="Envoyer"]');pg.wait_for_timeout(900)
    t=pg.inner_text('#asst-chat').replace('\u202f',' ').replace('\xa0',' ')
    chk('fiches',('Récurrente · Transport' in t,'+ 50 F de frais' in t,'Récurrente · Loyer' in t,'95 000 F' in t,'en pause' in t,'Rien à confirmer' in t,'Récurrente introuvable' in t,'pour éviter un doublon' in t),(True,)*8)
    before=E("txs.length")
    btn=pg.locator('#asst-chat .af-ok')
    btn.nth(0).click();pg.wait_for_timeout(900)   # r1 : 1 000 + 50 de frais
    chk('r1 : dépense + frais',E("txs.filter(t=>t.date==='2026-12-08').map(t=>[t.poste,t.amt,t.compte||null]).sort()"),[['Frais',50,'w'],['Transport',1000,'w']])
    chk('r1 : dernier avancé',E("recur.find(r=>r.id==='r1').dernier"),'2026-12-08')
    btn.nth(0).click();pg.wait_for_timeout(900)   # r2 : montant corrigé 95 000, Espèces
    chk('r2 : loyer 95 000 en espèces',E("txs.filter(t=>t.poste==='Loyer'&&t.date==='2026-12-08').map(t=>[t.amt,t.compte])"),[[95000,'e']])
    chk('plus rien à confirmer',E("asstContexte().totaux.recurrentesAConfirmer"),0)
    chk('2 dépenses + 1 frais ajoutés',E("txs.length")-before,3)
    # double clic / reconfirmation : pas de doublon
    E("asstExec({type:'recurrente',rid:'r1',dates:['2026-12-08'],montant:1000,compte:'w'}).catch(e=>window.__e=e.message)");pg.wait_for_timeout(400)
    chk('reconfirmation refusée',E("window.__e"),'Déjà confirmée entre-temps')
    chk('toujours 3',E("txs.length")-before,3)
    print('errors',errs)
    print('RÉSULTAT',sum(ok),'/',len(ok))
finally: srv.terminate()
