"""AYK+ | 12 ölçü • python video5.py --dil tr,en --ses ses5.wav"""
import argparse
import asyncio
import base64
import bisect
import io
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import time

# Spawn ile çalışan işçiler import sırasında dosya üretmez.
sys.dont_write_bytecode = True
REPO = Path("C:/Users/aykaraali/Desktop/Project AYK+/AYK-Plus-v12-yedek")
sys.path.insert(0, str(REPO / "scripts" / "magaza"))
import cekim as C
import ekranlar as E
import vitrin as VT
import video as V1
from ortak import server
import imageio_ffmpeg
from PIL import Image, ImageChops, ImageDraw
from playwright.async_api import async_playwright

# Windows spawn, video5 modülünü yeniden çözerken yönetmenin klasöründeki
# eski kopyayı değil bu dosyayı bulsun.
sys.path.insert(0, str(Path(__file__).resolve().parent))

T, G, V, INK, PAPER = VT.T, VT.G, VT.V, VT.INK, VT.PAPER
OUT = Path(VT.KOK) / "video5"
RW, RH, RS = 390, 844, 2.4
FPS, W, H, BPM = 30, 886, 1920, 100
BEAT = FPS * 60 // BPM
TOTAL = 48 * BEAT
SURE = TOTAL / FPS
BANT, GECIS = 372, 16
ALT = H - BANT
SETUP = "switchTab('gym'); setGymView('today'); startWorkout();"
ALL_SETS = SETUP + """
activeDay().exercises.forEach((ex,e)=>ex.sets.forEach((s,i)=>{
  if (!s.done) toggleSetDone(e,i);
}));
stopTimer(); state.workoutStartedAt = Date.now() - 52 * 60e3;
renderAll(); void finishAndLogWorkout();
"""
# Her plan tek gerçek durumu veya onun kesintisiz etkileşimini gösterir.
# Öğün ve sonuç tek kayıttır. Güç grafiği bitirilen aynı örnek antrenmandan.
KAYIT = {
    "set": SETUP + """
        toggleSetDone(0,0); toggleSetDone(0,1); stopTimer(); renderAll();
        window.scrollTo(0,90);
    """,
    "kas": ALL_SETS,
    "yemek": """switchTab('nutrition'); setNutriView('today');
        window.scrollTo(0,0); nyOpen(%CUMLE%); nyCheck();""",
    "olcum": """switchTab('mobility'); state.flexLog.pop(); renderAll();
        document.getElementById('flexCard').scrollIntoView({block:'center'});
        flexOpen(0,true);""",
    "esneme": "switchTab('mobility'); mobSesStart(mobRoutines()[0].id);",
    "guc": ALL_SETS + """
        document.getElementById('uiDlgOk').click();
        await new Promise(r=>setTimeout(r,950));
        closeModal('finishModal'); switchTab('progress'); setProgressView('guc');
        window.scrollTo(0,120);
    """,
}

# İlk vuruş, vuruş sayısı, plan, kaynak, renk, TR, EN, (vuruş, olay, saniye).
# Geçiş bir sonraki planın başında biter.
SAHNE = [
    (0, 4, "giris", None, T, "", "", []),
    (4, 8, "set", "set", T, "Seti bitir.|Dinlen.", "Finish a set.|Rest.",
     [(0,"tik",-2.36), (4,"tik",.05), (8,"tik",2.45)]),
    (12, 6, "saat", None, T, "Bileğinden|kaydet.", "Log sets on|your wrist.", []),
    (18, 4, "kas", "kas", T, "Hangi kaslar|çalıştı?", "Which muscles|did you work?",
     [(0,"harita",0), (2.5,"harita",1.3), (4,"harita",2.0)]),
    (22, 4, "yemek", "yemek", G, "Tek cümleyle|öğün ekle.", "Log a meal in|one sentence.",
     [(0,"ekle",-1.8), (3,"ekle",0), (4,"ekle",0)]),
    (26, 4, "makro", "yemek", G, "Kalori ve|makrolar.", "Calories|and macros.",
     [(0,"ust",0), (2,"ust",.55), (4,"ust",1.75)]),
    (30, 4, "olcum", "olcum", V, "Esnekliğini|ölç.", "Measure your|flexibility.",
     [(0,"gir",-.6), (1,"gir",0), (4,"gir",1.8)]),
    (34, 6, "esneme", "esneme", V, "Adım adım|esne.", "Stretch|step by step.",
     [(0,"bitti",-1.8), (3,"bitti",0), (6,"bitti",1.8)]),
    (40, 4, "guc", "guc", PAPER, "Gücünü|takip et.", "Track your|strength.",
     [(0,"ciz",.02), (2,"ciz",.57), (4,"ciz",1.77)]),
    (44, 4, "logo", None, INK, "Hesap yok.|Reklam yok.", "No account.|No ads.", []),
]


