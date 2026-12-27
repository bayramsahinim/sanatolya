rm -f td10/redone; : > td10/err.txt
printf "%s\n" "$@" | xargs -P4 -I{} sh -c 'python3 td10/movie.py r {} $(({}+25)) 2>>td10/err.txt'; touch td10/redone
