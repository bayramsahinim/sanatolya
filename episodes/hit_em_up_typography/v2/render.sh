cd /tmp/claude-0/s/912151684946/scratchpad
N=$(python3 -c "print(int((51.0-13.09)*24000/1001))")
rm -f h2/r/*.mp4 h2/godone; seq 0 48 $((N-1)) | xargs -P4 -I{} sh -c 'e=$(({}+48)); [ $e -gt '$N' ]&&e='$N'; python3 h2/movie.py r {} $e' 2>h2/r.err; touch h2/godone
