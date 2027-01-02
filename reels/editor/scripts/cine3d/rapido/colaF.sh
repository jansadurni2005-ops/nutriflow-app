# exporta cada reel aprobado en orden: añadir líneas a aprobados.txt
n=0; while true; do r=$(sed -n "$((n+1))p" aprobados.txt); if [ -z "$r" ]; then sleep 2; continue; fi; [ "$r" = FIN ] && break; ../v100/b3d/bin/python monta.py $r final && ../v100/b3d/bin/python verifica.py $r; n=$((n+1)); done
