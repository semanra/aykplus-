"""tema149.py : tek squat karesiyle arka plan seçenekleri, uygulamanın gerçek hareket sayfasında, iki tema"""
import sys,os,base64,io; from filmkur import *; from PIL import ImageDraw; from aciciz import FT
REPO=os.environ["DEPO"]; sys.path[:0]=[REPO+r"\scripts\kontrol"]
os.makedirs("g/t149",exist_ok=True); B=(120,225,1040,1225); oku=lambda p:np.array(Image.open(p).convert("RGBA"))
S=oku("y/plan/saf/alt.png"); M=oku("y/plan/saf/m_alt.png"); L=isik(S,M,"turkuaz",ol=2.).astype(float); A=S[...,3]/255.; g=np.clip(L-np.array((12,14,13)),0,255); al=np.clip(g.max(2)/235.,0,1)*(A<1); teal=np.array((40,235,216.)); 
ca=np.maximum(A,al*(1-A)); rgb=np.where((A>.02)[...,None],L,teal); Image.fromarray(np.dstack([rgb,ca*255]).clip(0,255).astype("u1"),"RGBA").crop(B).save("g/t149/saydam.png")
Image.open("y/film_s2/f_k3/f_0064.png").convert("RGB").crop(B).save("g/t149/studyo.png")
def u(p): return "data:image/png;base64,"+base64.b64encode(open(p,"rb").read()).decode()
SA,ST=u("g/t149/saydam.png"),u("g/t149/studyo.png"); im=lambda s:f'<img src="{s}" style="display:block;width:100%;position:relative">'
golge="<div style=\"position:absolute;left:18%%;right:18%%;bottom:3%%;height:9%%;border-radius:50%%;background:rgba(0,0,0,%s);filter:blur(12px)\"></div>"
kut=lambda st,ic:f'<div style="position:relative;border-radius:20px;overflow:hidden;margin:6px 0 12px;{st}">{ic}</div>'
O=[("1  Koyu stüdyo (143'teki)",lambda a:kut("",im(ST))),("2  Saydam, kartsız",lambda a:kut("",im(SA))),
   ("3  Uygulamanın kart rengi",lambda a:kut("background:"+("radial-gradient(75% 60% at 50% 55%,#FFFFFF,#DDE3E3)" if a else "radial-gradient(75% 60% at 50% 55%,#26292B,#141416)"),(golge%(".28" if a else ".6"))+im(SA))),
   ("4  Koyu kart + turkuaz arka ışık",lambda a:kut("background:radial-gradient(60% 50% at 50% 48%,#15413E,#101413 75%)",(golge%".6")+im(SA)))]
from ortak import server,TEST_INIT,SEED; from playwright.sync_api import sync_playwright
with server(REPO) as url, sync_playwright() as p:
    b=p.chromium.launch()
    for a in(0,1):
        c=b.new_context(viewport=dict(width=390,height=760),device_scale_factor=2,locale="tr-TR",color_scheme="light" if a else "dark",service_workers="block"); pg=c.new_page(); pg.add_init_script(TEST_INIT); pg.goto(url); pg.wait_for_function("typeof openExInfo==='function' && typeof state!=='undefined' && !!state"); pg.wait_for_timeout(600)
        pg.evaluate("a=>{state.settings.theme=a?'light':'dark'; state.activeTab='gym'; renderAll(); if(typeof applyTheme==='function')applyTheme(); openExInfo('Barbell Back Squat (High-Bar / Low-Bar)')}",a); pg.wait_for_selector("#exInfoImg"); pg.wait_for_timeout(300)
        for i,(t,f) in enumerate(O):
            pg.evaluate("h=>{let e=document.querySelector('#t149')||document.querySelector('#exInfoImg'); const d=document.createElement('div'); d.id='t149'; d.innerHTML=h; e.replaceWith(d)}",f(a)); pg.wait_for_timeout(250); pg.screenshot(path=f"g/t149/{i}{a}.png")
    b.close()
w,h=Image.open("g/t149/00.png").size; W,H=w//2+40,h//2+20; W=int(w*.62)+36; H=int(h*.62); o=Image.new("RGB",(4*W+36,2*H+150),(58,62,64)); D=ImageDraw.Draw(o)
for i,(t,f) in enumerate(O):
    D.text((36+i*W,22),t,font=FT(25),fill=(245,245,245))
    for a in(0,1): o.paste(Image.open(f"g/t149/{i}{a}.png").convert("RGB").resize((int(w*.62),H),3),(36+i*W,66+a*(H+36)))
o.save(sys.argv[1]); print(o.size)
