# python kor.py KLASOR ANAHTAR harfler : hangisi yeni belli olmayan karşılaştırma sayfaları
import sys,random,json; from PIL import Image,ImageDraw,ImageFont
S="son76/"; H=sys.argv[3]; r=random.Random(int(sys.argv[4]) if len(sys.argv)>4 else 7631); A={}; F=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",34)
V=dict(bas=["K_arka","_y1arka","_y2capraz","_y3yan","_y4yanR","_y5kasik"],orta=["K_arka","_y1arka","_y2capraz","_y3yan","_y4oncapraz","_y5kasik"]); n=0
for p,vs in V.items():
  for c in "GC":
    n+=1; h=list(H); r.shuffle(h); A[f"sayfa{n}"]=dict(zip("ABC",h)); L=[]
    for v in vs:
      v=v.replace("K_","_")
      for q,x in zip("ABC",h):
        s=Image.open(f"{S}{x}{p}{c}{v}.png").convert("RGBA"); b=Image.new("RGB",s.size,(12,14,13)); b.paste(s,(0,0),s); b=b.resize((800,round(b.height*800/b.width))); ImageDraw.Draw(b).text((14,8),q,font=F,fill=(255,220,60)); L.append(b)
    k=len(h); hh=max(i.height for i in L)
    for g in(0,1): o=Image.new("RGB",(k*808,3*(hh+8)),(60,60,60)); [o.paste(i,((m%k)*808,(m//k)*(hh+8))) for m,i in enumerate(L[g*3*k:(g+1)*3*k])]; o.save(f"{sys.argv[1]}/sayfa{n}_{g+1}.png")
json.dump(A,open(sys.argv[2],"w")); print("tamam")
