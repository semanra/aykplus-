"""90 Sumo Deadlift: ayak geniş, uçlar dışa; el bacakların arasında; diz ayak ucu yönünde açık, gövde daha dik."""
from poz import *
NO,AD=90,"17 Sumo Deadlift"; KAM=[16,5,5.5,.80]; ALET=[("bar","bar",dict(pr=.225,px=.66))]; BAR_KG=100; KAS={18:1.,19:.8,25:1.,21:1.,22:1.,23:1.,26:.5,27:.5,13:.5}; YAVAS="geri"
def poz(u): d,b=cekis(u,.375,38,.195,-.101,.2265,86,0,.02,2,-1,geri=3,kisa=.006); return d,{"bar":M4(t=b)}
