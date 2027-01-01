"""olcu.py : eski ve yeni figürün oranları ile Drillis-Contini şeması (boya göre yüzde)"""
import numpy as np; import kemikler as K; no=K.no
def olc(y,bas,ayak): j=lambda a:y[K.AD.index(a)]; H=np.load(bas)["V"][:,2].max()-ayak; z=lambda a:j(a)[2]-ayak; return H,dict(diz=z("lowerleg01.L"),kalça=z("upperleg01.L"),uyluk=no(j("upperleg01.L")-j("lowerleg01.L")),kaval=no(j("foot.L")-j("lowerleg01.L")),**{"üst kol":no(j("upperarm01.L")-j("lowerarm01.L")),"ön kol":no(j("wrist.L")-j("lowerarm01.L"))},omuz=z("upperarm01.L"),**{"omuz-bilek":no(j("upperarm01.L")-j("lowerarm01.L"))+no(j("wrist.L")-j("lowerarm01.L"))})
G=np.load("govde2.npz",allow_pickle=True)["head"].astype(float); E=olc(G,"BE_ayakta.npz",np.load("E_ayakta.npz")["P"][:,2].min()); Y=olc(K.Y,"BA_ayakta.npz",0.); R={"diz":28.5,"kalça":53.0,"uyluk":24.5,"kaval":24.6,"üst kol":18.6,"ön kol":14.6,"omuz":81.8,"omuz-bilek":33.2}
if __name__=="__main__":
    print("boy",round(100*E[0],1),round(100*Y[0],1)); [print(f"{k:11s} eski %{100*E[1][k]/E[0]:5.1f}  yeni %{100*Y[1][k]/Y[0]:5.1f}  insan %{R[k]}") for k in R]
