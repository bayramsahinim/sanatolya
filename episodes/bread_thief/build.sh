#!/bin/sh
# joins the parts of the scenes into world/shots.js
cd "$(dirname "$0")/world" && cat shots_head.js shots_rocks.js shots_a.js $(ls shots_b.js shots_c.js 2>/dev/null) shots_tail.js > shots.js && node --check --input-type=module < shots.js && echo joined $(wc -c < shots.js)
