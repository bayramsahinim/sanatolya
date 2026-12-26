cd /tmp/claude-0/s/912151684946/scratchpad; rm -f ak/r0*.mp4 ak/done
seq 0 25 675 | xargs -P4 -I{} sh -c 'python3 ak/movie.py r {} $(({}+25)) 2>>ak/err.txt'
ls ak/r0*.mp4 | sort | sed "s#.*/#file '#;s#\$#'#" > ak/li.txt
ffmpeg -v error -y -f concat -safe 0 -i ak/li.txt -i ak/mix.wav -map 0:v -map 1:a -vf "setparams=colorspace=bt709:color_trc=bt709:color_primaries=bt709" -c:v libx264 -preset medium -crf 18 -maxrate 24M -bufsize 36M -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart /home/user/sanatolya/output/Akon_Ghetto_v1_16x9.mp4 && touch ak/done
