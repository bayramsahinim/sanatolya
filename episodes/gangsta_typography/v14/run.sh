# pieces that are the same as in v13 are copied from there; only the listed ones are new
cd "$(dirname "$0")/.."
for a in 160 180 540 560 580;do echo $a $((a+10));echo $((a+10)) $((a+20));done | xargs -P 4 -L 1 python3 v14/movie.py r
for f in v14/p0*.mp4;do echo "file '$(basename $f)'";done > v14/c.txt
ffmpeg -v error -y -f concat -safe 0 -i v14/c.txt -i v14/mix14.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart v14/full.mp4; echo FULL $(date +%T)
