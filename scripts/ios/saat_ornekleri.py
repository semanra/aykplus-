# Saat ile telefonun sıra ve dinlenme kuralları aynı mı? Örnekleri telefonun gerçek koduyla üretir
# (ios/App/AykSaatCekirdek/Tests/AykSaatCekirdekTests/ornekler.json); Swift testi aynı sonucu bekler.
# nextSetPtr / ssPick / restAfterSet değişince yeniden çalıştır:  python scripts/ios/saat_ornekleri.py   (--bak: yalnız karşılaştırır)
import json, os, sys
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(R, "scripts", "kontrol"))
from ortak import server, TEST_INIT
from playwright.sync_api import sync_playwright
OUT = os.path.join(R, "ios", "App", "AykSaatCekirdek", "Tests", "AykSaatCekirdekTests", "ornekler.json")
JS = r"""() => {
  let x = 20261224; const R = () => (x = (x * 1103515245 + 12345) % 2147483648) / 2147483648, pick = a => a[Math.floor(R() * a.length)], out = [];
  while (out.length < 400) {
    const n = 1 + Math.floor(R() * 4), exs = []; let ss = '';
    for (let i = 0; i < n; i++) {
      const kd = pick(['weight', 'weight', 'weight', 'weight', 'time', 'cardio']); ss = R() < .45 ? (ss || 'g' + i) : '';
      const sets = Array.from({ length: 1 + Math.floor(R() * 4) }, (_, j) => ({ id: 's' + i + '_' + j, done: R() < .5, ...(kd === 'weight' ? { kg: 50, reps: 8, tp: pick(['', '', '', j === 0 ? 'w' : 'd', 'f']) } : kd === 'time' ? { sec: 30 } : { min: 10 }) }));
      sets.forEach(s => { if (!s.tp) delete s.tp; });
      exs.push({ id: 'x' + i, name: 'H' + i, kind: kd, rest: pick([30, 60, 90, 120, 0]), sets, ...(ss && kd !== 'cardio' ? { ss } : {}) });
    }
    const day = { id: 'd', name: 'd', exercises: exs }; ssCleanDay(day);
    const done = exs.flatMap((e, i) => e.sets.map((s, j) => s.done ? { e: i, s: j } : null)).filter(Boolean);
    if (!done.length) continue;
    const set = pick(done);
    out.push({ ex: exs.map(e => ({ x: e.id, ex: e.name, kd: e.kind, rest: e.rest, ...(e.ss ? { ss: e.ss } : {}), sets: e.sets.map(s => ({ s: s.id, d: s.done ? 1 : 0, ...(s.tp ? { tp: s.tp } : {}) })) })), set, next: nextSetPtr(day), rest: restAfterSet(day, set.e, set.s) });
  }
  return out;
}"""
with server(R) as url, sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_context(locale="tr-TR").new_page(); pg.add_init_script(TEST_INIT); pg.goto(url); pg.wait_for_function("window.aykBooted === true")
    a = pg.evaluate(JS); b.close()
yeni = json.dumps(a, ensure_ascii=False, separators=(",", ":")).replace('{"ex":', '\n{"ex":') + "\n"
if "--bak" in sys.argv:
    ayni = open(OUT, encoding="utf-8").read() == yeni
    print("örnekler güncel" if ayni else "ÖRNEKLER ESKİ: python scripts/ios/saat_ornekleri.py"); sys.exit(0 if ayni else 1)
open(OUT, "w", encoding="utf-8", newline="\n").write(yeni)
print(len(a), "örnek; dinlenmesiz", sum(o["rest"] == 0 for o in a), "drop", sum(o["rest"] == -1 for o in a), "bitmiş gün", sum(o["next"] is None for o in a), "süpersetli", sum(any("ss" in e for e in o["ex"]) for o in a))
