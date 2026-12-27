cd "$(dirname "$0")/.."; rm -f td4/redone; : > td4/err.txt
printf "%s\n" "$@" | xargs -P4 -I{} sh -c 'python3 td4/movie.py r {} $(({}+25)) 2>>td4/err.txt'; touch td4/redone
