// v100: örnek etiketler (elle yazılmış, gerçek etiket düzenlerine göre). tests/test_v100_etiket.py sayfada çalıştırır.
(() => {
// satır: [etiket, sütun değerleri...]; başlık ilk satır. tilt: eğim (y/x), h: yazı boyu
function T(rows,{xs=[0.55,0.78],tilt=0,h=0.03,gap=0.05,jit=0}={}){const o=[];rows.forEach((r,i)=>r.forEach((t,j)=>{ if(!t) return; const big=typeof t==="object"; const s=big?t.t:t, H=big?t.h:h, w=Math.min(0.42,s.length*0.0145*(H/0.03)), x=j?xs[j-1]:0.05; const cx=x+w/2; const cy=0.12+i*gap+tilt*cx+(jit?((i*7+j*3)%5-2)*jit:0)+(big?t.dy||0:0); o.push({text:s,x,y:cy-H/2,w,h:H,a:tilt}); })); return o;}
const TR=[["Besin Değerleri","100 g","Porsiyon (30 g)"],["Enerji (kJ/kcal)","1966/470","590/141"],["Yağ (g)","21","6,3"],["Doymuş yağ (g)","11","3,3"],["Karbonhidrat (g)","63","19"],["Şekerler (g)","36","11"],["Lif (g)","2,1","0,6"],["Protein (g)","6,2","1,9"],["Tuz (g)","0,48","0,14"]];
const W={k:470,f:21,c:63,p:6.2,basis:"100",serv:30};
const cases=[
 ["düz tablo",T(TR),W],
 ["2° eğik",T(TR,{tilt:0.035}),W],["4° eğik",T(TR,{tilt:0.07}),W],["-4° eğik",T(TR,{tilt:-0.07}),W],["7° eğik",T(TR,{tilt:0.12}),W],
 ["sık satır + titrek",T(TR,{gap:0.036,jit:0.002}),W],
 ["porsiyon solda, 100 g sağda",T(TR.map(r=>[r[0],r[2],r[1]])),W],
 ["binlik nokta",T([["","100 g"],["Enerji","1.966 / 470"],["Yağ","21 g"],["Karbonhidrat","63 g"],["Protein","6,2 g"]]),{k:470,f:21,c:63,p:6.2}],
 ["binlik nokta birimli",T([["","100 g"],["Enerji","2.092 kJ / 500 kcal"],["Yağ","21 g"],["Karbonhidrat","63 g"],["Protein","6,2 g"]]),{k:500}],
 ["kJ ve kcal ayrı hücre",T([["Besin öğesi","100 g","%BRD"],["Enerji (kJ)","1966","%23"],["Enerji (kcal)","470","%23"],["Yağ","21 g","%30"],["Karbonhidrat","63 g","%24"],["Protein","6,2 g","%12"]]),{k:470,f:21,c:63,p:6.2}],
 ["cümle başlık",T([["Ortalama besin değerleri (100 g için)"],["Enerji","470 kcal / 1966 kJ"],["Toplam yağ","21 g"],["- Doymuş yağ asitleri","11 g"],["Karbonhidratlar","63 g"],["- Şekerler","36 g"],["Diyet lifi","2 g"],["Protein","6,2 g"]]),{k:470,f:21,c:63,p:6.2,basis:"100"}],
 ["ürün adında yağ/protein",T([["Yağlı Tohumlu Protein Bar 35 g"],["Net miktar 35 g"],["Besin Değerleri","100 g","35 g"],["Enerji","1700 kJ/405 kcal","595 kJ/142 kcal"],["Yağ","14 g","4,9 g"],["Karbonhidrat","35 g","12 g"],["Protein","30 g","10,5 g"]]),{k:405,f:14,c:35,p:30,basis:"100"}],
 ["içindekiler satırı",T([["İçindekiler: süt, bitkisel yağ (%12), peynir altı suyu proteini 3 g"],["Besin Değerleri","100 g"],["Enerji","405 kcal"],["Yağ","14 g"],["Karbonhidrat","35 g"],["Protein","30 g"]]),{k:405,f:14,c:35,p:30}],
 ["içecek 100 ml + bardak",T([["Energy & Nutrients","100 ml","200 ml"],["Enerji","180 kJ/42 kcal","360 kJ/84 kcal"],["Yağ","0 g","0 g"],["Karbonhidrat","10,6 g","21 g"],["Protein","0 g","0 g"]]),{k:42,f:0,c:10.6,p:0,unit:"ml"}],
 ["ABD, büyük kalori",T([["Nutrition Facts"],["Serving size 2/3 cup (55g)"],[{t:"Calories",h:0.045},{t:"230",h:0.075,dy:-0.012}],["Total Fat 8g","10%"],["Saturated Fat 1g","5%"],["Trans Fat 0g"],["Total Carbohydrate 37g","13%"],["Dietary Fiber 4g","14%"],["Total Sugars 12g"],["Protein 3g"]],{gap:0.06}),{k:230,f:8,c:37,p:3,serv:55,basis:"serv"}],
 ["ABD iki sütun",T([["Nutrition Facts"],["Serving size 1 bar (40g)"],["Calories 190"],["Total Fat 7g","9%"],["Total Carb. 23g","8%"],["Protein 10g","20%"]]),{k:190,f:7,c:23,p:10,serv:40}],
 ["eser / az",T([["","100 g"],["Enerji","18 kcal"],["Yağ","<0,5 g"],["Karbonhidrat","3,9 g"],["Protein","0,9 g"]]),{k:18,c:3.9,p:0.9}],
 ["iki dil yan yana",T([["Besin Değerleri / Nutrition Facts","100 g"],["Enerji / Energy","1550 kJ / 370 kcal"],["Yağ / Fat","10,5 g"],["Doymuş Yağ / Saturated Fat","4,2 g"],["Karbonhidrat / Carbohydrate","58 g"],["Şeker / Sugar","20 g"],["Protein / Protein","8 g"]]),{k:370,f:10.5,c:58,p:8}],
 ["birim ayrı yazılmış",T([["","100g"],["Enerji","kcal 370"],["Yağ","g 10,5"],["Karbonhidrat","g 58"],["Protein","g 8"]]),{k:370,f:10.5,c:58,p:8}],
 ["OCR O ve l",T([["","l00 g"],["Enerji","37O kcal"],["Yağ","1O,5 g"],["Karbonhidrat","58 g"],["Protein","8,O g"]]),{k:370,f:10.5,c:58,p:8}],
 ["yalnız kJ",T([["","100 g"],["Enerji","1550 kJ"],["Protein","12 g"]]),{k:null,p:12}],
 ["protein tozu ölçek",T([["","100 g","1 ölçek (30 g)"],["Enerji","1600 kJ / 380 kcal","480 kJ / 114 kcal"],["Yağ","6 g","1,8 g"],["Karbonhidrat","7 g","2,1 g"],["Protein","75 g","22,5 g"]]),{k:380,f:6,c:7,p:75,basis:"100"}],
 ["yalnız ölçek sütunu",T([["","1 ölçek (30 g)"],["Enerji","114 kcal"],["Yağ","1,8 g"],["Karbonhidrat","2,1 g"],["Protein","22,5 g"]]),{k:114,p:22.5,basis:"serv",serv:30}],
 ["yalnız ölçek, eğik",T([["","1 porsiyon (30 g)"],["Enerji","114 kcal"],["Yağ","1,8 g"],["Karbonhidrat","2,1 g"],["Protein","22,5 g"]],{tilt:0.06}),{k:114,p:22.5,f:1.8,c:2.1,basis:"serv",serv:30}],
 ["100 g sucuk cümlesi",T([["100 g sucuk 130 g dana etinden üretilmiştir"],["Besin Değerleri","Porsiyon (30 g)","100 g"],["Enerji","135 kcal","450 kcal"],["Yağ","12 g","40 g"],["Karbonhidrat","0,3 g","1 g"],["Protein","6,6 g","22 g"]]),{k:450,f:40,c:1,p:22,basis:"100",serv:30}],
 ["1 adet (35 g)",T([["","1 adet (35 g)"],["Enerji","142 kcal"],["Yağ","4,9 g"],["Karbonhidrat","12 g"],["Protein","10,5 g"]]),{k:142,f:4.9,p:10.5,basis:"serv",serv:35}],
 ["yağ satırı okunmamış",T([["İçindekiler: bitkisel yağ 12 g"],["","100 g"],["Enerji","405 kcal"],["Karbonhidrat","35 g"],["Protein","30 g"]]),{k:405,f:null,c:35,p:30}],
 ["yanlış okunan değer uyarılır",T([["","100 g"],["Enerji","470 kcal"],["Yağ","2 g"],["Karbonhidrat","63 g"],["Protein","6,2 g"]]),{k:470,clash:true}],
 ["100 g başlığı okunmamış, paket yazısı var",T([["1 adet (200 g)"],["Enerji","61 kcal"],["Yağ","3,3 g"],["Karbonhidrat","4,7 g"],["Protein","3,5 g"]]),{k:61,p:3.5,unsure:true}],
 ["enerji en altta",T([["","100 g"],["Yağ","21 g"],["Karbonhidrat","63 g"],["Protein","6,2 g"],["Enerji","470 kcal"],["İçindekiler: bitkisel yağ 12 g"]]),{k:470,f:21,c:63,p:6.2}],
 ["porsiyon başlığı sorulmaz",T([["","1 porsiyon (30 g)"],["Enerji","114 kcal"],["Yağ","1,8 g"],["Karbonhidrat","2,1 g"],["Protein","22,5 g"]]),{basis:"serv",serv:30,unsure:false}],
 ["lifli ürün uyarılmaz",T([["","100 g"],["Enerji","380 kcal"],["Yağ","16 g"],["Karbonhidrat","42 g"],["Protein","33 g"]]),{k:380,clash:false}],
];
return cases.map(([ad, o, w]) => { const r = parseLabelLines(o); return [ad, Object.keys(w).filter(x => r[x] !== w[x]).map(x => x + '=' + r[x] + ' (olması gereken ' + w[x] + ')').join(', ')]; });
})()
