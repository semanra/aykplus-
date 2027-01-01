"""zaman.py IS.json CIKTI_KLASOR N BOYUT [kam2 a:b:c:..] : eşit adımlı is.json -> yavaş başlayıp yavaş biten N aralıklı, ara kareli iş"""
import sys,json,math,os; js,cik,N=sys.argv[1],sys.argv[2],int(sys.argv[3]); J=json.load(open(js)); K=J["kareler"]; n=len(K)-1; os.makedirs(cik,exist_ok=True); O=[]
for i in range(N+1):
    u=(.5-.5*math.cos(math.pi*i/N))*n; j=min(int(u+1e-9),n-1); t=u-j; O.append(dict(npz=K[j]["npz"],maske=K[j]["maske"],b=K[j+1]["npz"],maske2=K[j+1]["maske"],t=round(t,5),ad=f"{i:03d}",u=u/n))
J["kareler"]=O; J["cik"]=cik; J["bo"]=[int(x) for x in sys.argv[4].split("x")]
if len(sys.argv)>5: J["kam2"]=[float(x) for x in sys.argv[5].split(":")]
json.dump(J,open(f"{cik}/is.json","w")); print(len(O))
