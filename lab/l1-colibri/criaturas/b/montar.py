# ES-0033 — une PNG ya renderizados en una lámina. Uso: -P montar.py -- cols salida a.png b.png ...
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from criatura_lib import montar
a = sys.argv[sys.argv.index('--') + 1:]
montar(a[2:], int(a[0]), a[1])
