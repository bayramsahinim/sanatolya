N=354;for a in ${@:-0 80 160 215 250 280 310};do case $a in 0)e=80;;80)e=160;;160)e=215;;215)e=250;;250)e=280;;280)e=310;;*)e=$N;;esac;echo $a $e;done|xargs -P 3 -L1 python3 mix9.py r >v9/run.txt 2>&1
for f in $(ls v9/p0*.mp4);do echo "file '$PWD/$f'";done>v9/c.txt
ffmpeg -v error -y -f concat -safe 0 -i v9/c.txt -i mix9.wav -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart v9/part1.mp4;ffprobe -v error -show_entries stream=codec_name,nb_frames,duration -of csv v9/part1.mp4;cat v9/run.txt;echo done
