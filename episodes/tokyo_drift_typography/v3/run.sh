rm -f td3/redone; : > td3/err.txt
printf "%s\n" "$@" | xargs -P4 -I{} sh -c 'python3 td3/movie.py r {} $(({}+25)) 2>>td3/err.txt'; touch td3/redone
