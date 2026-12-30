# python teslim60.py HEDEF : 63-68, seçilen B figürü: önce/yeni, 90/90'ın üç pozu, yakın planlar, telefon boyu
import sys,os; from PIL import Image,ImageDraw,ImageFont
H=sys.argv[1]; F=lambda s:ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",s); BG=(12,14,13); AR=(60,60,60); S="son60/"
def ac(p): s=Image.open(p+".png").convert("RGBA"); b=Image.new("RGB",s.size,BG); b.paste(s,(0,0),s); return b
def yaz(i,t,s=30): ImageDraw.Draw(i).text((20,12),t,font=F(s),fill=(225,230,226)); return i
def kes(i,k): return i.crop((round(k[0]*i.width),round(k[1]*i.height),round(k[2]*i.width),round(k[3]*i.height)))
def izg(L,sut,w): 
    r=[yaz(i.resize((w,round(i.height*w/i.width)),Image.LANCZOS),t) for i,t in L]; h=max(i.height for i in r); sat=-(-len(r)//sut); o=Image.new("RGB",(sut*(w+10)-10,sat*(h+10)-10),AR); [o.paste(i,((n%sut)*(w+10),(n//sut)*(h+10))) for n,i in enumerate(r)]; return o
kay=lambda i,ad:i.save(os.path.join(H,ad)); A=(.06,.01,.94,.96); Y=(.16,.01,.84,.96)
kay(izg([(kes(ac("sec_eski/on_B"),A),"Önden, önceki B"),(kes(ac(S+"on"),A),"Önden, yeni B"),(kes(ac("sec_eski/yan_B"),A),"Yandan, önceki B"),(kes(ac(S+"yan"),A),"Yandan, yeni B"),(kes(ac("sec_eski/arka_B"),A),"Arkadan, önceki B"),(kes(ac(S+"arka"),A),"Arkadan, yeni B")],2,900),"63 B figürü, önceki ve yeni, ayakta.png")
P=[("bas","1 Başlangıç"),("orta","2 Orta an"),("bit","3 Öbür yan")]
kay(izg([(ac(S+p+"_on"),t+", önden") for p,t in P]+[(ac(S+p+"_cap"),t+", çaprazdan") for p,t in P],3,1100),"64 90-90 üç poz.png")
kay(izg([(ac("c/omz_e"),"Omuz düz gri, önceki"),(ac("c/omz_y"),"Omuz düz gri, yeni"),(ac("c/omz2_e"),"Omuz yandan, önceki"),(ac("c/omz2_y"),"Omuz yandan, yeni")],2,900),"65 omuz, düz gri, önceki ve yeni.png")
kay(izg([(ac(S+"e_"+k),t+", önceki") for k,t in(("kas","Kasık"),("diz","Diz arkası"),("kol","Koltuk altı"),("et","Oturuş arkadan"))]+[(ac(S+"bas_"+k),t+", yeni") for k,t in(("kas","Kasık"),("diz","Diz arkası"),("kol","Koltuk altı"),("et","Oturuş arkadan"))]+[(ac(S+"orta_kas"),"Orta an, kasık"),(ac(S+"orta_diz"),"Orta an, diz arkası"),(ac(S+"orta_kol"),"Orta an, koltuk altı"),(ac(S+"omuz"),"Ayakta, omuz")],4,820),"66 kıvrımlar yakından, önceki ve yeni.png")
kay(ac(S+"orta_cap"),"67 orta an, büyük.png")
t=Image.new("RGB",(1170,2532),(8,9,12)); y=90
for p,ad in P: i=kes(ac(S+p+"_on"),(.05,.03,.95,.97)); i=i.resize((round(i.width*735/i.height),735),Image.LANCZOS); ImageDraw.Draw(t).text((40,y),ad,font=F(42),fill=(225,230,226)); t.paste(i,((1170-i.width)//2,y+62)); y+=810
kay(t,"68 telefon boyunda.png")
