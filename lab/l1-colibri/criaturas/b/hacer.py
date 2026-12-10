# ES-0033 — construye un concepto en una pose y lo fotografía.
# Uso: blender -b ... -P hacer.py -- c=3 pose=reposo det=2 arcilla=0 res=640x480 spp=32 \
#        vistas="az,el,orto|lente:dist,cx,cy,cz;..." out=/work/criaturas/b/salida/x montar=cols:ruta
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from criatura_lib import *
import concepto3 as c3
import concepto4 as c4

A = dict(c='3', pose='reposo', det='2', arcilla='0', res='640x480', spp='32', vistas='0,0,o1.9,-0.02,0,-0.36',
         out='/work/criaturas/b/salida/prueba', montar='', blur='0', luz='exp', fstop='0', fundir='1', guardar='')
for a in sys.argv[sys.argv.index('--') + 1:]:
    k, v = a.split('=', 1)
    A[k] = v

POSES3 = dict(
    reposo=dict(cola_curv=[10, 50, 140, 380, 760], ala=dict(barrido=-22, elev=38, cab=20, tors=-18, flex=0.3)),
    # agarre: la cola cerrada en hélice sobre algo que no está; el cuerpo descansa colgado de ella
    agarre=dict(inc=58, cola_L=1.05, cola_curv=[150, 380, 620, 760, 820], cola_lat=0.16,
                ala=dict(barrido=-30, elev=48, cab=26, tors=-12, flex=0.3)),
    despegue=dict(inc=62, cabeceo=5, cola_curv=[60, -40, 40, 220, 300], timon=1.9, cola_lat=0.02,
                  ala=dict(barrido=-24, elev=58, cab=32, tors=-24, flex=0.22),
                  ala_mov=dict(elev=9, barrido=5, cab=4)),
    desplaz=dict(inc=18, cuello=1.5, cola_L=1.0, cola_curv=[-150, -110, 120, 200, -100], timon=0.45, cola_lat=0.05,
                 ala=dict(barrido=4, elev=8, cab=14, tors=-20, flex=0.2),
                 ala_mov=dict(elev=46, barrido=16, cab=22)),
)
POSES4 = dict(
    reposo=dict(al_b=0.54, al_c=0.15, al_flecha=0.45, aleta=dict(barrido=8, elev=22, cab=14, tors=-36, flex=0.32)),
    despegue=dict(al_b=0.54, al_c=0.15, al_flecha=0.45, inc=60, cabeceo=5, ten_curv=[10, 30, 20, 120, 380], ten_lat=0.0,
                  aleta=dict(barrido=-22, elev=60, cab=30, tors=-46, flex=0.2)),
    desplaz=dict(al_b=0.54, al_c=0.15, al_flecha=0.5, inc=24, cuello=1.3, ten_phi=-72, ten_L=1.05,
                 ten_curv=[-150, -70, 70, 130, -90], al_onda=0.04,
                 aleta=dict(barrido=-16, elev=14, cab=8, tors=-30, flex=0.55)),
)


def luces(modo):
    if modo == 'arcilla':
        luz((1.6, -1.8, 1.6), (0, 0, -0.1), 130, tam=1.2, nombre='principal')
        luz((-1.6, 1.4, 1.0), (0, 0, -0.1), 150, tam=0.8, color=(0.75, 0.85, 1.0), nombre='borde')
        luz((-1.2, -2.0, -0.6), (0, 0, -0.2), 14, tam=2.5, nombre='relleno')
    else:
        # luz de la experiencia: una principal lateral, contraluz de borde, casi nada de relleno
        K = float(A.get('expo', '1'))
        luz((1.9, -1.3, 1.25), (0.05, 0, -0.05), 170 * K, tam=0.5, color=(1.0, 0.97, 0.94), nombre='principal')
        luz((-1.3, 1.9, 0.9), (0, 0, -0.2), 300 * K, tam=0.4, color=(0.62, 0.78, 1.0), nombre='borde')
        luz((0.2, 1.6, -1.4), (0, 0, -0.4), 80 * K, tam=1.2, color=(0.5, 0.68, 1.0), nombre='borde_bajo')
        luz((-1.0, -2.2, -0.2), (0, 0, -0.2), 5 * K, tam=3.0, color=(0.6, 0.7, 1.0), nombre='relleno')


limpiar()
rx, ry = [int(x) for x in A['res'].split('x')]
arcilla = A['arcilla'] == '1'
blur = float(A['blur'])
sc = preparar(res=(rx, ry), muestras=int(A['spp']), blur=blur,
              fondo=(0.02, 0.022, 0.026) if arcilla else (0.0025, 0.0032, 0.006))
if A['c'] == '3':
    info = c3.construir(POSES3[A['pose']], detalle=int(A['det']))
else:
    info = c4.construir(POSES4[A['pose']], detalle=int(A['det']), fundir_aletas=A['fundir'] == '1')
if arcilla:
    bpy.context.view_layer.material_override = mat_simple('arcilla', (0.42, 0.43, 0.45), rough=0.55)
luces('arcilla' if arcilla else A['luz'])
if A['guardar']:
    bpy.ops.wm.save_as_mainfile(filepath=A['guardar'])

rutas = []
for i, v in enumerate(A['vistas'].split(';')):
    az, el, op, cx, cy, cz = v.split(',')
    kw = {}
    if op.startswith('o'):
        kw = dict(orto=float(op[1:]), dist=6)
    else:
        le, di = op.split(':')
        kw = dict(lente=float(le), dist=float(di))
        if float(A['fstop']) > 0:
            kw.update(fstop=float(A['fstop']), foco=float(di))
    if cx.startswith('T'):      # centro sobre el tentáculo, en el parámetro dado
        esp = info.get('esp_cola') or info.get('esp_ten')
        centro = tuple(esp.en(float(cx[1:]))[0] + np.array([0, float(cy), float(cz)]))
    else:
        centro = (float(cx), float(cy), float(cz))
    camara(centro, az=float(az), el=float(el), **kw)
    r = A['out'] + ('_%d.png' % i if ';' in A['vistas'] else '.png')
    render(r)
    rutas.append(r)
if A['montar']:
    cols_, dest = A['montar'].split(':', 1)
    montar(rutas, int(cols_), dest)
print('INFO', {k: v for k, v in info.items() if k in ('conteo', 'ventosas')})
