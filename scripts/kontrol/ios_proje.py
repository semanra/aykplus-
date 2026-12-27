# Mac olmadan iPhone projesi kontrolü (v98): project.pbxproj okunabiliyor mu, her Swift / kaynak dosyası doğru hedefte mi,
# plist'ler geçerli mi, Swift'teki metinlerin iki dilde karşılığı var mı, Siri cümleleri birebir aynı mı.
# Swift'in derlendiğini SÖYLEMEZ (onu Codemagic "ios-derleme-kontrol" söyler).   python scripts/kontrol/ios_proje.py
import os, re, sys, glob, plistlib
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "ios", "App"))
bad = []
def check(ok, msg):
    if not ok: bad.append(msg)
src = open("App.xcodeproj/project.pbxproj", encoding="utf-8").read()
toks = re.findall(r'/\*.*?\*/|//[^\n]*|"(?:[^"\\]|\\.)*"|[{}()=;,]|[^\s{}()=;,"]+', src, re.S); toks = [x for x in toks if not x.startswith(("/*", "//"))]; i = 0
def val():
    global i
    x = toks[i]; i += 1
    if x == "{":
        o = {}
        while toks[i] != "}":
            k = toks[i].strip('"'); assert toks[i + 1] == "=", (k, toks[i + 1]); i += 2
            v = val(); assert toks[i] == ";", (k, toks[i]); i += 1
            assert k not in o, "iki kez: " + k
            o[k] = v
        i += 1; return o
    if x == "(":
        a = []
        while toks[i] != ")":
            a.append(val())
            if toks[i] == ",": i += 1
        i += 1; return a
    return x[1:-1] if x[0] == '"' else x
root = val(); O = root["objects"]
where = {}
def walk(g, d):
    o = O[g]
    if o["isa"] in ("PBXGroup", "PBXVariantGroup"):
        d2 = os.path.join(d, o["path"]) if "path" in o else d
        for c in o["children"]: check(c in O, "grupta olmayan nesne " + c); walk(c, d2)
    if o["isa"] == "PBXGroup": return
    where[g] = [os.path.join(d, O[c]["path"]) for c in o["children"]] if o["isa"] == "PBXVariantGroup" else [os.path.join(d, o.get("path", ""))]
walk(O[root["rootObject"]]["mainGroup"], "")
use = {}
for tid, tg in O.items():
    if tg.get("isa") != "PBXNativeTarget": continue
    for ph in tg["buildPhases"]:
        for bf in O[ph].get("files", []):
            check(bf in O, "olmayan PBXBuildFile " + bf)
            ref = O[bf].get("fileRef")
            if not ref: continue
            check(ref in where, "gruba bağlı olmayan dosya " + O[bf]["fileRef"])
            for p in where.get(ref, []):
                p = p.replace("\\", "/"); use.setdefault(p, set()).add(tg["name"])
                if not p.endswith((".appex", ".app", "App/public", "App/config.xml", "App/capacitor.config.json")): check(os.path.exists(p), "dosya yok: " + p)
for f in glob.glob("App/*.swift") + glob.glob("AykSayac/*.swift") + glob.glob("AykSaat/*.swift") + glob.glob("AykSaatKadran/*.swift") + glob.glob("AykSaat/*.xcassets") + glob.glob("AykSaatCekirdek/Sources/*/*.swift") + glob.glob("AykSayac/*.ttf") + glob.glob("*/*.lproj/*.strings") + glob.glob("*/*.xcprivacy"):
    f = f.replace("\\", "/"); check(f in use, "hiçbir hedefte değil: " + f)
