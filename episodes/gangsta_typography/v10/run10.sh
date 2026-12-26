# chunk starts; the last chunk ends at N
N=838;L="${@:-$(seq 0 40 837)}"
python3 -c "import sys;sys.argv=['x'];import mix10 as m;m.load();import eazy10 as e;e.eqdata()"
for a in $L;do e=$((a+40));[ $e -gt $N ]&&e=$N;echo $a $e;done|xargs -P 3 -L1 python3 mix10.py r >v10/run.txt 2>&1
for f in $(ls v10/p0*.mp4);do echo "file '$PWD/$f'";done>v10/c.txt
ffmpeg -v error -y -f concat -safe 0 -i v10/c.txt -i mix10.wav -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart v10/full.mp4;ffprobe -v error -show_entries stream=codec_name,nb_frames,duration -of csv v10/full.mp4;cat v10/run.txt;echo done
