import ezdxf
import numpy as np
from ezdxf.math import OCS

def leer_nube_puntos_dxf(ruta):
    doc = ezdxf.readfile(ruta)
    msp = doc.modelspace()

    puntos = []

    for pl in msp.query('LWPOLYLINE[layer=="SECCIONES"]'):
        ocs = OCS(pl.dxf.extrusion)
        elevation = pl.dxf.elevation

        for x, y, *_ in pl.get_points("xyseb"):
            # Convertir XY + elevation a coordenadas reales 3D
            Xw, Yw, Zw = ocs.to_wcs((x, y, elevation))
            puntos.append([Xw, Yw, Zw])

    if not puntos:
        raise ValueError("No se encontraron puntos en la layer SECCIONES.")

    return np.array(puntos, dtype=float)
