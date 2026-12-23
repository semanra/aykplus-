// v98: src/markup.html içindeki gömülü sayı yazı tipini (AYKDisplay, Barlow Condensed 800 italik, OFL) kilit ekranı kartı ve
// widget için TTF'ye çevirir: iOS uzantıları WOFF2 okumaz. Paket gerekmez (Brotli, Node'un içinde).
//   node scripts/ios/yazi_tipi.mjs      → ios/App/AykSayac/AYKDisplay.ttf (Latin) + AYKDisplayExt.ttf (ı ş ğ İ …)
// Swift ikisini birlikte kullanır (AykStyle.display: önce Latin, olmayan harf öteki parçadan).
import fs from "node:fs";
import zlib from "node:zlib";

const KNOWN = "cmap head hhea hmtx maxp name OS/2 post cvt  fpgm glyf loca prep CFF  VORG EBDT EBLC gasp hdmx kern LTSH PCLT VDMX vhea vmtx BASE GDEF GPOS GSUB EBSC JSTF MATH CBDT CBLC COLR CPAL SVG  sbix acnt avar bdat bloc bsln cvar fdsc feat fmtx fvar gvar hsty just lcar mort morx opbd prop trak Zapf Silf Glat Gloc Feat Sill".match(/.{4} ?/g).map(s => s.slice(0, 4));
class R {
  constructor(b, p = 0) { this.b = b; this.p = p; }
  u8() { return this.b[this.p++]; }
  u16() { this.p += 2; return this.b.readUInt16BE(this.p - 2); }
  i16() { this.p += 2; return this.b.readInt16BE(this.p - 2); }
  u32() { this.p += 4; return this.b.readUInt32BE(this.p - 4); }
  take(n) { this.p += n; return this.b.subarray(this.p - n, this.p); }
  base128() { let v = 0; for (let i = 0; i < 5; i++) { const c = this.u8(); v = v * 128 + (c & 127); if (!(c & 128)) return v; } throw new Error("base128"); }
  u255() { const c = this.u8(); return c === 253 ? this.u16() : c === 255 ? this.u8() + 253 : c === 254 ? this.u8() + 506 : c; }
}
const be16 = v => { const b = Buffer.alloc(2); b.writeUInt16BE(v & 0xffff); return b; };
const be32 = v => { const b = Buffer.alloc(4); b.writeUInt32BE(v >>> 0); return b; };
const pad4 = b => Buffer.concat([b, Buffer.alloc((4 - b.length % 4) % 4)]);

