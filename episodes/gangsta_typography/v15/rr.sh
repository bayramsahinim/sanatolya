cd /tmp/claude-0/s/912151684946/scratchpad
for j in 0 1 2 3;do awk "NR%4==$j" g5/need.txt | python3 g5/rife.py & done; wait; touch g5/rdone
