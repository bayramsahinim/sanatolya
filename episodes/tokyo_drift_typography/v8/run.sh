cd /tmp/claude-0/s/912151684946/scratchpad; rm -f td8/redone; : > td8/err.txt
printf "%s\n" "$@" | xargs -P4 -I{} sh -c 'python3 td8/movie.py r {} $(({}+25)) 2>>td8/err.txt'; touch td8/redone