export function woff2ToTtf(buf) {
  const h = new R(buf);
  if (h.u32() !== 0x774f4632) throw new Error("WOFF2 değil");
  const flavor = h.u32(); h.u32();
  const n = h.u16(); h.u16(); h.u32();
  const comp = h.u32();
  h.p = 48;
  const dir = [];
  for (let i = 0; i < n; i++) {
    const f = h.u8(), tag = (f & 63) === 63 ? h.take(4).toString("latin1") : KNOWN[f & 63], ver = f >> 6;
    const orig = h.base128(), tr = tag === "glyf" || tag === "loca" ? ver === 0 : ver !== 0;
    dir.push({ tag, tr, len: tr ? h.base128() : orig });
  }
  const data = new R(zlib.brotliDecompressSync(buf.subarray(h.p, h.p + comp)));
  const T = {};
  dir.forEach(d => { T[d.tag] = { tr: d.tr, b: Buffer.from(data.take(d.len)) }; });
  const out = {};
  for (const k in T) if (!T[k].tr) out[k] = T[k].b;
  let xMins = null;
  if (T.glyf && T.glyf.tr) { const g = glyf(T.glyf.b); out.glyf = g.glyf; out.loca = g.loca; xMins = g.xMins; out.head.writeInt16BE(g.fmt, 50); }
  if (T.hmtx && T.hmtx.tr) out.hmtx = hmtx(T.hmtx.b, out.hhea.readUInt16BE(34), out.maxp.readUInt16BE(4), xMins);
  return sfnt(flavor, out);
}
function hmtx(b, nh, ng, xMins) {
  const r = new R(b), f = r.u8(), adv = [], lsb = [];
  for (let i = 0; i < nh; i++) adv.push(r.u16());
  for (let i = 0; i < nh; i++) lsb.push(f & 1 ? xMins[i] : r.i16());
  for (let i = nh; i < ng; i++) lsb.push(f & 2 ? xMins[i] : r.i16());
  const o = [];
  for (let i = 0; i < ng; i++) { if (i < nh) o.push(be16(adv[i])); o.push(be16(lsb[i])); }
  return Buffer.concat(o);
}
function glyf(b) {
  const r = new R(b); r.u16();
  const opt = r.u16(), ng = r.u16(), fmt = r.u16(), sz = Array.from({ length: 7 }, () => r.u32());
  const s = sz.map(z => new R(Buffer.from(r.take(z))));
  const [nC, nP, fl, gl, co, bb, ins] = s, ov = opt & 1 ? r.take((ng + 7) >> 3) : null;
  const bmp = bb.take(4 * ((ng + 31) >> 5)), out = [], off = [0], xMins = [];
  let pos = 0;
  for (let i = 0; i < ng; i++) {
    const c = nC.i16(), hasBB = bmp[i >> 3] & (0x80 >> (i & 7));
    let g = Buffer.alloc(0), xMin = 0;
    if (c === -1) {
      const st = co.p; let more = true, instr = false;
      while (more) {
        const f = co.u16(); co.u16(); co.take(f & 1 ? 4 : 2); co.take(f & 8 ? 2 : f & 0x40 ? 4 : f & 0x80 ? 8 : 0);
        more = !!(f & 0x20); if (f & 0x100) instr = true;
      }
      const body = co.b.subarray(st, co.p), box = bb.take(8), parts = [be16(-1), box, body];
      if (instr) { const l = gl.u255(); parts.push(be16(l), ins.take(l)); }
      g = Buffer.concat(parts); xMin = box.readInt16BE(0);
    } else if (c > 0) {
      const ends = []; let tot = 0;
      for (let k = 0; k < c; k++) { tot += nP.u255(); ends.push(tot - 1); }
      const pts = []; let x = 0, y = 0;
      for (let k = 0; k < tot; k++) {
        const f = fl.u8(), on = !(f & 128), v = f & 127, sg = (q, m) => (q & 1 ? m : -m);
        let dx, dy;
        if (v < 10) { dx = 0; dy = sg(v, ((v & 14) << 7) + gl.u8()); }
        else if (v < 20) { dx = sg(v, (((v - 10) & 14) << 7) + gl.u8()); dy = 0; }
        else if (v < 84) { const a = v - 20, q = gl.u8(); dx = sg(v, 1 + (a & 0x30) + (q >> 4)); dy = sg(v >> 1, 1 + ((a & 0x0c) << 2) + (q & 15)); }
        else if (v < 120) { const a = v - 84; dx = sg(v, 1 + (Math.floor(a / 12) << 8) + gl.u8()); dy = sg(v >> 1, 1 + ((Math.floor(a % 12) >> 2) << 8) + gl.u8()); }
        else if (v < 124) { const q0 = gl.u8(), q1 = gl.u8(), q2 = gl.u8(); dx = sg(v, (q0 << 4) + (q1 >> 4)); dy = sg(v >> 1, ((q1 & 15) << 8) + q2); }
        else { dx = sg(v, gl.u16()); dy = sg(v >> 1, gl.u16()); }
        x += dx; y += dy; pts.push([x, y, on]);
      }
      const il = gl.u255(), instr = ins.take(il);
      const xs = pts.map(q => q[0]), ys = pts.map(q => q[1]);
      const box = hasBB ? bb.take(8) : Buffer.concat([Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)].map(be16));
      xMin = box.readInt16BE(0);
      const F = [], X = [], Y = []; let px = 0, py = 0;
      pts.forEach(([a, d, on], k) => {
        let f = on ? 1 : 0; const dx = a - px, dy = d - py; px = a; py = d;
        if (k === 0 && ov && ov[i >> 3] & (0x80 >> (i & 7))) f |= 0x40;
        if (dx === 0) f |= 16; else if (Math.abs(dx) < 256) { f |= 2 | (dx > 0 ? 16 : 0); X.push(Buffer.from([Math.abs(dx)])); } else X.push(be16(dx));
        if (dy === 0) f |= 32; else if (Math.abs(dy) < 256) { f |= 4 | (dy > 0 ? 32 : 0); Y.push(Buffer.from([Math.abs(dy)])); } else Y.push(be16(dy));
        F.push(f);
      });
      g = Buffer.concat([be16(c), box, ...ends.map(be16), be16(il), instr, Buffer.from(F), ...X, ...Y]);
    }
    g = pad4(g); out.push(g); pos += g.length; off.push(pos); xMins.push(xMin);
  }
  const long = fmt === 1 || pos >= 0x20000;
  return { glyf: Buffer.concat(out), loca: Buffer.concat(off.map(o => long ? be32(o) : be16(o / 2))), fmt: long ? 1 : 0, xMins };
}
const sum = b => { let s = 0; const p = pad4(b); for (let i = 0; i < p.length; i += 4) s = (s + p.readUInt32BE(i)) >>> 0; return s; };
function sfnt(flavor, tables) {
  delete tables.DSIG;
  const tags = Object.keys(tables).sort((a, b) => (a < b ? -1 : 1)), n = tags.length, e = Math.floor(Math.log2(n)), sr = 16 * 2 ** e;
  tables.head.writeUInt32BE(0, 8);
  let off = 12 + 16 * n; const recs = [], body = [];
  tags.forEach(k => { const b = tables[k]; recs.push(Buffer.concat([Buffer.from(k, "latin1"), be32(sum(b)), be32(off), be32(b.length)])); body.push(pad4(b)); off += pad4(b).length; });
  const all = Buffer.concat([be32(flavor), be16(n), be16(sr), be16(e), be16(16 * n - sr), ...recs, ...body]);
  const hi = tags.indexOf("head"), at = all.readUInt32BE(12 + 16 * hi + 8);
  all.writeUInt32BE((0xb1b0afba - sum(all)) >>> 0, at + 8);
  return all;
}
// Yazı tipinin adları tek bir adla değiştirilir (Font.custom("AYKDisplay-Num"))
function nameTable(name) {
  const items = [[1, name], [2, "Regular"], [3, name], [4, name], [6, name], [0, "Barlow Condensed ExtraBold Italic, SIL Open Font License 1.1"]].sort((a, b) => a[0] - b[0]);
  let o = 0; const recs = [], strs = [];
  items.forEach(([id, s]) => { const u = Buffer.from(s, "utf16le").swap16(); recs.push(Buffer.concat([3, 1, 0x409, id, u.length, o].map(be16))); strs.push(u); o += u.length; });
  return Buffer.concat([be16(0), be16(items.length), be16(6 + 12 * items.length), ...recs, ...strs]);
}
export function readTables(ttf) { const n = ttf.readUInt16BE(4), t = {}; for (let i = 0; i < n; i++) { const p = 12 + 16 * i; t[ttf.toString("latin1", p, p + 4)] = Buffer.from(ttf.subarray(ttf.readUInt32BE(p + 8), ttf.readUInt32BE(p + 8) + ttf.readUInt32BE(p + 12))); } return t; }
function hasDigits(t) {   // cmap format 4'te U+0030 var mı
  const c = t.cmap, n = c.readUInt16BE(2);
  for (let i = 0; i < n; i++) { const o = c.readUInt32BE(4 + 8 * i + 4); if (c.readUInt16BE(o) !== 4) continue; const s = c.readUInt16BE(o + 6) / 2; for (let k = 0; k < s; k++) { const e = c.readUInt16BE(o + 14 + 2 * k), b = c.readUInt16BE(o + 16 + 2 * s + 2 * k); if (b <= 0x30 && e >= 0x30) return true; } }
  return false;
}
const css = fs.readFileSync("src/markup.html", "utf8");
for (const m of css.matchAll(/font-family:'AYKDisplay'[^}]*?base64,([A-Za-z0-9+/=]+)/g)) {
  const t = readTables(woff2ToTtf(Buffer.from(m[1], "base64")));
  const num = hasDigits(t), file = num ? "AYKDisplay.ttf" : "AYKDisplayExt.ttf";
  t.name = nameTable(num ? "AYKDisplay-Num" : "AYKDisplay-Ext");
  const ttf = sfnt(0x00010000, t);
  fs.writeFileSync("ios/App/AykSayac/" + file, ttf);
  console.log(`✓ ios/App/AykSayac/${file} (${Math.round(ttf.length / 1024)} KB, tablolar: ${Object.keys(t).join(" ")})`);
}
