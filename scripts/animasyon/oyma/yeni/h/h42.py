"""42 Conventional Deadlift: plaka yerde başlar, bar ayak ortasının üstünde dikey gider; kalça diz ile omuz arasında, sırt düz, üstte geriye yaslanma yok."""
from poz import *
NO,AD=42,"16 Conventional Deadlift"; KAM=[60,6,5.5,.80]; ALET=[("bar","bar",dict(pr=.225,px=.62))]; BAR_KG=100; KAS={18:1.,26:1.,27:1.,13:1.,21:.5,22:.5,23:.5,10:.45,33:.45,8:.35,9:.3}; YAVAS="geri"
def poz(u): d,b=cekis(u,.100,9,.275,-.116,.2265,82,0,.035,0,-1); return d,{"bar":M4(t=b)}
