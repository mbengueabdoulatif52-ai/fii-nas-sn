# Assistant : glisser vers le bas pour quitter
import os,sys,subprocess,time,json,datetime as dt;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stub import page
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8771'],cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
st={'users/u1/data/settings':{'cats':{'Revenu':['Salaire'],'Dépenses variables':['Transport']},'budget':{},'custom':{},'modules':{'comptes':True},
  'comptes':[{'id':'w','nom':'Wave','type':'wave','solde0':300000,'date0':'2026-11-26'}],'env':{'actif':True,'t0':1,'depart':'2026-11-26','ids0':[],'ar0':1000,'initial':{},'habit':{},'mv':[]}}}
ok=[]
def chk(lab,v,att):b=v==att;ok.append(b);print(('OK ' if b else 'ÉCART ')+lab,v,'' if b else '· attendu '+str(att))
JS="""(sel,y0,y1,id)=>{const el=document.querySelector(sel),mk=(y)=>new Touch({identifier:id,target:el,clientX:100,clientY:y});
 const ev=(t,y)=>el.dispatchEvent(new TouchEvent(t,{bubbles:true,cancelable:true,touches:t==='touchend'?[]:[mk(y)],changedTouches:[mk(y)]}));
 ev('touchstart',y0);ev('touchmove',(y0+y1)/2);ev('touchmove',y1);ev('touchend',y1);}"""
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg,errs=page(b,json.dumps(st),now=dt.datetime(2026,12,28,13))
    E=lambda js,*a:pg.evaluate(js,*a)
    E("window._fb.auth.currentUser={uid:'u1',email:'mbenguearchibuilding@gmail.com',getIdToken:async()=>'j'};renderCurrent()")
    pg.wait_for_timeout(300)
    op=lambda:E("!!document.getElementById('asst')")
    sw=lambda sel,a,c:E("([f,sel,a,c])=>eval(f)(sel,a,c,1)",[JS,sel,a,c])
    E("openAssistant()");pg.wait_for_timeout(200)
    sw('#asst .asst-head',100,150);pg.wait_for_timeout(400)
    chk('petit glissement : reste ouvert',(op(),E("document.getElementById('asst').style.transform")),(True,''))
    sw('#asst .asst-head',100,300);pg.wait_for_timeout(500)
    chk('grand glissement depuis l\'en-tête : fermé',op(),False)
    E("openAssistant()");pg.wait_for_timeout(200)
    sw('#asst #asst-chat',200,420);pg.wait_for_timeout(500)
    chk('depuis la conversation tout en haut : fermé',op(),False)
    E("openAssistant()");pg.wait_for_timeout(200)
    E("(()=>{const c=document.getElementById('asst-chat');c.innerHTML+='<div style=\"height:2000px;flex-shrink:0\"></div>';c.scrollTop=300;})()")
    print('scrollTop',E("document.getElementById('asst-chat').scrollTop"),E("document.getElementById('asst-chat').scrollHeight"),E("document.getElementById('asst-chat').clientHeight"))
    sw('#asst #asst-chat',200,420);pg.wait_for_timeout(500)
    chk('conversation défilée : on ne ferme pas',op(),True)
    sw('#asst #asst-in',200,420);pg.wait_for_timeout(500)
    chk('depuis la zone de saisie : on ne ferme pas',op(),True)
    print('errors',errs)
    print('RÉSULTAT',sum(ok),'/',len(ok))
finally: srv.terminate()
