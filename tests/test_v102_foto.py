# v102 — Değişim fotoğrafları. Gerçek fotoğraf, kamera veya dış bağlantı kullanmaz.
import base64
import json
import re
import threading
from datetime import date, timedelta
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from ortak_tohum import TEST_INIT
from playwright.sync_api import sync_playwright

PORT = 8876
ROOT = Path(__file__).resolve().parents[1]
SHOTS = ROOT / "tests" / "shots"
URL = f"http://127.0.0.1:{PORT}/index.html"
INIT = TEST_INIT + """
window.AYK_PF_FLAT = false;
window.photoOpens = 0;
window.fullReads = 0;
window.photoUrls = new Set();
const origOpen = IDBFactory.prototype.open;
IDBFactory.prototype.open = function(name,...args) {
  if (name === "aykplus_foto") {
    photoOpens++;
    if (window.noPhotos) throw new DOMException("blocked","SecurityError");
  }
  return origOpen.call(this,name,...args);
};
const origGet = IDBObjectStore.prototype.get;
IDBObjectStore.prototype.get = function(...args) {
  if (this.name === "foto") fullReads++;
  return origGet.apply(this,args);
};
const origPut = IDBObjectStore.prototype.put;
IDBObjectStore.prototype.put = function(...args) {
  if (this.name === "liste" && window.fullDisk) throw new DOMException("full","QuotaExceededError");
  return origPut.apply(this,args);
};
const make = URL.createObjectURL.bind(URL), release = URL.revokeObjectURL.bind(URL);
URL.createObjectURL = obj => {
  const url = make(obj);
  if (obj.type === 'image/jpeg') photoUrls.add(url);
  return url;
};
URL.revokeObjectURL = url => { photoUrls.delete(url); release(url); };
"""
IMAGE = """colour => {
  const c = document.createElement('canvas'); c.width = 1500; c.height = 2000;
  const g = c.getContext('2d');
  g.fillStyle = colour; g.fillRect(0,0,1500,2000);
  g.fillStyle = 'white'; g.beginPath(); g.arc(750,500,140,0,2*Math.PI); g.fill();
  g.fillRect(530,700,440,680); g.fillRect(540,1380,160,420); g.fillRect(800,1380,160,420);
  return c.toDataURL('image/jpeg').split(',')[1];
}"""
MEASURE = """root => [...root.querySelectorAll('button,input,.ft-body,.ft-card,.ft-f,.ft-top,.ft-day')].concat(root)
  .filter(el => {const r = el.getBoundingClientRect();
    return r.width && r.height && (el.scrollWidth > el.clientWidth+2 ||
      (el.matches('button,input') && (r.width < 43.9 || r.height < 43.9)));})
  .map(el=>[el.className,el.offsetWidth,el.offsetHeight,el.scrollWidth,el.innerText.slice(0,45)])"""