both = {"AykSayac/" + x for x in ("AykSayacAttributes.swift", "AykLiveIntents.swift", "AykAppIntents.swift", "AykShared.swift", "en.lproj/Localizable.strings", "tr.lproj/Localizable.strings")}
ortak = {"AykSayac/" + x for x in ("AykStyle.swift", "AYKDisplay.ttf", "AYKDisplayExt.ttf")}   # yazı tipi ve renkler saatle ortak
kadran = {"AykSaatKadran/" + x for x in ("KadranBilgi.swift", "KadranGorunum.swift", "en.lproj/Localizable.strings", "tr.lproj/Localizable.strings")} | {"AykSaat/Assets.xcassets"}   # görünüm, benzetici görüntüsü için uygulamada da derlenir
for f, tg in use.items():
    want = {"App", "AykSayac"} if f in both else {"AykSaat", "AykSaatKadran", "AykSayac"} if f in ortak else {"AykSaat", "AykSaatKadran"} if f in kadran else {"AykSaatKadran"} if f.startswith("AykSaatKadran/") else {"AykSayac"} if f.startswith("AykSayac/") else {"AykSaat"} if f.startswith(("AykSaat/", "AykSaatCekirdek/")) else {"App"}
    if not f.endswith((".appex", ".app")): check(tg == want, f"{f}: hedefler {sorted(tg)}, beklenen {sorted(want)}")
P = {}
for f in glob.glob("*/*.plist") + glob.glob("*/*.entitlements") + glob.glob("*/*.xcprivacy"): P[f.replace("\\", "/")] = plistlib.load(open(f, "rb"))
cfg = [o for o in O.values() if o.get("isa") == "XCBuildConfiguration"]
ext = [c["buildSettings"] for c in cfg if c["buildSettings"].get("PRODUCT_BUNDLE_IDENTIFIER") == "com.aykplus.app.sayac"]; app = [c["buildSettings"] for c in cfg if c["buildSettings"].get("PRODUCT_BUNDLE_IDENTIFIER") == "com.aykplus.app"]
check(len(ext) == 2 and all("AYK_EXTENSION" in e.get("SWIFT_ACTIVE_COMPILATION_CONDITIONS", "") for e in ext), "AYK_EXTENSION uzantının iki yapılandırmasında da olmalı")
check(all("AYK_EXTENSION" not in a.get("SWIFT_ACTIVE_COMPILATION_CONDITIONS", "") for a in app), "AYK_EXTENSION uygulamada OLMAMALI")
# v99: saat hedefi. Sürümü telefonunkiyle aynı olmalı, kimliği onunkinin altında; yoksa App Store paketi geri çevirir
saat = [c["buildSettings"] for c in cfg if c["buildSettings"].get("PRODUCT_BUNDLE_IDENTIFIER") == "com.aykplus.app.watchkitapp"]
check(len(saat) == 2 and all(b.get("SDKROOT") == "watchos" and b.get("TARGETED_DEVICE_FAMILY") == "4" and b.get("SKIP_INSTALL") == "YES" and b.get("WATCHOS_DEPLOYMENT_TARGET") == "11.0" for b in saat), "saat hedefinin ayarları eksik")
kad = [c["buildSettings"] for c in cfg if c["buildSettings"].get("PRODUCT_BUNDLE_IDENTIFIER") == "com.aykplus.app.watchkitapp.kadran"]
check(len(kad) == 2 and all(b.get("SDKROOT") == "watchos" and b.get("TARGETED_DEVICE_FAMILY") == "4" and b.get("SKIP_INSTALL") == "YES" and b.get("WATCHOS_DEPLOYMENT_TARGET") == "11.0" for b in kad), "kadran hedefinin ayarları eksik")
check(len({b["MARKETING_VERSION"] for b in ext + app + saat + kad}) == 1, "uygulama, uzantı ve saat sürümü farklı")
check(P["AykSaat/Info.plist"].get("WKApplication") is True and P["AykSaat/Info.plist"].get("WKCompanionAppBundleIdentifier") == "com.aykplus.app", "saatin Info.plist'inde eşlik ettiği uygulama yok")
check(P["AykSaat/Info.plist"].get("UIAppFonts") == P["AykSayac/Info.plist"].get("UIAppFonts") == P["AykSaatKadran/Info.plist"].get("UIAppFonts"), "saatin yazı tipi listesi farklı")
check(P["AykSaat/Info.plist"].get("WKSupportsLiveActivityLaunchAttributeTypes") == [], "kilit ekranı kartı saatte AYK+'ı açmaz")
hedef = {o["name"]: o for o in O.values() if o.get("isa") == "PBXNativeTarget"}
def icinde(h): return {O[O[bf]["fileRef"]]["path"] for ph in hedef[h]["buildPhases"] if O[ph]["isa"] == "PBXCopyFilesBuildPhase" for bf in O[ph]["files"]}, {O[O[d]["target"]]["name"] for d in hedef[h]["dependencies"]}
gomulu, bagli = icinde("App")
check(icinde("AykSaat") == ({"AykSaatKadran.appex"}, {"AykSaatKadran"}), "kadran kısayolu saat uygulamasına gömülmüyor")
check(gomulu == {"AykSayac.appex", "AykSaat.app"} and bagli == {"AykSayac", "AykSaat"}, f"uygulamaya gömülenler: {sorted(gomulu)}, bağlı hedefler: {sorted(bagli)}")
# Saat uygulaması çökmemeli: zorla açma yok; Series 6–8 ve SE 2'de Int 32 bittir, milisaniye sığmaz (benzeticide görünmez)
def cagri(s, ad):   # ad( … ) çağrılarının içi, ayraçlar sayılarak
    for m in re.finditer(r"(?<![\w.])" + ad + r"\(", s):
        d, j = 1, m.end()
        while d and j < len(s): d += {"(": 1, ")": -1}.get(s[j], 0); j += 1
        yield s[m.end():j - 1]