async def kutu(pg, sel):
    r = await pg.locator(sel).first.bounding_box(timeout=5000)
    if not r:
        raise RuntimeError("Görünmeyen öğe: " + sel)
    return [r["x"], r["y"], r["x"] + r["width"], r["y"] + r["height"]]


# Kaydırılan özet penceresi henüz açılırken bile gerçek animFinishMap
# karelerini al. PNG, tuvalin kendi çözünürlüğü ve alfa kanalını korur.
HARITA = """async () => {
  const start = performance.now(), frames = [];
  let t0, last;
  document.getElementById('uiDlgOk').click();
  while (true) {
    await new Promise(requestAnimationFrame);
    const t = performance.now(), cv = document.getElementById('finMap');
    if (t - start > 8500) throw new Error('finMap zaman aşımı');
    if (!cv || cv.height <= 150) continue;
    const ctx = cv.getContext('2d');
    if (t0 == null) {
      const px = ctx.getImageData(0,0,cv.width,cv.height).data;
      if (!px.some((v,i)=> i%4===3 && v>0)) continue;
      t0 = t;
    }
    const data = cv.toDataURL('image/png');
    if (data !== last) frames.push([(t-t0)/1000,data.split(',')[1]]);
    last = data;
    if (t - t0 >= 2050) return frames;
  }
}"""


