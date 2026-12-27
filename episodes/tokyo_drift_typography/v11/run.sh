rm -f td11/redone; : > td11/err.txt
printf "%s\n" "$@" | xargs -P4 -I{} sh -c 'python3 td11/movie.py r {} $(({}+25)) 2>>td11/err.txt'; touch td11/redone
