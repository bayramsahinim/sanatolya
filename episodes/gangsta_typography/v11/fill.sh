cd /tmp/claude-0/s/912151684946/scratchpad
python3 v11/clean.py
for p in m f;do for r in "1 140" "141 281" "282 422" "423 562";do python3 v11/fill.py $p $r & done;wait;echo $p $(date +%T);done
echo DONE