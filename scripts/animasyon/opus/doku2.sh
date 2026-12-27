set -e   # bir adım hata verirse dur
# lif.py'den sonrası (hızlı): bash doku2.sh
cp td_ham.npy td.npy; cp td_h_ham.npy td_h.npy; python dikis.py td_l.npy td.npy td_h.npy; python taban_ayak.py td.npy td_h.npy >/dev/null; python ayakb.py td.npy td_h.npy; python el.py td.npy td_h.npy; python ayakk.py td.npy td_h.npy; python maske.py; python kabar4.py
