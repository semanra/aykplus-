# Uygulamanın gerçek öğelerini HTML olarak kopyalar: her ekranda bir seçici listesi. python parca.py <çıktı> <dil>
import sys,os,json,base64
sys.path.insert(0,"scripts/magaza"); import ekranlar as E, cekim as C
from ortak import server, NO_ANIM
from playwright.sync_api import sync_playwright
OUT,l=sys.argv[1:3]
AL="""([sels])=>{const vars={};for(const [k,v] of document.body.computedStyleMap())if(k.startsWith('--'))vars[k]=v[0].toString();
 const o={vars,cls:document.body.className,html:document.documentElement.className,p:{}};
 for(const [ad,s,hepsi] of sels){const es=[...document.querySelectorAll(s)].filter(e=>e.getBoundingClientRect().width>0);if(!es.length){o.p[ad]=null;continue}
  o.p[ad]=(hepsi?es:es.slice(0,1)).map(e=>{const r=e.getBoundingClientRect(),c=getComputedStyle(e);return{w:r.width,h:r.height,x:r.x,y:r.y,html:e.outerHTML,color:c.color,bg:c.backgroundColor,fs:c.fontSize}})}
 return o}"""
EK=[
 ("beslenme","switchTab('nutrition'); setNutriView('today'); window.scrollTo(0,0)",[("hero",".n-hero",0),("seg","#nvToday .n-seg",0)]),
 ("yedin","nyOpen(%CUMLE%); nyCheck()",[("satir","#nyOut .yz-it",1),("alt","#yzFoot",0),("grup","#nyOut .yz-meal",0)]),
 ("sonra","nyGo(); await new Promise(r=>setTimeout(r,1500)); window.scrollTo(0,0)",[("hero",".n-hero",0)]),
 ("vaktim","switchTab('gym'); setGymView('today'); openTrim(); trimPick(30)",[("seg","#exSheetBody .t-seg",0),("sum",".tm-sum",0),("li",".tm-li",1),("h",".tm-h",1),("grp",".tm-grp",1),("body","#exSheetBody",0)]),
 ("set","closeModal('exSheet'); startWorkout(); toggleSetDone(0,0); toggleSetDone(0,1); stopTimer(); renderAll()",[("satir","#exCard_0 .sw-wrap",1),("kart","#exCard_0",0)]),
 ("setok","toggleSetDone(0,2); startTimer(90)",[("satir","#exCard_0 .sw-wrap",1),("hap","#restPillInner",0)]),
 ("guc","activeDay().exercises.forEach((ex,e)=>ex.sets.forEach((x,i)=>{if(!x.done)toggleSetDone(e,i)}));stopTimer();void finishAndLogWorkout();await new Promise(r=>setTimeout(r,300));document.getElementById('uiDlgOk').click();await new Promise(r=>setTimeout(r,900));closeModal('finishModal');switchTab('progress');setProgressView('guc');window.scrollTo(0,0)",[("grafik","#pExChart",0),("svg","#pExChart svg.p-chart",0)]),
 ("olcum","switchTab('mobility'); flexOpen(0,true)",[("govde","#flexBody",0),("img","#flexBody img",1),("svg","#flexBody svg",1)]),
 ("esneme","closeModal('flexModal'); mobSesStart(mobRoutines()[0].id)",[("img","#mobTImg",0),("baslik","#mobTTitle",0)]),
]
with server(E.REPO) as url, sync_playwright() as p:
    b=p.chromium.launch()
    cx=b.new_context(locale="tr-TR" if l=="tr" else "en-US",color_scheme="dark",viewport={"width":390,"height":844},device_scale_factor=2,has_touch=True)
    cx.add_init_script(E.FAKE_NATIVE); cx.add_init_script(NO_ANIM+";window.AYK_PF_FLAT=false;")
    pg=cx.new_page(); hata=[]; pg.on("pageerror",lambda e:hata.append(str(e)))
    pg.goto(url); pg.wait_for_function("window.aykBooted===true"); pg.evaluate(E.SETUP,l); pg.evaluate(C.EK); pg.wait_for_timeout(400); R={}
    for ad,js,sel in EK:
      pg.evaluate("async()=>{"+js.replace("%CUMLE%",json.dumps(C.CUMLE[l]))+"}"); pg.wait_for_timeout(500)
      R[ad]=pg.evaluate(AL,[sel]); pg.screenshot(path=f"{OUT}/ham-{l}-{ad}.png")
      print(l,ad,{k:(v and [(round(x['w']),round(x['h'])) for x in v][:8]) for k,v in R[ad]["p"].items()})
    json.dump(R,open(f"{OUT}/parca-{l}.json","w",encoding="utf8"),ensure_ascii=False); print(l,"hata",hata)
    if l=="tr":
      ks=pg.evaluate("()=>muscleMapCache.map(c=>c.key)"); k=[x for x in json.loads(ks[-1])[0] if x[1]>0]
      once=["Göğüs","Ön Omuz","Yan Omuz","Omuz"]; k.sort(key=lambda x:(once.index(x[0]) if x[0] in once else 9,-x[1])); print("kas",k)
      for n in range(len(k)+1):
        u=pg.evaluate("async m=>{const c=await paintMuscleMap3d(m,{theme:'dark',scale:'session'});return c.toDataURL('image/png')}",{a:v for a,v in k[:n]})
        open(f"{OUT}/kas{n}.png","wb").write(base64.b64decode(u.split(",")[1]))
    b.close()
