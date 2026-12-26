cd /tmp/claude-0/s/912151684946/scratchpad; rm -f ak3/r0*.mp4 ak3/done
while [ ! -f ak3/rdone ];do sleep 2;done
for a in 0000 0025 0675;do cp ak/r$a.mp4 ak3/;done
seq 50 25 650 | xargs -P4 -I{} sh -c 'python3 ak3/movie.py r {} $(({}+25)) >>ak3/out.txt 2>>ak3/err.txt'
sed 's#ak/#ak3/#' ak/li.txt > ak3/li.txt
ffmpeg -v error -y -f concat -safe 0 -i ak3/li.txt -i ak/mix.wav -map 0:v -map 1:a -vf "setparams=colorspace=bt709:color_trc=bt709:color_primaries=bt709" -c:v libx264 -preset fast -crf 17 -maxrate 24M -bufsize 36M -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart /home/user/sanatolya/output/Akon_Ghetto_v3_16x9.mp4 && touch ak3/done
