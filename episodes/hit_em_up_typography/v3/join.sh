cd /tmp/claude-0/s/912151684946/scratchpad
rm -f h3/l.txt; for f in $(ls h3/r/r*.mp4 | sort);do echo "file '$PWD/$f'" >>h3/l.txt;done
ffmpeg -v error -y -f concat -safe 0 -i h3/l.txt -i h2/mix.wav -map 0:v -map 1:a -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset medium -crf 15 -maxrate 34M -bufsize 60M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest $1
ffprobe -v error -count_frames -show_entries stream=codec_type,nb_read_frames,width,height,r_frame_rate,duration -of csv $1; ls -la $1