async def cek(pg, cx, ad):
    ol, boxes, frames = {}, {}, []
    if ad == "kas":
        frames = await pg.evaluate(HARITA)
        if len(frames) < 2:
            raise RuntimeError("Kas haritası hareket etmedi")
        return frames, {"harita": 0}, boxes

    # video4 CDP kaydı. Tıklama işaretlerini CDP ile aynı Unix saatinde tut.
    cdp = await cx.new_cdp_session(pg)
    acks = set()

    def on(ev):
        frames.append((ev["metadata"]["timestamp"], ev["data"]))
        task = asyncio.create_task(cdp.send("Page.screencastFrameAck",
                                          {"sessionId": ev["sessionId"]}))
        acks.add(task)
        task.add_done_callback(acks.discard)

    async def dok(key, sel):
        l, t, r, b = await kutu(pg, sel)
        x, y = (l+r)/2, (t+b)/2
        if not (0 < x < RW and 0 < y < RH):
            raise ValueError((sel, x, y))
        await pg.evaluate("p=>window.__tap(...p)", [x,y])
        await asyncio.sleep(.12)
        ol[key] = time.time()
        await pg.mouse.click(x,y)

    cdp.on("Page.screencastFrame", on)
    await cdp.send("Page.startScreencast", {
        "format": "jpeg", "quality": 96, "maxWidth": round(RW*RS),
        "maxHeight": round(RH*RS), "everyNthFrame": 1})
    await asyncio.sleep(.28)
    if ad == "set":
        card = await kutu(pg, "#exCard_0")
        await asyncio.sleep(2.6)
        await dok("tik", '[onclick="toggleSetDone(0, 2)"]')
        await asyncio.sleep(3.85)
        pill = await kutu(pg, "#restPillInner")
        after = await kutu(pg, "#exCard_0")
        boxes["set"] = [10, min(card[1],after[1])-1, 380, pill[3]-3]
        boxes["satir"] = await kutu(pg, '[data-set-row="0-0"]')
    elif ad == "yemek":
        boxes["yemek"] = await kutu(pg, "#yzCard")
        await kutu(pg, "#nyKcal")
        await asyncio.sleep(2.5)
        # nyGo, 60 ms sonra yeni öğüne kayar. Kullanıcının üste dönüşünü
        # aynı çizim çevriminde uygula. Uygulamanın sayaçları çalışmaya devam eder.
        await pg.evaluate("""() => {
          const end = performance.now()+1300;
          function topFrame() {
            window.scrollTo({top:0,behavior:'instant'});
            if(performance.now()<end) requestAnimationFrame(topFrame);
          }
          topFrame();
        }""")
        await dok("ekle", '#yzGo[onclick="nyGo()"]')
        await pg.evaluate("document.getElementById('toastWrap').innerHTML=''")
        await pg.locator("#yzModal").wait_for(state="hidden", timeout=4000)
        await asyncio.sleep(2.05)
        seg = await kutu(pg, "#nvToday .n-seg")
        hero = await kutu(pg, "#nvToday .n-hero")
        boxes["makro"] = [seg[0]-1,seg[1]-1,hero[2]+1,hero[3]+1]
    elif ad == "olcum":
        top = await kutu(pg, "#flexModal .sheet")
        foot = await kutu(pg, "#flexBody .es-nt")
        boxes["olcum"] = [0,top[1],RW,foot[3]+7]
        await asyncio.sleep(.8)
        ol["gir"] = time.time()
        await pg.locator("#flexBody [data-flex-in]").first.fill("4")
        await asyncio.sleep(2.1)
    elif ad == "esneme":
        title = await kutu(pg, "#mobTTitle")
        await kutu(pg, "#mobTImg")
        await asyncio.sleep(2.15)
        await dok("bitti", "#mobTDone")
        await asyncio.sleep(2.65)
        if "greatest" not in (await pg.locator("#mobTTitle").inner_text()).lower():
            raise RuntimeError("İkinci hareket yüklenmedi")
        boxes["esneme"] = [0,title[1]-9,RW,744]
        boxes["poz"] = await kutu(pg, "#mobTImg")
    elif ad == "guc":
        await asyncio.sleep(.35)
        ol["ciz"] = time.time()
        await pg.evaluate("() => { animChartReset(); renderProgress(); window.scrollTo(0,120) }")
        await asyncio.sleep(2)
        sel = await kutu(pg, "#pExChart .p-select")
        await kutu(pg, "#pExChart svg.p-chart")
        card = await kutu(pg, "#pExChart")
        boxes["guc"] = [card[0],sel[1]-4,card[2],card[3]]
        boxes["rekor"] = await kutu(pg, "#pPrs .p-pr:nth-child(4)")
    await cdp.send("Page.stopScreencast")
    if acks:
        await asyncio.gather(*acks)
    if not frames:
        raise RuntimeError("CDP kaydı boş: " + ad)
    return sorted(frames), ol, boxes



