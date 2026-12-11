#!/bin/bash
# Mide un comando de render: tiempo de pared, memoria usada del sistema (pico - inicio) y CPU media.
# Uso: medir_render.sh <etiqueta> <archivo_resultado.tsv> -- <comando...>
etq=$1; out=$2; shift 3
m0=$(free -m | awk '/Mem:/{print $3}'); pico=$m0
read -r _ u0 n0 s0 i0 _ < /proc/stat
t0=$(date +%s.%N)
"$@" > "${out%.tsv}.$etq.log" 2>&1 &
pid=$!
while kill -0 $pid 2>/dev/null; do m=$(free -m | awk '/Mem:/{print $3}'); [ $m -gt $pico ] && pico=$m; sleep 1; done
wait $pid; rc=$?
t1=$(date +%s.%N)
read -r _ u1 n1 s1 i1 _ < /proc/stat
cpu=$(echo "scale=1; 100*(($u1+$n1+$s1)-($u0+$n0+$s0))/(($u1+$n1+$s1+$i1)-($u0+$n0+$s0+$i0))" | bc)
seg=$(echo "$t1-$t0" | bc)
LC_NUMERIC=C printf "%s\t%s\t%.1f\t%s\t%s\n" "$etq" "$rc" "$seg" "$((pico-m0))" "$cpu" | tee -a "$out"
