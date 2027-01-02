# cola única de piezas: coge el siguiente reel libre
H=$1; shift
for r in "$@"; do if [ ! -f r/$r.hecho ] && mkdir r/$r.lock 2>/dev/null; then ../v100/b3d/bin/python pieza.py $r $H 2>&1 | grep --line-buffered -E " s$|Error|line [0-9]"; echo "LISTO $r $(date +%T)"; rmdir r/$r.lock; touch r/$r.hecho; fi; done
