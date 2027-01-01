while pgrep -f "render22.py 720" >/dev/null; do sleep 2; done
MODO=obj nice -n 2 b3d/bin/python render24.py 720 8 4 0 354 0 r/o7 > r24.log 2>&1
MODO=som nice -n 2 b3d/bin/python render83.py 360 12 4 7:63,95:281 r/ws > r83.log 2>&1
MODO=obj nice -n 2 b3d/bin/python render83.py 792 10 4 7:63,95:281 r/wo >> r83.log 2>&1
