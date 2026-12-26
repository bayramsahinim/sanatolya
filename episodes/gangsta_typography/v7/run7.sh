for a in ${@:-0 54 108 162 216 270};do echo $a $((a+54>320?320:a+54));done | xargs -P 3 -L1 python3 mix7.py r > v7/run.txt 2>&1
for f in $(ls v7/p0*.mp4);do echo "file '$PWD/$f'";done>v7/c.txt
ffmpeg -v error -y -f concat -safe 0 -i v7/c.txt -i mix7.wav -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart v7/part1.mp4; ffprobe -v error -show_entries stream=codec_name,nb_frames,duration -of csv v7/part1.mp4;cat v7/run.txt
