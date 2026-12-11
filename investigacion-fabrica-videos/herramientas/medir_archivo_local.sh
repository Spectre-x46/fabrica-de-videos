#!/bin/bash
# A8: mediciones locales de un mp4 aportado por el usuario (sin API ni navegador).
# uso: medir_archivo_local.sh <tag> <id> <archivo.mp4> <dir_salida> <dir_wav>
# Salidas en <dir_salida>: cortes.txt (instantes de corte, umbral de escena 0.3), loudness.txt (EBU R128),
# frames/ (0, 5, 15 s y cada 15 s, 480 px, jpg) ; en <dir_wav>: <tag>_<id>.wav (mono 44,1 kHz, para Demucs).
set -u
tag=$1; id=$2; f=$3; out=$4; wavdir=$5
mkdir -p "$out/frames" "$wavdir"
ffmpeg -nostdin -v error -y -i "$f" -vn -ac 1 -ar 44100 -c:a pcm_s16le "$wavdir/${tag}_${id}.wav"
ffmpeg -nostdin -i "$wavdir/${tag}_${id}.wav" -af ebur128 -f null - 2>&1 | grep -A12 "Summary" > "$out/loudness.txt"
ffmpeg -nostdin -i "$f" -vf "scale=320:-2,select='gt(scene,0.3)',showinfo" -an -f null - 2>&1 | grep -o "pts_time:[0-9.]*" | cut -d: -f2 > "$out/cortes.txt"
dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
for t in 0 5 $(seq 15 15 ${dur%.*}); do
  ffmpeg -nostdin -v error -y -ss $t -i "$f" -frames:v 1 -vf scale=480:-2 -q:v 4 "$out/frames/t$(printf %04d $t).jpg"
done
echo "$tag $id dur=$dur cortes=$(wc -l < "$out/cortes.txt") frames=$(ls "$out/frames" | wc -l)"
