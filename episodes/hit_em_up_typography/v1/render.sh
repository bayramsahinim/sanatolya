cd "$WORK"

rm -f h/r/*; date +%T >h/go.log; seq 0 60 957 | xargs -P4 -I{} sh -c 'e=$(({}+60)); [ $e -gt 958 ]&&e=958; python3 h/movie.py r {} $e' 2>h/r.err; date +%T >>h/go.log; touch h/godone
