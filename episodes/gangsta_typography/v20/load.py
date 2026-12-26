"put the words back and run: python3 load.py > g10/movie.py"
import re,json;W=json.load(open('g10/words10.json'));print(re.sub(r'W(\d+)_',lambda m:W[int(m[1])],open(__file__.replace('load.py','movie.py')).read()),end='')
