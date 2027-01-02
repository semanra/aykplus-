# bash kuyruk.sh "no:anahtarlar" ... : sırayla et çöz + yoğun gövdeye yay. Günlük y/plan/coz_NO.log
export PATH="$HOME/.ayk-python/Scripts:$PATH" PYTHONUTF8=1
for q in "$@"; do n=${q%%:*}; k=${q#*:}; python coz.py $n $k ${ADIM:-24} > y/plan/coz_$n.log 2>&1 && python yay.py $n $k > y/plan/yay_$n.log 2>&1; echo "BİTTİ $n $(date +%T)" >> y/plan/kuyruk.log; done
