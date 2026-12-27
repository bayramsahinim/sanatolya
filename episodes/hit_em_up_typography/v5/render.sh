cd /tmp/claude-0/s/912151684946/scratchpad
rm -f h5/alldone; python3 h5/gx.py >h5/gx.log 2>&1
seq 0 48 1073 | xargs -P4 -I{} sh -c 'e=$(({}+48)); [ $e -gt 1074 ]&&e=1074; python3 h5/movie.py r {} $e' 2>h5/r.err
sed 's#h3/#h5/#g;s#h2/mix#h4/mix#' h3/join.sh > h5/join.sh; bash h5/join.sh /home/user/sanatolya/output/Hit_Em_Up_v5_16x9.mp4 >h5/join.log 2>&1; touch h5/alldone