async def kaydet(p, url, lang, ad):
    b = await p.chromium.launch(headless=True, args=[f"--force-device-scale-factor={RS}"])
    try:
        # Kısa telefon görünümünde uygulama alt düğmeleri kendisi yaklaştırır.
        height = 744 if ad == "esneme" else RH
        cx = await b.new_context(locale="tr-TR" if lang == "tr" else "en-US",
            color_scheme="dark", viewport={"width": RW, "height": height},
            device_scale_factor=RS, reduced_motion="no-preference")
        await cx.add_init_script(E.FAKE_NATIVE)
        await cx.add_init_script(V1.INIT)
        pg = await cx.new_page()
        errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        await pg.goto(url)
        await pg.wait_for_function("window.aykBooted === true")
        await pg.evaluate(E.SETUP, lang)
        await pg.evaluate(C.EK)
        await pg.wait_for_timeout(3300)
        await pg.evaluate(V1.TAP_JS)
        hz = KAYIT[ad].replace("%CUMLE%", json.dumps(C.CUMLE[lang]))
        await pg.evaluate("async () => { " + hz + " }")
        await pg.wait_for_timeout(1100)
        await pg.evaluate("document.getElementById('toastWrap').innerHTML=''")
        frames, ol, boxes = await cek(pg, cx, ad)
    finally:
        await b.close()
    for key, box in boxes.items():
        l,t,r,bt = box
        # Chromium, 2.4 DPR değerinde kenarı yarım CSS pikseline yuvarlayabilir.
        if not (-.5 <= l < r <= RW+.5 and -.5 <= t < bt <= RH+.5):
            raise ValueError(f"{lang}/{ad}: kadraj ekran dışında {box}")
        boxes[key] = [max(0,l), max(0,t), min(RW,r), min(RH,bt)]
    d = OUT / "_kayit" / lang / ad
    d.mkdir(parents=True, exist_ok=True)
    ext = "png" if ad == "kas" else "jpg"
    for i, (_, data) in enumerate(frames):
        (d / f"{i:04d}.{ext}").write_bytes(base64.b64decode(data))
    z = dict(t=[f[0] for f in frames], ol=ol, boxes=boxes, ext=ext)
    (d / "z.json").write_text(json.dumps(z), encoding="utf8")
    print(f"{lang}/{ad}: {len(frames)} kare", errors[:2] or "", flush=True)


