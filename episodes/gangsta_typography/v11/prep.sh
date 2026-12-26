cd /tmp/claude-0/s/912151684946/scratchpad
python3 v11/lam2.py r 1-93 153-161 174-190 & python3 v11/lam2.py r 191-240 292-368 & python3 v11/lam2.py r 369-485 & python3 v11/lam2.py r 486-562 & wait; echo LAMA $(date +%T)
python3 v11/rvm.py 0 4 5 & python3 v11/rvm.py 1 2 9 & python3 v11/rvm.py 3 7 & python3 v11/rvm.py 6 8 & wait; echo RVM $(date +%T)
bash v11/sr.sh; date +%T
