#!/bin/bash
# Aynı anda tek Blender (bellek 16 GB): bash ../blender_kilit.sh <komut...>
K=/c/Users/aykaraali/Desktop/AYK-animasyon-deneme/.blender_kilit
while ! mkdir "$K" 2>/dev/null; do o=$(cat "$K/pid" 2>/dev/null); [ -n "$o" ] && ! kill -0 "$o" 2>/dev/null && rm -f "$K/pid" && rmdir "$K" 2>/dev/null; sleep 2; done
echo $$ > "$K/pid"; trap 'rm -f "$K/pid"; rmdir "$K"' EXIT
"$@"