async def yazilar(p, lang):
    font = VT.FONT
    if os.getenv("AYK_BARLOW"):
        data = base64.b64encode(Path(os.environ["AYK_BARLOW"]).read_bytes()).decode()
        font = ("<style>@font-face{font-family:'Barlow Condensed';font-weight:800;"
                "font-style:normal;src:url(data:font/ttf;base64," + data + ")}</style>")
    b = await p.chromium.launch(headless=True)
    try:
        pg = await b.new_page(viewport={"width": 1480,"height": 660}, device_scale_factor=2)
        await pg.set_content(f"""<!doctype html><meta charset="utf-8">{font}
        <style>
        *{{margin:0;padding:0}}
        body{{background:transparent}}
        #a{{font:normal 800 176px/1.15 'Barlow Condensed';letter-spacing:-.014em;
            white-space:nowrap;font-synthesis:none;display:inline-block;padding:18px}}
        #a svg{{display:block;width:708px;height:auto}}
        </style><div id="a"></div>""", wait_until="load")
        loaded = await pg.evaluate("""async()=> (await document.fonts.load(
           '800 176px "Barlow Condensed"','AYK Türkçe ğüşİı')).length""")
        if not loaded:
            raise RuntimeError("Barlow Condensed 800 bulunamadı. AYK_BARLOW yolunu kontrol et.")
        result = {}
        async def satir(yazi, px):
            await pg.eval_on_selector("#a","(e,p)=>{e.style.fontSize=p[1]+'px';e.textContent=p[0]}",[yazi,px])
            data = await pg.locator("#a").screenshot(omit_background=True)
            return Image.open(io.BytesIO(data)).convert("RGBA").getchannel("A")
        def kucult(m):
            return m.resize((m.width//2,m.height//2),Image.Resampling.LANCZOS)
        # Bütün bölümler tek puntoyu paylaşır: en uzun satır 805 px'e sığar.
        satirlar = {s[2]: (s[5] if lang=="tr" else s[6]).split("|") for s in SAHNE[1:]}
        px = await pg.evaluate("""lines=>{
          const e=document.getElementById('a'); e.style.fontSize='176px';
          const w=Math.max(...lines.map(t=>{ e.textContent=t;
              return e.getBoundingClientRect().width-36 }));
          return Math.min(176,Math.floor(176*805/w))
        }""",[t for r in satirlar.values() for t in r])
        print(lang,"başlık",px,"px",flush=True)
        taban = (await satir("H",px)).getbbox()[3]//2
        for ad,lines in satirlar.items():
            result[ad] = []
            for line in lines:
                m = await satir(line,px)
                b0 = m.getbbox()
                result[ad].append((kucult(m.crop((b0[0],0,b0[2],m.height))),taban))
        for i,word in enumerate(("Kaldır.","Ye.","Esne.") if lang=="tr" else ("Lift.","Eat.","Stretch.")):
            m = await satir(word,205)
            result[i] = [kucult(m.crop(m.getbbox()))]
        await pg.eval_on_selector("#a","(e,s)=>e.innerHTML=s",VT.YAZI)
        raw = await pg.locator("#a svg").screenshot(omit_background=True)
        logo = Image.open(io.BytesIO(raw)).convert("RGBA")
        result["marka"] = logo.resize((logo.width//2,logo.height//2),Image.Resampling.LANCZOS)
        return result
    finally:
        await b.close()


class Kayit:
    def __init__(self, root, lang, ad):
        self.d = root / "_kayit" / lang / ad
        z = json.loads((self.d / "z.json").read_text(encoding="utf8"))
        self.t, self.ol, self.boxes, self.ext = z["t"], z["ol"], z["boxes"], z["ext"]
        self.last = None
        if ad == "yemek":
            # Modalın kapanış süresi yük altında değişir. Gün seçicisinin
            # beyaz zemini yeniden görünür görünmez sayı animasyonuna gir.
            for t in self.t[bisect.bisect_left(self.t,self.ol["ekle"]):]:
                im = self.al(t)
                x = round(im.width * 38 / RW)
                y = round(im.height * (self.boxes["makro"][1]+26) / RH)
                if min(im.getpixel((x,y))) >= 247:
                    self.ol["ust"] = t
                    break
            else:
                raise RuntimeError("Gün seçicisi görünmedi. --sahne yemek ile kaydı yenileyin.")

    def al(self,t):
        i = max(0, bisect.bisect_right(self.t,t)-1)
        if i != self.last:
            with Image.open(self.d / f"{i:04d}.{self.ext}") as f:
                self.im = f.convert("RGBA" if self.ext=="png" else "RGB")
            self.last = i
        return self.im


def esle(kay, es, x):
    p = [(v,kay.ol[k]+dt) for v,k,dt in es]
    # Yeni ekranın ilk karesi gecikirse önceki pencereye ya da bitmiş
    # grafiğe bir kareliğine dönme.
    first = kay.t[min(len(kay.t)-1,bisect.bisect_left(kay.t,p[0][1]))] if es[0][1] in ("ust","ciz") else kay.t[0]
    for (a,t0),(b,t1) in zip(p,p[1:]):
        if x <= b:
            return max(first, t0+(t1-t0)*(x-a)/(b-a))
    return p[-1][1]


def saat(lang, state):
    # İki özgün 410×502 görüntü, tek gövde ve tek optik merkez.
    with Image.open(Path(VT.HAM)/"saat"/f"{lang}-{state}.png") as f:
        im = f.convert("RGBA")
    if im.size != (410,502):
        raise ValueError(im.size)
    w = 1640
    body = Image.new("RGBA",(w,2008),"black")
    k = round(w*.045)
    pic = im.resize((w-2*k,round((w-2*k)*502/410)),Image.Resampling.LANCZOS)
    body.paste(pic,(k,k),pic)
    mask = Image.new("L",body.size)
    ImageDraw.Draw(mask).rounded_rectangle((0,0,w-1,2007),round(w*.235),fill=255)
    body.putalpha(mask)
    return body


def kamera(x, beats):
    # Hafif doğrusal bileşen giriş ve çıkışta hareketi sürdürür.
    u = max(0., min(1., x/beats))
    return .28*u + .72*(.5 - .5*math.cos(math.pi*u))


def bolge(im, top, zoom, wh=(W,ALT), height=RH, cx=RW/2):
    w,h = wh
    bw = RW/zoom
    bh = bw*h/w
    left = min(RW-bw,max(0,cx-bw/2))
    top = min(height-bh,max(0,top))
    sx,sy = im.width/RW,im.height/height
    box = (left*sx,top*sy,min(im.width,(left+bw)*sx),min(im.height,(top+bh)*sy))
    return im.resize(wh,Image.Resampling.LANCZOS,box=box)


def yazi_maskesi(rows):
    # Her başlık aynı iki taban çizgisine oturur: bölümler arasında yazı zıplamaz.
    mask = Image.new("L",(W,BANT))
    for j,(m,taban) in enumerate(rows):
        # Satır kutuları üst üste biner: yapıştırma alttakini silmesin.
        kat = Image.new("L",mask.size)
        kat.paste(m,(40,(166,326)[j]-taban))
        mask = ImageChops.lighter(mask,kat)
    return mask


def giris(yz, kay, x):
    # Üç renk ilk karede mevcut. Aynı uygulamanın üç farklı canlı kesiti.
    out = Image.new("RGB",(W,H))
    for i,color in enumerate((T,G,V)):
        y = i*640
        out.paste(color,(0,y,W,y+640))
        if x < i:
            continue
        text = yz[i][0]
        out.paste(INK,(40,y+(212-text.height)//2,40+text.width,y+(212-text.height)//2+text.height),text)
        u = kamera(x-i,4-i)
        if i == 0:
            k = kay("set")
            im = k.al(k.ol["tik"]-2)
            pic = bolge(im,353+5*u,1.04+.045*u,(806,428))
        elif i == 1:
            k = kay("yemek")
            im = k.al(k.ol["ust"]+.36+.6*(x-1))
            pic = bolge(im,k.boxes["makro"][1]+77+5*u,1.106+.025*u,(806,428))
        else:
            k = kay("esneme")
            im = k.al(k.t[0])
            pic = bolge(im,135+4*u,1.11+.042*u,(806,428),744)
        out.paste(pic,(40,y+212))
    return out


def saat_plani(watches,x,u):
    canvas = Image.new("RGB",(W,ALT),"#1E1E21")
    w = round(820+50*u)
    h = round(w*502/410)
    im = watches[int(x>=3)].resize((w,h),Image.Resampling.LANCZOS)
    dx,dy = (W-w)//2,(ALT-h)//2
    canvas.paste(im,(dx,dy),im)
    # Düğmenin sağındaki boş alanda, gerçek dokunma işaretiyle aynı dil.
    t = (x-3)*.6
    if -.24 <= t < 0:
        q = (t+.24)/.24
        r = round(31+26*q)
        mx,my = dx+round(w*.79),dy+round(w*(.045+.91*432/410))
        overlay = Image.new("RGBA",(W,ALT))
        ImageDraw.Draw(overlay).ellipse((mx-r,my-r,mx+r,my+r),
            fill=(255,255,255,54),outline="white",width=5)
        canvas.paste(overlay,(0,0),overlay)
    return canvas


def ekran(s,x,yz,kay,watches):
    _,beats,ad,source = s[:4]
    u = kamera(x,beats)
    if ad=="giris":
        return giris(yz,kay,x)
    if ad=="logo":
        fr = Image.new("RGB",(W,ALT),INK)
        logo = yz["marka"]
        fr.paste(logo,((W-logo.width)//2,(H-logo.height)//2-BANT),logo)
        return fr
    if ad=="saat":
        return saat_plani(watches,x,u)
    k = kay(source)
    t = esle(k,s[7],x)
    im = k.al(t)
    if ad=="kas":
        fr = Image.new("RGB",(W,ALT),"#1E1E21")
        h = round(1190+60*u)  # iki figürün kolları da kadrajda
        w = round(im.width*h/im.height)
        pic = im.resize((w,h),Image.Resampling.LANCZOS)
        fr.paste(pic,((W-w)//2,(ALT-h)//2),pic)
        return fr
    if ad=="set":
        return bolge(im,76+5*u,1+.028*u)
    if ad=="yemek":
        # Yalnızca onay sayfası. Alttaki soluk kalori sayısı kadraja girmez.
        # Sayfanın kendi düz zeminini alt kenara kadar sürdür.
        z = 1.025+.051*u
        top = k.boxes["yemek"][1]+1
        h = int((RH-top)*W*z/RW)
        sheet = bolge(im,top,z,(W,h))
        fr = Image.new("RGB",(W,ALT),sheet.getpixel((W//2,h-3)))
        fr.paste(sheet,(0,0))
        return fr
    if ad=="makro":
        return bolge(im,k.boxes["makro"][1]-11+6*u,1.052+.044*u)
    if ad=="olcum":
        return bolge(im,111+20*u,1.04+.047*u)
    if ad=="esneme":
        return bolge(im,62+6*u,1+.04*u,height=744)
    if ad=="guc":
        return bolge(im,k.boxes["guc"][1]-6+9*u,1.039+.025*u)
    raise KeyError(ad)


def kareler(lang, yz, hedef, root):
    cache = {}
    def kay(ad):
        if ad not in cache:
            cache[ad] = Kayit(root,lang,ad)
        return cache[ad]
    watches = [saat(lang,state) for state in ("set","dinlenme")]
    masks = {s[2]:yazi_maskesi(yz[s[2]]) for s in SAHNE[1:]}
    for n in range(*hedef):
        i = bisect.bisect_right([s[0]*BEAT for s in SAHNE],n)-1
        s = SAHNE[i]
        x = n/BEAT-s[0]
        old = ekran(s,x,yz,kay,watches)
        if s[2]=="giris":
            fr = old
        else:
            fr = Image.new("RGB",(W,H),s[4])
            fr.paste(old,(0,BANT))
            fr.paste("white" if s[2]=="logo" else INK,(0,0,W,BANT),masks[s[2]])
        remaining = (s[0]+s[1])*BEAT-n
        if remaining<GECIS and i+1<len(SAHNE):
            nxt = SAHNE[i+1]
            q = .5+.5*math.cos(math.pi*remaining/GECIS)
            # Tek geçiş: 16 karelik ortak eğri. Yeni planın ilk vuruşunda
            # ekran başlık bandının alt kenarına ulaşır.
            incoming = ekran(nxt,0,yz,kay,watches)
            # Geçiş ortasında sınırı satır aralarına denk getir. Aynı
            # eğrinin iki ucunda hız yine sıfır, süre ve vuruş değişmez.
            lead = {"saat":.086, "kas":-.012, "yemek":.012,
                    "makro":.030, "olcum":-.023, "esneme":.055}.get(nxt[2],0)
            fr.paste(incoming,(0,H-round(ALT*(q+4*lead*q*(1-q)))))
            off = round(BANT*q)
            band = Image.new("RGB",(W,BANT),s[4])
            if i==0:
                band.paste(old.crop((0,0,W,212)),(0,-off))
                if off < BANT-212:
                    band.paste(old.crop((0,212,W,BANT-off)),(0,212))
            if s[4]!=nxt[4]:
                band.paste(nxt[4],(0,0,round(W*q),BANT))
            mask = Image.new("L",(W,BANT))
            if i:
                mask.paste(masks[s[2]],(0,-off))
            mask.paste(masks[nxt[2]],(0,BANT-off))
            ink = Image.new("RGB",(W,BANT),INK)
            if nxt[2]=="logo":
                ink.paste("white",(0,0,round(W*q),BANT))
            band.paste(ink,(0,0),mask)
            fr.paste(band,(0,0))
        yield fr


VK = ["-c:v","libx264","-preset","medium","-crf","15","-profile:v","high",
      "-level","4.0","-pix_fmt","yuv420p","-colorspace","bt709",
      "-color_primaries","bt709","-color_trc","bt709"]


def parca(a):
    root,lang,yz,n0,n1,yol = a
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [ff,"-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24",
           "-s",f"{W}x{H}","-r",str(FPS),"-i","-","-vf","scale=out_color_matrix=bt709",
           *VK,"-threads","2",str(yol)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as pr:
        for n,fr in enumerate(kareler(lang,yz,(n0,n1),root),n0):
            pr.stdin.write(fr.tobytes())
            if n%15 == 7:
                fr.resize((221,480),Image.Resampling.LANCZOS).save(
                    root/lang/f"_k{n//15:02d}.jpg", quality=94)
        pr.stdin.close()
        if pr.wait():
            raise RuntimeError(f"FFmpeg: {yol}")
    return yol


def kodla(lang,yz,ses,yol):
    from concurrent.futures import ProcessPoolExecutor
    d = OUT/lang
    s = [TOTAL*i//4 for i in range(5)]
    with ProcessPoolExecutor(3) as pool:
        pl = list(pool.map(parca,[(OUT,lang,yz,s[i],s[i+1],d/f"_p{i}.mp4") for i in range(4)]))
    lst = d/"_l.txt"
    lst.write_text("".join(f"file '{q.name}'\n" for q in pl),encoding="ascii")
    g = ["-i",str(ses)] if ses else ["-f","lavfi","-i","anullsrc=r=48000:cl=stereo"]
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),"-y","-loglevel","error",
        "-f","concat","-safe","0","-i",str(lst),*g,"-map","0:v","-map","1:a",
        "-t",str(SURE),"-c:v","copy","-af","apad","-c:a","aac","-b:a","256k",
        "-ar","48000","-ac","2","-movflags","+faststart",str(yol)],check=True)
    for q in [*pl,lst]:
        q.unlink()
    print("Bitti",yol,flush=True)


async def ana():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dil",default="tr,en",choices=["tr","en","tr,en","en,tr"])
    parser.add_argument("--sahne",nargs="+",default=[],help=",".join(KAYIT))
    parser.add_argument("--kayit",choices=["var","yok"],default="var")
    parser.add_argument("--ses",type=Path)
    args = parser.parse_args()
    if args.ses and not args.ses.is_file():
        parser.error(f"Ses bulunamadı: {args.ses}")
    langs = args.dil.split(",")
    names = [a for group in args.sahne for a in group.split(",")]
    if "makro" in names:
        names = ["yemek" if k=="makro" else k for k in names]
    if set(names)-set(KAYIT):
        parser.error("Kayıt adları: "+", ".join(KAYIT))
    todo = [] if args.kayit=="yok" else list(dict.fromkeys(names or KAYIT))
    missing = [f"{l}/{a}" for l in langs for a in KAYIT
               if a not in todo and not (OUT/"_kayit"/l/a/"z.json").exists()]
    if missing:
        parser.error("Önce tam kayıt alın. Eksik: "+", ".join(missing))
    for l in langs:
        for ad,field,key in [("esneme","ol","bitti"),("guc","boxes","rekor")]:
            if ad not in todo:
                z = json.loads((OUT/"_kayit"/l/ad/"z.json").read_text(encoding="utf8"))
                if key not in z[field]:
                    parser.error(f"{l}/{ad} eski kayıt. İlk çalıştırmada tam kayıt alın.")
    async with async_playwright() as p:
        titles = {l: await yazilar(p,l) for l in langs}
        if todo:
            with server(E.REPO) as url:
                jobs = [(l,a) for l in langs for a in todo]
                for i in range(0,len(jobs),2):
                    await asyncio.gather(*(kaydet(p,url,l,a) for l,a in jobs[i:i+2]))
    for l in langs:
        d = OUT/l
        d.mkdir(parents=True,exist_ok=True)
        kodla(l,titles[l],args.ses,d/f"AYK-tanitim-1.3-{l}.mp4")


if __name__ == "__main__":
    asyncio.run(ana())
