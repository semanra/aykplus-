# puanlama kareleri: bash kare4.sh ÖNEKNO
rm -f h3_*.png ta_*.png
TDD=td_h.npy LENS=108 SEV=2 bash bes.sh d61.npz d61.npz h3 0,24,46,71 25:2.6:5.2:.33 1100 8
SEV=2 LENS=80 bash bes.sh e21.npz pz14.npz ta 0,8 50:.95:4.7:.86,140:.95:4.7:.86 1100 8
python goz.py mor ../astra/t$1_9090.png h3_00_25:130:50:1000 h3_24_25:130:50:1000 "|" h3_46_25:130:50:1000 h3_71_25:130:50:1000
python goz.py tur ../astra/t$1_squat.png ta_08_50:60:30:1040 ta_08_140:60:30:1040 "|" ta_00_50:0:0:1100:0:.2 ta_00_140:0:0:1100:0:.2
