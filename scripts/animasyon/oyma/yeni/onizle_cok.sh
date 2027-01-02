for n in "$@"; do python onizle.py $n; done 2>&1 | cut -c1-360
