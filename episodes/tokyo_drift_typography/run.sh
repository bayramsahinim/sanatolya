cd "$(dirname "$0")/.."; rm -f td/r0*.mp4 td/done td/err.txt
seq 0 25 850 | xargs -P4 -I{} sh -c 'python3 td/movie.py r {} $(({}+25)) 2>>td/err.txt'
ls td/r0*.mp4 | sort | sed "s#.*/#file '#;s#\$#'#" > td/li.txt
ffmpeg -v error -y -f concat -safe 0 -i td/li.txt -i td/mix.wav -map 0:v -map 1:a -vf "setparams=colorspace=bt709:color_trc=bt709:color_primaries=bt709" -c:v libx264 -preset medium -crf 18 -maxrate 24M -bufsize 36M -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart ${1:-/home/user/sanatolya/output/Tokyo_Drift_v1_16x9.mp4} && touch td/done
