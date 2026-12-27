cd "$(dirname "$0")/.."; rm -f td2/redone; : > td2/err.txt
printf "%s\n" "$@" | xargs -P4 -I{} sh -c 'python3 td2/movie.py r {} $(({}+25)) 2>>td2/err.txt'; touch td2/redone
