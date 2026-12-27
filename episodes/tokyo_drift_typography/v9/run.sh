cd /tmp/claude-0/s/912151684946/scratchpad; rm -f td9/redone; : > td9/err.txt
printf "%s\n" "$@" | xargs -P4 -I{} sh -c 'python3 td9/movie.py r {} $(({}+25)) 2>>td9/err.txt'; touch td9/redone