COUNT = """async () => {
  const db = await new Promise(resolve=>{const r=indexedDB.open('aykplus_foto'); r.onsuccess=()=>resolve(r.result)});
  const tx = db.transaction(['foto','liste']);
  const n = await Promise.all(['foto','liste'].map(key=>new Promise(resolve=>{
    const r=tx.objectStore(key).count(); r.onsuccess=()=>resolve(r.result);
  }))); db.close(); return n;
}"""


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def run(browser):
    errors = []
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, has_touch=True,
                              locale="tr-TR", color_scheme="dark", service_workers="block")
    ctx.add_init_script(INIT)
    pg = ctx.new_page()
    pg.set_default_timeout(7000)
    pg.on("pageerror", lambda error: errors.append(str(error)))
    pg.goto(URL)
    ev, click, wait = pg.evaluate, pg.click, pg.wait_for_function
    loc = pg.locator
    today = date.fromisoformat(ev("todayStr()"))
    day = lambda n: (today + timedelta(days=n)).isoformat()

    def check_layout(root, shot=None):
        bad = loc(root).evaluate(MEASURE)
        assert not bad, bad
        assert ev("document.documentElement.scrollWidth <= innerWidth+1")
        if shot:
            SHOTS.mkdir(exist_ok=True)
            pg.screenshot(path=SHOTS / ("v102_" + shot + ".png"))

    def escape():
        pg.keyboard.press("Escape")

    def settle():
        ev("async () => {await saveSettled(); writeMirror(true)}")

    def upload(colour="steelblue", camera=False):
        jpeg = base64.b64decode(ev(IMAGE, colour))
        pg.set_input_files("#ftCamera" if camera else "#ftGallery",
                           {"name": "sample.jpg", "mimeType": "image/jpeg", "buffer": jpeg})
        loc("#ftSave").wait_for()

    def save(n):
        click("#ftSave")
        wait(f"!ftView() && ft.rows.length === {n}")
        check_layout("#ftCard")

    def reveal():
        click("#ftEye")
        wait("!document.body.classList.contains('ft-blur')")

    def hide():
        click("#ftEye")
        click(".ft-choice:last-child")
        wait("!state.settings.photosShow && !$('ftCard')")
        assert ev("!araFeats().some(x=>x.id==='foto') && araSearch('değişim foto').set.length === 1")
        assert ev("photoUrls.size===0")

    assert ev("""() => {
      const s = normalizeState({settings:{photosShow:'false',photosHideTip:'true'}});
      return s.settings.photosShow && !s.settings.photosHideTip && state.settings.photosShow && photoOpens===0;
    }""")
    ev("""() => {state.weightLogs=[{ts:Date.now(),weight:96.8}]; switchTab('progress');setProgressView('genel')}""")
    assert ev("photoOpens===0")
    source = (ROOT / "src/app/67-foto.js").read_text(encoding="utf-8")
    keys = re.findall(r'\bt\("([^"]+)"', source)
    assert len(keys) > 30 and not ev("keys => keys.filter(k=>!Object.hasOwn(EN,k))",keys)
    assert ev("!!EN['{n} hafta'].one && !!EN['{n} hafta'].other")
    ev("setProgressView('kilo')")
    click(".ft-row")
    check_layout("#ftSheet", "ekle")
    assert loc("#ftCamera").get_attribute("capture") == "environment"
    assert loc("#ftGallery").get_attribute("capture") is None
    pg.set_input_files("#ftGallery", {"name": "bad.heic", "mimeType": "image/heic", "buffer": b"invalid"})
    wait("toastWrap.textContent.includes('JPEG')")
    assert ev(COUNT) == [0, 0]
    upload()
    assert loc("#ftKg").input_value() == "96,8"
    assert "yedeğine girmez" in loc("#ftBody").inner_text()
    check_layout("#fotoPage", "kaydet")
    pg.fill("#ftDay", day(1))
    click("#ftSave")
    wait("toastWrap.textContent.includes('geçmiş')")
    pg.fill("#ftDay", day(-28))
    wait("ftKg.value === ''")
    pg.fill("#ftKg", "98,3")
    ev("window.fullDisk=true")
    click("#ftSave")
    wait("toastWrap.textContent.includes('boş alanı')")
    assert ev(COUNT) == [0, 0]
    ev("window.fullDisk=false")
    save(1)
    assert not loc(".ft-diff").count() and loc(".ft-prompt").count() == 1
    click(".ft-btns button:last-child")
    upload("seagreen", camera=True)
    # Kaydetmeden çıkarken sorar; altta yatay kaydırma fotoğrafı atmaz
    ev("""() => { const p = $('fotoPage'), mk = (x, y) => new Touch({identifier:1, target:p, clientX:x, clientY:y});
      const f = (type, x) => p.dispatchEvent(new TouchEvent(type, {touches:type==='touchstart'?[mk(x,820)]:[], changedTouches:[mk(x,820)], bubbles:true}));
      if (window.Touch && window.TouchEvent) { try { f('touchstart',300); f('touchend',120); } catch (e) {} } }""")
    assert loc("#ftSave").is_visible() and not ev("!!uiDlg")
    escape()
    wait("!!uiDlg && uiDlgTitle.textContent.includes('kaydedilmedi')")
    click("#uiDlgCancel")
    assert loc("#ftSave").is_visible()
    assert "yedeğine girmez" not in loc("#ftBody").inner_text()
    save(2)
    assert ev("fullReads===0 && state.weightLogs.length===1 && state.weightLogs[0].weight===96.8")
    assert "−1,5" in loc(".ft-diff").inner_text()
    assert "4 HAFTA" in loc(".ft-diff").inner_text()
    assert ev("""async () => {
      const row=await ftStore('get',ft.rows[0].id);
      const size=async buf=>{const im=new Image(), url=URL.createObjectURL(new Blob([buf],{type:'image/jpeg'}));
        im.src=url;await im.decode();URL.revokeObjectURL(url);return Math.max(im.naturalHeight,im.naturalWidth)};
      return row.img instanceof ArrayBuffer && row.kucuk instanceof ArrayBuffer && await size(row.img)===1600 &&
        await size(row.kucuk)===480 && new Uint8Array(row.img)[0]===255;
    }""")
    settle()
    # Gerçek dosya dışa aktarma yolunu yakala. Aynada, depoda ve dosyada ne resim ne de kimlik bulunmalı.
    backup = ev("""async () => {
      const original = saveTextFile; let file;
      try {saveTextFile=async text=>{file=text;return 'cancel'};await exportBackupFile()}
      finally {saveTextFile=original}
      return [file,JSON.stringify(localStorage),JSON.stringify(await aykStoredState()),ft.rows.map(x=>x.id)];
    }""")
    for text in backup[:3]:
        assert all(marker not in text for marker in backup[3] + ['"kucuk"', '"aci"', "aykplus_foto", "/9j/"])
    assert json.loads(backup[0])["settings"]["photosShow"]
    pg.reload()
    wait("!!document.querySelector('#ftCard .ft-show')")
    assert "blur" in loc("#ftCard img").first.evaluate("el=>getComputedStyle(el).filter")
    assert ev("fullReads===0")
    reveal()
    loc("#ftCard").evaluate("el => el.scrollIntoView({block:'center'})")
    check_layout("#ftCard", "kart")
    click("#ftEye")
    click(".ft-choice:first-of-type")
    assert loc("#ftCard .ft-show").is_visible()
    reveal()
    click(".ft-btns button:first-child")
    wait("[...document.querySelectorAll('.ft-cmp img')].every(x=>x.naturalWidth)")
    check_layout("#fotoPage", "yan")
    click("#ftBody .t-seg:first-child button:last-child")
    slider = loc("#fotoPage [role=slider]")
    slider.press("ArrowRight")
    assert int(slider.input_value()) > 50
    box = slider.bounding_box()
    pg.mouse.move(box["x"] + box["width"]/2, box["y"] + 80)
    pg.mouse.down()
    pg.mouse.move(box["x"] + box["width"]*.75, box["y"] + 80, steps=5)
    pg.mouse.up()
    assert int(slider.input_value()) > 65
    ev("""() => {Object.defineProperty(document,'hidden',{configurable:true,value:true});
       document.dispatchEvent(new Event('visibilitychange'));delete document.hidden}""")
    assert loc("#fotoPage .ft-show").is_visible()
    click("#fotoPage .ft-show")
    escape()
    hide()
    assert "Görünüm ve dil" in loc("#toastWrap .toast-note").inner_text()
    click("#toastWrap [data-undo] button")
    loc("#ftEye").wait_for()
    reveal()
    hide()
    assert not loc("#toastWrap .toast-note").count()
    settle()
    pg.reload()
    ev("() => {switchTab('progress');setProgressView('kilo');openProfile('app')}")
    assert ev("!$('ftCard') && !photoOpens && !$('setPhotosShow').checked")
    ev("() => {closeProfile(); void resetToDefaults()}")
    wait("!!uiDlg")
    assert "fotoğrafları dahil" in loc("#uiDlgMsg").inner_text()
    click("#uiDlgCancel")
    wait("!uiDlg")
    ev("() => {switchTab('progress');setProgressView('kilo');openProfile('app')}")
    assert ev("!photoOpens && !$('setPhotosShow').checked")
    ev("state.weightLogs=[{ts:Date.now(),weight:96.8}]")
    click("#setPhotosShow")
    ev("closeProfile()")
    loc("#ftCard .ft-show").wait_for()
    click(".ft-all")
    assert loc("#fotoPage .ft-show").first.is_visible()
    loc("#fotoPage .ft-show").first.click()
    click(".ft-gi")
    click(".ft-fields button:first-child")
    pg.fill("#ftDay",day(-1))
    click("#ftSheet .ft-action")
    wait("!ft.sheet && ft.rows[0].gun === '" + day(-1) + "'")
    click(".ft-fields button:last-child")
    pg.fill("#ftKg","95,7")
    click("#ftSheet .ft-action")
    wait("!ft.sheet && ft.rows[0].kg===95.7")
    assert ev("state.weightLogs[0].weight===96.8")
    ev("async () => {window.originalPhoto=await ftStore('get',ft.rows[0].id)}")
    click(".ft-danger")
    wait("ft.rows.length===1")
    click("#toastWrap [data-undo] button")
    wait("ft.rows.length===2")
    assert ev("""async () => {const r=await ftStore('get',originalPhoto.id);
      return JSON.stringify(r)===JSON.stringify(originalPhoto) && ['img','kucuk'].every(k=>{
        const b=new Uint8Array(originalPhoto[k]), a=new Uint8Array(r[k]);
        return b.length===a.length && a.every((x,i)=>x===b[i])})}""")
    escape()
    # Tek fotoğrafta örtü yalnız fotoğrafın üstünde: yandaki "bir fotoğraf daha ekle" kutusuna dokunulabilir
    ev("() => { window.r0 = ft.rows; ft.rows = ft.rows.slice(0, 1); ftCardDraw(); ftBlur(true); $('ftCard').scrollIntoView({block:'center'}); }")
    pg.screenshot(path=str(SHOTS / "v102_tek_kart.png"))
    click("#ftCard .ft-prompt")
    wait("ft.sheet !== ''")
    ev("() => { ftCloseSheet(); ft.rows = r0; ftCardDraw(); ftBlur(false); }")
    # Geri al her durumda fotoğrafı geri getirir: hemen sekme değişince, fotoğraflar gizlenince, yer dolunca
    def sil():
        ev("ftDetail(originalPhoto.id)")
        click(".ft-danger")
        wait("ft.rows.length===1")
    for sonra in ["switchTab('gym')", "ftShow(false)"]:
        sil()
        ev("() => { document.querySelector('#toastWrap [data-undo] button').click(); " + sonra + "; }")
        ev("() => { state.settings.photosShow = true; switchTab('progress'); setProgressView('kilo'); }")
        wait("ft.rows && ft.rows.length===2")
        assert ev("async () => (await ftStore('list')).length === 2")
    sil()
    ev("fullDisk = true")
    click("#toastWrap [data-undo] button")
    wait("$('toastWrap').innerText.includes('geri getirilemedi')")
    ev("fullDisk = false")
    click("#toastWrap [data-undo] button")
    wait("ft.rows.length===2")
    # Depolama yanıt vermezse ekran kilitli kalmaz
    ev("""() => { window.st0 = setTimeout; window.setTimeout = (f, ms, ...a) => st0(f, ms >= 5000 && ms <= 10000 ? 200 : ms, ...a);
      window.open0 = IDBFactory.prototype.open; IDBFactory.prototype.open = () => ({}); window.del0 = IDBFactory.prototype.deleteDatabase; IDBFactory.prototype.deleteDatabase = () => ({}); ftDetail(originalPhoto.id); }""")
    click(".ft-danger")
    wait("!ft.busy")
    assert ev("ft.rows.length===2") and ev("ftWipe()") is False
    ev("() => { IDBFactory.prototype.open = open0; IDBFactory.prototype.deleteDatabase = del0; window.setTimeout = st0; renderAll(); }")
    wait("ft.rows && ft.rows.length===2")
    # Kilosu okunamayan satır gizlenmez; fotoğraflar gizliyken alınmış yedek nerede olduklarını söyler
    ev("async () => { const r = await ftStore('get', originalPhoto.id); await ftStore('put', { ...r, kg: 'x' }); ftLeave(); renderAll(); }")
    wait("ft.rows && ft.rows.length===2 && ft.rows.some(r => r.kg === null)")
    ev("() => ftStore('put', originalPhoto).then(() => { ftLeave(); renderAll(); })")
    wait("ft.rows && ft.rows.length===2 && ft.rows.every(r => r.kg !== null || r.id !== originalPhoto.id)")
    ev("ftBlur(false)")
    ev("() => {setLang('en');setUnits('imperial');setTheme('light')}")
    pg.set_viewport_size({"width":320,"height":640})
    ev("() => {state.settings.textSize='xlarge';document.documentElement.style.setProperty('--fs','1.3');document.documentElement.style.setProperty('--fs-d','1.15');renderAll()}")
    check_layout("#ftCard")
    click(".ft-btns button:last-child")
    check_layout("#ftSheet")
    upload("teal")
    assert "Weight that day (lb)" in loc("#ftBody").inner_text()
    check_layout("#fotoPage")
    pg.fill("#ftDay",day(-1))
    pg.fill("#ftKg","176")
    save(3)
    assert ev("ft.rows[0].kg===bodyDispToKg(176) && ft.rows[1].gun===ft.rows[0].gun")
    click(".ft-btns button:first-child")
    click("#ftBody .t-seg:first-child button:last-child")
    click("[data-slot='0']")
    click("[data-choice]:first-child")
    wait("ftView().pair[0].gun === '"+day(-28)+"'")
    check_layout("#fotoPage", "ust-en")
    escape()
    click(".ft-all")
    check_layout("#fotoPage", "liste-en")
    click("#fotoPage .t-seg button:nth-child(3)")
    assert "No photos yet" in loc("#ftBody").inner_text()
    click("#fotoPage .t-seg button:first-child")
    click(".ft-gi")
    check_layout("#fotoPage","tek-en")
    click(".ft-top button")
    escape()
    assert ev("ftPair()[0].gun !== ftPair()[1].gun")   # aynı gün iki çekim varsa önceki günle karşılaştırılır
    ev("setProgressView('genel')")
    assert ev("photoUrls.size===0")
    ev("() => {window.noPhotos=true;setProgressView('kilo')}")
    wait("!ft.loading")
    assert ev("!$('ftCard') && !!$('pWeight')")
    ev("() => {window.noPhotos=false;setProgressView('genel');setProgressView('kilo')}")
    loc("#ftEye").wait_for()
    click(".ft-btns button:last-child")
    click(".ft-ang button:nth-child(2)")
    upload("coral")
    pg.fill("#ftKg","")
    save(4)
    assert ev("ft.rows[0].aci==='yan' && ft.rows[0].kg===null && ftPair()[0].aci==='on'")
    click(".ft-btns button:last-child")
    upload("salmon")
    click("#fotoPage .t-seg button:nth-child(2)")
    pg.fill("#ftDay",day(-14))
    save(5)
    assert ev("ftPair()[0].aci==='yan' && !document.querySelector('.ft-diff').innerText.includes('LB')")
    click(".ft-btns button:first-child")
    click("#fotoPage .t-seg:nth-last-child(2) button:first-child")
    assert ev("ftView().pair.every(x=>x.aci==='on')")
    escape()
    # Fabrika ayarlarına sıfırla: "tüm veri" fotoğrafları da kapsar; sonra yeniden eklenebilir
    ev("() => { void resetToDefaults() }")
    wait("!!uiDlg")
    click("#uiDlgOk")
    wait("uiDlgTitle.textContent === 'Final confirmation' || !!uiDlg")
    pg.wait_for_timeout(300)
    click("#uiDlgOk")
    wait("!uiDlg && state.activeTab!=='progress'")
    assert not ev("async () => (await indexedDB.databases()).some(d=>d.name==='aykplus_foto')")
    ev("() => { state.settings.onboarded = true; renderAll(); switchTab('progress'); setProgressView('kilo') }")
    loc("#ftCard .ft-row").wait_for()
    assert not errors, errors
    ctx.close()
    print("OK — fotoğraf ekleme, kota, gizlilik, yedekler, karşılaştırma, düzeltme, geri alma, lb, EN, 320 px ve 44 px")


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", PORT), partial(Handler,directory=str(ROOT))) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch()
                run(browser)
                browser.close()
        finally:
            server.shutdown()