for f in glob.glob("AykSaat/*.swift") + glob.glob("AykSaatKadran/*.swift") + glob.glob("AykSaatCekirdek/Sources/*/*.swift"):
    s = re.sub(r"//[^\n]*", "", open(f, encoding="utf-8").read()); duz = re.sub(r'"(?:[^"\\\n]|\\.)*"', '""', s)
    for ad, k in (("try!", r"\btry!"), ("as!", r"\bas!"), ("fatalError", r"\bfatalError\b|\bpreconditionFailure\b"), ("zorla açma (!)", r"[\w\)\]]!(?!=)")): check(not re.search(k, duz), f"{f}: {ad} kullanılmış")
    for ic in cagri(s, "Int"): check(not re.search(r"timeIntervalSince1970|\b(an|at|vt|st|bas|bitis|sonAt|kilit)\b", ic) or "/" in ic, f"{f}: milisaniye Int'e çevriliyor: Int({ic})")
    check(not re.search(r"\b(an|at|vt|st|bas|bitis|dinBas|sonAt|kilit|ends)\s*:\s*Int\b", duz), f"{f}: zaman alanı Int")
group = re.search(r'group = "([^"]+)"', open("AykSayac/AykShared.swift", encoding="utf-8").read()).group(1)
for e in ("App/App.entitlements", "AykSayac/AykSayac.entitlements", "AykSaat/AykSaat.entitlements", "AykSaatKadran/AykSaatKadran.entitlements"): check(group in P[e].get("com.apple.security.application-groups", []), "App Group yok: " + e)
for b, w in [(x, "App/App.entitlements") for x in app] + [(x, "AykSayac/AykSayac.entitlements") for x in ext] + [(x, "AykSaatKadran/AykSaatKadran.entitlements") for x in kad]: check(b.get("CODE_SIGN_ENTITLEMENTS") == w, "yetki dosyası bağlı değil: " + w)
info = P["App/Info.plist"]
if P["App/App.entitlements"].get("com.apple.developer.healthkit"): check("NSHealthShareUsageDescription" in info and "NSHealthUpdateUsageDescription" in info, "HealthKit var, izin metni yok")
for x in ("en", "tr"): d = {k for k in open(f"App/{x}.lproj/InfoPlist.strings", encoding="utf-8").read().split('"')[1::4]}; check(d == {k for k in info if k.endswith("UsageDescription")}, f"InfoPlist.strings ({x}) izin metinleri farklı: " + str(d ^ {k for k in info if k.endswith("UsageDescription")}))
# v99: saatin Sağlık yetkisi, izin metinleri ve arka plan kipleri. "audio" yalnız titreşim içindir (Apple: antrenman oturumunda titreşim veren uygulama bunu da ekler). "physical-therapy" esnemede bilek aşağıdayken saymak içindir (SaatUzatma)
si = P["AykSaat/Info.plist"]; sk = {k for k in si if k.endswith("UsageDescription")}
check(set(P["AykSaat/AykSaat.entitlements"]) == {"com.apple.developer.healthkit", "com.apple.security.application-groups"} and "com.apple.developer.healthkit" not in P["AykSaatKadran/AykSaatKadran.entitlements"] and all(b.get("CODE_SIGN_ENTITLEMENTS") == "AykSaat/AykSaat.entitlements" for b in saat), "saatin Sağlık yetkisi bağlı değil")
check(sk == {"NSHealthShareUsageDescription", "NSHealthUpdateUsageDescription"} and si.get("WKBackgroundModes") == ["workout-processing", "physical-therapy"] and si.get("UIBackgroundModes") == ["audio"], "saatin Info.plist'inde Sağlık metni veya arka plan kipi eksik")
for x in ("en", "tr"): check({k for k in open(f"AykSaat/{x}.lproj/InfoPlist.strings", encoding="utf-8").read().split('"')[1::4]} == sk, f"saatin InfoPlist.strings ({x}) izin metinleri farklı")
for x in P["AykSayac/Info.plist"].get("UIAppFonts", []): check(os.path.exists("AykSayac/" + x), "yazı tipi yok: " + x)
def strings(f): return {k.replace('\\"', '"'): v for k, v in re.findall(r'^"((?:[^"\\]|\\.)*)" = "((?:[^"\\]|\\.)*)";', open(f, encoding="utf-8").read(), re.M)}
en, tr = (strings(f"AykSayac/{x}.lproj/Localizable.strings") for x in ("en", "tr"))
check(set(en) == set(tr), "Localizable iki dilde farklı: " + str(set(en) ^ set(tr)))
kd = [strings(f"AykSaatKadran/{x}.lproj/Localizable.strings") for x in ("en", "tr")]; kk = set(re.findall(r'"(kadran\.\w+)"', "".join(open(f, encoding="utf-8").read() for f in glob.glob("AykSaatKadran/*.swift"))))
check(set(kd[0]) == set(kd[1]) == kk, "kadran metinleri farklı: " + str(kk ^ set(kd[0])))
check(open("AykSaatKadran/KadranBilgi.swift", encoding="utf-8").read().count(group) == 1, "kadranın App Group adı farklı")
code = "\n".join(re.sub(r"//.*", "", open(f, encoding="utf-8").read()) for f in ["AykSayac/AykAppIntents.swift", "AykSayac/AykControls.swift", "AykSayac/AykHomeWidget.swift", "AykSayac/AykLiveIntents.swift", "App/AykShortcuts.swift"])
used = set(re.findall(r'(?:LocalizedStringResource(?: \{| =)|IntentDescription\(|dialog:|Parameter\(title:|\.workout:|Label\(|displayName\(|configurationDisplayName\(|description\(|shortTitle:|localized:|Text\()\s*"([^"]+)"', code))
check(len(used) > 15 and used <= set(en), "sözlükte olmayan Swift metni: " + str(used - set(en)))
sh = open("App/AykShortcuts.swift", encoding="utf-8").read(); phr = {p.replace("\\(.applicationName)", "${applicationName}") for p in re.findall(r'"([^"]*\\\(\.applicationName\)[^"]*)"', sh)}
for x in ("en", "tr"):
    d = strings(f"App/{x}.lproj/AppShortcuts.strings"); check(set(d) == phr, f"Siri cümleleri farklı ({x}): {set(d) ^ phr}"); check(all("${applicationName}" in v for v in d.values()), "cümlede uygulama adı yok: " + x)
reg = set(re.findall(r"registerPluginInstance\((\w+)\(\)", open("App/AykBridgeViewController.swift", encoding="utf-8").read()))
have = {m for f in glob.glob("App/*Plugin.swift") for m in re.findall(r"class (\w+Plugin): CAPPlugin", open(f, encoding="utf-8").read())}
check(reg == have, "kaydedilmeyen eklenti: " + str(reg ^ have))
for f in glob.glob("*/*.swift"):
    s = re.sub(r'"(?:[^"\\\n]|\\.)*"|//[^\n]*', "", open(f, encoding="utf-8").read())
    for a, b in ("{}", "()", "[]"): check(s.count(a) == s.count(b), f"{f}: {a}{b} sayısı tutmuyor ({s.count(a)}/{s.count(b)})")
print("\n".join("SORUN " + x for x in bad) or f"iPhone projesi tamam: {len(use)} dosya, {len(used)} metin, {len(have)} eklenti")
sys.exit(1 if bad else 0)
