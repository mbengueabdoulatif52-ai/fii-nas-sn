# Mouvements de poches dans leur propre collection : migration, deux appareils, ancien appareil, annulation
import os,sys,subprocess,time,json,datetime as dt;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stub import page
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8771'],cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
V='Dépenses variables'
env={'actif':True,'t0':1,'depart':'2026-11-26','ids0':[],'ar0':300000,'initial':{},'habit':{},'mv':[
  {'id':'mi0aaaa1','t':'rep','de':'_','vers':'Alimentation','amt':50000,'d':'2026-11-27'},
  {'id':'mi0aaaa2','t':'rep','de':'_','vers':'Transport','amt':20000,'d':'2026-11-27'}]}
st={'users/u1/data/settings':{'cats':{'Revenu':['Salaire'],V:['Alimentation','Transport','Loisirs']},'budget':{},'custom':{},'modules':{},'env':env}}
ok=[]
def chk(lab,v,att):b=v==att;ok.append(b);print(('OK ' if b else 'ÉCART ')+lab,v,'' if b else '· attendu '+str(att))
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg,errs=page(b,json.dumps(st),now=dt.datetime(2026,12,1,9));pg.wait_for_timeout(600)
    E=lambda js:pg.evaluate(js)
    SOL="(()=>{const c=envCalc();return[c.ar,c.sol.Alimentation,c.sol.Transport,c.sol.Loisirs]})()"
    store="(async()=>{const s=await window._fb.getDocs('users/u1/poches_mv');return s.docs.map(d=>d.id).sort()})()"
    chk('migration : 2 documents',E(store),['mi0aaaa1','mi0aaaa2'])
    chk('réglages sans mouvements',E("(async()=>{const s=await window._fb.getDoc('users/u1/data/settings');return 'mv' in (s.data().env||{})})()"),False)
    chk('soldes identiques',E(SOL),[230000,50000,20000,0])
    # autre appareil : ajoute un mouvement directement
    E("window._fb.setDoc(window._fb.doc(window._fb.db,'users/u1/poches_mv/zz9autre'),{t:'rep',de:'_',vers:'Loisirs',amt:10000,d:'2026-12-01'})");pg.wait_for_timeout(400)
    # cet appareil : déplace 5 000 d'Alimentation vers Transport
    E("(async()=>{env.mv.push({id:envNouvId(),t:'dep',de:'Alimentation',vers:'Transport',amt:5000,d:'2026-12-01'});await envSave();})()");pg.wait_for_timeout(500)
    chk('les deux opérations gardées',E(SOL),[220000,45000,25000,10000])
    chk('4 documents',len(E(store)),4)
    # ancien appareil (version précédente) : réécrit ses réglages avec un mouvement dedans
    E("(async()=>{const s=await window._fb.getDoc('users/u1/data/settings');const d=s.data();d.env={...d.env,mv:[{id:'mi0vieux',t:'rep',de:'_',vers:'Loisirs',amt:1000,d:'2026-12-01'}]};await window._fb.setDoc(window._fb.doc(window._fb.db,'users/u1/data/settings'),d);})()");pg.wait_for_timeout(900)
    chk('ancien appareil : rien perdu, son mouvement repris',E(SOL),[219000,45000,25000,11000])
    chk('5 documents, réglages vidés',(len(E(store)),E("(async()=>{const s=await window._fb.getDoc('users/u1/data/settings');return (s.data().env.mv||[]).length})()")),(5,0))
    # annuler un mouvement : le document disparaît
    E("(async()=>{env.mv=env.mv.filter(m=>m.id!=='zz9autre');await envSave();})()");pg.wait_for_timeout(500)
    chk('annulation',(len(E(store)),E(SOL)),(4,[229000,45000,25000,1000]))
    # sauvegarde : contient les mouvements
    E("window.__dl=null;URL.createObjectURL=b=>{window.__blob=b;return 'blob:x'}")
    print('errors',errs)
    print('RÉSULTAT',sum(ok),'/',len(ok))
finally: srv.terminate()
