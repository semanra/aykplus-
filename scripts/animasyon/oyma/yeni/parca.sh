# bash parca.sh is.json SON_DOSYA PARCA : işi küçük parçalarla bitirir, arada kilidi bırakır
for i in $(seq 1 60); do [ -f "$2" ] && break; ENCOK=$3 bash film.sh $1; sleep 6; done
