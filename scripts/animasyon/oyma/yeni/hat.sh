# bash hat.sh NO ... : et çözümü biten hareketi bekler, sonra film kur -> ölç -> EEVEE -> iki zeminde teslim. Günlük y/plan/hat.log
export PATH="$HOME/.ayk-python/Scripts:$PATH" PYTHONUTF8=1
for q in "$@"; do n=${q%%:*}; k=0,.25,.5,.75,1; [ "$q" != "$n" ] && k=${q#*:}
 until grep -q "BİTTİ $n " y/plan/kuyruk.log; do sleep 10; done; t0=$SECONDS
 python film_kur.py $n $k > y/plan/kur_$n.log 2>&1 && python olc_film.py $n f > y/plan/olc_$n.log 2>&1; bash film_k.sh y/h/$n/f/is.json > y/plan/film_$n.log 2>&1; python teslim.py $n > y/plan/tes_$n.log 2>&1
 echo "TESLİM $n $(date +%T) $((SECONDS-t0)) sn" >> y/plan/hat.log; done
