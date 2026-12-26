cd /tmp/claude-0/s/912151684946/scratchpad
rm -f v12/p*.mp4; ls v12/p*.jpg >/dev/null 2>&1
python3 - <<'P' > v12/jobs.txt
for a in range(0,698,29):print(a,min(698,a+29))
P
xargs -P 4 -L 1 python3 v12/movie.py r < v12/jobs.txt
for f in v12/p0*.mp4;do echo "file '$(basename $f)'";done > v12/c.txt
ffmpeg -v error -y -f concat -safe 0 -i v12/c.txt -i mix10.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart v12/full.mp4; echo FULL $(date +%T)
