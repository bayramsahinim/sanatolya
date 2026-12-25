k=$1; export RES=.83334 SPP=4
OUT=full/B python3 b/sb.py r $k 149 2 > b/fB$k.log 2>&1
OUT=full/C python3 b/sc.py r $k 173 2 > b/fC$k.log 2>&1
OUT=full/D python3 b/sd.py r $k 218 2 > b/fD$k.log 2>&1
OUT=full/A python3 b/scene.py r $((47+k)) 137 2 > b/fA$k.log 2>&1
echo done > b/fin$k
