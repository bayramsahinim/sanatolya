cd /tmp/claude-0/s/912151684946/scratchpad; rm -f td7/redone; : > td7/err.txt
printf "%s\n" "$@" | xargs -P4 -I{} sh -c 'python3 td7/movie.py r {} $(({}+25)) 2>>td7/err.txt'; touch td7/redone
