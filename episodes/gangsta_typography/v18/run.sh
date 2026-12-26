cd /tmp/claude-0/s/912151684946/scratchpad; rm -f g8/r0*.mp4 g8/done g8/main.mp4 g8/out.txt g8/err.txt
go(){ xargs -P4 -I{} sh -c 'python3 g8/movie.py r {} $(({}+20)) >>g8/out.txt 2>>g8/err.txt'; }
for a in $(seq 140 20 520);do cp g7/$(printf r%04d $a).mp4 g8/;done
(seq 0 20 120; echo 540) | go
for a in $(seq 0 20 540);do printf "file 'r%04d.mp4'\n" $a;done > g8/m.txt; ffmpeg -v error -y -f concat -safe 0 -i g8/m.txt -c copy g8/main.mp4
seq 560 20 700 | go
for a in $(seq 0 20 700);do printf "file 'r%04d.mp4'\n" $a;done > g8/li.txt
ffmpeg -v error -y -f concat -safe 0 -i g8/li.txt -i g5/mix.wav -map 0:v -map 1:a -vf "scale=in_color_matrix=bt601:out_color_matrix=bt709,setparams=colorspace=bt709:color_trc=bt709:color_primaries=bt709" -c:v libx264 -preset fast -crf 17 -maxrate 24M -bufsize 36M -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart /home/user/sanatolya/output/Gangsta_v18_16x9.mp4 && touch g8/done
