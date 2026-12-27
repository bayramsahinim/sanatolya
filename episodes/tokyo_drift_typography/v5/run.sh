cd "$(dirname "$0")/.."; rm -f td5/redone; : > td5/err.txt
printf "%s\n" "$@" | xargs -P4 -I{} sh -c 'python3 td5/movie.py r {} $(({}+25)) 2>>td5/err.txt'; touch td5/redone
