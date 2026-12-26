cd /tmp/claude-0/s/912151684946/scratchpad
rm -f v13/p*.mp4; ls v13/p*.jpg >/dev/null 2>&1
python3 - <<'P' > v13/jobs.txt
for a in range(0,740,20):print(a,min(740,a+20))
P
xargs -P 4 -L 1 python3 v13/movie.py r < v13/jobs.txt
for f in v13/p0*.mp4;do echo "file '$(basename $f)'";done > v13/c.txt
ffmpeg -v error -y -f concat -safe 0 -i v13/c.txt -i v13/mix13.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart v13/full.mp4; echo FULL $(date +%T)
