cd /tmp/claude-0/s/912151684946/scratchpad
while [ ! -f h3/srdone ];do sleep 2;done
cat h4/more.txt >> h3/need.txt; sed -i '/^$/d' h3/need.txt; python3 h3/sr.py 0 1 >>h3/sr4.log 2>&1
python3 h4/slow.py 0 1 >h4/slow.log 2>&1
N=$(python3 -c "print(int((57.9-13.09)*24000/1001))")
# everything before frame 768 is unchanged from version 3
for a in $(seq 0 48 720);do case $a in 48|96|192|288|336);; *) ln -sf ../../h3/r/r$(printf %04d $a).mp4 h4/r/r$(printf %04d $a).mp4;; esac;done
(echo 48; echo 96; echo 192; echo 288; echo 336; seq 768 48 $((N-1))) | xargs -P4 -I{} sh -c 'e=$(({}+48)); [ $e -gt '$N' ]&&e='$N'; python3 h4/movie.py r {} $e' 2>h4/r.err
sed 's#h3/#h4/#g;s#h2/mix#h4/mix#' h3/join.sh > h4/join.sh; bash h4/join.sh /home/user/sanatolya/output/Hit_Em_Up_v4_16x9.mp4 >h4/join.log 2>&1; touch h4/alldone
