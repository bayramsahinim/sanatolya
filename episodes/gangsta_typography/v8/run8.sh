python3 -c "import sys;sys.argv=['x'];import mix8;mix8.load()"
N=358;for a in ${@:-0 51 102 153 204 255 306};do e=$((a+51));[ $a = 306 ]&&e=$N;echo $a $e;done|xargs -P 3 -L1 python3 mix8.py r >v8/run.txt 2>&1
for f in $(ls v8/p0*.mp4);do echo "file '$PWD/$f'";done>v8/c.txt
ffmpeg -v error -y -f concat -safe 0 -i v8/c.txt -i mix8.wav -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart v8/part1.mp4;ffprobe -v error -show_entries stream=codec_name,nb_frames,duration -of csv v8/part1.mp4;cat v8/run.txt;echo done
