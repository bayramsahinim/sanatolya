cd "$(dirname "$0")/.."; rm -f td6/redone; : > td6/err.txt
printf "%s\n" "$@" | xargs -P4 -I{} sh -c 'python3 td6/movie.py r {} $(({}+25)) 2>>td6/err.txt'; touch td6/redone
