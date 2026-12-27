# bütün doku zinciri tek komut (≈60 sn): bash doku.sh
python lif.py td_ham.npy td_l.npy | tail -1; cp td_ham.npy td.npy; cp td_h_ham.npy td_h.npy
python dikis.py td_l.npy td.npy td_h.npy; python taban_ayak.py td.npy td_h.npy >/dev/null; python ayakb.py td.npy td_h.npy; python el.py td.npy td_h.npy; python maske.py; python kabar4.py
